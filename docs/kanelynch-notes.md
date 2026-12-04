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

## The PC build (2026-12-04)

What this PC lacked, and what stands in (none of it game data; the binaries are git-ignored):

- **Host glslangValidator** (the native renderer's EDRAM compute shaders): `tools/build_glslang.bat`, from the SDK's
  glslang, as the base says.
- **DXC with SPIR-V.** Renut's XenosRecomp and its host shaders compile HLSL to SPIR-V; the reblue `dxc-bin` binaries
  are not in the base's files, the Windows SDK's DXC is built without SPIR-V, and downloads are out. RenderDoc 1.46's
  `plugins\d3d12\dxcompiler.dll` has the SPIR-V back end: `tools/build_dxc_shim.bat` fills `dxc-bin` with it, the
  Windows SDK's `dxil.dll` and import library, and `tools/dxc_shim/dxc_shim.cpp` as `dxc.exe` (the SDK's dxc.exe front
  end refuses `-spirv` on its own; the shim passes the command line to the DLL and writes `-Fo` / `-Fh` as dxc.exe does).
- **The output folder `sdk/out/win-amd64`** is shared by `tools/build_host.bat` (the code generator) and the PC build.
  Rebuilding the generator with build_host after the PC build replaced the PC build's `rexruntime.dll/.lib` with the
  host flavour (no Vulkan): rexgpu-xenos then failed to link. Rule here: build_host once; afterwards the generator is
  rebuilt by the PC build (`cmake --build app\out\pc --target rexglue`).
- **RENUT=OFF does not link** in this base (display_sync / frame_stats live in the renderer library). The PC build is
  configured with `BANJO_RENUT_RENDERER=ON`, `KATAMARI_RENUT_HOOKS=OFF`; the boot chooses `banjo_renderer = "emulated"`
  (the SDK's Xenos emulation) until Renut's hooks are at this game's Direct3D.

Code-generation fixes:

- `vspltw vD,vB,15` (8 sites in one function): the generator took the 5-bit UIMM as the word index (3 - 15 = -12, a
  pshufd immediate clang refuses). The VMX unit uses the field's low 2 bits (low 3 for vsplth, 4 for vspltb), as Xenia
  does: fixed in `sdk/src/codegen/builders/vector.cpp`; handoff 1.
- `ldbrx` (7 sites): unimplemented (a trap that threw as the first mission loaded, `sub_823299B0`). Port 144's builders
  turned on for this game: `extra_instructions = true` in `app/renut_config.toml` (exact; off in the base only because
  a game without these instructions sees no change).

## First boots on the PC (2026-12-04, emulated GPU)

- `boot1`: the dirty-disc error at start: the game opens `UPDATE:\KaneAndLynch.zip` (the title update's archive), and
  `update:` was not mounted. `tools/run_pc.ps1 -Update` (default `kanelynch\update`) passes `update_data_root`; the
  Switch package needs the update folder too.
- `boot3` (title update mounted): the title screen ("PRESS START") at 30 s; audio (XMA) decoding, files read; no
  error lines.
- `menu1` (`input_script` START then A): "User signed in as Kane", the main menu (Campaign / Multiplayer / Options),
  Campaign, the loading screen of the first mission (`scenes\Locations\M01_A`), then the `ldbrx` trap above.
- The intro movies (`Movies\*.wmv`) did not show before the title in these runs: to check when the movie player is
  looked at ("Movies").

## Coroutines (2026-12-04)

`menu2` (after the `ldbrx` fix) crashed as the first mission loaded: `C0000028` (STATUS_INVALID_UNWIND_TARGET) in the
host `longjmp` called by `sub_8251DFD0`. Glacier runs its scripted objects as **stack-copying coroutines**:

- the scheduler `sub_8251DFD0` (co = `*(r31+84)`; its context `ctx = *(co+12)`, made by `sub_824CC900` when null) stores
  its r1 at `ctx+1352` and setjmps into the global buffer `0x832CB460`. A coroutine that yielded (`*(co+8) == 2`) gets
  its saved guest stack slice copied back (heap `ctx+1344`, size `ctx+1348`, to `r1 - size - 4096`) and a longjmp
  into `ctx`; otherwise the body `sub_8251E890(co)` is called after a 4128-byte alloca (filled with 0xAA guards).
  State 4 after the setjmp returns: the context is freed (`sub_824CC8B8`) and `co+12` cleared.
- the yield `sub_8251E958` (508 call sites) setjmps into `ctx`, copies `r1 .. ctx+1352 - 4096` to the heap and
  longjmps to `0x832CB460`; it returns 1 when resumed with 2. The body ends (state 4) with the same longjmp.

The game's guest-stack copies are right on the host too; what is lost is the coroutine's *host* frames, which the
longjmp out of the body unwinds, so the resume longjmps into a dead frame. Fix (`app/src/kanelynch_coroutines.cpp`,
key `kanelynch_coroutine_fibers`, on; `kanelynch_coroutine_stack_kb` 2048):

- the body is hooked (`REX_HOOK_RAW(sub_8251E890)`; `direct_calls.py --redo` sends the scheduler's call through it):
  each coroutine body runs on a host fiber of its own (`rex::thread::Fiber`, Windows fibers / the SDK's aarch64
  switch), keyed by its context address;
- `ppc_longjmp` got a hook (`g_ppc_longjmp_hook` in the codegen's pch template and in `app/generated/renut_pch.h`,
  null for every other game; handoff 2). On a coroutine's fiber a longjmp to `0x832CB460` switches back to the
  scheduler's fiber, which does that longjmp on its own stack; on the scheduler's side a longjmp into a suspended
  coroutine's `ctx` switches to its fiber, which does it there, where the yield's setjmp is;
- the guest registers need nothing: each setjmp site reloads the whole PPCContext it saved (`ctx = env`, the codegen's
  setjmp form), so the thread's one PPCContext is right after every switch;
- state 4 after a coroutine switched back: its fiber is destroyed. A context made again at the address of a fiber that
  never ended gets a new fiber (counted as "dropped" in the `[coroutine]` lines).

Exact: the guest sees the same memory and registers as on the console; only where the host frames live changes.

Two mistakes on the way (runs `coro1`-`coro4`): the first check took addresses from 0xF0000000 up as implausible, and
the coroutine objects and contexts live in the physical heap (0xF4CF7020); then the reads of `co+12` / `co+8` used
`base + ea`, while the physical heap sits 4 KB further on in the host's view (`REX_PHYS_HOST_OFFSET`): every coroutine
object up there read as garbage and fell back to the game's code (the process died without a crash record).
`kanelynch_coroutine_trace = N` logs the first N events (new / out / in / back, with the guest r1 and the state).

`coro5` (300 s, emulated GPU, `input_script` START and A presses): **gameplay**. The first mission's opening cutscene
(the prison truck), then Kane in control in the street ("Get a move on." at 285 s); 5,194 coroutines started, 5,000
ended, about 200 live, 94,846 switches, none left to the game's code, no crash.
