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

## Renut at Kane & Lynch's Direct3D (XDK 2.0.6132; 2026-12-05)

Renut's hooks, device offsets and guest data addresses are Beautiful Katamari's (XDK 2.0.5632). No other port's
generated tree or image is on this PC, so everything below comes from Kane & Lynch's own image and the two signature
tables (`tools/xdk_2.0.5632_renut_sigs.json` Katamari, `tools/xdk_2.0.6534_renut_sigs.json` Poker Smash).

### Placing the hooks

`tools/xdk_sigmatch.py find` (struct mask): Katamari's table gives 181 leads, Poker Smash's 289; 168 agree, 9 differ
(render-state getters: settled by the state table below), 42 have no lead. Kane & Lynch's private-part functions match
Poker Smash's signatures, not Katamari's: its device layout is close to 2.0.6534's. The 42 are placed by link order
(`tools/kanelynch_d3d_gaps.py`: the functions between the leads of the nearest placed neighbours, with their sizes
against the table's) and read by hand (`out/renut_map/`).

### The device layout (`tools/kanelynch_device_offsets_recover.py`)

The 5632 table holds the SHA-1 of each of Katamari's functions with field offsets kept. For a function placed here with
Katamari's instruction count, rewriting its device offsets by candidate shifts until the hash is Katamari's gives
Katamari's offset of each field exactly: 41 offsets from 285 functions; with the zones below 69 functions reproduce
Katamari's hash, 30 do not (their code changed between the XDKs; their offsets read by hand). Katamari -> Kane & Lynch:

| Katamari offsets | shift | evidence |
|---|---|---|
| 0 .. 10940 | 0 | hashes (10752 .. 10940) |
| ~11764 .. 13180 | +8 | hashes: VertexDeclaration 11812 -> 11820, the render-state block 11840.. -> 11848.., sampler fields, IndexBuffer .. DepthStencil 12432..12448 -> 12440..12456, 12668 -> 12676; read: PixelShader / VertexShader 0x318C / 0x3190 -> 0x3194 / 0x3198, the snapshot end 0x31A0 -> 0x31A8 (12,712 bytes, as 2.0.6534's), Predication 0x319C -> 0x31A4, BeginTiling's TilingSurfaces 0x31B0 -> 0x31B8, TileCount 0x31C4 -> 0x31CC, TileRects 0x31C8 -> 0x31D0, TileOrigins 0x32B8 -> 0x32C0, the extents 0x3374/78 -> 0x337C/80, Flags 0x337C -> 0x3384 |
| 13184 .. 13428 | +16 | BeginTiling: clear colour 0x3380 -> 0x3390 (std, 8 bytes inserted after Flags), ClearZ 0x3390 -> 0x33A0, ClearStencil -> 0x33A4; hashes 13232 / 13240 -> 13248 / 13256; InKickOff 13216 -> 13232, VerticesRingEnd 13428 -> 13444 (BeginVertices) |
| 13480 .. 21560 | +24 | hash: PresentInterval 13572 -> 13596; read: CommandBuffer 13492 -> 13516, display mode 13520.. -> 13544.., 0x3510 -> 0x3528, 0x3530 -> 0x3548, scaler 0x3584 -> 0x359C, auto surfaces 14800.. -> 14824.., fence words 14888.. -> 14912.., critical sections 14920 / 14948 -> 14944 / 14972 (addi), gamma ramp 14980 -> 15004, SwapCount 16536 -> 16560, 16684 / 16688 -> 16708 / 16712, SideBuffer 16704 -> 16728 (CreateDevice stores XMemAlloc(4800) there), FenceNoWrite 21508 -> 21532, display mode 21516..21528 -> 21540..21552, the -1 words 21532 / 36 -> 21556 / 60, perf frequency 21560 -> 21584 |
| 21672, 22244 / 22248 | +28 | the 41 -1 words (`addi r11,r31,21700; li r9,-1; li r10,41`), the gamma pending words (22272 / 22276, the 1536-byte copy) |
| 22264 | +36 | hash: BehaviorFlags -> 22300 |
| allocation | 0x5800, cleared 0x5780 | `Direct3D_CreateDevice` `sub_82587080`: `li r3,22528` (128-aligned), `li r5,22400`; Katamari 0x5700 |

These are the same as Banjo-Kazooie: Nuts & Bolts' title update 3 from 13232 to 16728 (InKickOff, VerticesRingEnd,
CommandBuffer, PresentInterval, the critical sections, SideBuffer).

### Guest data

| What | Katamari | Kane & Lynch | Evidence |
|---|---|---|---|
| render / sampler state tables | `0x82AD8E48` / `0x82AD9308` | `0x82AA7B00` / `0x82AA7FC0` | {getter, setter, default} x 101 and x 20 (records 0-9 the stubs `8226CDD0` / `8247AAC0`); record 10 ZEnable `825881C8` |
| XDK build qword (device +10880) | `0x82AD93F8` | `0x82AEE070` | CreateDevice's `ld r11,-8080(0x82AF0000)`, `std r11,10880(r31)` |
| VdGlobalDevice import record | `0x82000750` | `0x82000974` | holds 0xFFCAE000, the kernel variable Katamari's resolves to; read by 9 D3D functions |
| D3DCAPS9 | `0x820FC1F8` | `0x820FE188` | GetDeviceCaps `sub_825947B0`: memcpy(out, it, 304) |
| full viewport | `0x820FAEB4` | `0x820FE0F8` | D3D_SetSurfaceInfo `sub_82587460`, BeginTiling's SetViewport |
| format table | `0x820FA9D0` | `0x820FE078` | read by the 8 texture-layout functions (`sub_82591A38` ...) |
| XPhysicalAlloc's no-large-pages flag | `0x8315DFE0` | `0x82AEEC04` | XPhysicalAlloc `sub_8268E508` (the MmAllocatePhysicalMemoryEx caller) |
| HiZ owner | `0x8315E830` | `0x8330C1CC` | CreateSurface `sub_82593370`: claims it when 0 |
| XMemFree / XMemAlloc | `sub_824CAB98` | `sub_8268E690` / `sub_8268E5F8` | frees with `lis r4,0xB1800000` |

### The remap (applied 2026-12-05)

- `tools/renut_hook_remap_kanelynch.py`: each hook line by the D3D name in its comment; the hand map
  (`tools/renut_hook_map_kanelynch.txt`, 36 lines), then the state table (`out/renut_map/state_hooks.json`, 222), then the
  2.0.6534 leads (61), then the 2.0.5632 leads (2: Acquire / ReleaseThreadOwnership, `lwz 10888` / `stw 10888`, as
  Katamari's). 311 hooks registered here; 10 left unhooked because they are not linked in this game (the hand map's
  `-` lines: GetCubeMapSurface, GetVolumeLevel, Lock3DSurface, Surface_LockRect / UnlockRect, Volume_LockBox,
  SetTexture_Inline, DrawIndexedTessellatedVertices, BeginRingManual (no `lwz r3,48(r3); blr` in the Direct3D range),
  UnsetAll (inlined in Uninitialize)). The 33 hooks Katamari left unhooked stay so (none has a lead here). Report:
  `out/renut_map/remap_report.txt`; each changed line carries `// kanelynch-nx: Katamari sub_X, <evidence>`.
- `tools/kanelynch_device_zones_apply.py`: the zones above on 150 offset tokens (d3d.h, d3d_native.h,
  d3d_native_state.cpp, hooks/*.cpp, render/draw.cpp, render/draw.h), each line tagged `// kanelynch-nx: X->Y`. Besides the
  `katamari-nx:` sites, a scan of the device accessors found the untagged ones (state.cpp's viewport / scissor log,
  device.cpp's -1 word list and the 0x34B8..0x34CC loop, `B(0x2F93)` -> 0x2F9B, draw.h's field boundaries 0x2DF8 / 0x2EF8 /
  0x2F98 -> +8). kDeviceAllocSize is 0x5780 (the game's cleared size; Renut's block puts the side buffer after it),
  kDeviceSnapshotSize 0x31A8. `kDeltaPrivateUnreadEnd` 11776 stays (conservative: K&L's first read field there is 11772+).
- The guest data of the table above in `d3d_native_state.cpp`, `hooks/device.cpp`, `hooks/draw.cpp`, `hooks/resource.cpp`;
  `GameXMemFree` is `sub_8268E690` (address r3, attributes r4).
- `KATAMARI_RENUT_HOOKS` (the base's option name, read by `banjo_renut_select.h`) defaults ON in
  `cmake/banjo_renut_gpu.cmake`; the PC cache needs `-DKATAMARI_RENUT_HOOKS=ON` once.

### D3D9LTCG forms and argument registers (`tools/kanelynch_hook_args.py`)

Each registered hook's C++ parameters against the registers its function here reads on entry (the hook macro hands
integers r3.. and floats f1.. independently). 280 match; the rest:

| Function | Here | Hook |
|---|---|---|
| Direct3D_CreateDevice `sub_82587080` | reads r7 (pPresentParameters) only; BehaviorFlags 0x0C000001 stored; the device written to the global `0x83310878` (0 first), not through r8 | raw: `(0, 1, 0, 1, r7, &0x83310878)` (the hook turns 1 into 0x0C000001) |
| BeginTiling `sub_8259C4C8` | r3, r5 Count, r6 rects; Flags 1 (no first clear), colour 0, ClearZ 1.0 (`0x8210F7EC`), stencil 0; also zeroes +12716 | raw: `BeginTilingImpl(r3, r5, r6, 0, 1, 1.0f, 0)`, then +12716 = 0 |
| EndTiling `sub_8259C710` | r3, r6 pDestTexture (r5 saved, unread); ResolveFlags 0 (+0x100/0x200 but the last tile), last tile colour `0x820978E0` (zero), Z 1.0, stencil 0, no parameters | raw: `EndTilingImpl(r3, true, 0, 0, r6, 0x820978E0, 1.0f, 0, 0)` |
| DrawVerticesUP `sub_8259B568` | r3, r5 count, r6 data; PrimitiveType 6 and stride 44 constant inside; the caller's `li r4,6` is a REX_DEAD_DEF | raw: `(r3, 6, r5, r6, 44)` |
| SetTexture `sub_825935B8`, SetStreamSource `sub_82589F58` | read one register more (r6 / r8): the caller's precomputed dirty bit, `or`-ed into the device's pending mask (+24) | the hooks mark their own state: unchanged |
| DrawIndexedVertices `sub_8259BF00` | BaseVertexIndex r5 not read | all 10 callers set r5 = 0: unchanged |
| Resolve `sub_82596A30` | DestLevel r8 not read | all 19 callers set r8 = 0: unchanged |
| GetDeviceCaps, BlockOnFence, LockResource, VB / IB Lock, CreateVertexBuffer, CreateTexture, SetGammaRamp / SetPWLGamma | do not read a register the hook leaves unused (`/*name*/`) | unchanged |
| Lock2DSurface, LineTexture_LockRect, Get2D / 3DSurfaceDesc, LockSurface, SetViewport, D3D_SetViewport, ClearF, Clear | read the rest after the first call (pass-through to the callee, or after the FPR save helper / a branch) | unchanged |

No call site of a registered hook has a REX_DEAD_DEF on a register the hook uses, DrawVerticesUP's r4 aside.

### Link fixes for Kane & Lynch's own functions

- GetCurrentThreadId: Katamari's `sub_824C1C10` becomes `sub_8268DDB8` (`lwz r11,256(r13); lwz r3,332(r11); blr`, the
  only copy in this image), imported in `hooks/device.cpp` as `GuestGetCurrentThreadId`.
- The SDK's wait registry (`rex/system/wait_registry.h`) gets `SetOn(bool)`: the runtime DLL exports functions, not its
  `g_on`, so the key `kanelynch_wait_dump_s` (src/kanelynch_keys.cpp: blocked guest waits with their guest callers every
  N s) turns it on through a function. Handoff (non-game-specific).

## Renut boots and the stop after START (2026-12-05)

Runs `renut1`, `hang1`-`hang6` (`--banjo_renderer=renut --renut_gpu_backend=vulkan`, START at 28 s, A presses):
the device is made, about 30 fps, 13-19k draws per 10 s (600-1,384 skipped for want of a host shader). The captures are
black. About 20 s after START the game stops presenting.

What stops (wait dump `hang3`, host stacks `hang4` with `tools/host_stacks.py`, the player trace `hang5`/`hang6` with
`--kanelynch_player_trace`, src/kanelynch_player_diag.cpp):
- The game plays a loading movie through its video player (XMV-like, vtables 0x8204C1E0 / 0x8204C8E0) synchronously on
  the main thread: slot 80 (`sub_827C82D0`) -> Play, slot 76 (`sub_827CA638`), which waits on the player's event +132
  ("frame decoded", slot 176) and renders the frames it gets. The player's four threads: decoders at +264 (slot 140,
  `sub_827C9858`) and +268 (slot 144, `sub_827C9B40`), and +272 / +276 (slots 148 / 152), made suspended by Open (slot 36,
  `sub_827C9E50`); Play resumes the two decoders.
- The +268 decoder's stream (source +48, vtable 0x8204BFA0) fails its first decode step: slot 120 `sub_827BD6C0` (a WMA-
  style codec: `sub_827C4F00`, `sub_827C5010`, state at +520) returns 0x8000FFFF. The decoder calls the player's error
  handler (slot 96, `sub_827C84F0`: state +224 = 2, every event set once) and suspends itself. Play wakes once, finds no
  frame and waits again: no one sets +132 any more. The game's render thread (`sub_821E0F18`) waits on its per-frame
  event (F80000B0), which the main thread no longer sets.
- **The same happened on the emulated GPU** (`emu8`, `emu9`, `--gpu_plugin=xenos`: the save-game screen, then LOADING
  for good), while `coro5` (the same inputs, before the remap) played this same movie and went on to gameplay. A CPU-side
  regression, not Renut's.
- **Cause: `post_codegen.py` run a second time over an already processed tree** (after the remap). Some passes undo their
  previous work first (dead_ctx_defs restored 164 files and redid them); `leaf_dead_stores` has no undo and wrote 2 files,
  so the first run's decisions stayed, taken while 91 fewer functions counted as having their address taken (the hooks
  had not named the D3D functions yet). The trees differ in 53 files: the second-run tree drops return-value stores
  (`REX_DEAD_DEF(r3, ctx.r3.s64 = 0 / 1)` before a `blr` in sub_8220E690, sub_82741A70, sub_82910020, sub_829D6FC8,
  sub_82896180 and others) and has other float-load / store forms. The codec's own files are identical.
- **Fix: a fresh codegen, then one post_codegen** (out/codegen of 02:0x, out/post_codegen_fresh.log; the twice-processed
  tree kept in out/gen_twice). `emu10`: the movie decodes, Play returns, the first mission's opening cutscene at 75 s,
  as `coro5`. Rule from here: **after a hook change, run tools/codegen.ps1 before tools/post_codegen.py**, never
  post_codegen alone. Handoff 6.
- The emulated GPU needs `--gpu_plugin=xenos` (the staged rexgpu-xenos.dll); without it the game draws nothing.

### Guest physical memory with Renut

`renut2` (fresh tree, Renut): gameplay loading at about 55 s, then the game's own 15 MB `XPhysicalAlloc`
(MmAllocatePhysicalMemoryEx 0xEC8C00, range A0000000-BFFFFFFF, 64 KB alignment) found no contiguous range (15 MB free in
pieces, the largest 14 MB), a 4 MB file read went to address 0 and the game called XamShowDirtyDiscErrorUI. Renut's
resource memory was small (`renut3`, `ilomilo_physical_census`: 3-21 live, 7-30 MB); its fixed blocks were 64 MB of record
heap, 4 MB ring sink, 1 MB ring data and 4 MB vertex scratch. `renut_record_heap_mb` now defaults to **16** here
(src/renut_engine/gpu/guest/guest_records.cpp, as GTA IV's port cut its own): `renut4` ran 150 s into the first mission
with no allocation failure, 30 fps, 60-84k draws per 10 s.

`renut4`'s picture: the title screen is right; in the first mission the characters draw but the scene does not: 69-82k
draws per 10 s are skipped with "no host shader" (the shader cache has the 328 containers of the data scan; 53 more were
captured in the run and go into the next build).

### Shaders (2026-12-05)

- 54 vertex shaders read inputs with no row in RENUT_VERTEX_INPUT_LOCATIONS (DXC: "partial explicit stage input
  location assignment"). A census of the 188 vertex containers in out/renut_shader_dump: COLOR0-7, BINORMAL0-1,
  NORMAL0-1, TANGENT0-1, POSITION0-1, TEXCOORD0-3, BLENDWEIGHT0, BLENDINDICES0; never BLENDWEIGHT1-3, POSITION2-4 or
  TEXCOORD4-10. `RENUT_VERTEX_INPUTS_KANELYNCH` (shader_common.h, on here): COLOR3-5 at 23-25 (halo3-nx's
  BLENDWEIGHT1-3), COLOR6 / COLOR7 / BINORMAL1 at 29-31.
- One vertex / pixel pair passes COLOR2-4 interpolators: `RENUT_INTERPOLATOR_COLOR2_4` (shader_recompiler.cpp, on
  here), last in the list so the others keep their locations.
- Build: 0 translator errors, 338 containers. `renut5` (150 s): no draw skipped for want of a host shader, nothing new
  captured; the first mission's 135 s frame matches the emulated GPU's (`coro5`) at the same moment, the game's own blur
  included. A pixel comparison (RenderDoc, the same frame on both renderers) is still to do.



## The stop at the first mission: DrawIndexedVerticesUP (2026-12-05 08:xx)

- The CG-13 census runs (`cg13_gameplay`, `cg13_dbg`, `cg13_nowork`, `cg13_bare`) and a plain run like `renut5`
  (`plain6`, the same binary) all stopped at the first mission's load, about 66 s in: Windows reported 0x80000003 in
  rexruntime.dll at `rex::debug::Break` (llvm-symbolizer, C:/Program Files/LLVM/bin). With `--log_level=debug` the
  line before is `*** STOP: 0x000000F5`: the game called KeBugCheck(0xF5). `renut4` / `renut5` had passed the same
  point, so it depends on timing (whatever vertex shader is bound at that draw); taking the census keys out one by one
  did not change it.
- The guest caller: sub_825A78A0 (Direct3D's draw validation) calls KeBugCheck(245) when device +0x34C0 is 0 (the
  export count: no BeginExport pending, `kExportCount` in d3d_native_state.cpp) and the bound vertex shader has flag
  0x10 at +872 (memexport). Of its four callers, BeginVertices (sub_8259B0C8), DrawVertices (sub_8259BB18) and
  DrawIndexedVertices (sub_8259BF00) are Renut's hooks; the fourth, at 0x8259B678, is in sub_8259B5B0, the game's
  BeginIndexedVertices, whose only caller is sub_8259BA98: **D3DDevice_DrawIndexedVerticesUP**, which the remap had left
  unhooked ("not found in either table"). So those draws ran the game's own Direct3D over Renut's device state: never
  drawn by Renut, and sometimes stopped by its validation.
- sub_8259BA98 is D3D9LTCG's form for its one caller (bl at 0x821DE9F4): it reads r3, r6 (NumVertices), r7
  (IndexCount), r8 (pIndexData) and r10 (pVertexStreamZeroData) only; PrimitiveType 4, BaseVertexIndex 0, index format
  1 (16-bit) and stride 28 are constants inside it. Hooked with Renut's D3DDevice_DrawIndexedVerticesUP_hook
  (hooks/draw.cpp, BANJO_RENUT_HOOK_RAW(sub_8259BA98)); then codegen.ps1 and one post_codegen.py (the caller now calls
  sub_8259BA98, not `__imp__`), a full build.
- `cg13_gameplay2` (300 s, all census keys and the submit worker): no stop; Kane in control at 285 s.
- tools/census_sites.py also looks for this PC's llvm-symbolizer (C:/Program Files/LLVM/bin).
- built_ptr_scan (2026-12-05, after the codegen of 02:0x): 1 candidate, 0x82200004, the copy loop's `addi r11,r11,4`
  already turned down on 2026-12-04 (overrides.toml): nothing to register.
- The census and its verdicts: docs/kanelynch-near-exact.md.

## Calling convention (step 2, 2026-12-05, the tree of 08:xx)

- `tools/cc_entry_census.py`: 32,390 functions, 377 read a vector register on entry (v127-v111 and v1-v31: the
  callee-saved and argument registers); "pointer-reached functions reading v0 or v32-v63 on entry (must be none):
  **none**" (out/cc_entry.txt).
- `tools/cc_exit_census.py`: 25,945 indirect call sites, 296 with a register of EXIT_DEAD read after the call
  (out/cc_exit.txt). Every one is value-independent:
  - 288 reach an unconditional `trap` (`tw 31,r0,r0`, the game's assert), which the generator writes as
    `// UNIMPLEMENTED: trap` + `REX_UNIMPLEMENTED(...)`; the census parses that comment as an instruction it does not
    know and answers "reads every register". REX_UNIMPLEMENTED throws (renut_pch.h): it reads no guest register.
  - 8 read r0 only, all at `twi 31,r0,22` (8261C938 x2, 828B2218 x2, 828B1ED0 x2, 8260B6D8, 828AEE80), the debug
    trap Beautiful Katamari had too: `ppc_trap(ctx, base, 22)` only logs a warning, reading no register.
  So reg_liveness's exit bound holds for this game: SASRT_REG_LIVENESS_EXIT_ABI and HOOKS_ABI stay as the base has them.
  (Found with a scratch copy of the census that lists the reads per site; the base's census could skip
  `UNIMPLEMENTED:` comment lines and value-independent traps itself: noted in handoff 7.)

## The native deko3d renderer: this game's census (step 3, 2026-12-05)

porting-guide-renderer.md section 2 (banjo-nx's docs), each item measured on the PC (Renut on Vulkan, `rcensus1`,
300 s, the first mission; `--banjo_renut_diag_fast_census --banjo_renut_diag_unleashed_census
--banjo_renut_diag_shadow_census --banjo_renut_diag_draw_log_s=200`):

1. **Where draws come from:** all direct calls. "draw sources: 108058 immediate, 0 replayed from recorded command
   buffers"; the Unleashed census: "RunCommandBuffer 0 recordings run". Kane & Lynch records no D3D command buffers, so
   the record-time pieces (fast path FastDrawLocked, sections 4.2-4.7, its field bits come from recordings) never run:
   "fast draws: 0 fast, 108057 full". Every draw takes DrawStateLocked. About 360 draws a frame (108k per 10 s at
   30 fps), against Banjo's ~5,000: the render thread's per-draw cost matters much less here.
2. **Where resources come from:** streams 0.3-0.4 % from a Create hook, index buffers 0.0 %, textures 24-29 % from a
   Create hook or D3D_SetTextureHeader; Locks: 0 vertex, 0 index, ~3,780 texture a census (14.8 MB). The game builds
   its own buffer headers (Glacier), as N&B does: the record-time objects (4.6) are the way, not creation hooks.
3. **How state is set:** the N18 census of the CG-13 run: 0 staged draws with a state tag (no inline state writes
   seen); the setters are the hooked ones.
4. **Memexport:** the fast-path census's "own exports 0.00 %, exports pending 0.0 %"; the memory line: "memexport
   8 MB", "memexport readback 0 MB". The game has memexport shaders bound (the KeBugCheck of the first mission: a vertex
   shader with the memexport flag) but draws none with an export pending in the scenes played.
5. **Shadow passes:** "draw kinds: 0 depth-only" (0 without a colour target). The shadow census counts the fast path's
   depth-only draws, so it has nothing to count; the draw log shows a 256x256 colour target (guest colour format 5) with a
   D24S8 depth drawn first each frame with one shader pair (two draws of 3,252 indices at 200 s; what it is, a shadow
   or a reflection map, not looked at). No depth-only work to special-case.
6. **Threads:** the console's rex_profile.log (a console run, on the user's word). On the PC: the game renders on a
   guest thread of its own (started at sub_821E0F18, the caller of D3DDevice_Swap sub_82593F00) and reads the
   controller on another (below).

