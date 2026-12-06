// kanelynch-nx (2026-12-06): Fragile Alliance for fewer than 4 players (kanelynch_fa_solo; on by default since the
// user's word, 2026-12-06: "players will always want it on". It only widens the choice: 4-8 players still work).
//
// The idea is Reflocs's PC mod "Solo Fragile Alliance" (nexusmods.com/kaneandlynchdeadmen/mods/4), which edits the PC
// game's Menu/frontend.xml so a System Link match can be made for one player. On the Xbox 360 build the XML alone does
// not do it: the code that applies the match option clamps the number of players to 4..8 as well. So, at run time and
// with no game file changed:
//
//  1. sub_823E5338, the XML reader of a MercsFACustomBoundsToggleText (the choosers of the Fragile Alliance match
//     screens), reads CustomLowerBound / CustomUpperBound into +324 / +328; with the cvar on, the lower bound becomes 0
//     after it (what the mod's XML does). The decrement checks (823E53E8) use +324.
//  2. sub_823CE1A8(r3, r4 = option name, r5 = choice index) sets a match option. For "MP_NumberOfPlayers" (0x823CE600)
//     it does v = index + 1, clamps v to 4..8, then sub_825234F8(*(0x833113A0), v) (stores it, clamped to 1..8) and
//     sub_82523428(*(0x833113A0), v, 0). "MP_NumberOfPlayersCl" (0x823CE674) does the same with v = index. With the
//     cvar on and v < 4, the hook calls those two again with v (at least 1), as the game's own code does.
//
// With the cvar off both wrappers only call the game's function (the game's 4-player minimum). Lets the Dope Bag DLC's
// maps (Fragile Alliance only) be played alone over System Link (net_offline_sockets).
#include <cstdint>
#include <cstring>

#include <rex/cvar.h>
#include <rex/hook.h>
#include <rex/logging.h>

#include "renut_pch.h"

REXCVAR_DEFINE_BOOL(kanelynch_fa_solo, true, "Kane & Lynch",
                    "Fragile Alliance matches for 1 to 3 players as well (System Link; idea from Reflocs's PC mod "
                    "\"Solo Fragile Alliance\"). false = the game's 4-player minimum");

namespace {

uint8_t* Guest(uint8_t* base, uint32_t ea) { return base + ea + REX_PHYS_HOST_OFFSET(ea); }

uint32_t U32(uint8_t* base, uint32_t ea) {
  uint32_t v;
  std::memcpy(&v, Guest(base, ea), 4);
  return __builtin_bswap32(v);
}

void Put32(uint8_t* base, uint32_t ea, uint32_t v) {
  v = __builtin_bswap32(v);
  std::memcpy(Guest(base, ea), &v, 4);
}

bool NameIs(uint8_t* base, uint32_t ea, const char* want) {
  if (ea < 0x10000) return false;
  const size_t n = std::strlen(want) + 1;  // with the terminator: an exact match
  return std::memcmp(Guest(base, ea), want, n) == 0;
}

}  // namespace

REX_EXTERN(__imp__sub_823E5338);
REX_HOOK_RAW(sub_823E5338) {
  const uint32_t self = ctx.r3.u32;
  __imp__sub_823E5338(ctx, base);
  if (!REXCVAR_GET(kanelynch_fa_solo)) return;
  const int32_t lower = int32_t(U32(base, self + 324));
  if (lower > 0) Put32(base, self + 324, 0);
}

REX_EXTERN(__imp__sub_823CE1A8);
REX_EXTERN(sub_825234F8);
REX_EXTERN(sub_82523428);
REX_HOOK_RAW(sub_823CE1A8) {
  const uint32_t name = ctx.r4.u32;
  const int32_t index = int32_t(ctx.r5.u32);
  __imp__sub_823CE1A8(ctx, base);
  if (!REXCVAR_GET(kanelynch_fa_solo)) return;
  int32_t v;
  if (NameIs(base, name, "MP_NumberOfPlayers")) {
    v = index + 1;
  } else if (NameIs(base, name, "MP_NumberOfPlayersCl")) {
    v = index;
  } else {
    return;
  }
  if (v >= 4) return;  // the game's own value stands
  if (v < 1) v = 1;
  const uint32_t r3 = ctx.r3.u32;
  const uint32_t settings = U32(base, 0x833113A0);
  ctx.r3.u64 = settings;
  ctx.r4.u64 = uint32_t(v);
  sub_825234F8(ctx, base);
  ctx.r3.u64 = settings;
  ctx.r4.u64 = uint32_t(v);
  ctx.r5.u64 = 0;
  sub_82523428(ctx, base);
  ctx.r3.u64 = r3;
  REXLOG_INFO("[fa_solo] number of players {}", v);
}
