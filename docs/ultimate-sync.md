# Syncs with the ultimate base

The base: [renut_nx_ultimate_base](https://github.com/ChanseyIsTheBest/renut_nx_ultimate_base), merged into this port's
branch `ultimate`. Since the rebase below the port shares the base's history, so a three-way `git merge` takes every
commit in a range. docs/syncing-a-port-prompt.md is the procedure for the next sync. LAST below is the base commit the
port is at.

## LAST = 4618885d (2026-12-19): the rebase

**Range:** 4ebbe019..4618885d, ports 554-987 (every base commit since the one kanelynch-nx 1.0.0 was copied from).

**How.** This repository's first commit (ce87b92c) has 4ebbe019's tree, apart from FFmpeg's nine configure-made headers.
Commit 09cbc4ca tracks those headers, as the base does. A local graft (`git replace --graft ce87b92c 4ebbe019`, removed
after the merge commit) gave git its merge base, as transformers-nx did. Then `git merge base/main` ran, and the result
is merge commit c62acfc6 (its message lists every resolution).

**What the base already had of this port.** Ports 601-610 are kanelynch-nx's own base handoff, in the base's form:
- the marked device compare surviving SetFVF (601);
- vsplt* (602);
- the longjmp hook (603);
- read-only guest memory taken as read-write (604);
- the read-fault census (605);
- System Link on offline sockets (606);
- keystrokes from any controller (607);
- the .opcm resampler (608);
- the split-screen clears and the translator's extra inputs (609);
- the tools' fixes (610).

Those files are the base's now. The key table:

| kanelynch-nx 1.0.0 key / name | Now (the base's) | This port's value |
|---|---|---|
| kanelynch_clear_viewport_screen | renut_clear_viewport_past_tile | on (the base's default) |
| waitreg::SetOn | waitreg::TurnOn(on, objects) | TurnOn(true, false) |
| RENUT_VERTEX_INPUTS_KANELYNCH block | RENUT_VERTEX_INPUTS_COLORS (shader_common.h) | 1 |
| (its interpolator change) | RENUT_INTERPOLATOR_COLOR2_4 (renut_interpolators.h) | 1 |
| guest_readonly_as_readwrite | the same | true (kanelynch_switch_defaults.toml; off in the base) |

**Conflicts and how they were resolved.**
- **The base's form wins** in these files:
  - queued.cpp, device.cpp
  - census_sites.py, hang_dump.ps1
  - exception_handler_switch.cpp, wait_registry.*, xboxkrnl_memory.cpp, page_bits.h
  - opus_decoder.cpp, opus_pcm.cpp, xmo_opus.cpp, filesystem/CMakeLists.txt
  - xam_net.cpp, switch_perf.cpp
  - heap_used_bitmap_test.cpp
  - pch_h.inja (96006114: the merge had put the longjmp hook block in twice)
- **The base's form, with this game's lines put back:**
  - draw.cpp: NoteSplitScreen() in the split-screen clear branch, and the declaration offset 0x2FA0;
  - resource.cpp: AddRef / Release as the base's raw hooks at K&L's sub_82597EF8 / sub_82597F70, and the large-pages
    word 0x82AEEC04;
  - renut_app.h: update_root;
  - game_menu.cpp: the base's 30-60 fps choices, with the default 60 (choice 7);
  - CMakeLists.txt: K&L's sources, author and version;
  - banjo_renut_gpu.cmake: ports 745-746 and K&L's hook option text;
  - graphics_options.cpp: the base's keys beside kanelynch_coop_dynamic_resolution;
  - switch_shaders.ps1: the Program Files Python fallback.
- **This port's form:** README.md, hot_edges.txt, hot_functions.txt, indirect_promotions.txt, localized*.txt, hand.txt.
  The base's additions there are Beautiful Katamari's.
- **banjo_hand_natives.h:** the base's generic part (port 909's B16T / WithB16 and the rest) with this port's six-entry
  enum. Katamari's natives and the include of its SDK natives are left out.
- **Not taken (Katamari's data):**
  - its PGO profile (pgo/; pgo-inplace/ stays this game's and is stale after the merge);
  - indirect_no_cache.txt, banjo_hot_opt.inc, prefetch_ahead.txt, silent_stores.txt;
  - prefetch_ab.txt's groups (the file is kept, with no groups);
  - cpu/hot/sdk/katamari_sdk_*;
  - katamari_switch*.toml, dist/switch/katamari-nx, katamari_stage_diag.cpp.

  The tools handle a missing list: they skip that step. CMake RENUT_KATAMARI_SDK_NATIVES stays at the base's ON;
  without the header it only defines a macro.

**The hook tables.** tools/renut_hook_remap_kanelynch.py --dry-run over the merged hooks finds no hooked line at a
Katamari address: 32 lines stay unhooked as in 1.0.0, and 8 raw lines are edited by hand. The previous report is kept as
out/renut_map/remap_report_2026-12-05.txt. No address the base added since 4ebbe019 sits in a hook or data line: the
only ones are in comments, and prefetch_ab.txt's groups were emptied.

**transformers-nx's general fixes** (3a7204c7). These were taken from its tree at cee35ab8, where it stood on base
14672d47; the base does not have them yet:
- transformers_renut_level_textures, transformers_renut_tiled_strips (both on);
- the multi-spec renut_diag_ps_constants;
- the GPU capture's timeline;
- the LSFG fallback when there is no generator;
- transformers_deko3d_files_folder;
- the prefetch self-test skipped when there are no rules (Ryujinx);
- gtav-nx's neutral pad and ObDereferenceObject fixes;
- port 565's log line;
- run_pc.ps1's quoted -Extra;
- inline_save_rest.py (the last post_codegen step).

The hunks that hold transformers-nx's device layout (XDK 2.0.5426) were left out.

**Named differences from the base** (`git diff base/main` outside pgo-inplace/ and docs/):
- **this game's files:**
  - kanelynch_*.cpp, kanelynch_builtin_config.h.in, kanelynch_switch*.toml, dist/switch/kanelynch-nx;
  - the WMV hook (kanelynch_wmv_ffmpeg.cpp);
  - tools/kanelynch_*, the hook map and remap tool;
  - autopilot.py, dxc_shim, host_stacks.py, make_test_game.py, hevc_movie.py, opcm_resample_test.cpp;
- **the D3D layer at XDK 2.0.6132:**
  - d3d.h, d3d_native.h, d3d_native_state.cpp, hooks/*.cpp;
  - draw.h / draw.cpp / guest_records.cpp's device offsets, and the record heap's 16 MB;
- **this game's settings:**
  - renut_config.toml, overrides.toml, renut_funcs.toml, locals_optout.txt;
  - the six-native list and hand.txt, hot_edges.txt / hot_functions.txt, localized*.txt, indirect_promotions.txt;
  - dlc_install.cpp (Katamari's packs out), banjo_hot_guest.cpp (Katamari's natives' keys out);
  - switch_code_blocks.cpp (the toml's name);
- **the build scripts' paths** (build_*.bat, cfg_host.bat, pc_env.bat, package_switch.ps1, run_*.ps1,
  make_enhancement_configs.py);
- **transformers-nx's fixes above.**

No file of the base is older here without one of these reasons.

**Added after the merge.**
- **Natives (c4cfffe1).** The base's natives library (natives/, tools/natives_find.py) finds 329 of its functions in
  this game (out/natives_found.csv: 70 C runtime, 207 XAudio2, 41 XAudio, 9 D3D, 2 game; XDK 2.0.6132, as PGR4). Three
  C runtime ones are hooked as hand natives (hand.txt, localized.txt): memcpy 825D5820 (N&B's 82C111C0 words), memset
  825D7890 (Katamari's 827E7A40 words) and memmove 825D0810 (Bangai-O's 82424250, as transformers-nx has it; it hands
  dst < src to the memcpy native and declines dst > src).
- **One bulk copy out.** sub_82309D78's localized copy returns another r3 than the original (copy 0xD5B58B00,
  original 0x712AA0E0, 3 passes in a row in verify_rebase2). The original's exits return its input r3 (`mr r3,r25`).
  It is now an `# out:` line in localized_bulk.txt; docs/base-handoff.md has it for the base.

**Checks run (PC, RENUT on, hooks on).** Codegen 165 written, 0 errors; post_codegen in full (batch 8, inline_save_rest:
236 stubs, 28,188 sites); the PC build 0 errors. Verify runs of 420 s with the menu script:
- verify_rebase1 (no script: title screen only): 0 differences.
- verify_rebase2: 1 difference, sub_82309D78 (above).
- verify_rebase3 (without it): 0 differences. 798 copies reached; 795 of 806 bulk; 211 M calls compared; the three
  natives 0 differences (7.1 M, 1.0 M, 0.27 M calls); every self-check 0 (flush mode 1.78 B checks, generated code,
  the r1 mirror 1.12 B calls, call reloads, stack forwards). The one error line is the ResolvePath one older runs have
  too. Gameplay in the first mission, to a mission-failed screen.

**The Switch build.** switch_shaders.ps1: 338 of 338 shaders. The everyday NRO (app/out/switch, build e90e7a48)
builds. tools/make_katamari_tomls.py is the base's again: the port deleted it before 1.0.0, and the base's
emu_toml_check.py, make_emu_toml.py and make_test_toml.py import its `apply`. Nothing else of it is used.

**The DKSH cache tag is `uam110-sw8-bnx7` now** (1.0.0: bnx6). The rebased NRO refuses 1.0.0's cache and the
installer page's, and replaces it with its own on the first run. out/rebase_cache/deko3d_shaders.bin is a bnx7 cache
made from console run 2's pipeline list (card_backup/pipeline_list.bin: 8,905 pipelines, 616 variants, 0 failed). The
installer needs its wasm uam rebuilt and CACHE_TAG `bnx7` before it can serve this build.

**Ryujinx** (2026-12-20, out/emu_runs/emu_rebase1-5 and emu_rel100, emu_rel100b-c; the co-op script of emu_coopdyn1):
- The rebased NRO boots, plays the intro, the title screen, the attract movie, loads the save and reaches the main
  menu, at a steady 30 fps; no crash; no error line but the old ResolvePath one.
- Neither it nor 1.0.0's NRO (the same toml, its own bnx6 cache and deko3d_glsl.bin) got past the menus today: player
  1's scripted START on the title screen is not taken by either build (emu_rebase4 against emu_rel100c, the same
  timing with a warm cache), while emu_coopdyn1 (2026-12-06) took it. The same in both builds, so the script, not the
  rebase. Gameplay is covered by the PC verify above and waits for the console.
- A release NRO needs its deko3d_glsl.bin beside it on the SD (emu_rel100 without it: shaders missing, black frames).

**The LTO link and port 981.** The instrumented NRO (PGO generate, LTO, the shaders inside) failed at the link: port 981's relative .incbin needs the assembler's -I <app>, which the LTRANS step lacked. app/CMakeLists.txt gives the LTO link the same -I (base-handoff.md); E:\klpgo\gen2\renut.nro then built (111,926,099 bytes).

**Not run yet:**
- the PGO training of the rebased code (E:\klpgo\build_gen2.bat: the instrumented NRO, profile to
  E:\klpgo\pgo-inplace2; 1.0.0's pgo-inplace is kept) and the release NRO (LTO + that profile);
- a console A/B against 1.0.0 (both PGO + LTO);
- the installer's sync (wasm uam, CACHE_TAG bnx7, the release files).

pgo-inplace/ in the repository is still 1.0.0's. The console runs wait for the user's word.
