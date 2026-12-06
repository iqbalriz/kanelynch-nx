# For the Renut ultimate base: what kanelynch-nx found (2026-12-07)

Two changes in base code, both exact. Each says what it fixes, how it was checked and what it measured.

## 1. The marked device compare survives SetFVF (`renut_marked_deltas_own_declaration`, on)

File: app/src/renut_engine/gpu/backend/queued.cpp (MarkedDelta, MarkedStage, the two worker checks).

- **The bug.** ssasr-nx's marked compare (`ssasr_renut_host50` #2) compares only the device chunks a native setter
  marked. The XDK's `D3DDevice_SetFVF` is guest code with no hook. It builds its declaration inside the device
  (render/draw.h `kDeviceOwnDeclarationBegin` / `End`, culdcept-nx's port 213), writes the FVF word next to it, and
  points the declaration word at it with plain stores.
- **What went wrong.** The periodic check found "device chunk +12224 (0x2FC0) changed with no mark" about a minute
  into every Kane & Lynch run and turned the marked compare off for the rest of the run. Every port whose game calls
  SetFVF loses the path the same way. Look for that warning in a port's log.
- **How it was found.** A PC hardware write watchpoint on the device word named the writer: sub_8258ADE0, called from
  sub_8258BDA0 (`addi r4,r31,12192; stw r3,12432(r31); bl 0x8258ade0; stw r4,11820(r31)`).
- **The fix.**
  - The declaration's chunks and the declaration word's chunk count as tagged (compared at every draw) once the
    declaration word has pointed at the device's own declaration.
  - A check that finds a change in them before that turns this on instead of turning the marks off. A
    SetVertexDeclaration can follow a SetFVF before any draw.
  - A game that never uses SetFVF pays one compare of a word per draw until it does.
- **Checked (PC co-op).**
  - `ssasr_renut_host50_verify` (every delta against every chunk): 0 misses, about 11 chunks compared a draw
    instead of all of them.
  - `banjo_renut_snapshot_deltas_verify`: about 1.1 M draws, 0 differences.
  - Ryujinx reaches the mission with the path kept on.
- **Measured (console, co-op, handheld, stock clocks; console_coop2 against console_owndecl).** Neutral for this game.
  - The draw thread's share in the capture code: 7.5 % before (CaptureDelta, comparing the whole device), 7.7 % after
    (MarkedDelta 6.5 + CaptureDelta 1.2).
  - The marked compare reads about 11 scattered chunks, each a cache miss on the device and on the shadow. The whole
    compare reads in order, which the hardware prefetcher covers. A game with fewer marks a draw, or one whose
    device lines stay in cache, may still gain; ssasr-nx measured its gain on its own game.
  - Kept on because it is exact and makes the path work as designed. `false` gives the old behaviour.

## 2. A port's default declaration address (app/src/renut_engine/gpu/d3d/hooks/device.cpp)

The native CreateDevice points the declaration word at the device's own declaration. When a port moves the device
layout, that address has to move with `kDeviceOwnDeclarationBegin` (render/draw.h). kanelynch-nx had shifted every
other field by +8 but left this one at Katamari's 0x2F98, where the game's SetFVF uses 0x2FA0. It was harmless, because
the game sets a declaration before its first draw. The base could add a static_assert tying the two together.

## Also measured here, for the base's tables

- `BLUR_FPCR_ONE_MODE` (on for the Switch): the PC census of a co-op session showed 451,593,400 flush-mode checks
  and none that switched.
- An indirect-call census including co-op (on top of the 436 existing promotions): the 147 new candidate sites take
  5.6 % of the remaining indirect calls, about 64,000 a second. That is under 0.1 % of a core, so no rebuild was done.
  85 % of the remaining indirect calls are at sites with many targets.