**banjo_late_input: off for this game.** frame_latency.cpp now counts the frames' first controller reads by thread
(the `[latency]` line's "first reads on the swapping thread N, on another M"; a diagnostic, nothing else changes).
`smaa1`: "on the swapping thread 0, on another 300" in every window. The late input would delay the game thread by the
render thread's slack: Sonic 4's case. app/kanelynch_switch_defaults.toml: `banjo_late_input = false`.

**SMAA: after pixel shader 67B9D86E2FA2A83F.** The draw logs at 200 s (`rcensus1`, frames 5912 / 5913) and 270 s
(`smaa1`, frame 8000) end the same way: the post chain (6E17167F1D551980 / BEEBD2F4CA4F26D9 blur passes at 1280x720 and
640x360, 7FD8410F634CC5E5), then 67B9D86E2FA2A83F, a full-screen blend (07060706) onto the scene's target A93054F0,
then 2-4 quad-list draws with depth (896FF81E302F21E6: the HUD / subtitles) and a full-screen EA64C1F843AB89A7. With
`banjo_renut_smaa_after_ps = "67B9D86E2FA2A83F"`: "SMAA ... 300 frames" in every window from the first mission's load
on (0 in the title screen and menus, which do not draw it). In the defaults toml.

**MSAA:** off (the base's msaa_level 1) until the user decides; Katamari's 4x taken out of the tomls.

**The device layout:** checked by the CG-13 run's delta layout guard ("32 clean looks ... retired"): d3d.h is right.

**Hook arguments:** listed for every hook at the remap (out/renut_map/hook_args.txt: 280 as the signature, the rest by
hand); the hook added today (DrawIndexedVerticesUP sub_8259BA98) by hand.

**The tomls:** app/kanelynch_switch_defaults.toml and app/kanelynch_switch.toml rewritten for this game (their
headers say what was taken out and why): Renut on deko3d, the console's post-process precision and shadow size, the
SMAA composite, late input off, a release build's logging, no forwarder id (it would write under sdmc:/atmosphere);
the player's file: MSAA 1, frame cap "Game", language "System" (the game's five: English, French, German, Italian,
Spanish), switch_perf_count_calls false, the button maps.

**The deko3d tools on this PC** (tools/deko3d_build_tools.sh needs MSYS2 clang64 and a SPIRV-Cross source tree, neither
here; no downloads): uam from app/thirdparty/uam built with MSYS2's own gcc (`out/deko3d_tools/uam-msys`, copied with
msys-2.0.dll to `uam-build/`; the MSVC target lacks pthread.h), and SPIRV-Cross as RenderDoc 1.46's
`plugins/spirv/spirv-cross.exe` (vulkan-sdk-1.4.357.0) copied to `spirv-cross-build/`. Not in the repository.

## The first emulator run (step 4, 2026-12-05): `emu_switch1`

