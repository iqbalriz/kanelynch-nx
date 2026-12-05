# Kane & Lynch: what is not exact, and the switches it decides

kanelynch-nx, 2026-12-05. Every number here is from a PC run of Renut's renderer (Vulkan) with the runtime census on
(`banjo_diag_runtime_census`, a line every 10 s); the PC build keeps `BLUR_FPCR_ONE_MODE` OFF so the census can count.
The Switch build decides nothing from these alone: each switch is built, checked on the PC (verify, 0 differences),
in Ryujinx (the same picture), and measured on the console only on the user's word (porting prompt step 7).

## The run

`cg13_gameplay2` (2026-12-05 08:4x, 300 s, 29 windows):

    powershell -File tools/cg13_census.ps1 -Seconds 300 -Name cg13_gameplay2 -Sticks 150
      -Script "28:START,36:A,44:A,52:A,70:A,80:A,95:A,110:A,130:A,140:A,160:RT@3,175:RT@3,190:RT@4,205:LT@2,
               206:RT@3,220:RT@3,235:RT@4,250:RT@3,265:RT@3,280:RT@4"
      -Extra "--ssasr_renut_host50_census=true --ssasr_submit_worker=true --banjo_renut_snapshot_deltas_verify=true
              --renut_delta_layout_guard_looks=32 --audio_channel_census=true
              --banjo_diag_indirect_census=../../../../indirect_gameplay.txt"

(`--log_level=debug` too; the census file's path is relative to app/out/pc because run_pc.ps1 splits -Extra at
spaces: it is `E:\Ports\Xbox Recomp\kanelynch\indirect_gameplay.txt`.) Title screen, the save and loading screens, the
first mission's opening cutscene (the prison truck) and the first minutes in control ("Get a move on.", 285 s capture).

**Scenes still to census:** the script reaches only the start of the first mission. The heavier scenes (the first
firefights, the bank in mission 2, the night club crowd) need play beyond what a blind input script gets to; a census
file a scene goes next to indirect_gameplay.txt when they are reached (`-Visible` and a hand-played run, or a save at
the scene). Until then every verdict below is "first mission, cutscene and the first minutes".

The first runs of this census (`cg13_gameplay`, `cg13_dbg`, `cg13_nowork`, `cg13_bare`, and the plain `plain6`) all
stopped at the first mission's load: KeBugCheck(0xF5) from the game's own Direct3D validation, reached through the
game's DrawIndexedVerticesUP that Renut did not hook. Fixed before this run (docs/kanelynch-notes.md, "The stop at the
first mission: DrawIndexedVerticesUP").

## The table

