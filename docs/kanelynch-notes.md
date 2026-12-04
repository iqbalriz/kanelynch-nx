# Kane & Lynch: Dead Men port: notes

This file records the port: what each step found, with its evidence. The project starts from the ultimate base
(renut_nx_ultimate_base, `E:\Ports\Xbox Recomp\renut-ultimate\base`, read-only): its SDK, app, tools, Renut renderer on
deko3d and post-codegen passes. The base's own docs (docs/*.md other than this file, docs/kanelynch-near-exact.md and
docs/progress-log.md) are kept as they came; Katamari's notes are the worked example.

The user's request (2026-12-04): port Kane & Lynch: Dead Men to the PC and the Switch with ReXGlue from the ultimate
base, the Switch the main goal; work uninterrupted, decisions written down here.

## Decisions (made without asking, as the request said)

| What | Decision | Why |
|---|---|---|
| Game files | `kanelynch\game` from the disc image (XGD2, 394 files, 5.5 GB, `tools/extract_iso.py`) | the request's inputs |
| Title update | **Ported with title update #2 (v1.1, `TU_19K61V0_...G2`)**: its `default.xexp` copied next to `default.xex` in `kanelynch\game` (the code generator and the runtime apply it, as banjo-nx's title update 3); its two archives (`KaneAndLynch.zip`, `data.zip`) in `kanelynch\update` | the latest code the game shipped; banjo-nx's method (renut-nx `docs/title-update-3.md`) |
| DLC | "The Dope Bag" (content type 2, 439 MB: four Fragile Alliance maps DL02/04/05/07) extracted to `kanelynch\dlc`; the runtime installs the package from the `dlc` folder (`app/src/renut_engine/dlc_install.cpp`) | the request's inputs |
| Port folder | `kanelynch\kanelynch-nx`, a new git repo from a copy of the base's files (the base folder has no history of its own) | the request |
| `app/assets` | a junction to `kanelynch\game` | the manifest reads `assets/default.xex`; no second 5.5 GB copy |
| Commits | author `Iqbalriz`, the user's GitHub noreply address | the request ("my GitHub noreply address"); found in the user's earlier port rules |
| Internal project name | `renut` (as the base) | the base's CMake, passes and renderer name `renut_*` files and targets |
| PC toolchain | `tools/pc_env.bat` rewritten for this PC: VS 2022 Build Tools, LLVM 20 (`C:\Program Files\LLVM`), Python 3.14 (`C:\Program Files\Python314`); `cfg_host.bat` / `build_host.bat` build this repo's `sdk` into `out\host` | the base's file named VS 18, MSYS2 clang 22 and banjo-nx's D: folders, none of which exist here |
| Ryujinx data folder | `E:\Ports\Xbox Recomp\New folder\ryu-data\kanelynch` made from the system folders, keys and firmware of the default Ryujinx data folder (`%APPDATA%\Ryujinx`) | `ryu-data` holds a Ryujinx build, not a `katamari` data folder: there was none to copy from |

## The game (2026-12-04)

- Disc: XGD2, 394 files. `default.xex`: title **534307E0**, media `6095B29C`, version 0.0.0.2; base `0x82000000`, entry
  `0x8266ACA0`, image 0x1320000 (20 MB); AES + basic compression.