The Switch NRO (deko3d only, the built-in defaults, out/emu_tomls/emu_switch1.toml: captures every 15 s, the input
script, snapshot verify, the layout guard, the audio census, info logging) in Ryujinx for 480 s. The game and the
title update are directory junctions on the emulator SD (`switch/kanelynch-nx/game_root` and `update_root`, to
E:\Ports\Xbox Recomp\kanelynch\game and ...\update): no 5.5 GB copy. Game data stays out of the repository.

- **The update on the Switch:** rex_app.cpp reads `update_data_root` before the toml loads, so a toml key cannot set
  it. OnConfigurePaths (app/src/renut_app.h) takes an `update_root` folder next to the NRO, as `game_root`.
- **Boots to gameplay:** the logos, title, menus, the chapter 1 briefing, the intro cutscene and the first mission
  (29 captures, out/emu_runs/emu_switch1). Three captures (135-166 s) are a white screen: the crash scene's scripted
  white-out, which the PC shows too (`smaa1` at 75 and 105 s). By eye, the scenes match the PC's.
- **SMAA:** "SMAA ... 297-301 frames" in every gameplay window.
- **Snapshot verify:** 0 differ in every window but one: 220 of 85,594 draws, all at device +0x2FEB (the rebuilt
  device 00, the device A4), right after the mission loaded; 0 in the next windows (the next rebase). That byte is
  the fourth of InitializeApiState's word at +0x2FE8 (hooks/device.cpp: "three zero bytes; N&B leaves the fourth from
  its stack"). No Renut code reads the word, so the picture cannot change; the verify's narrow compare is
  conservative there. No guest code writes +12264..+12267 off a device register directly (the generated tree).
- **Empty-path opens:** three NtCreateFile('') failures, the same three on the PC: the game's own.
- **Emulator fps** are not measured or compared (the console decides). A RenderDoc pixel comparison needs the same
  frame on both sides; not done yet (the runs do not reach the same frame).

## The user's decisions (2026-12-05, after step 4)

The user: "all decision i leave it to you, but i think we need to optimized it as much as possible because it will be
running on switch, and i think for now we make msaa 1/off and the rest is like this too to make not heavy".

- **MSAA: 1 (off)**, in app/kanelynch_switch.toml (the player can raise it).
- **The rest light:** the console's post-process precision ("Game"), shadow resolution 1x, frame cap "Game" (30 fps),
  release logging; no feature that adds GPU or CPU work is turned on.
- **Optimise:** the CPU work comes first (step 6's machine copies, the enhancement keys); anything that changes the
  picture or the sound stays off by default (the port's rule) unless it is measured to be the same.
- **switch-libopus is not installed** (a download: the rules ask for the user's word for each download, and this
  decision was general). The Opus media of step 8 wait for it; the build runs without (REX_NO_OPUS).
- **Console runs** still go through the user (the console is shared with other port sessions).

## Step 5: the enhancement keys (2026-12-05)

- `ultimate_renut_replay_inherit_same`, `sasrt_gpu_skip_inert_draws`, `banjo_renut_stream_redeem`: on by default (their
  definitions). In `emu_switch1`: skip_inert 0 draws skipped a window (the game has no draw that can write nothing);
  stream redeem made 5-6 dynamic streams cacheable again; replay inherit has nothing to do (no recorded command
  buffers). Snapshot verify 0 differ with them on (the one window at +0x2FEB is a byte no Renut code reads).
- `banjo_renut_tags_check` stays 32: it checks recorded command buffers, which this game does not make.
- **Stereo (`audio_speaker_config=1`, PC `stereo1`):** the game then drops the centre and LFE but still writes the rear
  pair in menus and some scenes (FL/FR every frame, RL/RR 0-100 %). It is the game's own stereo mix, a different sound
  from the 5.1 mix the port folds; the saving (two fewer channels mixed by the game) is unmeasured. Kept at the exact
  default 0x00010001; a console A/B candidate (renut_ab.toml).

## Step 6: the machine copies (2026-12-05)

- **Profile:** `emu_profile1`, the Switch NRO in Ryujinx for 600 s with `switch_profile_stacks = true` (title, menus,
  intro, the first mission). The rules keep hand-written natives to console profiles; the machine copies take the
  emulator's (as Katamari's bulk list did), to be refreshed from a console profile when the user runs one. The main
  game thread: 57 % generated code, ~20 % the register save / restore helpers (__savegprlr / __restgprlr), 6.5 %
  XObject::memory(). The render thread: PushFloatConstants 13 %, the draw 13 %, texture hashing 8 %.
- **List:** `tools/switch_hot_bulk.py out/emu_runs/emu_profile1/rex_profile.log app/out/switch/renut --write
  app/src/cpu/hot/localized_bulk.txt --min-samples 3 --merge`: 156 functions (left out: 70 under 40 instructions,
  39 tiny leaves, 2 time base, 1 MMIO).
- **Made:** a fresh codegen (out/codegen_bulk1.log), then one post_codegen (out/post_codegen_bulk1.log): "bulk: 156
  copies in 12 shards", none refused.
- **PC verify** (`tools/run_pc_verify.ps1`, the guard on every call): `verify_bulk2` (420 s, into the first mission):
  156 of 156 copies reached, 186,052,778 calls compared, **0 differences** (14 registers differing only in a NaN's
  sign, taken as the same); every other verify counter 0 (r1 mirror, stack forwards, flush-mode flow). `verify_bulk1`
  (menus and the attract movie): 68 reached, 13.4 M calls, 0 differences.
- **poison_dead** (`poison2`, `--banjo_hot_poison_dead=true`, 300 s): 154 of 156 reached; the game plays into the first
  mission as before; no new error.
- **Input scripts:** with the copies' PC build the title screen shows at ~30 s; `20:START,24:A` pressed too early
  (the attract loop). From here: `30:START,34:A,45:START,49:A,62:A,80:A,100:A`.
- **Switch NRO** with the copies in place (SASRT_HOT_IN_PLACE ON): 71.5 MB.
- **Ryujinx with the copies** (`emu_bulk1`, 600 s, stack sampling): title, menus, the crash scene and on through the
  first mission (further than `emu_switch1`; the save from the PC runs is not on the emulator's SD, the run's own
  progress is). The picture looks as before. The game thread's samples: copies 53 %, host 27 % (the register save /
  restore helpers ~11 %), generated code 20 %. Not a speed comparison (emulator runs are not compared).
- **Hand-native candidate for a console profile:** sub_8293BD98, 13 % of the game thread in `emu_bulk1` (0.6 % in
  `emu_profile1`, which ended earlier in the mission). Its loop is byte loads, xors and byte stores (`lbzx` / `xor` /
  `stbx`, three calls, one indirect): a decrypt or decompress loop over streamed data, by its shape. A hand native
  needs a console profile first (the rules).

## The console through sys-autopilot (2026-12-05)

The console moved to another address on the network (tools/autopilot.py takes it from --host or KANELYNCH_CONSOLE). sys-botbase froze it when the user installed it, so the user asked for
**sys-autopilot** (github.com/TooTallNate/sys-autopilot 1.6.0, TCP 4150) in its place; sys-ftpd-light is not running
either. sys-autopilot needs no login on this network (`/status` and the MCP endpoint answer as they are).

- **tools/autopilot.py**: its MCP tools called as plain JSON-RPC over HTTP (no Claude config change, no token). Only a
  run's needs are offered: status, screenshot, taps / sequences / sticks, the card's listing, reading, hashing and
  uploading. Writes are refused outside `/switch/kanelynch-nx`; nothing is deleted; the system tools (sleep, restart,
  power off, uninstall, DNS, clock, theme, airplane mode, tokens) are not offered.
- **Its quirks:** card paths are plain absolute paths (`/switch/...`, no `sdmc:`); a request must close its connection
  (keep-alive requests were reset); `upload_file` takes base64 in the JSON body: autopilot.py streams it from disk 3 MB
  at a time and checks every file's SHA-256 on the card (`hash_file`, "matched":true), three tries a file.
- **There is no running-title query** (sys-botbase's `title`): the launch is checked on screenshots instead (the Home
  tile's name before A, the game's own screens after).
- **The game data on the card:** `/switch/kanelynch-nx/game_root` (the disc, 5.86 GB, 396 files) and `update_root`
  (the title update), uploaded at ~1.9 MB/s over Wi-Fi with `putdir` (a file already there at its size is skipped, so
  an interrupted upload resumes). The card had 18.7 GB free before.
- **The launch:** no forwarder for this game, so hbmenu in full-memory mode (R held while a game tile starts: hbmenu
  takes that title's place; the game itself does not run), then the NRO from its list.

## The first console run (2026-12-05, `console_run1`, on the user's word)

The NRO of step 6 (156 machine copies in place), started from the user's forwarder ("Kane & Lynch: Dead Men", read on
a screenshot before A); out/console_profile1.toml (stack sampling, info logging, the input script). The user copied
the game to the card and made the forwarder; the update was missing from that copy (its first start reached the
dirty-disc error, `rex_crash.log`: an exit() after it), so update_root was uploaded again over sys-autopilot.
~10 minutes: title, menus, the crash scene, the first mission, until the scripted stick walked Kane into a "Mission
Failed". Logs: out/console_run1 (renut_002.log, rex_profile.log, screenshots, profile_top.txt).

**The console ran at handheld clocks** (the profile: "Reverse-NX: says handheld ... obeying handheld"; CPU 1020 MHz,
GPU 460.8 MHz, memory 1600 MHz), docked or not.

**Frame rate (the 10 s wall-clock lines, handheld clocks, MSAA off):** 30 fps in the menus and most of the mission;
26.6-28.8 fps through its heaviest stretch (120-270 s: 140,000-175,000 draws per 10 s, render thread 13-16 ms a
frame, GPU 20-30 ms a frame); 23.6 fps once (130 s); 12.6 fps during the mission's load (90 s). The GPU is the limit in
the heavy stretch (20-30 ms of a 33 ms frame), the render thread second.

**CPU (stack samples):**
- Main XThread: generated code 48 %, machine copies 47 %; sub_8293BD98 5.9 % (the hand-native candidate),
  sub_82155C40 4.7 %, sub_82303D00 4.0 % (generated: not on the list), sub_8224AFD8 3.2 %.
- The render-side guest thread (XT@821E0F18): copies 47 %, sub_826A55F0 15 %, sub_821C3D60 12 %.
- **~95,000 emulated reads a second** ("faults/s: emulated read 93,062-100,880"; "watching: unmapping (every read
  faults)", Horizon has no read-only pages for the guest window). Two game worker threads (XT@825AF0C0 / 825AEFF8)
  spend 54-56 % of their samples in the fault path (RexResumeTrap, the exception entry, RexGmQueryProtect,
  RexGmShadowFor, PhysicalHeap::TriggerCallbacks) around sub_825C8AD8 (39-43 %: vector code, lvlx / vadduwm), and
  the XMA decoder thread 52 % (its memcpy 32 %). The hot-read unwatch (xmemory.cpp, at the first read) is in place, so
  the pages are watched again as fast as they are read: a ping-pong between the CPU's reads and the renderer's
  re-watching. Likely the largest CPU cost of the port. Ryujinx does not show it (its watch mode is "untested", 0
  emulated reads), so only the console can measure it.
- **Next: the census.** `switch_read_fault_census` (new, off by default; exception_handler_switch.cpp and
  switch_perf.cpp): per 10 s the profile names the most-read guest pages, the reading code, and how many reads
  unwatched their page. Built into the NRO; a console run on the user's word.

## The emulated reads: the game's read-only data (2026-12-05)

**The census** (`console_run2`, the census NRO, `switch_read_fault_census = true`, on the user's word; 10 minutes):
up to 156,714 emulated reads in 10 s, **0 of them unwatched their page**: the hot-read unwatch never takes. The pages:
guest A4127000-A4C26000 and the same physical pages through the 0x1_0000_0000 view (physical 0x04129000-0x04C26000).
The reading code (addr2line on app/out/switch/renut): the game's sub_825C8AD8 (two load sites, 15.1 M reads each over
the run; at 0x825Cxxxx in the XDK audio library, with sub_825B4998 and sub_825B6CA0 also reading), and the SDK's XMA
decoder (memcpy, BitStream::Peek, XmaContext::Decode, XmaContext::GetPacketInfo).

