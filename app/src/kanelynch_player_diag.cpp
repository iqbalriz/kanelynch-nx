// kanelynch-nx (2026-12-05): a diagnostic for the video player (XMV-like, its class at 827C...; vtable 0x8204C1E0 /
// 0x8204C8E0) on the PC. With Renut's renderer the game stopped after START (PC runs hang1-hang4): the main thread
// waited in the player's synchronous Play (vtable slot 76, sub_827CA638) for the "frame decoded" event (player + 132,
// set by slot 208), and the decoder threads (slots 140 / 144) had suspended themselves. This logs the player's calls
// that decide it: Open (slot 36), Play, the decoder threads' bodies, the state setters (slots 264 / 268), the event sets
// and the frame wait, the end / error handlers (slots 92 / 96), with the guest caller (lr) and the player's fields.
// Off unless kanelynch_player_trace > 0 (the number of lines). Each wrapper calls the game's own function.
#include <atomic>
#include <cstdint>
#include <cstring>

#include <rex/cvar.h>
#include <rex/hook.h>
#include <rex/logging.h>

#include "renut_pch.h"

REXCVAR_DEFINE_INT32(kanelynch_player_trace, 0, "Kane & Lynch/Diagnostics",
                     "Log this many calls of the video player's methods (src/kanelynch_player_diag.cpp); 0 none")
    .range(0, 1000000)
    .lifecycle(rex::cvar::Lifecycle::kInitOnly);

namespace {

std::atomic<int> g_left{-1};

bool Take() {
  int left = g_left.load(std::memory_order_relaxed);
  if (left < 0) {
    g_left.store(REXCVAR_GET(kanelynch_player_trace));
    left = g_left.load(std::memory_order_relaxed);
  }
  return left > 0 && g_left.fetch_sub(1) > 0;
}

uint32_t U32(uint8_t* base, uint32_t ea) {
  if (ea < 0x10000) return 0;
  uint32_t v;
  std::memcpy(&v, base + ea + REX_PHYS_HOST_OFFSET(ea), 4);
  return __builtin_bswap32(v);
}

// The player's fields this reads: the source object (+44), the device (+48), the states (+212 / +216 / +220 /
// +224), playing (+240) and the four thread handles (+264..+276).
void Fields(const char* what, uint8_t* base, uint32_t p, uint32_t lr, uint32_t extra) {
  if (!Take()) return;
  REXLOG_INFO("[player] {} p {:08X} lr {:08X} x {:08X}; src {:08X} dev {:08X} st {} {} {} {} playing {} thr {:08X} "
              "{:08X} {:08X} {:08X}",
              what, p, lr, extra, U32(base, p + 44), U32(base, p + 48), U32(base, p + 212), U32(base, p + 216),
              U32(base, p + 220), U32(base, p + 224), U32(base, p + 240), U32(base, p + 264), U32(base, p + 268),
              U32(base, p + 272), U32(base, p + 276));
}

void Source(uint8_t* base, uint32_t p) {
  const uint32_t src = U32(base, p + 44);
  const uint32_t vt = U32(base, src);
  if (!src || !vt || !Take()) return;
  REXLOG_INFO("[player] source {:08X} vtable {:08X}: 56 {:08X} 60 {:08X} 64 {:08X} 68 {:08X} 72 {:08X} 76 {:08X} "
              "88 {:08X} 104 {:08X} 120 {:08X}",
              src, vt, U32(base, vt + 56), U32(base, vt + 60), U32(base, vt + 64), U32(base, vt + 68),
              U32(base, vt + 72), U32(base, vt + 76), U32(base, vt + 88), U32(base, vt + 104), U32(base, vt + 120));
  // Its streams (source slot 60 hands out +44 / +48 / +52): the decoders call their slots 72 / 80 / 120 / 136.
  for (uint32_t off : {44u, 48u, 52u}) {
    const uint32_t s = U32(base, src + off);
    const uint32_t svt = U32(base, s);
    if (!s || !svt || !Take()) continue;
    REXLOG_INFO("[player] source +{} = {:08X} vtable {:08X}: 12 {:08X} 20 {:08X} 72 {:08X} 80 {:08X} 84 {:08X} "
                "120 {:08X} 136 {:08X}",
                off, s, svt, U32(base, svt + 12), U32(base, svt + 20), U32(base, svt + 72), U32(base, svt + 80),
                U32(base, svt + 84), U32(base, svt + 120), U32(base, svt + 136));
  }
}

}  // namespace

#define KL_PLAYER_WRAP(sub, what, after)                       \
  REX_EXTERN(__imp__##sub);                                    \
  REX_HOOK_RAW(sub) {                                          \
    const uint32_t p_ = ctx.r3.u32, lr_ = uint32_t(ctx.lr);    \
    Fields(what " in", base, p_, lr_, ctx.r4.u32);             \
    __imp__##sub(ctx, base);                                   \
    if (after) Fields(what " out", base, p_, lr_, ctx.r3.u32); \
  }

KL_PLAYER_WRAP(sub_827CA638, "Play", true)
KL_PLAYER_WRAP(sub_827C9858, "decoder1 body", true)
KL_PLAYER_WRAP(sub_827C9B40, "decoder2 body", true)
KL_PLAYER_WRAP(sub_827CB220, "thread272 body", true)
KL_PLAYER_WRAP(sub_827CB778, "thread276 body", true)
KL_PLAYER_WRAP(sub_827C9500, "state212 set", false)
KL_PLAYER_WRAP(sub_827C9530, "state216 set", false)
KL_PLAYER_WRAP(sub_827C9468, "set +132 (frame)", false)
KL_PLAYER_WRAP(sub_827C9458, "set +116", false)
KL_PLAYER_WRAP(sub_827C93C0, "wait +132 (frame)", true)
KL_PLAYER_WRAP(sub_827C84F0, "slot96 (error)", false)
KL_PLAYER_WRAP(sub_827C83B8, "slot92 (end)", false)
KL_PLAYER_WRAP(sub_827CA450, "slot84 (play async)", true)
KL_PLAYER_WRAP(sub_827CA140, "slot52 (stop)", true)

REX_EXTERN(__imp__sub_827C9E50);
REX_HOOK_RAW(sub_827C9E50) {
  const uint32_t p = ctx.r3.u32, lr = uint32_t(ctx.lr);
  Fields("Open in", base, p, lr, ctx.r4.u32);
  __imp__sub_827C9E50(ctx, base);
  Fields("Open out", base, p, lr, ctx.r3.u32);
  Source(base, p);
}

// Play: the streams again (they may be made when the file is parsed, after Open).
REX_EXTERN(__imp__sub_827C82D0);
REX_HOOK_RAW(sub_827C82D0) {
  Source(base, ctx.r3.u32);
  __imp__sub_827C82D0(ctx, base);
}
