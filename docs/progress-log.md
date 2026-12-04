# kanelynch-nx progress log

One line per step, newest last. Times are local (the PC's clock).

- 2026-12-04 17:5x: disc extracted (394 files, 5.5 GB), title update #2 and the DLC "The Dope Bag" extracted.
- 2026-12-04 18:0x: repo created from a copy of the base (24,451 files), first commit.
- 2026-12-04 18:1x: PC toolchain scripts adapted to this PC; host SDK (code generator) build started.
- 2026-12-04 18:2x: Katamari's codegen lists cleared; Kane & Lynch's renut_config.toml (safe keys, no diet).
- 2026-12-04 19:xx: codegen clean with the title update (3 tail-jump functions bounded; 225 functions from the sweeps, 1
  callback by hand); setjmp / longjmp set; switch_check clean.
- 2026-12-04 20:xx: Katamari's pieces taken out (movie hook, stage diagnostic, hand natives, DLC list, tomls, PGO
  profiles, dist folder, icon); Renut's Katamari hooks off by default; post_codegen.py in full (exit 0); Ryujinx data
  folder `ryu-data\kanelynch` made and the run scripts pointed at it; first PC build started (RENUT=OFF).
- 2026-12-04 21:xx-23:xx: first PC build and boot (emulated GPU): title screen, main menu, first mission loading;
  `vspltw` UIMM fix (handoff 1), `extra_instructions` for `ldbrx`, the shader scan (318 containers), the dxc shim.
- 2026-12-05 00:xx: Glacier's stack-copying coroutines on host fibers (`src/kanelynch_coroutines.cpp`, a
  `ppc_longjmp` hook in the pch template: handoff 2; guest_fibers.cpp's physical-heap reads: handoff 3). PC run
  `coro5`: **gameplay** in the first mission, 300 s, no crash.