**The cause** (PC `readonly1`, a diagnostic log of the game's read-only requests in xboxkrnl_memory.cpp): two calls
only, both `MmSetAddressProtect(..., PAGE_READONLY)` from the game at lr 82219524: A3FE0000 size 0xEC8C00 (14.8 MB,
covering every page of the census) and A63C0000 size 0x33FC00 (3.3 MB). The game loads that data (its sound data, by
who reads it) and marks it read-only. On the PC that costs nothing; on the Switch the guest window has no page
permissions, so a read-only page is unmapped and every read of it is a fault, emulated through the shadow. The unwatch
hook cannot lift a protection the game asked for.

**The fix: `guest_readonly_as_readwrite`** (SDK, xboxkrnl_memory.cpp; off by default, on in
app/kanelynch_switch_defaults.toml): MmSetAddressProtect's read-only requests leave the pages readable and writable;
the ranges are remembered and MmQueryAddressProtect answers with the protection the game asked for. Exact: the game
only reads that memory (a write would have crashed on the 360), and every value it reads is the same. PC
`readonly2` (the key on, 240 s): into the first mission, sound in all six channels every window, no new error.
Console measurement next (the same NRO; the key's effect shows in the profile's "emulated read" count and the worker
threads' samples).

**On the console** (`console_run3`, the NRO with guest_readonly_as_readwrite on from the built-in defaults, the same
toml and input script as `console_run2`, on the user's word; 10 minutes, handheld clocks). Against `console_run1`
(the step-6 NRO without the key), 58 game windows each:

| | console_run1 | console_run3 |
| --- | --- | --- |
| emulated reads a second (mean / max) | 75,816 / 114,903 | **0 / 0** |
| CPU total, mean of the 4 cores' 400 % | 224 % | **155 %** |
| fps, mean / lowest window (game windows) | 29.29 / 11.2 | 30.54 / 26.1 |
| the mission's heavy stretch (140,000-170,000 draws per 10 s) | 26.6-28.8 fps, render thread 13-16 ms | **29.3-30.0 fps**, render thread 11-13 ms |
| audio worker threads XT@825AF0C0 / 825AEFF8, samples | 6,421 / 6,261 | 1,384 / 2,017 |
| XMA decoder thread, samples | 3,967 (52 % in the fault path) | below the busy list |

Not an in-run A/B (two runs, the game's paths differ a little): the drop to 0 emulated reads and the freed 0.7 of a
core are direct; the fps figures are the runs' own. The heavy stretch is now GPU-bound only (GPU 22-28 ms a frame,
render thread 11-13 ms). The picture and sound need no comparison: the change leaves every value the game reads the
same.

## After the read-only fix: the console profile's next items (2026-12-05)

**The console GPU profile run did not happen.** out/console_gpu1.toml (renut_gpu_profile 10, the counters, the
shader split, a frame diagnostic at 200 s) went to the card as kanelynch.toml; the Home menu showed the forwarder
selected, but sys-autopilot's press of A failed ("input failed"), and a minute later another port session's game was
on the console (its "Preparing shaders" screen). The console is shared: left alone until it is free again. The card's
kanelynch.toml is the GPU profile toml now (harmless: diagnostics only).

**The machine copies from the console profile** (console_run3, the NRO that wrote it; switch_hot_bulk.py --min-samples
3 --merge): 353 functions added to localized_bulk.txt (among them sub_82303D00, 256 samples on the main thread, and
the audio worker's sub_825C8AD8 family); left out: 93 small ones under 40 instructions and the ones the copy tool
refuses. The emulator's 156 stay.

**The heap's bit search (SDK, exact; handoff 10).** The game thread XT@82218D48 spent 60 % of its samples (8 % of a
core, all through the mission) in BaseHeap::AllocRange: the game's sub_8268E508 makes small top-down physical
allocations (MmAllocatePhysicalMemoryEx), and page_bits::FindFreeRun crossed the heap's used top `count` pages per
step. FindFreeRun now moves past a used run in one step (LastFree / FirstFree over the 64-page words) before checking a
range: the same bases in the same order, minus bases that hold a used page, so the same answer.
tools/tests/heap_used_bitmap_test.cpp (now 140,000 searches, every other one 1-8 pages) PASS against the page-table
scan; a 131,072-page heap with its top 90 % used, 2 pages top down: 228.5 us a search -> 0.94 us (PC).

**Decision: no hand native for sub_8293BD98 for now.** It is 674 guest instructions (float compares, a byte mask
written per element: not the small byte loop it looked like), already a machine copy, 6.7 % of the main thread; the
heavy stretch is GPU-bound since the read-only fix (render thread 11-13 ms, GPU 22-28 ms), so a CPU saving there would
not show in the frame rate. It comes back if a console profile shows the main thread as the limit.

**The PC verify of the 509 copies (`verify_bulk3`, 420 s) failed two ways:**
- no sound from the start ("SDL in 10 s: 0 frames with data"), and the game quit at the chapter-select's A (100 s;
  at the shutdown the audio callback 825BA0C0 "did not return within 250 ms");
- one difference: sub_82148A28 stored a NaN whose sign differed (copy 0xFF, original 0x7F at the float's top byte;
  input f1 = -NaN), three passes in a row; the guard switched it off.

**The bisection** (plain PC runs of 45-60 s with copies switched off by their own keys, `--banjo_cpu_native_sub_X=false`;
audiobis1-6): the 37 new copies of the audio library's range off: sound; 18 of them off: none; then 10, 5, 2, 1:
**sub_825AF8D0** alone (66 instructions; 7 console samples) brings the silence. It spins (db16cyc) on a 64-bit word until
the word is 0 or the caller's, then stores 0 to it: a lock's release. Both its forms keep the loop's compiler barrier,
so the read is not hoisted; the PC runs have the copy guard on (it runs a call in both forms and rolls one back),
which a spin on another thread's word may not survive. Not proven either way; with 7 and 10 samples (sub_825AF798
inlines it) the copies are not worth the risk: both are kept out for good ("# out:" lines of localized_bulk.txt), with
sub_82148A28. 506 copies.

**506 copies, checked** (a fresh codegen, one post_codegen, PC build):
- `verify_bulk4` (tools/run_pc_verify.ps1, 420 s, the guard on every call): **506 of 506 reached, 165,418,827 calls
  compared, 0 differences** (14 registers differing only in a NaN's sign, taken as the same; 221 differed once and not
  when repeated: other threads' writes); r1 mirror, stack forwards (32.3 M), flush-mode flow: 0 differences. Sound in
  every 10 s window; the game played into the first mission (its "Mission Failed" by the scripted stick at 406 s).
- `poison3` (`--banjo_hot_poison_dead=true`, 300 s): 479 of 506 reached; sound throughout; the same errors as before
  (three ResolvePath lines), none new.

## Docked at 720 lines; the emulator's heap (2026-12-05)

**Ryujinx with the 506-copy NRO** (`emu_bulk3`, 600 s, emu_bulk1.toml): into the first mission, then **std::bad_alloc
at ~7 minutes** (rex_crash.log): the game's CreateFiber (sub_8251E890 -> Fiber::Create) could not get its host stack;
"malloc's arena 2626.5 MB, in use 1501.3 MB, free pieces 1125.3 MB, ... room 1.5 MB": the heap had reached the GPU
region (552 MB) and was in pieces. Ryujinx runs docked, so the render was the base's docked dynamic 972-1080 lines
(the render targets at x1.5).
- `emu_mem1` (the same with `renut_memory_report = 10`, `banjo_renut_heap_walk_every = 1`): no crash in 600 s, but
  the heap taken grew to 2275 MB with 744 MB of it free in 18,000 pieces (in use ~1530 MB).
- `emu_mem2` (the same, `banjo_renut_dynamic_resolution_docked = false`: 720 lines, x1): the heap levels at
  **1681 MB taken, 159 MB free** (in use ~1530 MB), no crash, into the mission.
- The console's handheld run 3: ~1870 MB taken, 208 MB free in its walk.

**Decision: docked renders at the game's 720 lines** (`banjo_renut_dynamic_resolution_docked = false` in
app/kanelynch_switch_defaults.toml; the console scales the 1280x720 image to the TV). It is the 360's own picture
(pixel-identical), costs the GPU less than 972-1080 (docked GPU 768 MHz against handheld's 460.8: the handheld frame's
22-28 ms leaves no room for 1.8-2.25x the pixels), and the 1.5x targets fragmented the heap. The game menu's docked
row turns dynamic resolution back on for a player who wants it. The base's ports 271/272 record the same cause for
SASRT's docked bad_alloc.

## Console run 4: the 506 copies, the heap search, the GPU profile (2026-12-05)

`console_run4`, under the user's standing word for this plan: the NRO of 765964fd (506 copies in place, the heap bit
search, docked 720), out/console_gpu2.toml (stack sampling, info log, `renut_gpu_profile = 10`, the counters, the
shader split, a frame diagnostic at 200 s, the same input script). The console was busy with another port's game
earlier (the first attempt's A failed and another session's game came up); this run waited until the Home menu showed
nothing running. Handheld clocks. The scripted walk died at ~4 minutes this time (the "Mission Failed" menu for the
rest; a press of A for "Restart Scene" did not take, the stick script moves the cursor).

- **Frame rate:** 30 fps in every gameplay window; the heavy stretch (130,000-200,000 draws per 10 s): GPU 18.5-28.1 ms,
  render thread 9.4-13.8 ms, 29.4-30.0 fps. As in run 3 (not an A/B: two runs).
- **The heap search, direct:** the allocating thread XT@82218D48 at 6.7-8.7 % of a core in run 3's mission, ~1 % in
  run 4 (2.8 % at most); BaseHeap::AllocRange is no longer among any thread's functions.
- **The CPU profile** (switch_hot_bulk.py, out/run4_hot_report.txt): the main thread's samples 80 % copies, 16 %
  generated (48 % generated in run 3); the audio workers 87-90 % copies.