| Census | Counts (cumulative over 300 s unless "a second") | Verdict |
|---|---|---|
| **CG-13** (one flush mode, `BLUR_FPCR_ONE_MODE`) | 25 of 29 windows met denormals; at most 1,228 of ~319,000 FPU-mode regions a second (0.4 %) and 4,588 any-mode cold paths a second; ~630,000 flush-mode switches a second that the Switch build leaves out | **Not clean; the user decided: ON** (2026-12-05). Sites below |
| a. #1 signalling NaNs at float copy stores | 0 | clean |
| a. #2 NaNs into float-to-integer conversions | 4 | **not clean: #2 stays off** |
| a. #17 divisions by zero, INT_MIN / -1 | 0, 0 (unsigned 0) | clean |
| a. #5 integer compares copying XER[SO] | 0 | clean |
| a. #41 float compares with a NaN | 65,611 | off (any count keeps it off) |
| a. #42 vector max/min lanes that differ | 225,172 of 59.2 M | off |
| a. #3 / #4 FPSCR writes / reads | 522 / 522, never changing the mode (to nearest only) | - |
| b. r1 mirror (`BLUR_NX_R1_ASSUME`) | checked after 1.19 G calls: 0 differences | census clean; the guard build of step 7 b decides |
| Stack forwards against the real load | 11.1 M checked: 0 differences | clean |
| d. Stale frame words (elisions) | 0 written, 0 read (this build elides nothing: the elision census needs a `SSASR_STALE_CENSUS=ON` build, step 7 d) | to do in step 7 d |
| g. Relaxed floats: single ops with an input that is not a single | 1,412,903 of 209.5 M; one ulp or less 68,244, **more than one ulp 701,923**, NaN / infinite 0 | off (changes results by more than one ulp; picture-changing: the user's decision in any case) |
| h. Denormal singles through float copies (`REX_SSASR_PURE_FLUSH`) | 119,967 | **not clean: off** |
| Near-exact audio (Blur's node loop) | gains 0, ramps 0 | the loop is not used by this game |
| Delta layout guard (d3d.h's Device) | "32 clean looks (4096 marked groups, 1142 changed, every change marked): retired" | **d3d.h's layout is right** (m_Constants +0x480, VS +0x780, PS +0x1780: step 3's check) |
| Snapshot verify (`banjo_renut_snapshot_deltas_verify`) | 103,375 draws checked, 0 differ | clean |
| N18 census (state tags) | 0 staged draws with a state tag (tags: none) | no tag narrowing (step 7 j) |
| Capture pool | 0 made, 0 deleted at 38.3 MB held | the 64 MB pool never has to make or delete |
| Audio channels (`audio_channel_census`, speaker config 00010001) | most windows FL FR RL RR; the last window all six (FL FR C LFE RL RR, 1876 frames each) | the game writes 5.1: the stereo check (step 5, `audio_speaker_config=1`) has to hear the centre and LFE folded in |
| Indirect calls | 8,342 sites, 364 M calls; 7,665 sites always one target | app/indirect_promotions.txt: 436 sites, guards catch 59.2 % of calls (applied in step 6) |
| Threading keys (ports 401-404), a second | handle lookups 6,198 (4 found the lock taken), critical-section waits 488, mutant waits 0, PulseEvent 203, SignalObjectAndWait on an event 0 | census fine for `kernel_handle_lookup_striped` and `kernel_critsec_direct_futex` (step 7 k: on after their PC + Ryujinx check run). `thread_event_pulse_exact`: the game pulses events (203 a second): stays as it is |

## CG-13's sites (out/cg13_gameplay2_sites.txt)

A site is where one flush mode for all code would change a scalar result: "on" is the switch back into flush mode that
ended a scalar stretch with a denormal operand or an underflow inside (the stretch itself is before it, often in the
caller: the switch sits at the function's first vector instruction); "?" is the caller of an any-mode cold path (a
denormal single loaded by `lfs` / `lfsx`). 92 sites; the start-up self-check's own (banjo::FormsSelfCheck, 21 sites)
left out. By function, cumulative over 300 s:

| Function | Hits | Sites | What is there |
|---|---|---|---|
| sub_825A9CB0 | 76,495 | 4 | three `lfsx` of singles from stack tables (a 13 KB frame) and a `vsubfp`; a denormal single loaded becomes 0 (below 1.2e-38): a table interpolation, no division seen at the loads |
| sub_82481FB8 | 49,944 | 1 | `vmsum3fp128 v0,v0,v0` (a length squared) at the entry: the scalar stretch is in the caller |
| sub_82458F00 | 49,691 | 1 | `vmulfp128` at the entry: as above |
| sub_828F5EE8 | 33,673 | 1 | `vmsum3fp128` (a dot product) |
| sub_82155F70 | 13,549 | 1 | `vmaddfp` |
| sub_828F7118 | 8,449 | 1 | `vmsum3fp128` |
| sub_8232A110, sub_8225A8A0, sub_821A14E0, sub_829F0AF8, sub_829E6D98, sub_822595E0 | 3,964-6,274 each | 1-5 | vector arithmetic after a scalar stretch |
| sub_82239688 | 3,605 | 1 | `lfs f1,24(r11)`: a denormal single loaded |
| 70 more | under 650 each | | |

**What is known:** every site is a stretch of scalar code that met a denormal (below 1.2e-38 as a single) or made one.
A flushed denormal becomes zero; that matters only where it is divided by, normalised, compared against zero or fed
to a simulation replayed from input. None of the sites read so far does that at the site, but the "on" sites' stretches
are in their callers and were not followed (the census records where a stretch ends, not where it starts).
**What is not known:** whether any caller divides by or normalises such a value, and whether the game keeps anything
that replays from input (not looked for). A visible effect would be a picture or a physics difference, which the
Ryujinx run (step 4) compares against the PC at the same moments.

**Decision for the user:** keep `BLUR_FPCR_ONE_MODE` ON for the Switch (the base's default; it leaves out about 630,000
`msr fpcr` a second) unless the Ryujinx comparison shows a difference, or build the Switch folder with
`-DBLUR_FPCR_ONE_MODE=OFF` now to be exact at that cost. The Switch build has not been made yet either way.

**Decided (the user, 2026-12-05): keep `BLUR_FPCR_ONE_MODE` ON for the Switch build.** If the Ryujinx comparison
(step 4) or a later scene's census shows a difference that traces to a site here, it comes back to the user.

## Step 7: which switches are on (2026-12-05)

**On:** `BLUR_FPCR_ONE_MODE` only (the user's decision, above). **Off, every other not-exact switch (a-l)**, the
Switch build exact apart from that one:
- a. near-exact #1, #17, #5 had clean censuses (0 in every window), #2, #41, #42 did not. The clean three were not
  turned on: with the read-only fix (docs/kanelynch-notes.md) the game holds its 30 fps cap through the first mission
  at handheld clocks and the heavy stretch's limit is the GPU (18.5-28 ms a frame, render thread 9-14 ms, game thread
  under it), so a CPU saving would not show, and each needs a build, a PC verify, Ryujinx and a console A/B.
- b, c, d, e, f, i, j, k, l: not built. e (loose barriers) is off in the build (`SSASR_NON_EXACT` OFF), and
  tools/find_self_loops.py on the rc1 ELF finds 0 self-branches in recompiled functions.
- g (relaxed floats) and h (the denormal flush) stay off: their censuses are not clean, and g changes results by more
  than one ulp.
These come back if a console profile shows the CPU as the limit (a later chapter, docked play).
