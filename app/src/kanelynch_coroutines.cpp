// kanelynch-nx (2026-12-04): Kane & Lynch's coroutines (IO Interactive's Glacier engine) on host fibers.
//
// The game runs its scripted objects as coroutines that share the guest stack and swap it by copying
// (docs/kanelynch-notes.md, "Coroutines"):
//   - the scheduler stores its r1 in the coroutine's context (ctx = *(co + 12): +1352), sets up the scheduler buffer
//     (setjmp into the global jmp_buf below), and either calls the coroutine's body (first run: the function hooked
//     here, after a 4128-byte alloca) or, for a coroutine that yielded (state *(co + 8) == 2), copies the saved stack
//     slice back to where it was and longjmps into ctx;
//   - a yield setjmps into ctx, copies its guest stack slice (r1 up to the scheduler's r1 - 4096) to the heap
//     (+1344, size +1348) and longjmps to the scheduler buffer; the body ends (state 4) with that same longjmp.
// Recompiled code keeps its call chain on the host stack, and a host longjmp out of the body unwinds the coroutine's
// host frames: the resume's longjmp then went into a frame that was gone (PC run menu2: STATUS_INVALID_UNWIND_TARGET,
// C0000028, in the resume as the first mission loaded).
//
// Here each coroutine body runs on a host fiber of its own, and the two longjmps that cross between the scheduler and
// a coroutine become fiber switches (renut_pch.h's g_ppc_longjmp_hook):
//   - on a coroutine's fiber, a longjmp to the scheduler buffer switches to the fiber that started it, which then does
//     that longjmp on its own stack, where the scheduler's setjmp is;
//   - on the scheduler's side, a longjmp to a coroutine's ctx switches to that coroutine's fiber, which then does that
//     longjmp on its own stack, where its yield's setjmp is.
// The game's own guest stack copies still run, unchanged: the guest memory is as on the console, and each setjmp site
// reloads the guest registers it saved (the codegen's `ctx = env`), so the one PPCContext the thread uses is right after
// every switch. A coroutine whose state is 4 after it switched out has ended: its fiber is destroyed. A context made
// again at the address of a fiber that never ended (a coroutine dropped while it was suspended) gets a new fiber.
//
// Anything it cannot handle (a coroutine started inside another, a context address that is not plausible, no host
// fiber) runs the game's own code, as before.
#include <atomic>
#include <cstdint>
#include <cstring>
#include <memory>
#include <mutex>
#include <unordered_map>

#include <rex/cvar.h>
#include <rex/hook.h>
#include <rex/logging.h>
#include <rex/thread/fiber.h>

#include "renut_pch.h"

REXCVAR_DEFINE_BOOL(kanelynch_coroutine_fibers, true, "Kanelynch/Engine",
                    "Kane & Lynch's coroutines (Glacier's stack-copying setjmp/longjmp ones) on host fibers. false: the "
                    "game's own code, which crashes at the first mission on the PC (src/kanelynch_coroutines.cpp). Read "
                    "once")
    .lifecycle(rex::cvar::Lifecycle::kInitOnly);
REXCVAR_DEFINE_INT32(kanelynch_coroutine_stack_kb, 2048, "Kanelynch/Engine",
                     "kanelynch_coroutine_fibers: each coroutine's host stack in KB (its recompiled calls nest on it)")
    .range(256, 65536)
    .lifecycle(rex::cvar::Lifecycle::kInitOnly);

REXCVAR_DEFINE_INT32(kanelynch_coroutine_trace, 0, "Kanelynch/Engine",
                     "kanelynch_coroutine_fibers: log this many coroutine events (start / yield / resume / end, with the "
                     "guest r1 and state); 0 none")
    .range(0, 1000000)
    .lifecycle(rex::cvar::Lifecycle::kInitOnly);

REX_EXTERN(__imp__sub_8251E890);