- **The GPU, one gameplay frame** (frame_diag_20261205_170838.log, hardware timestamps, 24.6 ms): the game's draws
  at 1280x720 16.2 ms (one blended pixel shader, BC603519F2E4F09A, 5.4 ms in 15 draws: the game's own effect),
  colour resolves 3.3 ms (ten 1280x720 resolves, four of them as 320-pixel strips, the game's own), SMAA 1.57 ms
  (edges 1.15, weights 0.30, blend 0.12), the 256x256 pass 0.96 ms, depth resolves 0.78 ms, present 0.45 ms. The
  colour hand-over already takes one resolve a frame (301 a window not drawn). Nothing else exact stands out: the
  frame is the game's own drawing.

**Decision: SMAA off by default** (`banjo_renut_smaa_handheld` / `_docked = false` in the Switch defaults). The game's
targets are single-sampled (the 360 shows no anti-aliasing), so SMAA changes the picture; off is the 360's picture and
1.57 ms less GPU a frame, as the user asked for "not heavy". The game menu's SMAA rows turn it on. NRO rebuilt.

**Decision: no further GPU work for now.** With SMAA off the heaviest frame measured is ~26.5 ms of the 33.3 ms
budget at handheld clocks; the game holds its 30 fps cap. What remains is the game's own shading.

## The rc1 package (2026-12-05)

`..\builds\2026-12-05_1720_rc1` (tools/package_switch.ps1, rewritten from Katamari's for this game): the NRO of
commit 5fa4f7a6 (70.1 MB, md5 74fdfd6d055a24fbd8afdd53306b882e: 506 copies, the read-only fix, the heap search,
docked 720, SMAA off), kanelynch.toml (dist's renut_play.toml: diagnostics off), configs/ (renut.toml with the log, the
stack profiler and the GPU profile; renut_play.toml; renut_ab.toml with 30 s halves and target 1, a Vulkan-only key, as
the do-nothing control), kanelynch-nx.elf, source_5fa4f7a663ec.tgz, README.txt (dist/switch/README.txt: the SD layout,
update_root required, how to take a console profile), PACKAGE_NOTES.txt (what to test). No game data.

The NRO, kanelynch.toml and configs/ were put on the console's card (sdmc:/switch/kanelynch-nx; game_root and
update_root already there), replacing run 4's test toml (its input script would have pressed buttons in the user's
own play). rc1 differs from run 4's NRO only in two built-in keys (SMAA off): no console run of rc1 itself yet.

Not done: the web installer page (step 10's second half): it waits on step 8's media work (the installer's game.json
writers must match the PC tools), which needs switch-libopus, a download for the user's word.


## Media (the request's step 8, 2026-12-05)

**switch-libopus.** devkitPro's switch-libopus 1.3-2 installed with the user's word ("Yes, download it"):
`pacman -S switch-libopus` (dkp-libs), giving portlibs/switch/lib/libopus.a. The first NRO after it still said "this
build has no libopus" (Ryujinx emu_opcm1): sdk/src/filesystem/CMakeLists.txt decides REX_NO_OPUS at configure time,
so the build had to configure again (touch that file); emu_opcm2 on had the decoder.

**The census** (the disc's 5,592 MB; `game/`):

| Files | Size | What | Done |
|---|---|---|---|
| XBox2_{Def,Fre,Ger,Ita,Spa}.str ("IOISNDSTREAM") | 2,847 MB | streamed sounds: kinds 20 / 26 16-bit big-endian PCM (dialogue mono 16 / 32 kHz with a "LIP " chunk first, ambiences, the level music 2-4 stereo stems interleaved = 4-8 channels); kind 21 XMA (about 210 MB in Def, 45 MB a language) | PCM to Opus (`.opcm`); XMA kept |
| scenes/**/*.zip | 1,822 MB | the levels, deflate already (zlib-1 on a slice: 99.1-99.6 %) | kept |
| Movies/*.wmv | 768 MB | 15 ASF, WMV3 1280x720 29.97 fps, 4.9-7.3 Mbit/s, WMA 2 audio | kept (below) |
| scenes/**/*.WAV + .WHD | 386 + 19 MB | a scene's resident sounds; the WHD's records with flags 0x10000 lie in the WAV (248 MB, mono 16-bit big-endian); the localized _LS_ WAVs have none (kept) | PCM to Opus; WHD LZ4 (26 % on a slice) |
| default.xex, xexp, xml | 13 MB | | kept |

**The format.** `.opcm` (the base's opus_pcm.h). This port's SDK reads 4, 6 and 8 channels as stereo pairs
(sdk/src/filesystem/opus_pcm.cpp: one decoder a pair, the packet table packets x pairs entries, packet p of pair s at
p * pairs + s; the stream row unchanged, an old reader refuses such a stream). The writer is kanelynch-nx-installer's
lib/opcm.js with lib/ioi.js (the engine's tables; documented there), and its PC twin test/opcm_ioi_node.mjs: the same
writer with ffmpeg's libopus in place of WebCodecs, so the page and the PC tool write the same bytes from the same
packets (the work order: "the installer's game.json writers must match the PC tools byte for byte").

Decisions (the user: "optimized as much as possible because it will be running on switch"):
- bit rates: a stereo pair 96 kbit/s (Kameo's choice), mono 48, speech at 16 kHz 40;
- **CELT-only Opus** (application lowdelay). In application audio the encoder made hybrid (SILK + CELT) frames for
  the speech, and the Switch's libopus 1.3 decodes a newer encoder's hybrid frames a sample late and 4-6 dB from that
  encoder's own decode: emu_opcm2 matched the model at 3-13 dB on every hybrid sound and 73-105 dB on every CELT one.
  CELT-only costs 14 MB (907 -> 921 MB). Handoff 11 for the base and the other ports;
- a sound whose byte order reads unclear (noise-like ambiences, 463 in Def) is taken big-endian: 4,504 of the 4,513
  clear ones are; one that reads clearly little-endian stays as it is;
- each sound's rate given as the nearest standard one (the dialogue's 32,003-32,181 Hz as 32,000: the samples are the
  same; one resampling filter);
- byte ranges shared by two entries (the same sound under two names) are encoded once;
- the "LIP " chunk's bytes are kept: the PCM starts 32 bytes past 16 + L, on an even byte of the entry.

**Sizes** (decimal MB; test/opcm_ioi_node.mjs, every byte the .opcm keeps compared with the original):

| File | Before | After |
|---|---|---|
| XBox2_Def.str | 1,381.3 | 399.9 (2,119 sounds as Opus; 285.2 MB kept as it was: XMA, headers, LIP, padding) |
| XBox2_Fre / Ger / Ita / Spa.str | 351.1 / 375.2 / 371.9 / 367.6 | 95.3 / 98.3 / 100.9 / 100.9 |
| 143 scene WAVs (84 with no PCM record, kept) | 343.6 | 125.5 |
| all | 3,190.2 | 921.0 (-2,269 MB) |

The game folder goes from 5,592 to about 3,323 MB (the WHD LZ4 adds about 14 MB more; the movies, below, not done).
Encoding on this PC: 169 s for XBox2_Def.str, 70-74 s a language file, about 10 min in all (8 ffmpeg jobs).

**Checked in Ryujinx** (emu_opcm3: the Switch NRO with libopus 1.3, a test game folder of hard links with the
.opcm files in place of their originals (tools/make_test_game.py; the master copy untouched), opus_pcm_dump on;
the first mission for 7 minutes): what the game read compared with a model of the reader (test/opcm_model_check.mjs:
the same packets decoded by ffmpeg, the pre-skip dropped, resampled back by the same filter):
- XBox2_Def.str: 131 ranges, median 106.8 dB, worst 71.6 dB (the 4-channel music, 18.9 M samples read); 2-channel
  78.8 dB; 151 stored ranges read, every byte the original's;
- KaneAndLynch.WAV: 98 sounds, median 106.3, worst 59.1 dB; M01A_Main.WAV: 405 sounds, median 103.0, worst 48.8 dB;
  every stored byte the original's.
(tools/opcm_compare.py compares with the original instead: Opus is perceptual, 10-20 dB waveform SNR; lag 0.)

**Not measured: the decode cost on the console, and listening.** The console test needs the .opcm files on the card
with the originals moved aside (a plain NAME beside NAME.opcm wins); sys-autopilot (tools/autopilot.py) can upload
but not move or delete, and the request keeps deletions on the card to the user. Ryujinx's timing is not the
console's (the request). For the user: copy `..\game_opcm` (hard links; the game's data, never shared) over
game_root on the card, or let a 3.3 GB upload into a second folder (game_data_root) run (~35 min).

**The movies: not done.** The hook needs the game's XMedia WMV9 wrapper (as Culdcept's / Banjo's: decode, get output,
flush, destroy, GetData). The WMV9 decoder's FourCC checks are at sub_827FC450, sub_827FC798, sub_82809020 and
sub_828396E0 ('WMV1'-'WMV3', 'WMVA', 'WMVP', 'WMVR'); the wrapper is not identified yet (no Culdcept or Banjo
generated code on this PC to match against). On the Switch the H.265 needs nxvideo, which needs devkitPro's
switch-ffmpeg (with nvtegra): not installed, a download for the user's word. Estimate at the doc's 35 % of the video
bitrate: 768 -> about 290 MB.

**Packing.** Only the WHDs pack (game.json lz4: scenes/*.whd); the zips, movies and xex are compressed already.

**Console, 2026-12-05.** The user copied the 64 .opcm files (out/opcm_card) onto the card and took the originals off (M01FAA_Main.WAV and M02FAA_Main.WAV stayed: those two levels keep their PCM). First try: the voices were silent, because the card still had the rc1 NRO, built before libopus (it holds "has no libopus"), which reads every Opus stream as silence. After uploading the libopus build (app/out/switch/renut.nro, 73,578,693 bytes, sha256 4d72c53f...), the user: "yes it works now". The decode cost on the console is still not measured. A release package with Opus must be built from a libopus build, never from rc1.

**Console decode cost (console_opcm1, 2026-12-05 19:42-19:50; out/console_runs/console_opcm1).** The NRO with a new opus_pcm_log line every 10 s over all .opcm reads (a handle the game keeps open never prints its own); the card toml with log_level info and opus_pcm_log (restored after). Menu, Chapter 1 load, its opening cutscene, about 1.5 min of gameplay with gunfire. Over the 213 s from the cutscene on (20 windows): 418 KB/s of PCM made (the 4-channel music and the ambiences, dialogue), 76.9 ms a second in the reads (7.7 % of one core): Opus decode 28.7 ms, resampling 40.7 ms, the rest 7.5 ms; the 10 s windows 6.2-11.2 %; the longest read 115.6 ms. The level load: 9.98 MB made in 3.4 s (the longest read 1.04 s, inside the loading screen). The reads run on the game's streaming thread, not the render one: 29.2-30.0 fps in every window, as before. No [opcm] error.
Possible saving: the resampler is more than half of it; its 4-8 channel path is the generic loop (per tap, per channel); a 4-channel path shaped like the stereo one should take most of the 40 ms a second off.

**The resampler made per channel count (console_opcm2, 2026-12-05 20:00-20:07).** ResampleFrames<CH> (1, 2, 4, 6, 8): the channel count known to the compiler (the 4-channel music had the generic loop) and two output frames side by side; the same products added in the same order, so the samples are the same: a PC test of the old loop against the new (5 ratios incl. 147/320, 1-8 channels, the edges; -O0, -O2, -O3 -ffp-contract=fast) gave 2,197,516 samples, none different. The same route on the console (menu, Chapter 1, its cutscene, gameplay), the same toml; from the cutscene on:

| | console_opcm1 (before) | console_opcm2 (after) |
|---|---|---|
| PCM made | 418 KB/s | 411 KB/s |
| in the reads, a second | 76.9 ms (7.7 % of a core) | 56.1 ms (5.6 %) |
| decode | 28.7 ms | 29.4 ms |
| resample | 40.7 ms (99.8 ms a MB) | 19.8 ms (49.2 ms a MB) |
| longest read in play | 115.6 ms | 81.8 ms |
| the level load (9.98 MB) | 3,381 ms, longest read 1,040 ms | 2,536 ms, longest read 779 ms |

Two runs of two builds (the change is in the code timed, and ms a MB of PCM is the figure compared); 30 fps held in both. Left: Opus decode itself (libopus 1.3, 29 ms a second).

## The busy fight: what limits it (console_busy1, 2026-12-05 20:19-20:22, the user playing)

The user's video (20:12) showed 14-25 fps in Chapter 1's junkyard fight after the helicopter, the overlay's busiest core at 90-100 % and the GPU at 35-60 % (CPU 1020 MHz, GPU 460.8 MHz). A profile of the same fight (out/console_prof_busy.toml: stack sampling, info log; the card toml restored after; the NRO of 28ca6d95):
- 10 s windows of 23.6-26.4 fps with 290,000-400,000 draws (1,100-1,700 a frame); render thread 22-30 ms a frame, GPU 16-24 ms; 1 % lows 10-16 fps. Not the GPU.
- The worst window (22 fps, CPU total 293 % of 400): Main XThread 80 %, the game's draw-submission thread XT@821E0F18 64 %, renut render 65 % (core 1), four XT@8218D210 workers 7 % each, XT@82321AD0 12 %, the audio library's XT@825AEFF8 / XT@825AF0C0 10 + 9 %, XT@82218968 6 %: cores 0-2 (every game thread's mask 0x7) about 280 % of 300 %; core 3 (the system's; renut stage and the audio output) 49 % idle.
- During the hitches (frames over 45 ms): Main XThread 83 % busy, the render thread 59 %, XT@821E0F18 61 %; no wait on Swap's frames-ahead limit: the game thread itself is the limit.
- Main XThread in the fight: 57 % machine copies, 39 % generated code (new functions this fight runs; 16 % in run 4's first minutes), 5 % host; flat (sub_8293BD98 6.8 %, sub_82303D00 4.7 %, then 3 % and less).
- renut render: FastDrawLocked 17 %, WholeGeometryTry 7.6 %, PushFloatConstants 7.5 %, FillTextures 6.5 %, PagesClean 4.9 % (about 18 us a draw).
Levers, all without a picture change: the copies from this profile (the generated 39 %); the idle half of core 3 for the audio threads (guest_thread_entry_cores) and the main thread above the workers' priority (switch_thread_priorities); the CPU clock (the user's sys-clk / Horizon OC: 1020 -> 1785 MHz); the render thread's per-draw cost (the base's code).

**Correction and decision (same day).** switch_hot_bulk.py (which tells in-place copies from generated code; a plain name count does not) over the whole of console_busy1: Main XThread 77.5 % copies, 17.7 % generated, 4.8 % host (not 57 / 39). The generated rest is spread thin (the largest 0.5 %); --min-samples 3 --merge would add 15 functions, 1.9 % of the main thread: no measurable gain for a codegen, a PC verify and a build. **Not done** (the list change reverted). The thread layout is tested first: out/console_prof_busy2.toml = console_prof_busy plus guest_thread_entry_cores "825AEFF8=0x8,825AF0C0=0x8,82321AD0=0xF" and switch_thread_priorities "Main XThread=0x3A"; the same NRO as console_busy1 (28ca6d95).

**The thread layout, measured (console_busy2, 20:29-20:35, the user playing the same fight; the same NRO).** It took: the audio threads and XT@82321AD0 on core 3 (core 3 idle 47 % -> 23 % median), the main thread at 0x3A. The busy windows (200,000 draws or more): busy1 9 windows 27.2 fps, 1,065 draws a frame, 1 % lows median 16.2; busy2 15 windows 26.5 fps, 1,038 draws a frame, 1 % lows median 15.0. **No gain** (two runs of a played fight: within the noise, if anything worse). The main thread took more CPU a frame (72 % -> 86 % busy, 26.6 -> 32.6 ms a frame): it does not only compute, it also waits by polling, and the freed core time went to that. The chain is the main thread -> the draw thread XT@821E0F18 (66-74 %, a third of it renut's capture: CaptureDelta, QueueDraw, SetTexture, SetStreamSource) -> renut render (57-64 %, about 20 us a draw). **Not adopted**: nothing changed in the defaults; the card has the user's toml again. Audio: 2 silent gaps in each run, the same.
What is left at 1020 MHz: the renderer's CPU cost a draw on two threads (the base's code: a handoff), hand natives for the main thread's top copies (6.8 % and 4.7 %), and the CPU clock (the user's Horizon OC).

## Three other ports read for their CPU work (2026-12-05, the user's request)

rr6-nx, wwe2k14-nx and ds2-nx (public GitHub repositories; shallow clones read only, in the session's scratch folder, nothing built or run; three readers, one a port). All three come from the same family (sa2-nx / the ultimate base, the Renut capture-and-replay renderer).
- **Already here:** rr6-nx's renderer and SDK work went up to the base (ports 44-50, 251-254) and is on in this port (lock-free records, the inline clock, NEON compares, the command stage on core 3, the warm helper, the record worker, the capture batches, snapshot deltas narrow, static linear textures, occlusion queries, FPCR one mode, copies in place).
- **Not here, the biggest:** PGO + LTO. BANJO_SWITCH_LTO is OFF in tools/build_switch.bat's build and there is no pgo-inplace/ profile. Measured elsewhere at stock clocks where the CPU limits: ds2-nx +11-12 % fps (24.4 -> 27.1, 18.8 -> 21.0), +19-32 % with its codegen round; sa2-nx about 15 % from PGO; sasrt-nx game thread -4.1 %, SDK objects -0.7 % process / -1.9 % render thread. Exact (compiler work, -ffp-contract=off at the link). Needs: an instrumented NRO (about 15 fps) played 20-30 minutes on the console (the fight included), the .gcda merged (tools/pgo_merge.py), the in-place form's profile in pgo-inplace/, build folders without spaces (GCC's LTO makefile), a clean use build; the copies' file needs -fno-math-errno -fomit-frame-pointer to inline with the game code (wwe2k14-nx). The request keeps PGO + LTO to the user's word (step 9).
- **Smaller, to check after:** wwe2k14-nx's latching of per-draw cvar statics (guard loads in PushSharedConstants: 38 of 48 samples), its swap_wait_late (the Swap waits only until the previous frame read its guest data), its run_early / run_emit / draw_merge render-thread shortcuts (verify-gated, no published gain); ds2-nx's kernel_critsec_spin 64 (-36 % critical-section waits; 0 here) and its critical-section inlining; hand natives for store-forwarding stalls (rr6-nx, a method).

**PulseEvent as on the 360 (console_busy3, 21:0x, the same NRO and fight, the user playing).** The fight's hitch stacks (console_busy1) had 16.3 % of the main thread in NtPulseEvent: the base's old pulse is Set, MaybeYield, Sleep(10 us), Reset (9.7 % yielding, 5.7 % asleep), about 200 pulses a second. thread_event_pulse_exact (port 404, off by default; step 7 had left it off on the census alone): Ryujinx emu_pulse1 420 s into the mission, the usual 3 ResolvePath errors only; console_busy3: NtPulseEvent 16.3 % -> 1.1 % of the main thread, but its waits in NtWaitForSingleObjectEx 10.3 % -> 13.8 % (XObject::Wait 10.4 -> 20.4 %); 11 busy windows 27.0 fps (busy1 27.2, busy2 26.5), 1 % lows median 13.7; audio 2 gaps as before; nothing stuck. So the pulse's time was waiting in disguise: the main thread waits on the thread it pulses, and the limit is the draw chain (the game's draw thread XT@821E0F18 and renut render). **Adopted** in app/kanelynch_switch_defaults.toml: the 360's semantics, no sleep, no lost wake-up (the old pulse can lose one: port 404). Next: PGO + LTO (the renderer and the capture are in its profile), the user's choice of order ("Small fixes, then PGO").


## PGO + LTO (the request's step 9, 2026-12-05/06; the user: "Small fixes, then PGO")

**Training.** The instrumented NRO (`-DBANJO_PGO=generate -DBANJO_SWITCH_LTO=ON`, the copies in place, the defaults with
thread_event_pulse_exact; build folder E:\klpgo\gen1 and profile folder E:/klpgo/pgo-inplace, both without spaces:
GCC's parallel LTO link writes the build folder unquoted into a makefile, and this repository's path has one; about 30
min to build, 108.8 MB). The user played one session on the console, the junkyard fight included, with the normal card
toml; it wrote pgo/banjo_pgo_1.stream (8.9 MB). sys-autopilot's read_file returns text only (bytes that are not UTF-8
come back as '?'), so the user copied the stream to the PC (sha256 51d6c2ec... matched the card's). tools/pgo_merge.py
with --gen-build: 595 .gcda files (pgo-inplace/, kept in the repository; 9.8 MB). The optimised build
(`-DBANJO_PGO=use -DBANJO_SWITCH_LTO=ON`, E:\klpgo\use1, the game shaders still inside for the A/B): 79.7 MB (the
everyday NRO 73.6 MB); no profile mismatch in its log (4 LTO notes on two Vulkan header copies' enums, not the profile).

**The fight (console_pgo1, 2026-12-06 00:0x, the user playing the same junkyard fight; the toml of console_busy3, so
the NRO is the only difference).** Busy windows = 10 s windows of 200,000 draws or more (out/console_runs, one parser
over all four runs):

| Run | NRO | busy windows | fps | draws a frame | render thread ms a frame | GPU ms a frame | 1 % low median | slowest window |
|---|---|---|---|---|---|---|---|---|
| busy1 | everyday (28ca6d95) | 9 | 27.21 | 1,065 | 22.0 | 20.2 | 16.3 | 23.6 |
| busy2 | same, thread layout | 15 | 26.45 | 1,038 | 22.9 | 21.7 | 15.2 | 22.2 |
| busy3 | same, exact PulseEvent | 11 | 26.96 | 1,053 | 22.2 | 20.2 | 14.7 | 23.9 |
| **pgo1** | **PGO + LTO** | 18 | **28.35** | 1,100 | **15.4** | 22.0 | **18.7** | **26.1** |

The render thread's time a frame fell by 31 % (22.2 -> 15.4 ms) with more draws a frame; fps +5 % against busy3, the
1 % lows +27 %, the slowest window 23.9 -> 26.1 fps. Core 3 idle 41-43 % (busy3 46-49 %). Errors as before (the 3
ResolvePath lines), no audio gap in the log, nothing stuck. Exact: compiler work only, -ffp-contract=off at the link,
-fno-math-errno as before. (The 1 % low medians here come from this parser; the earlier sections' 16.2 / 13.7 paired
the windows slightly differently.) The instrumented session's exit wrote rex_crash.log "exit() outside an orderly
shutdown" at HOME, X, A (the instrumented NRO's last dump; the optimised NRO's run wrote none).

**Adopted.** The release is built with this profile: `set BUILD_DIR=E:\klpgo\rel1` and tools\build_switch_release.bat
(it now takes BUILD_DIR and CMAKE_EXTRA from the environment; add `-DBANJO_PGO_DIR_IN_PLACE=E:/klpgo/pgo-inplace`, a
copy of pgo-inplace/ without a space, if the path with the space gives trouble). Train again after a change to the draw
path or the copies (docs/building.md).


## The rc2 package (2026-12-06)

`..\builds\2026-12-06_0016_rc2` (tools/package_switch.ps1 -Name rc2 -Build E:\klpgo\use1; -Build may now be an absolute
folder): the PGO + LTO NRO measured in console_pgo1, byte for byte (79,743,173 bytes, sha256 dcea0f71...,
md5 f15aa3c79d68ac1657fb51789966b8a0), its ELF, kanelynch.toml (dist's renut_play.toml, the same as the user's card
toml), configs/, source_5f010c77a826.tgz, README.txt, PACKAGE_NOTES.txt (what is new since rc1, what to test). No game
data (the source archive's only .wav files are FFmpeg's and SDL's own test samples).

Decision: the game shaders stay inside the NRO, as in rc1 and the measured NRO (BANJO_RENUT_RELEASE_SHADERS OFF). The
release-shaders form needs deko3d_glsl.bin made from the player's files (tools/make_release.py, the installer page,
not done) and would be a build never run on the console. The NRO is already on the card (since console_pgo1), with the
user's own toml.


## Dynamic resolution: fnxf_xiii-2's, read (2026-12-06, the user's question)

**Where the fight's time goes after PGO (console_pgo1, per 10 s window).** Most busy windows have the GPU at 14-23 ms a
frame (the 33.3 ms budget) and still drop below 30 fps (26.35 fps at 18.65 ms): the CPU (the game's main and draw
threads). Two windows at the fight's peak had the GPU at 31.6 / 31.8 ms mean, 99th percentile 37.6 / 38.9 ms, at
26.7 / 26.1 fps: there the GPU limits. Before PGO the render thread (22 ms a frame) hid this.

**What fnxf_xiii-2 does** (github.com/recomp-nx/fnxf_xiii-2 1.0.1, commit 8e45b27, read only;
app/src/renut_engine/gpu/render/dynamic_resolution.{h,cpp}, 548 lines, from xc1fsr's): the scene's targets keep their
full size; each frame only a fraction of them is drawn from the top-left corner, in steps of 18 lines down to
fnxf_xiii_2_drs_min (50-100 %); viewports, scissors, clears and resolves are scaled by it (46 places in draw.cpp), and
what is resolved from such a target goes into a texture of the drawn size (fnxf_xiii_2_drs_sized, one kept a level),
so the game's shaders need no change. The level follows the GPU's frame time (backend/video.cpp CollectGpuTime) with a
20 % margin: down at once when over, up after 500 ms when the predicted time fits, 3 s of memory of the loads seen.
Only frames of 3D gameplay (4 or more depth-written geometry draws in the frame before) lower it; menus, loading and
movies stay full. It lives in their renderer's fork (RenderScale::drs, the descriptor index's level bits 20-25, the
upscalers' shaders), about a month of their work (2026-11-07 to 12-02), and in FF XIII-2 it lowers from resolutions
above the 360's (900p / 1080p scenes) as much as below.

**What this port has already.** The base's internal resolution (banjo_renut_render_height_handheld / _docked, 360-1080
in steps of 9 lines; banjo-nx's): the 3D image drawn at that height, scaled to the display after the game's final
composite (banjo_renut_smaa_after_ps, set for Kane & Lynch: 67B9D86E2FA2A83F), the HUD drawn over at full size; from
the next frame. Shadow maps and the post-processing buffers keep the console's sizes. Not exact (off by default: 720).

**Judgement.** Dynamic resolution can only help the GPU-bound moments (2 of the 18 busy windows here) and docked mode,
not the CPU-bound drops (most of them). And Kane & Lynch draws about 1,100 draws a frame: if the GPU's time at the peak
is mostly per-draw and per-vertex work rather than pixels, a lower resolution saves little. So first one console test,
no code: the fight with banjo_renut_render_height_handheld = 576 (1024x576, 64 % of the pixels), GPU ms a frame in the
peak windows against console_pgo1. If the peak's GPU time falls well under 33 ms, port the controller (fnxf_xiii-2's
policy, driving the base's internal height, which already changes from the next frame, or their sized-target scheme
if re-making the targets at each change costs too much); off by default, an option in the game menu. If it falls
little, the GPU's peak is not pixels and dynamic resolution is not worth it here.


**The fixed 576 test (console_res576, 2026-12-06 00:26-00:30, the user playing the same fight; the PGO NRO; the pgo1
toml plus banjo_renut_render_height_handheld = 576; the log: "Internal heights: handheld 1024x576").** Busy windows
(200,000 draws or more), against console_pgo1:

| Run | busy windows | fps | draws a frame | render thread ms | GPU ms mean | GPU ms per 1,000 draws | heaviest window's GPU mean / 99th | 1 % low median | slowest window |
|---|---|---|---|---|---|---|---|---|---|
| pgo1 (720) | 18 | 28.35 | 1,100 | 15.4 | 22.0 | 20.7 | 31.8 / 38.9 | 18.7 | 26.1 |
| res576 | 18 | 28.81 | 1,107 | 14.8 | 16.8 | 16.1 | 22.6 / 29.9 | 18.0 | 24.6 |

64 % of the pixels took the GPU's time down 22-24 % (so about two thirds of it scales with pixels) and the heaviest
windows from 31-32 ms to 21-23 ms: no window GPU-bound any more. But fps only +1.6 %, the 1 % lows the same, and the
slowest window (24.6 fps at GPU 21.3 ms) was CPU-bound: the fight's drops are mostly the CPU, as console_pgo1 said.

**Found on the way: the base has dynamic resolution already** (graphics_options.cpp, Nuts&Bolts' of 2026-10-28,
rr6-nx's per-mode switches): banjo_renut_dynamic_resolution_handheld (off by default; the game menu's row, from the
next frame) between banjo_renut_dynamic_handheld_low / _high (540-720 lines, steps of 36), by the GPU's time a frame
against banjo_renut_dynamic_gpu_ms (34.5 ms, a moving average). No port of fnxf_xiii-2's is needed. Note: at 34.5 ms
it would not have acted in console_pgo1 at all (the heaviest windows' mean 31.6-31.8 ms, their slow frames 38-39);
for this 30 fps game a threshold near 28 ms would act at the peaks.

**Decision.** Pixel-identical stays the default: dynamic resolution off in handheld (and docked, as before). It is an
option the player can turn on in the game menu (A+B+X+Y+L+R); it helps the GPU-bound peaks (2 of 18 windows), not the
CPU-bound drops. The remaining lever for the drops is the CPU: the game's main and draw threads.


## The web installer page (the request's step 10, second half; 2026-12-06)

kanelynch-nx-installer (commit c70a397, not pushed): release 1.0.0-rc2 (tools/make_release.py: the rc2 NRO,
kanelynch.toml = dist's renut_play.toml, manifest.json with the game's 394 files and the title update's default.xexp
SHA-256 3b240b00... and its 2 other files).

Decisions:
- `"shaders": false`: the page makes no shaders; the NRO carries them (the measured rc2 NRO). The release-shaders
  form (deko3d_glsl.bin from the player's files) would need the shader records of the game's files and a build never
  run on the console; a later round if the NRO's size matters.
- `achievements/.*` skipped: the PC build had written achievements/names.toml (port 553) into the game folder, and the
  manifest would have asked every player's disc for it.
- The icon: a plain text icon (the port has none; the cover art on the user's Home menu is their forwarder's), not the
  game's art on a public page.
- The page's texts follow game.json: no shader text, the re-encode note about the sound only.

Checked: test/full_node.mjs on the disc image (Kane & Lynch - Dead Men (World) (En,Fr,De,Es,It).iso), the title update
package (TU_19K61V0...) and the DLC package, --opus (ffmpeg's libopus): a 4.12 GB zip in 632 s; test/check_zip.py OK
(400 entries, CRCs, the release files, the title update's 3 files, game_root's 394 files, the 64 .opcm: every byte
outside the samples the original's; 3,042 -> 878 MB). Found and fixed on the way: the Node path's encoder made hybrid
Opus frames (the page's WebCodecs path is CELT only), so the first zip's 64 .opcm all differed from the card's; after
the fix all 64 are byte for byte the files the console played ("yes it works now"). check_zip.py read 4-8 channel
streams wrongly (fixed). Handoff 11 section 4. The page loads in Chromium with no console error. Not run: the page's
own build in a browser (WebCodecs) end to end.


## Pixel comparison, native renderer against the emulated GPU (the request's step 4 remainder; 2026-12-06)

RenderDoc captures need the same frame on both sides, and the two renderers never reach the same gameplay frame (the
game's timing differs). So the comparison is made where the picture holds still: the title screen ("PRESS BUTTON"),
reached with no input. The same PC build (app/out/pc/renut.exe of 2026-12-05 16:09), tools/run_pc.ps1 -Visible -Every 5,
75 s each: `px_emu2` (`--banjo_renderer=emulated --gpu_plugin=xenos`; `--gpu_plugin` alone, px_emu1, still runs Renut)
and `px_nat1` (Renut, SMAA off: the earlier native runs' captures had SMAA on and do not count). The title spans 25-55 s
(the attract movie after). The title's background animates (scratches, the faces' light), so only the pixels that stay
the same in each run's five captures at 30-50 s are compared: 94,420 of 921,600.

| Difference (largest channel, 0-255) | pixels | share |
|---|---|---|
| 0 | 10,900 | 11.5 % |
| 1-4 | 80,645 | 85.4 % |
| 5-16 | 2,825 | 3.0 % |
| more than 16 | 50 | 0.05 % |

Renut is on average 0.5 / 1.1 / 0.9 levels brighter (R / G / B) over those pixels: a small even offset over the text and
the background alike (the 8x difference image of "PRESS BUTTON": the glyphs' inside 1-4 levels, no edge, no shift, no
missing element), the kind a gamma ramp's or a format's precision gives; nothing visible. So the two renderers are
**not pixel-identical, but within a few levels** on this frame. Which side is the console's is not known here (the
emulated GPU is an emulator too); the RenderDoc per-draw comparison stays undone for gameplay (no common frame). The
earlier visual check of gameplay (renut5's 135 s against coro5's, the game's blur included) stands. The Switch's
deko3d renderer is not in this comparison (it was checked against Ryujinx's picture, step 4).

## Movies (2026-12-06; the work order's step 8)

The game's Movies\*.wmv (15 files, 733 MB: ASF, WMV3 Main profile 1280x720 at 29.97 fps, no B pictures) are played by
Microsoft's XMedia WMV9 wrapper, the same one culdcept-nx found in Culdcept Saga, with the same layout. Its entry points
in Kane & Lynch (reached only through the interface filler sub_827FC798's table, no direct callers): +4 destroy
sub_827FC118, +8 decode sub_827FC1C8, +12 get output sub_827FC228, +16 flush sub_827FC0C0, +40 GetData sub_827FBE00, the
status to an HRESULT sub_827FBD28; V = C+32 (+0 the stream node's payload fetch, sub_827CD4C8 in the runs, +4 the node,
+32 / +36 the size, +68 the decoder, +72 the pts, +84 / +88 the sequence header, +108 the frame's I420 size).

`app/src/cpu/kanelynch_wmv_ffmpeg.cpp` is culdcept-nx's culdcept_wmv_ffmpeg.cpp at these addresses (credit culdcept-nx,
and through it sasrt-nx and tw2de_nx). One change: mode 2 (the game's decoder and FFmpeg, compared) takes the frame's
bytes from GetData as the game's decoder takes them (512 bytes a call, each from where the last stopped), not from the
node's fetch (a function pointer here).

| Key | Default | What |
|---|---|---|
| `kanelynch_wmv_ffmpeg` | 1 | 0 the game's decoder; 1 FFmpeg (WMV3) / nxvideo (H.265) on the host; 2 both, compared |
| `kanelynch_movie_nvdec` | 1 | 0 H.265 in software; 1 H.265 on NVDEC; 2 WMV3 on NVDEC too |
| `kanelynch_movie_decode_priority` | 0x2C | the thread's priority while it waits for NVDEC |
| `kanelynch_movie_max_clock`, `_vic_copy`, `_verify`, `_verify_dump` | true, true, false, "" | as Culdcept's |

Results:
- **PC, mode 2 (pc_runs/mov_m2b): FFmpeg's WMV3 is bit-identical to the game's decoder**: 80 frames compared over two
  movies (the title screen's and the first attract), 0 samples differ in Y, U and V; 1,641 of 1,641 frames decoded.
  So mode 1 is on by default (the picture is the same; the work leaves the guest's decoder).
- PC, mode 1 (mov_m1): 1.7-2.4 ms a frame decoding, 0.12 ms copying.
- Ryujinx, an H.265 Attract01 (the title screen's movie) in software (kanelynch_movie_nvdec 0; Ryujinx has no H.265 on
  NVDEC): emu_hevc1 (made by tools/hevc_movie.py, culdcept-nx's, with NVENC) and emu_hevc3 (made by the installer's
  page in the browser, test/movie_browser.html): 1,641 of 1,641 frames, the picture right; the WMV3 movie after it by
  FFmpeg (13-15 ms a frame under emulation).
- The installer's re-encode (Chrome, the RTX 3050's encoder): Attract01 34.7 to 12.9 MB in 7 s; test/movie_check.mjs OK
  (the same stream layout and sequence header, 322 audio objects the same, PSNR Y 43.1 dB average, 37.2 minimum).
- The console (NVDEC) is not tested yet: it needs the user (a card with the H.265 movies).

Decisions (made without asking, under "work uninterrupted"):
- `kanelynch_wmv_ffmpeg` 1 by default: bit-identical to the game's decoder, so allowed by the pixel-identical rule.
- The installer's "movies" option is ticked by default, as the template's audio option is (the page says it is lossy and
  how to keep the originals); fraction 0.35 and a keyframe every 120 frames, as Culdcept's. Unticked, the WMV files are
  kept and decoded by FFmpeg on the CPU.
- tools/hevc_movie.py (culdcept-nx's, unchanged) is kept for test movies.

Seen once in Ryujinx (emu_hevc2, 2026-12-06), before any movie: an abort at boot, an invalid indirect call from
sub_821652F8 (a virtual call in a game thread's loop, guest LR 0x82165598). The same NRO ran the title screen in the
runs before and after it; not seen on the console or the PC. Recorded, not chased.

## rc3 (2026-12-06): the movies

`..\builds\2026-12-06_0154_rc3`: the PGO + LTO NRO (E:\klpgo\use1, the same profile as rc2: the hook is new code, so
it has no counts; the game code's profile still applies, no mismatch warnings) with the movie hook and nxvideo; 82.3 MB
(rc2 + 2.5 MB). Ryujinx (emu_hevc_rel): the H.265 title movie, 791 frames in 30 s, no fault. The installer's release
is now this NRO (1.0.0-rc3, sha256 a9c212de...). The console: not run yet (the user).

Console (2026-12-06, the user, rc3 with the 15 H.265 movies of builds/2026-12-06_0154_rc3/H265_MOVIES): "i tested it and
the movies is normal". The movies' step is done; NVDEC's time a frame was not logged (renut.toml not used).

## Docked clocks and the police car's explosion (2026-12-06, the user's video)

The user tried Reverse-NX's fake docked with the GPU at 768 MHz (rc3): "performanya sepertinya kurang lebih sama aja".
Their 20 s video of the junkyard (Status Monitor overlay): 30 fps until the police car comes through the wall and
explodes, then ~2-3 s at 19.6, 12.3, 9.9, 11.8, 23.3 fps. In those seconds the GPU is 10-14 % busy at 768 MHz and the
RAM load falls (26 to 15 %), while one CPU core is at 94-100 % (the other shown 33-58 %), CPU 1020 MHz. So the drop is
one game thread's CPU work (the GPU waits for it), and docked mode cannot help: the Switch's CPU runs at 1020 MHz docked
or not. Next: out/console_prof_spike.toml (the 2 ms sampler, a report for each frame over 70 ms) on this scene, to see
what that thread does in the explosion (debris, physics, particles, or loading).

Profile of the explosion (console_spike1, 2026-12-06, rc3, the user played the junkyard to the police car and on;
out/console_prof_spike.toml). banjo_slow_frame_profile_ms gave nothing: its frame marker is Banjo's (0 frames seen in
this game). rex_profile.log's hitch sections did: two windows of ~2.3 s over 45 ms (46 and 36 frames); in them the main
thread's samples spread over ~25 different game functions, one or two samples each (no single culprit; too few samples
to rank). The 2 ms sampler's last 30 s (the fight after the explosion), real work (system calls taken off):
- Main XThread: 94 % running, ~89 % in game code, flat: sub_8293BD98 5.2 %, sub_82303D00 3.2 %, sub_821A6AC8 3.0 %,
  sub_8224AFD8 2.5 %, then 1-2 % each (the menus' windows: 9-17 %).
- XT@821E0F18 (the draw thread): 85 %, sub_826A55F0 15.9 %, sub_821C3D60 14.3 %.
- XT@825AEFF8: ~28 % of game code (sub_825AE080 8.3 %).
- renut render / stage / TimerQueue show ~100 % "running" but are almost all in their wait calls (not CPU).
So in the fight the game's main thread is nearly saturated on its own at 1020 MHz; the explosion's extra work (debris,
effects) has no room and the frame stretches to 80-100 ms. No one function to fix; the levers are a faster CPU clock
(sys-clk 1785 MHz, the user's choice), or many small gains across the main thread's top 20 (sub_8293BD98's hand native
first, 5 %), then a PGO retrain with the fight and the explosion in the training run.

## 810 machine copies from the fight's profiles (2026-12-06)

The user: optimise the code further for stock clocks ("bisa jalan lancar di stock clock itu lebih baik"; at CPU 1785 MHz
the explosion drops only to ~20 fps). console_spike1's 2 ms sampler: in the fight, 17 % of the main thread's work was
still generated code, over ~1,450 functions (top 40: 6.4 %, top 200: 11.4 %); the copies 81 %, waits 12 %, host 2 %.
- **List:** `tools/switch_hot_bulk.py` over console_spike1 (rc3's ELF), console_pgo1 and console_docked1 (rc2's ELF),
  `--min-samples 2 --merge`: 305 new functions (left out: 130 small, 30 time base, 28 tiny leaves, 7 named in app/SDK
  sources, a few MMIO / unimplemented).
- **Made:** a fresh codegen and one post_codegen (out/codegen_bulk5.log, out/post_codegen_bulk5.log): 811 copies.
- **PC verify** (`verify_bulk5`, 420 s, the guard on every call): **800 of 811 reached, 157,480,354 calls compared,
  1 difference**: sub_82148860 stores a NaN whose sign differs (copy 0x7F, original 0xFF), 3 passes in a row, the
  same as sub_82148A28: kept out ("# out:" line). Sound in all 41 windows.
- Then a fresh codegen and one post_codegen again (bulk6): **810 copies**. This also redoes the movie hooks' tree
  properly (they had only had direct_calls.py --redo, against the rule of handoff 6).
- Next: the PGO training build (E:\klpgo\gen1), the user's training session through the fight and the explosion,
  then the use build and a console comparison with console_spike1.

## 2026-12-06: PGO retrain with the fight and the explosion (pgo2)

- Training: two sessions of the instrumented bulk6 build (E:\klpgo\gen1, 810 copies), banjo_pgo_2 and banjo_pgo_3.stream, merged with --all into E:\klpgo\pgo-inplace (596 .gcda, summary runs = 2) and copied to pgo-inplace/ in the repo (the rc3 profile is in E:\klpgo\pgo-inplace_rc3). The use build (E:\klpgo\use1, 83,753,157 bytes, sha256 d0aeea0c...) has no profile mismatch (the four "mismatching definition" lines are LTO notes on the Vulkan headers). Ryujinx emu_use6: title screen, no crash. Kept in builds/2026-12-06_1400_pgo2 (NRO and ELF).
- Console run console_use6 (handheld, CPU 1020 MHz, GPU 460.8 MHz, the profiler toml; the user's toml restored after, sha256 checked): the explosion still drops to about 10 fps (the user). The worst 10 s window: 71 frames over 45 ms, 4191 ms in total, 25.1 fps on average.
- During those hitches the main thread is 82 % in game code spread over hundreds of functions, about 12 % waiting (the semaphore in sub_828B6460, waits in sub_8218D850), 1 % making coroutine fibers. The 30 s reports have the same flat profile as console_spike1 (sub_8293BD98 5 %, sub_82303D00 3 %, sub_821A6AC8 3-4 %).
- Conclusion: the explosion is the game's own work on one core; it scales with the CPU clock (the user: 1785 MHz gives about 20 fps, twice 1020 MHz). 30 fps at 1020 MHz would need the game code about 3x faster; machine copies and PGO give a few percent, which this scene does not show. No single function is worth a hand native (the largest is 5 %).
- Seen in passing, not done: each Glacier coroutine gets a new 2 MB host stack that is zero-filled (std::vector resize in Fiber::Create, sdk/src/core/fiber_switch.cpp), about 17 per second, more in fights; a pool of stacks would remove that work (about 1 % of the main thread in the hitches).

- rc4 packaged (builds/2026-12-06_1404_rc4, the pgo2 NRO, sha256 d0aeea0c...; source_0bc21571fe41.tgz), at the user's word ("Jadikan rc4 saja"); the installer's release 1.0.0-rc4 (commit 4bef7d9). rc4 is on the card.

## 2026-12-06: the DLC on the PC (dlc_menu1-7)

- app/out/pc/dlc holds a hard link to The Dope Bag's package. It is installed and read in place, and the game opens ContentPack000. Its probe for every Fragile Alliance map fails only for the maps that are not in the package (M01-M06 FA, DL01/03/06/08/09/10): DL02/04/05/07 resolve.
- The maps are Fragile Alliance only (multiplayer), and the menus work: Multiplayer, the first-game rules, the Fragile Alliance menu, then Ranked Match / Player Match / System Link.
  - Ranked Match does nothing (no Xbox Live).
  - System Link without sockets: "Network cable disconnected", then the game goes back to the title screen.
  - With net_offline_sockets = true, the System Link menu opens (Quick Match, Custom Match, Host a Match), and Host a Match shows the scenario picker (Hot Coffee, Hertzer & Sons, the bank, A Walk in the Park, ...).
- Quick Match, and Host a Match's Accept, stop the game thread (no 10 s reports after them) right after the first offline socket calls: getsockname and WSAGetOverlappedResult are stubs (sdk/src/kernel/xam/xam_net.cpp). WSARecvFrom returns -1 and ignores its overlapped.
- Next, if wanted: make a solo System Link host work on offline sockets, which is the only way into a DLC map. It is not known yet whether the game starts a match with one player.

## Solo Fragile Alliance and the DLC maps (2026-12-06)

- The Dope Bag's maps (DL02/04/05/07) are Fragile Alliance only, and with no Xbox Live the only way in is a System Link match. To play one alone, set both:
  - net_offline_sockets = true (System Link on loopback sockets; without it "Network cable disconnected");
  - kanelynch_fa_solo = true (app/src/kanelynch_fa_solo.cpp).
- Then Multiplayer, Fragile Alliance, System Link, Host a Match: choose the scenario (the DLC's after the base game's; "The Dope Bag" is a random one of its four), set Number of players to 1, Accept, Ready.
- Why a hook: the PC game's mod (Reflocs's "Solo Fragile Alliance") only edits Menu/frontend.xml's CustomLowerBound / CustomUpperBound. The 360 build also clamps the number of players to 4..8 in its option setter sub_823CE1A8 (0x823CE600 and 0x823CE674), so the hook does both at run time: the choosers' lower bound to 0 (sub_823E5338's +324) and the number of players re-applied below 4 with the game's own sub_825234F8 / sub_82523428.
- The network fixes this needed (overlapped WSARecvFrom, WSAGetOverlappedResult, getsockname, WSAWaitForMultipleEvents's wait-any) are in the progress log, 2026-12-06.

**Decision (2026-12-06, the user: "i think players will always want it on"): solo Fragile Alliance on by default.**
kanelynch_fa_solo defaults to true (in the code, so on the PC too), and the Switch defaults (app/kanelynch_switch_defaults.toml) set net_offline_sockets = true. The player's toml (app/kanelynch_switch.toml) shows kanelynch_fa_solo so it can be turned off. It only widens the choice: 4 to 8 players still work as before. Checked on the PC with the sockets on: Ranked Match and Player Match still do nothing (no Xbox Live) and back out cleanly (fa_default1, fa_default2), and the campaign starts and plays (fa_default3).

## Co-op split screen (2026-12-06)

- Campaign -> Game Mode "Co-op" needs two signed-in players: connect the second controller first (its lights No2; the controller applet is L+R+ZR), then choose Co-op; on "Press START on a 2nd controller", whoever presses START is Lynch. xam_guest_signin_on_connect (Switch defaults) signs it in on connect.
- Each player needs a whole controller (two sticks, triggers): a Pro Controller, a Joy-Con pair or the handheld. Single sideways Joy-Cons have one stick and no ZL/ZR (SL/SR are the triggers): playable only barely.
- kanelynch_clear_viewport_screen (draw.cpp ClearTargetsLocked): the split screen's scene target has a 320-wide tile surface; clears keep a viewport wider than the tile. Off = the right view black.
- PC tests: the device selector's message box blocks the XAM queue on the PC (ImGui, unanswered); connect player 2 before choosing Co-op (the script in coop_pc14: input_script "34:START@2r,40:A@2r,48:A@2r,56:DOWN@2r,60:RIGHT@2r,66:A@2r,100:A@2r,112:A@2r", input_script_p2 "52:RB@2r,76:START@2r,90:A@2r").
- Console co-op (2026-12-06, the user: "game runs normal, but the frame rate is mostly on 15-20 fps"). Profiled session console_coop2 (out/console_coop2.toml on the card for it; the user's toml put back after, sha256 05814a4f... checked): handheld, CPU 1020 MHz, GPU 460.8 MHz. The 10 s windows of split screen: 15.6-30 fps (heavy stretches 15.6-18.6). Worst window: frame 64 ms, Renut's render thread busy 42.5 ms, GPU 29.4 ms, 3,280 draws a frame; no emulated reads. The game's two threads are the limit, each ~90 % running: Main XThread flat game code (sub_8293BD98 6.7 %, sub_821A6AC8 4.0 %, sub_82303D00 3.5 %, sub_8291EAB0 3.4 %), the draw thread XT@821E0F18 sub_826A55F0 18.8 % (the D3D library's draw-time state flush, 1,072 instructions, already a machine copy) and sub_821C3D60 15.5 %. Split screen draws the scene and its post twice: every stage roughly doubles, and the three CPU stages are all near the frame. A faster CPU clock (sys-clk 1785 MHz, the user's choice) speeds all three; code work on one thread alone moves the limit to the next (Renut's render thread at 42 ms caps at ~24 fps).
- console_coop3 (2026-12-06, out/console_coop3.toml; the user's toml put back after, sha256 checked): switch_thread_cores = "XT@8218D210=0xF@3" did not apply: the four workers still had mask 0x7 (the guest core layout sets the mask again after the name's), and they were only ~2.3 % of a core each. Core 3 stayed ~33 % idle in co-op. In the slow windows of this session (17-24 fps) the GPU took 29-37 ms a frame and Renut's render thread 30-35 ms, with the game's main and draw threads still near full: at stock handheld clocks every stage of the split screen is at or over a 33 ms frame. Machine copies: switch_hot_bulk over console_coop2 gave 32 functions of 2-4 samples (under 1 %): not made. Conclusion: no single code change reaches 30 fps in co-op at stock clocks; sys-clk (CPU and GPU) or a lower resolution in co-op are the levers.
- Lower resolution in co-op (2026-12-06, the user: "Lower resolution in co-op"): kanelynch_coop_dynamic_resolution (on, render/graphics_options.cpp): handheld dynamic resolution (540-720 lines, lowered only while the GPU's time a frame is over banjo_renut_dynamic_gpu_ms 34.5) is on while the split screen is (its clears, kanelynch_clear_viewport_screen's, seen in the last 2 s: NoteSplitScreen in draw.cpp). One player: as before. Docked already has its own range (972-1080, on by default). Ryujinx in handheld mode (its Config.json docked_mode false for the run, put back), out/emu_coopdyn1.toml with banjo_renut_dynamic_test_s 3: emu_coopdyn2 "dynamic resolution, handheld mode: on" at the split screen's first frame, then 720 -> 540 -> 720 in steps, both views right at every height. emu_coopdyn1 aborted once at the mission's intro, before the split screen (InvalidFunctionTrap from sub_829E2FA0; the new code was not active then); not seen again in emu_coopdyn2. NRO (PGO use1) sha256 d6a7affbabfd59d54a0428fc4f32cefd9e32f22aadc58554c522a0192525ed22.
- console_coopdyn (2026-12-07, NRO d6a7affb..., out/console_coop2.toml on the card for it; the user's toml put back after, sha256 checked): "dynamic resolution, handheld mode: on" when the split screen began (off and on again across a load), but no step down in the whole session, rightly: the split screen's frames took 50-63 ms (16-21 fps in the heavy windows) and the GPU 25-38 ms of them, so the GPU was never the limit; the CPU side is (Renut's render thread 30-39 ms, the game's two threads near full). Lowering the resolution cannot help co-op at stock clocks. kanelynch_coop_dynamic_resolution stays on: it acts only when the GPU is behind, which a faster CPU clock (sys-clk) brings. A first launch that session (renut_020) stopped 20 s in at start-up with no crash log (closed).

## 2026-12-07: two CPU ideas from the FF XIII-2 port's table, checked for co-op

The user asked to try two items from the FF XIII-2 port's CPU table: a fixed floating-point mode and a fresh
indirect-call census that includes co-op. Neither gives co-op anything, so no new build was made.

- Fixed FP mode: already on in the Switch build. app/CMakeLists.txt sets BLUR_FPCR_ONE_MODE ON for Switch, which
  defines REX_FPCR_ONE_MODE (the PGO build's build.ninja has it on every compile). In that mode
  disableFlushMode is empty and flushModeIsOff() is constant true (sdk/include/rex/ppc/context.h), so the guest
  never switches the FPCR. The PC verify line agrees: 451,593,400 flush-mode checks, none switched.
- Indirect-call census in co-op (PC, 330 s, split-screen prison yard; banjo_diag_indirect_census, a path without
  spaces because tools/run_pc.ps1 splits -Extra on spaces):
  - The existing 436 promotions already take about 730,000 calls a second (241,640,101 promoted calls).
  - About 1,140,000 calls a second stay indirect, and 85.4 % of them are at sites with many targets
    (826A55F0 site 3 alone: 4 targets of 14.2 M each plus 27 M others), which a guard cannot catch.
  - tools/indirect_promotions.py on this census promotes 147 sites (141 new), catching 5.6 % of the remaining
    calls: about 64,000 calls a second on the PC. At a few nanoseconds saved each, that is well under 0.1 % of
    one core, which the console could not measure. Co-op's 50-64 ms frames are spent elsewhere.
  - Not applied: a new codegen and PGO build for this would be a big rebuild with risk and no visible gain. The
    list is out/indirect_promotions_coop.txt (not committed) if it is ever wanted; merge it with
    app/indirect_promotions.txt rather than replacing it, because this census only counts calls the current
    promotions miss.

## 2026-12-07: a base fix from the co-op profile (the user: "find another optimization method that can give something to renut base")

- Audit: the base's off-by-default list holds per-game fixes, speed-ups the console measured as slower, and not-exact
  forms the user keeps off. This port uses everything else, so the contribution had to come from the profile.
- Found:
  - ssasr-nx's marked device compare turned itself off about a minute into every run ("device chunk +12224 (0x2FC0)
    changed with no mark").
  - A PC hardware watchpoint named the writer: the XDK's SetFVF (sub_8258ADE0 from sub_8258BDA0), which builds its
    declaration inside the device with no setter mark.
- Fixed in the base code, exact: `renut_marked_deltas_own_declaration` (on), commit 93ab0936.
  - The PC verify of every delta: 0 misses.
  - The snapshot verify: about 1.1 M draws, 0 differences.
  - Ryujinx reaches the mission.
- Console co-op (console_owndecl, NRO 983fa860..., the user played; profiling toml, then the user's toml put back):
  - The path stays on.
  - The capture share of the draw thread is 7.7 % against 7.5 % before: neutral on this game, because the scattered
    chunk reads miss the cache where the whole compare streams.
  - fps of the split-screen windows: 22.5, against 23.3 and 21.3 in the earlier sessions (different stretches).
- Side fix: hooks/device.cpp's default declaration address 0x2F98 -> 0x2FA0 (kDeviceOwnDeclarationBegin; the game's
  SetFVF uses 12192). PC verify run: 150 k draws, 0 differences. Not on the card yet.
- The write-up for the base: docs/base-handoff.md.
- My mistake: when copying the test files I overwrote a change the user had made to the card's kanelynch.toml at
  00:59 (1,721 bytes; my copy step did not stop on the hash mismatch). Their 05814a4f version is back. That edit has
  to be redone. From now on a card file that does not match is saved before anything is written over it.

## 2026-12-08: thread priorities from jc2nx / watchdogs-nx, tried in co-op (negative)

- Background: the user asked whether jc2nx (github.com/Vasin228/jc2nx) and watchdogs-nx (its commit b09fa4d) have CPU
  ideas for us.
  - Every general one is already in this port or the base: no FPCR switches, no global lock (skip_msr), address
    waits for events and semaphores, the lock-free clock, native memcpy / memset, setter marks, store cards, -O3,
    -fno-math-errno, PGO and LTO.
  - Their remaining ones are game-specific.
  - Two compiler flags are not exact (-fno-trapping-math, -ffp-contract=fast) and are still untried here.
- The test: their guest priority boost, adapted. Co-op fills cores 0-2, and every game thread was at 0x3B. The test
  toml (out/console_prio/kanelynch_prio.toml) added:
  `switch_thread_priorities = "Main XThread=0x3A,XT@821E0F18=0x3A"`
  The base key applied it, and the game kept it: both threads ran at 0x3A for the whole run, the others at 0x3B.
- Console co-op (console_prio, the same NRO as console_owndecl, the user played; the card's toml saved first, then put
  back, 05814a4f):
  - Split-screen fps: 22.2 against 21.3-23.3 in the three earlier sessions. No gain.
  - 1 % lows: 10.5 fps against 13.4-13.9.
  - Longest frame per 10 s window: mostly 100-250 ms, against 55-125 before.
  - Holding the side threads back (one at 82321AD0 doing about 18-27 % of a core, the audio-range ones at
    825AEFF8 / 825AF0C0) makes the main thread wait for their work in bursts.
- Not adopted: equal priorities (the default) stay. This adds to the base's "measured: no gain" row for
  switch_thread_priorities: Kane & Lynch co-op, worse 1 % lows.

## License files: the template's Katamari text replaced (2026-12-11, the user: "Yes, fix Kane & Lynch")

Found while making transformers-nx 1.2.0: the installer's release/LICENSES.txt was still the installer template's
(titled KATAMARI-NX, naming katamari-nx.nro and its source). The installer never put it in a package (the manifest
does not name it), so no player had it, but it is on the repository and the page's site. Now kanelynch-nx's: its
header and credits (the base and its ports, Ridge Racer 6 Recomp with its BSD text), the GPL section's list, and the
source links for reNut's adaptation, uam's patches and the LGPL relink. THIRD_PARTY_NOTICES.md's template lines fixed
too: the copyright line (the base's code ChanseyIsTheBest's, this port's Iqbalriz's), the installer
(kanelynch-nx-installer) and the trademark line (Kane & Lynch: Dead Men; the Switch icon and docs/icon.jpg).
app/icon/app.ico (the PC build's icon, the base's) is not described there and was not checked. Not pushed.