- XDK: every static library **2.0.6132** (XAPILIB 2.0.6132.2), with **D3D9LTCG** and **XAUDLTCG**: Direct3D and XAudio
  linked with link-time code generation, so (as Sonic 4 and Asura's Wrath found) hooked functions can drop constant
  arguments. Imports xboxkrnl / xam 2.0.6132 (min 2.0.5766). Halo 3 is the same XDK build.
- Engine: IO Interactive's Glacier. Data by kind (first 4 bytes):

| Kind | Files | Size | Notes |
|---|---|---|---|
| `.str` (`IOIS`) | 6 | 2,847 MB | `XBox2_Def.str` 1.38 GB, one per language (Eng 56 bytes, Fre/Ger/Ita/Spa ~360 MB each) |
| `.zip` (PK) | 59 (+24 DLC) | 1,822 MB (+338) | the scenes (`scenes\Locations\*\*_Main.zip`, cut-scenes, loaders) |
| `.wmv` (ASF) | 15 | 768 MB | `Movies\*.wmv` (attract, intro, cut-scene movies): ASF WMV, culdcept-nx's container |
| `.WAV` / `.WHD` / `.SND` | 143 / ~170 / ~25 | 386 MB (+118 DLC) | headerless sound banks with separate headers |
| update | 3 | 3.4 MB | `default.xexp`, `KaneAndLynch.zip`, `data.zip` |

## Code generation (2026-12-04)

- Config `app/renut_config.toml`: the base's codegen keys that need no per-game audit. The register diet
  (`non_volatile_as_local`, `elide_lr_stores`, `non_argument_as_local`) waits for this game's audits, as Katamari's did.
- Katamari's function lists taken out: `app/config/renut_funcs.toml`, `app/overrides.toml`, the hot lists
  (`app/src/cpu/hot/hand.txt`, `localized.txt`, `localized_bulk.txt`, `app/config/hot_*.txt`, `locals_optout.txt`),
  `app/indirect_promotions.txt`.
- First codegen (2026-12-04, `tools/codegen.ps1`; host SDK built with `tools/build_host.bat rexglue`): the title update
  applied ("XEX patch applied successfully: base version 0.0.0.2, new version 0.0.2.2"). It stopped on 18 calls whose
  "target not in any function": three functions reached only by tail jumps, now bounded in `app/config/renut_funcs.toml`
  (a compare helper 0x829830F0, a slot-23 virtual-call thunk 0x827BA620, an adjusted-this thunk 0x825B4990). The second
  run: 335 files, 484 "Unimplemented: trap" notes (the game's `tw` asserts; normal).
- Function discovery: `tools/pointer_fixpoint.py` added 110 functions, `tools/gap_sweep.py` 115 more (both to their fixed
  point, in `app/overrides.toml`); `tools/built_ptr_scan.py` then found one callback built in code and not yet a function,
  the comparator 0x826F7BC8 (built at 0x82710848, passed in r6 to the sort 0x825D1C98), added by hand; its other lead,
  0x82200004, is an `addi r11,r11,4` false lead (rejected, written next to the entry).
- `tools/switch_check.py --gen app/generated`: 803 switches, 580 through tables; truncated 0, wrong 0, missed 0. Four
  tables have "no bound" (they switch on their index register directly, fine) and two odd shapes are tail calls through
  function tables in data (fine).
- setjmp / longjmp found by shape (`renut_config.toml` has the evidence): setjmp 0x829D3490, longjmp 0x825D4C90.
- XBLA licence: not applicable (a disc game; `license_mask` stays as the base has it).

## Katamari's pieces taken out (2026-12-04)

- Sources: `src/cpu/katamari_wmv_ffmpeg.cpp` (the movie hook at Katamari's addresses; Kane & Lynch's own player comes
  later, "Movies"), `src/cpu/katamari_stage_diag.cpp`; Katamari's 18 hand-written natives and their keys
  (`src/cpu/hot/banjo_hand_natives.h`, `src/cpu/banjo_hot_guest.cpp`; the A/B target 69 is free); the DLC pack list and
  its title gate (`src/renut_engine/dlc_install.cpp`).
- Renamed: `src/katamari_keys.cpp` -> `src/kanelynch_keys.cpp`; the Switch tomls -> `app/kanelynch_switch.toml` (the
  player's `kanelynch.toml`) and `app/kanelynch_switch_defaults.toml`; `KATAMARI_BUILTIN_CONFIG` ->
  `KANELYNCH_BUILTIN_CONFIG`; the SD folder `sdmc:/switch/kanelynch-nx`; `RENUT_GAME_NAME` "Kane & Lynch: Dead Men".
- Deleted: `pgo/`, `pgo-inplace/` (Katamari's profiles), `dist/switch/katamari-nx`, `tools/make_katamari_tomls.py`, the
  icon.
- `KATAMARI_RENUT_HOOKS` defaults to OFF (`app/cmake/banjo_renut_gpu.cmake`) until Renut's hooks are moved to this game's
  Direct3D; the base's other address hooks were already behind `KATAMARI_BANJO_ADDRESS_HOOKS` (0).