namespace {

constexpr uint32_t kSchedulerBuffer = 0x832CB460;  // the scheduler's jmp_buf (lis r11,-31955; addi r3,r11,-19360)
constexpr uint32_t kCoContext = 12;                // *(co + 12): the coroutine's context, its jmp_buf first
constexpr uint32_t kCoState = 8;                   // *(co + 8): 1 running, 2 yielded, 3, 4 ended
constexpr uint32_t kStateEnded = 4;

// As the generated code reads: the physical heap (0xE0000000 and up) sits 4 KB further on in the host's view
// (REX_PHYS_HOST_OFFSET). The coroutine objects and their contexts live there (0xF4CF7020).
inline uint32_t LoadU32(uint8_t *base, uint32_t ea) {
  uint32_t v;
  std::memcpy(&v, base + ea + REX_PHYS_HOST_OFFSET(ea), 4);
  return __builtin_bswap32(v);
}
// The whole guest space but the first and last 64 KB (contexts come from the physical heap, 0xE0000000 and up: 0xF4CF7020).
inline bool Plausible(uint32_t ea) { return ea >= 0x10000 && ea < 0xFFFF0000u; }

struct Coroutine {
  rex::thread::Fiber *host = nullptr;
  rex::thread::Fiber *parent = nullptr;  // the fiber that switched to it last (the scheduler's)
  PPCContext *ctx = nullptr;
  uint8_t *base = nullptr;
  uint32_t co = 0, buffer = 0;
  // the longjmp the other side does when it is switched to
  uint32_t jump_buffer = 0;
  int jump_value = 0;
  bool running = false;
  bool returned = false;  // the body returned (it never does on the console)
};

std::mutex g_mutex;
std::unordered_map<uint32_t, std::unique_ptr<Coroutine>> g_coroutines;  // by context address
uint64_t g_started = 0, g_ended = 0, g_dropped = 0, g_switches = 0, g_refused = 0;
thread_local Coroutine *t_current = nullptr;  // the coroutine whose fiber runs now on this thread

std::atomic<int> g_trace_left{-1};
#define CO_TRACE(...)                                                                       do {                                                                                        if (g_trace_left.load(std::memory_order_relaxed) > 0 && g_trace_left.fetch_sub(1) > 0)       REXLOG_INFO("[coroutine-trace] " __VA_ARGS__);                                        } while (0)

bool On() {
  static const bool on = REXCVAR_GET(kanelynch_coroutine_fibers);
  return on;
}

// Back on the scheduler's side after a switch to c: destroy its fiber if the coroutine ended.
void AfterSwitchBack(Coroutine *c) {
  const bool ended = c->returned || LoadU32(c->base, c->co + kCoState) == kStateEnded;
  std::lock_guard<std::mutex> lock(g_mutex);
  c->running = false;
  CO_TRACE("back co {:08X} state {} r1 {:08X}{}", c->co, LoadU32(c->base, c->co + kCoState), c->ctx->r1.u32,
           ended ? " (ended)" : "");
  if (!ended)
    return;
  ++g_ended;
  if (g_ended <= 4 || (g_ended % 1000) == 0)
    REXLOG_INFO("[coroutine] {:08X} ended ({} started, {} ended, {} dropped, {} switches, {} live)", c->co, g_started,
                g_ended, g_dropped, g_switches, g_coroutines.size() - 1);
  c->host->Destroy();
  g_coroutines.erase(c->buffer);
}

void FiberMain(void *param) {
  Coroutine *c = static_cast<Coroutine *>(param);
  __imp__sub_8251E890(*c->ctx, c->base);
  // The body ends with a longjmp to the scheduler on the console; if it returns, the scheduler's call returns.
  c->returned = true;
  t_current = nullptr;
  rex::thread::Fiber::SwitchTo(c->parent);
  for (;;)  // never switched to again (destroyed)
    rex::thread::Fiber::SwitchTo(c->parent);
}

void LongjmpHook(u32 &buffer, int &value) {
  if (Coroutine *c = t_current) {
    // On a coroutine's fiber: only the scheduler buffer leaves it (a yield, or the end); its own longjmps stay.
    if (buffer != kSchedulerBuffer) {
      CO_TRACE("own  co {:08X} longjmp {:08X} value {}", c->co, buffer, value);
      return;
    }
    c->jump_buffer = buffer;
    c->jump_value = value;
    CO_TRACE("out  co {:08X} ctx {:08X} value {} state {} r1 {:08X}", c->co, c->buffer, value,
             LoadU32(c->base, c->co + kCoState), c->ctx->r1.u32);
    t_current = nullptr;
    rex::thread::Fiber::SwitchTo(c->parent);
    // Resumed: the scheduler's longjmp into this coroutine's context, done here on its own stack.
    buffer = c->jump_buffer;
    value = c->jump_value;
    return;
  }
  // On the scheduler's side: a longjmp into a suspended coroutine's context resumes its fiber.
  Coroutine *c = nullptr;
  {
    std::lock_guard<std::mutex> lock(g_mutex);
    auto it = g_coroutines.find(buffer);
    if (it == g_coroutines.end() || it->second->running) {
      CO_TRACE("pass longjmp {:08X} value {} ({})", buffer, value,
               it == g_coroutines.end() ? "no coroutine" : "its coroutine runs");
      return;
    }
    c = it->second.get();
    c->running = true;
    ++g_switches;
  }
  c->parent = rex::thread::Fiber::Current();
  c->jump_buffer = buffer;
  c->jump_value = value;
  CO_TRACE("in   co {:08X} ctx {:08X} value {} state {} r1 {:08X}", c->co, c->buffer, value,
           LoadU32(c->base, c->co + kCoState), c->ctx->r1.u32);
  t_current = c;
  rex::thread::Fiber::SwitchTo(c->host);
  // It yielded or ended: the longjmp it did, done here, where the scheduler's setjmp is.
  buffer = c->jump_buffer;
  value = c->jump_value;
  AfterSwitchBack(c);
}

}  // namespace

// The coroutine's body, called by the scheduler (r3 = co) on a coroutine's first run.
REX_HOOK_RAW(sub_8251E890) {
  if (g_trace_left.load(std::memory_order_relaxed) < 0)
    g_trace_left.store(REXCVAR_GET(kanelynch_coroutine_trace));
  if (!On() || t_current || !base) {
    CO_TRACE("nested body co {:08X} on co {:08X} r1 {:08X}", ctx.r3.u32, t_current ? t_current->co : 0, ctx.r1.u32);
    __imp__sub_8251E890(ctx, base);
    return;
  }
  static const size_t stack_bytes = size_t(REXCVAR_GET(kanelynch_coroutine_stack_kb)) << 10;
  const uint32_t co = ctx.r3.u32;
  const uint32_t buffer = Plausible(co) ? LoadU32(base, co + kCoContext) : 0;
  if (!Plausible(buffer) || (!rex::thread::Fiber::Current() && !rex::thread::Fiber::ConvertCurrentThread())) {
    {
      std::lock_guard<std::mutex> lock(g_mutex);
      if (++g_refused <= 8)
        REXLOG_WARN("[coroutine] {:08X}: context {:08X} not handled (state {}, r1 {:08X}, lr {:08X}, {} live); the game's "
                    "own code",
                    co, buffer, Plausible(co) ? LoadU32(base, co + kCoState) : 0, ctx.r1.u32, uint32_t(ctx.lr),
                    g_coroutines.size());
    }
    __imp__sub_8251E890(ctx, base);
    return;
  }
  Coroutine *c = nullptr;
  {
    std::lock_guard<std::mutex> lock(g_mutex);
    if (!g_ppc_longjmp_hook) {
      g_ppc_longjmp_hook = LongjmpHook;
      REXLOG_INFO("[coroutine] Glacier coroutines on host fibers ({} KB stacks)", stack_bytes >> 10);
    }
    std::unique_ptr<Coroutine> &slot = g_coroutines[buffer];
    if (slot && slot->running) {
      if (++g_refused <= 8)
        REXLOG_WARN("[coroutine] {:08X}: context {:08X} is running; the game's own code", co, buffer);
    } else {
      if (slot) {
        ++g_dropped;  // made again where one that never ended was
        slot->host->Destroy();
        slot.reset();
      }
      auto fresh = std::make_unique<Coroutine>();
      fresh->ctx = &ctx;
      fresh->base = base;
      fresh->co = co;
      fresh->buffer = buffer;
      fresh->host = rex::thread::Fiber::Create(stack_bytes, FiberMain, fresh.get());
      if (fresh->host) {
        fresh->running = true;
        c = fresh.get();
        slot = std::move(fresh);
        ++g_started;
        ++g_switches;
        if (g_started <= 4 || (g_started % 1000) == 0)
          REXLOG_INFO("[coroutine] {:08X} started (context {:08X}; {} live)", co, buffer, g_coroutines.size());
      } else {
        g_coroutines.erase(buffer);
        if (++g_refused <= 8)
          REXLOG_WARN("[coroutine] {:08X}: no host fiber ({} KB); the game's own code", co, stack_bytes >> 10);
      }
    }
  }
  if (!c) {
    __imp__sub_8251E890(ctx, base);
    return;
  }
  c->parent = rex::thread::Fiber::Current();
  CO_TRACE("new  co {:08X} ctx {:08X} state {} r1 {:08X} ctx+1352 {:08X}", co, buffer, LoadU32(base, co + kCoState),
           ctx.r1.u32, LoadU32(base, buffer + 1352));
  t_current = c;
  rex::thread::Fiber::SwitchTo(c->host);
  // It yielded or ended.
  const bool returned = c->returned;
  const uint32_t jump_buffer = c->jump_buffer;
  const int jump_value = c->jump_value;
  AfterSwitchBack(c);  // c may be gone after this
  if (returned)
    return;
  ppc_longjmp(jump_buffer, jump_value);  // to the scheduler buffer: on this stack (t_current is null here)
}
