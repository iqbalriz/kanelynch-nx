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
- 2026-12-05 01:xx: Renut's hooks remapped to Kane & Lynch's D3D (311 registered), the device layout zones applied,
  the hook argument registers checked (280 as the signature, the rest by hand); first Renut boots: title screen
  and a stop after START (`hang1`-`hang6`, wait dump and host stacks).
- 2026-12-05 02:xx: the stop traced to the loading movie's audio decode failing, also on the emulated GPU: a second
  post_codegen run over a processed tree (stale leaf dead-store decisions). Fresh codegen + one post_codegen: fixed
  (`emu10`). Then guest physical memory ran out under Renut at the first mission (`renut2`): record heap 64 -> 16 MB;
  `renut4`: **Renut on Vulkan into the first mission**, 150 s; most gameplay draws still lack a host shader.
- 2026-12-05 02:4x: shader translator: Kane & Lynch's vertex input rows and COLOR2-4 interpolators, every shader
  translates; `renut5`: the first mission draws as on the emulated GPU. Commit 000b5913.

- 2026-12-05 08:xx: built_ptr_scan clean (the one known non-callback). The CG-13 census runs stopped at the first
  mission: KeBugCheck(0xF5) from the game's Direct3D, reached through its DrawIndexedVerticesUP (sub_8259BA98), which
  Renut did not hook. Hooked (constants of D3D9LTCG's form), codegen + one post_codegen, build. `cg13_gameplay2`
  (300 s): no stop; docs/kanelynch-near-exact.md (CG-13 not clean: 25 of 29 windows, the user's decision; d3d.h's
  layout confirmed by the delta guard; snapshot verify 0 of 103,375 differ); app/indirect_promotions.txt (436 sites).
- 2026-12-05 09:xx: the user: BLUR_FPCR_ONE_MODE stays ON for the Switch. Step 2: the entry census none; the exit
  census 296 reads, all value-independent (traps): the liveness ABI stays on.
- 2026-12-05 10:xx: step 3 (the native deko3d renderer): this game's census (docs/kanelynch-notes.md: all direct draws, no recorded command buffers, ~360 draws a frame, no depth-only shadow pass), late input off (the game reads the pad on another thread), SMAA after pixel shader 67B9D86E2FA2A83F, MSAA 1 until the user decides; the tomls rewritten for this game. deko3d tools built here without downloads; 338 shaders, 0 failed; the NRO built (deko3d only; Opus optional: switch-libopus is not installed). The Switch build takes the title update from update_root next to the NRO (update_data_root is read before the toml loads).
- 2026-12-05 11:xx: step 4: the Switch NRO in Ryujinx (`emu_switch1`, 480 s) boots to the first mission on deko3d; SMAA every frame; the scenes match the PC by eye; snapshot verify 0 differ but one window (device +0x2FEB, a byte no Renut code reads). The title update from update_root next to the NRO.
- 2026-12-05 12:xx: the user left every decision to me, asking for the lightest Switch build (MSAA off). Step 5: the three enhancement keys already on, tags_check moot (no recorded command buffers); stereo kept exact (a console A/B). Step 6: 156 machine copies from a Ryujinx stack profile; PC verify 186 M calls, 0 differences; poison_dead plays normally; Switch NRO rebuilt.
- 2026-12-05 14:xx: the console via sys-autopilot (tools/autopilot.py; sys-botbase froze it). First console run: handheld clocks, 30 fps in most of the first mission, 26.6-28.8 fps in its heaviest stretch (GPU 20-30 ms). ~95,000 emulated reads a second (watched pages read by two game workers and the XMA decoder): a census key added for the next console run.
- 2026-12-05 14:2x: the census run on the console: the emulated reads are the game's own read-only data (two MmSetAddressProtect calls, 18 MB, read by its audio mixer and the XMA decoder; 0 unwatched). guest_readonly_as_readwrite (exact, on in the Switch defaults); PC checked; NRO built.
- 2026-12-05 14:4x: console_run3 with guest_readonly_as_readwrite: emulated reads 0 (from ~76,000/s), CPU total 224 % -> 155 %, the first mission's heavy stretch 29.3-30 fps (from 26.6-28.8). The rest of the frame there is GPU.
- 2026-12-05 15:0x: the console GPU profile run blocked (A failed; another session took the console). 353 machine copies added from the console profile; the heap bit search skips used runs (exact, 240x on a full heap; handoff 10); the sub_8293BD98 hand native deferred (the heavy stretch is GPU-bound).
- 2026-12-05 15:4x: verify_bulk3 (509 copies): no sound and a quit at 100 s; bisected to sub_825AF8D0 (a spin-wait lock release); it, sub_825AF798 and sub_82148A28 (a NaN sign difference) kept out: 506 copies, rebuilt.
- 2026-12-05 16:2x: 506 copies: verify_bulk4 0 differences (165 M calls, all 506 reached), poison3 clean; Switch NRO building.
- 2026-12-05 17:0x: Ryujinx (docked) bad_alloc at 7 min with the docked 972-1080 render: the heap in pieces (emu_mem1: 2275 MB taken, 744 MB free); docked at 720 lines (emu_mem2: 1681 MB, 159 MB free, no crash): the Switch default now. NRO rebuilt.
- 2026-12-05 17:2x: console_run4 (506 copies, heap search, docked 720): 30 fps through the mission, GPU 18.5-28 ms; the allocating thread 8 % -> 1 %; GPU frame 24.6 ms (game draws 16.2, resolves 3.3, SMAA 1.6). SMAA off by default (the 360 has none). NRO rebuilt.
- 2026-12-05 17:3x: rc1 package (builds/2026-12-05_1720_rc1) made and put on the card with the play toml; step 7 recorded (only BLUR_FPCR_ONE_MODE on).
- 2026-12-05 19:xx: step 8 media: switch-libopus 1.3 installed (the user's yes); the PCM sound of the .str files and scene WAVs as Opus (.opcm; 4-8 channel music as stereo pairs, SDK reader extended): 3,190 -> 921 MB; CELT-only after Ryujinx showed libopus 1.3 decodes hybrid frames differently; emu_opcm3: the game's reads match the model at a median 103-107 dB. kanelynch-nx-installer made (game.json, lib/ioi.js). Movies not done (needs switch-ffmpeg, the wrapper hook); console listening and decode cost not measured (the card needs the originals moved aside).
- 2026-12-05 19:3x: console: the Opus sound works ("yes it works now") after the libopus NRO replaced rc1 (rc1 has no libopus: every .opcm read as silence, the voices first noticed). Decode cost not measured yet.
- 2026-12-05 19:5x: console_opcm1: the Opus sound costs 7.7 % of one core on the streaming thread in gameplay (decode 2.9 %, resample 4.1 %), 30 fps held; the longest read 116 ms (1.04 s inside the level load). opus_pcm_log now also prints every 10 s.
- 2026-12-05 20:1x: the resampler per channel count (bit-identical, PC test): console_opcm2: resampling 40.7 -> 19.8 ms a second (99.8 -> 49.2 ms a MB), the Opus reads 7.7 -> 5.6 % of a core; the level load's sound 3.4 -> 2.5 s.
- 2026-12-05 21:2x: the junkyard fight on the console, three runs (busy1 base, busy2 thread layout, busy3 exact PulseEvent): 27.2 / 26.5 / 27.0 fps; the layout not adopted, thread_event_pulse_exact adopted (exact, removes the pulse's sleeps; no fps change: the draw chain is the limit). Three other ports read: PGO + LTO is the untaken lever.
- 2026-12-06 00:2x: step 9 PGO + LTO: instrumented NRO trained by the user on the console (one session, the fight included; 595 .gcda in pgo-inplace/); the optimised NRO in the same fight (console_pgo1): 28.35 fps over 18 busy windows against 26.96 (busy3), render thread 22.2 -> 15.4 ms a frame, 1 % lows median 14.7 -> 18.7, slowest window 23.9 -> 26.1. Adopted for the release; build_switch_release.bat takes BUILD_DIR (a folder without spaces).
- 2026-12-06 00:2x: rc2 package (builds/2026-12-06_0016_rc2): the measured PGO + LTO NRO (console_pgo1) byte for byte, the game shaders inside as rc1; already on the card.
- 2026-12-06 00:3x: dynamic resolution studied (fnxf_xiii-2's read; the base has its own, off in handheld): the fight at a fixed 576 (console_res576): GPU 22.0 -> 16.8 ms a frame, peaks 31.8 -> 22.6, but fps 28.35 -> 28.81 only (the drops are the CPU). Kept off by default; the game menu's option.
- 2026-12-06 01:xx: web installer (kanelynch-nx-installer c70a397): release 1.0.0-rc2, no shader making (the NRO carries them); full_node on the ISO + title update + DLC: check_zip OK, the 64 .opcm byte for byte the card's after fixing the Node encoder's application (handoff 11 section 4).
- 2026-12-06 01:1x: pixel comparison on the title screen (the same PC build, Renut vs the emulated GPU, SMAA off): of 94,420 still pixels 11.5 % equal, 85.4 % within 1-4 levels, 50 above 16; Renut about 1 level brighter. Gameplay per-draw comparison not possible (no common frame).
- 2026-12-06 01:3x: the final report written (kanelynch/out/FINAL_REPORT.md): what works, the near-exact table, media, next steps, handoffs 1-11, decisions.

## 2026-12-06: movies (step 8)

- The XMedia WMV9 wrapper found at Kane & Lynch's addresses; culdcept-nx's hook ported (app/src/cpu/kanelynch_wmv_ffmpeg.cpp,
  mode 2 from GetData). devkitPro's switch-ffmpeg installed (the user: "okay you can download all the needed"), so the
  Switch build has nxvideo (RENUT_NXVIDEO).
- PC mode 2: FFmpeg bit-identical to the game's decoder (80 frames, 0 samples differ); mode 1 default.
- Ryujinx: H.265 Attract01 (tools/hevc_movie.py and the installer page's) plays, 1,641 of 1,641 frames, software HEVC.
- Installer: game.json "movies" (fraction 0.35, gop 120), its text; the browser's re-encode checked (PSNR 43.1 dB).
- One Ryujinx boot abort (sub_821652F8's virtual call), not repeated: recorded.
- rc3 packaged (builds/2026-12-06_0154_rc3): rc2's PGO profile, the movie hook, nxvideo; the installer's release 1.0.0-rc3.
- H.265 movies for the user's console test: builds/2026-12-06_0154_rc3/H265_MOVIES (all 15 by tools/hevc_movie.py, NVENC, 0.35 of the bitrate: 733 -> 262 MB; each movie_check.mjs OK, PSNR Y 38.1-52.4 dB average, Attract02's the lowest). Not in git (game data).
- 2026-12-06, the console (the user, rc3 with the H.265 movies on the card): "i tested it and the movies is normal". NVDEC's path works on the hardware; no decode times collected.
- The user's docked-clock video: the explosion's drop to ~10 fps is one CPU thread (GPU 10-14 % busy); out/console_prof_spike.toml made for a profile of it.
- console_spike1: the explosion profiled on the console; the main thread is ~89 % busy in game code through the fight (flat, no single culprit); the user's toml restored (sha256 checked).
- 810 copies (305 new, from the fight's console profiles); verify_bulk5: 800 reached, 157 M calls, 1 difference (sub_82148860, a NaN's sign: kept out). PGO training build next.

## 2026-12-06: PGO training build (bulk6, 810 copies)

- E:\klpgo\gen1\renut.nro (114,276,549 bytes, build 53c0e63f) passed Ryujinx run emu_gen6b (170 s, out/emu_hevc1.toml): title screen reached, no rex_crash.log.
- Uploaded to the card as kanelynch-nx.nro for the user's training session (junkyard fight through the police-car explosion). rc3 is restored from builds/2026-12-06_0154_rc3 afterwards.
- The card already holds pgo/banjo_pgo_1.stream (old training); the new session writes the next number.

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

## 2026-12-06: System Link on offline sockets, and solo Fragile Alliance (fa_solo3-10)

- The System Link host works on offline sockets (net_offline_sockets = true). SDK changes (sdk/src/kernel/xam/xam_net.cpp, sdk/src/system/xsocket.cpp):
  - WSARecvFrom takes its fromlen argument and its overlapped: a queued datagram completes it at once; otherwise it is pending (WSA_IO_PENDING) until a datagram comes.
  - WSAGetOverlappedResult (was a stub) polls the pending receive: 1 with the bytes, or 0 with WSA_IO_INCOMPLETE.
  - getsockname (was a stub): family 2, the bound port.
  - WSASendTo completes its overlapped (it asserted there was none).
  - WSAWaitForMultipleEvents passed fWaitAll straight to the NT wait, where 0 means all and 1 means any: the game's network pump (sub_829CC2A0) waits for any of 8 receive events and waited for all of them, which hung. Now it waits in 10 ms slices and polls the pending receives between them.
- With that, Host a Match gets to the lobby ("Players connected: 1", Ready) but the number of players stays at 4 or more, even with the menu XML's bounds lowered as in Reflocs's PC mod "Solo Fragile Alliance" (nexusmods.com/kaneandlynchdeadmen/mods/4): the option setter sub_823CE1A8 clamps "MP_NumberOfPlayers" (0x823CE600) and "MP_NumberOfPlayersCl" (0x823CE674) to 4..8.
- app/src/kanelynch_fa_solo.cpp, cvar kanelynch_fa_solo (off by default; it changes the game's rules): it lowers the match choosers' lower bound to 0 after their XML reader (sub_823E5338, +324), and re-applies a number of players below 4 after sub_823CE1A8 with the game's own calls (sub_825234F8, sub_82523428). No game file is changed.
- PC (fa_solo6, fa_solo10; kanelynch_fa_solo and net_offline_sockets on): a 1-player System Link match on Hot Coffee starts and plays, and on The Dope Bag (random among Clean Cut, Hookers' Trail, Flying High and Hasta la Vista: the DLC's scenarios are listed after the base game's) Hasta la Vista loads and plays.
- tools/run_pc.ps1 takes -MaxCaptures (passing --nfsmw_captura_max in -Extra twice is a parse error and drops every option).
- Not tested yet: the Switch build, Ryujinx and the console.
- Ryujinx (emu_fasolo2, the PGO use1 NRO of 88e6569f, sha256 below not taken; The Dope Bag's package hard-linked into the emulator SD's dlc folder): the same flow, and a 1-player match on Flying High (a Dope Bag map) loads and plays. Not tried on the console yet.
- Console (2026-12-06, the user): the same NRO (sha256 911d8e6e963dd9accc6e3cfc506115918b732045fe5e7e19cbfb9a8dab1a94ab) with The Dope Bag's package in the card's dlc folder and both settings in the toml: solo Fragile Alliance works ("It works"). The card's own toml was put back after the test (sha256 05814a4f...); the NRO and the DLC stay on the card.
- Solo Fragile Alliance on by default at the user's word (kanelynch_fa_solo = true in the code; net_offline_sockets = true in the Switch defaults; kanelynch_fa_solo listed in the player's toml). PC checks with the sockets on: fa_default1 / fa_default2 (Ranked Match and Player Match do nothing, as before, and back out), fa_default3 (the campaign's first chapter starts and plays).
- rc5 packaged at the user's word ("Yes, make rc5"): builds/2026-12-06_1740_rc5 (NRO sha256 611655ff...76dd, the PGO use1 build of fb866bab; kanelynch-nx.elf; source_fb866bab1721.tgz), PACKAGE_NOTES.txt and README.txt with the solo Fragile Alliance section; the installer's release 1.0.0-rc5 (commit 5b4dc95, its DLC text says how to play the maps alone). Put on the card afterwards (hash checked; the card's toml unchanged, 05814a4f...); not played there yet.

## 2026-12-06: campaign co-op split screen on the Switch

- The user: "this game has local co-op splitscreen, can we make that on switch too with 2 joycons/controllers?"
- Sign-in and joining (commit e43d8adb): XamInputGetKeystroke(Ex) for any user reads controllers 1-4 (input_keystroke_any_user, on), so player 2's START on "Press START on a 2nd controller" is seen; xam_guest_signin_on_connect = true in the Switch defaults, so a second controller is a signed-in guest as soon as it connects (the game asks for "two signed in players" and never opens the sign-in screen).
- The right view was black (Renut). The draw log (EDRAM bases, resolve rects, sampled textures and clear rects added to it) showed: the scene target (A930A530, 1280x720) has a 320-wide tile as its surface (it is resolved in four 320-wide strips), and ClearTargetsLocked took any viewport ending at or past the tile's width as "bounded by the tile": the left view's clears (viewport 0 0 638 720, one of them black) cleared the whole target, the right view's picture with it. Fix: kanelynch_clear_viewport_screen (on): only a viewport ending at the tile's edge is widened; one wider than the tile is in the target's coordinates and kept. A one-player frame's clears are unchanged (their viewport is the whole target). The window scissor rule is left as it is (the register is bounded by D3D).
- PC coop_pc14: both views from the first gameplay frame on. Ryujinx emu_coop3 (PGO use1 NRO sha256 4c82b98d67c0c96b1304198a1e4225e03b79a63f601e363334da7e9e5e4b67d0, out/emu_coop3.toml: player 2 connects before Co-op is chosen): both views, 19-27 fps in the emulator. Not tried on the console yet.
- On the card (2026-12-06, the user's "Yes, copy it"): the emu_coop3 NRO (sha256 4c82b98d...67d0, hash checked); the card's toml unchanged (05814a4f...). Console co-op test pending.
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

## 2026-12-08: the console's address taken out of the history (the user: "we can remove console ip in the file")

- Before the first push, the console's local address was taken out of tools/autopilot.py and docs/kanelynch-notes.md
  (autopilot.py now takes --host or KANELYNCH_CONSOLE) and out of every earlier commit that had it, with git
  filter-branch on those two files only. Every tree is otherwise the same, CRLF kept, and the last tree is unchanged.
- The rewrite gave the 55 commits from e246cf85 on new hashes. The docs and package names before this entry cite
  the old ones. Old -> new:

  - e246cf85 -> ee5da8bf  The console through sys-autopilot: tools/autopilot.py
  - 8d660664 -> 55094dbd  The first console run; switch_read_fault_census for the emulated reads
  - e725a6f1 -> ca7aba77  guest_readonly_as_readwrite: the game's read-only audio data no longer faults on the Switc
  - 76d7041c -> 079ce483  Console: guest_readonly_as_readwrite takes the emulated reads to 0 and the heavy stretch t
  - 63c09659 -> 1130dd8b  Machine copies from the console profile (506), heap search past used runs
  - 765964fd -> 211d1696  Switch: docked at the game's 720 lines
  - f218bbeb -> be880aa1  Switch: SMAA off by default; console run 4 notes
  - 5fa4f7a6 -> ca1272ee  Package: Kane & Lynch's README, tomls and package script
  - ee1383db -> cfdd78a3  Notes: rc1 package, step 7's switches
  - b0a6d1e5 -> c60490f6  Media step: .opcm streams of 4-8 channels (stereo pairs), the dump checker, the test game 
  - 427c01f7 -> d517eee7  Notes: the Opus sound works on the console with the libopus build (rc1 has none)
  - cd8e7d89 -> 1d545be1  opus_pcm_log: a line every 10 s over all .opcm reads; the console's decode cost in the not
  - 28ca6d95 -> de2a0c19  opcm resampler: one loop per channel count, two frames at a time (bit-identical); resampli
  - 3231b07d -> 294c798b  Restore the notes and progress log: the last three appends truncated them (open for writin
  - e2bdbab3 -> e83ec17f  Notes: what limits the junkyard fight (console_busy1)
  - 6082cff7 -> fe67674e  Notes: the copy round from the fight profile not worth it; the thread layout test
  - ee9b0e42 -> fc89eebe  Notes: the thread layout gives no gain in the fight (console_busy2); not adopted
  - 00beb0e5 -> 32bf3591  Notes: what rr6-nx, wwe2k14-nx and ds2-nx did that this port has not (PGO + LTO first)
  - 9ade660b -> bdbfc839  Exact PulseEvent by default (thread_event_pulse_exact): the old pulse's yield and sleep we
  - 2c3243b8 -> 4db985fe  PGO + LTO: the in-place profile from the user's console session; the fight 26.96 -> 28.35 
  - 5f010c77 -> a4dad5d0  package_switch.ps1: -Build may be an absolute folder (the PGO + LTO builds live outside th
  - 70fe5f5f -> 13401151  Notes: the rc2 package (the measured PGO + LTO NRO)
  - 98b512b2 -> f7b2f048  Notes: fnxf_xiii-2's dynamic resolution read; the fight's GPU-bound windows after PGO; a f
  - bd990522 -> f54a3ca4  Notes: the fight at a fixed 576 (GPU -24 %, fps +1.6 %: the drops are the CPU); the base's
  - af308be2 -> 9af0b1a1  Notes: the web installer page (release 1.0.0-rc2, checked on the disc image)
  - 6c9747c6 -> 94e76c10  Notes: the title screen's pixels, Renut against the emulated GPU (within 1-4 levels, not i
  - 206e3468 -> cc12e61e  Progress log: the final report
  - aef320a7 -> b891ce65  Movies: the XMedia WMV9 wrapper's hook (FFmpeg's WMV3, nxvideo's H.265)
  - f7881e20 -> 4afbf368  rc3: the movies in the release NRO; culdcept-nx credited for the movie hook
  - 0b9de2df -> 4c574bb6  Progress log: the H.265 movies made for the console test
  - ea5d3e6c -> f3ccd3f1  Movies: the H.265 movies play normally on the console (the user, rc3)
  - 8e68c53d -> 56d367c1  Notes: the explosion's drop is CPU-bound (the user's docked-clock video)
  - f66b3d34 -> d2391e48  Notes: the explosion's console profile (the main thread saturated, flat)
  - 53c0e63f -> 016d65d2  810 machine copies: 305 more from the fight's console profiles (verify_bulk5: 1 NaN-sign d
  - 0bc21571 -> c5b24f0e  PGO retrain with the fight and the explosion; console result
  - 14b1251b -> 2e502c66  rc4 packaged
  - 0db03759 -> 2348b809  The DLC on the PC: installed, its maps found; reachable only through System Link
  - 88e6569f -> c06723c9  System Link on offline sockets; opt-in solo Fragile Alliance (kanelynch_fa_solo)
  - 8ce7f1c4 -> 9d29508e  progress log: solo Fragile Alliance on Ryujinx (Flying High)
  - b28a0267 -> f2196595  progress log: solo Fragile Alliance works on the console
  - fb866bab -> 6e9f4d58  Solo Fragile Alliance on by default
  - c7545ec1 -> bbe9c1f0  rc5 packaged
  - 088fb229 -> ffe720a1  progress log: rc5 on the card
  - e43d8adb -> 51a38d50  Co-op input: a second controller can join Kane & Lynch's split screen
  - dd2c93b8 -> 6e253a18  Co-op split screen: clears keep a viewport wider than the tile; guest sign-in on connect o
  - d6dd12a6 -> 87e74832  Co-op NRO on the card
  - cde4cf27 -> 3fa00b40  Notes: console co-op profile (CPU-bound in the game's threads)
  - 661cf475 -> 619c8ae6  Notes: co-op on the console, second profile (every stage near the frame at stock clocks)
  - 43b0119e -> 166d973b  Co-op: handheld dynamic resolution while the split screen is on (kanelynch_coop_dynamic_re
  - 2c0f2d7d -> 8d41728d  Notes: co-op dynamic resolution on the console (CPU-bound, no step down)
  - 6b802ecb -> 8f10238e  docs: FF XIII-2 CPU ideas checked for co-op (fixed FP mode already on; co-op indirect cens
  - 93ab0936 -> 9d5186f4  renut: the marked device compare survives SetFVF (renut_marked_deltas_own_declaration, on)
  - 6ee0d6ee -> 9e6891b4  Default declaration at the device's own (0x2FA0); base handoff and console result of the S
  - b282115f -> 8ad43d2f  docs: jc2nx / watchdogs-nx ideas checked; co-op thread priority test (worse 1 % lows, not 
  - 4504e3f8 -> e29bef84  No console address in the repository: tools/autopilot.py takes --host or KANELYNCH_CONSOLE

## 2026-12-08: NRO author and icon

The user's request: "i put the icon for the nro and please change the author nro name to iqbalriz" (the NRO still said ChanseyIsTheBest, the base's author).

- app/CMakeLists.txt: AUTHOR "Iqbalriz" (the spelling of the repo's commit identity).
- tools/switch/icon/kanelynch_icon.jpg: the user's icon (kanelynch/icon.jpg, 1024x1024) made 256x256 baseline JPEG with PIL (LANCZOS, quality 95). It is the game's cover art, so it is git-ignored (tools/switch/icon/*.jpg) like the rest of the game's material; without it the NRO gets libnx's default icon.
- Checked in the built NRO (E:/klpgo/use1, PGO+LTO): NACP name 'Kane & Lynch: Dead Men', author 'Iqbalriz', version 1.0.2; the ASET icon is the 35611-byte file, 256x256. NRO sha256 0b7a2ff5...ac97. This build also has the 0x2FA0 default-declaration fix.

Copied to the console (the user's word, "Yes, copy it") as /switch/kanelynch-nx/kanelynch-nx_iqbalriz.nro, sha256 matched. Not over kanelynch-nx.nro: the tool reads card files only as text, so the old NRO (83,888,325 bytes, 2026-12-07 01:36, sha256 2e80fa18...93c4, no local file matches it) could not be saved first. Both are in the folder; the port finds its files by folder, so either runs the same config and saves. A Sphaira forwarder made for kanelynch-nx.nro still starts the old one.

## 2026-12-08: 60 fps by default

The user: "this game default setting is 30fps, can we make the default 60fps? because in most scene it already locked 30fps and its a waste if we dont unlock the fps" (the release needed the game menu, A+B+X+Y+L+R, to pick 60 fps; the user plays it that way, at the game's right speed).

- frame_cap's default "Game" (the game's presentation interval 2, 30 fps) -> "60", the value the menu's "60 fps" writes (app/src/kanelynch_keys.cpp). The menu's default choice is "60 fps" (app/src/game_menu.cpp, index 2).
- The player's file and the packaged ones: app/kanelynch_switch.toml, dist/switch/kanelynch-nx/renut_play.toml (the release's kanelynch.toml), renut.toml, renut_ab.toml; dist/switch/README.txt.
- A player's existing kanelynch.toml keeps its own frame_cap ("Game" from an older release) until it is changed in the menu or the file is deleted.
- "Game" and "30 fps" stay in the menu for a steady pace.
- Build E:/klpgo/use1/renut.nro (PGO+LTO): frame_cap = "60" in its built-in toml, none of "Game"; NACP author Iqbalriz, the user's icon. sha256 bef5cdf6...176c. Not on the console (the card has the 0b7a2ff5 build as kanelynch-nx_iqbalriz.nro).

On the console (the user's word, "Yes, copy it"): the user had already put the icon build in place as kanelynch-nx.nro (sha256 0b7a2ff5, checked: the build of 7ca48631, rebuildable) and removed the old one; the 60 fps build (bef5cdf6) written over it, sha256 matched. The card's kanelynch.toml (1723 bytes) not touched.

## 2026-12-08: the installer makes the shaders, as pgr3-nx's does (in progress)

The user: "let's just do it like pgr3-nx do for shaders, so we have a same installer features" (after asking whether this makes the NRO safe to publish: it takes the translated shaders out of it; the recompiled game code and 20 runtime shaders stay).

- tools/kanelynch_shader_records.py (new): every shader of out/renut_shader_dump located for the page. 338 = 68 in default.xex (the title update's image; the page scans it itself) + 250 in 11 records (each a scene's <scene>.fxc member of its .zip, deflate_raw, greedy: M05A_Main.fxc alone holds 184) + 20 in no game file in any form (whole, header or microcode alone: the game makes them at runtime) -> "nro_shaders". Kane & Lynch's zips store 4 bytes after each member's deflate stream inside its compressed size: the page's DecompressionStream('deflate-raw') refused them ("trailing junk"), so a record's "stored" is the stream's own length.
- The release NRO: tools/renut_release_shaders.py --keep out/kanelynch_shader_records.json (the 20 built in as a raw 260 KB package; no SPIR-V), E:/klpgo/use1 reconfigured with -DBANJO_RENUT_RELEASE_SHADERS=ON (PGO + LTO as before): 81,632,083 bytes (83,909,459 with every shader), sha256 3f948bc8...0c86. Not run on the console yet. (use1 is now the release form; -DBANJO_RENUT_RELEASE_SHADERS=OFF gives the everyday build back.)
- The installer (kanelynch-nx-installer, not committed): game.json "shaders": true; tools/make_release.py from pgr3-nx-installer (its "nro_shaders", records files with "records", every title update file out of game_files); py/ synced from this port (tools/sync_from_base.py --base ../kanelynch-nx: deko3d_glsl.py and deko3d_glsl_opt.py were the base's of 2026-12-02); wasm/renut_hlsl rebuilt from this port's translator (its COLOR2-4 interpolators; Emscripten 6.0.11 in E:/tools/emsdk, downloaded for it). uam is the base's, the same.
- No dictionaries (--glsl-dict, --dksh-dict): trained on the game's shaders they would be game-derived bytes on the page; pgr3-nx-installer ships none either.
- test/full_node.mjs (no re-encodes): default.xex 68 of 68, the game's files 250, GLSL of 318 made in 55 s, 327 variants in 10 s; native GLSL 117 the same, 201 differ (the page's DXC is newer, as documented). test/check_zip.py: OK (486 entries, deko3d_glsl.bin 15.0 MB, deko3d_shaders.bin 5.8 MB).
- Still to do: the card's pipeline_list.bin (the console was off) for the variant lists and the 95 / 99 % levels (tools/deko3d_variant_predict.py, predict_curve.py); a console run of the release NRO with the page's files.

Continued (2026-12-08):
- The 95 / 99 % levels: the user copied the card's pipeline_list.bin (5,105 records, 571 stage variants; 102 of the game's 150 pixel shaders drawn) and deko3d_shaders.bin to kanelynch/card_backup/ (sha256 matched on the card; autopilot's read_file is text-only and turns every non-UTF-8 byte into '?'). tools/predict_curve.py with the list's first N % as the sample and the whole list as the truth: 5 / 10 / 25 / 50 % reach at most 81-82 % (the later chapters draw pixel shaders the first half never did); 75 %: 95 % at score >= 0.1786, 99 % at >= 0.0421. tools/deko3d_variant_predict.py on the whole list: 5,224 pipelines. make_release.py --coverage 95:0.1786 --coverage 99:0.0421 with --shipped-only --code-copy 4:6 --res-copies --res-odd-heights: 95 % 1,479 variants, 99 % 4,060.
- Console run 1 (the page's 95 % files, the release NRO 3f948bc8): the cache came back 1.7 MB: the NRO refused the page's cache (tag uam110-sw8-bnx4; the NRO's kCacheTag is bnx6 since uam patches 9 and 10) and compiled about 146 variants in the session. The installer template's wasm/uam and lib/variants.js were the base's of 2026-12-02. Fixed in the installer: wasm/uam rebuilt from this port's uam (patches 9-12), CACHE_TAG bnx6. Checked: the new wasm uam gives the PC uam's (out/deko3d_tools) DKSH byte for byte on all 338 shaders' GLSL; the template's differed in 31.
- Console run 2 (the page's new 95 % cache, 21,391,808 bytes, bnx6): kept (its index rewritten with the page's 1,806 records); 21,518,412 bytes after the session: about 10 variants compiled during play.
- The installer's release 1.0.0-rc6 committed (kanelynch-nx-installer 514c87c; test/check_release.py: 6 of 6). Both levels: test/full_node.mjs --reference and test/check_zip.py OK.
- On the way: E: filled up during the tests (46 GB free to 0; this work's files about 10 GB: E:/klpgo, E:/tools/emsdk); the user freed space. Python 3.12 is no longer on this PC; 3.14 got lz4 (pip --user) for the installer's check_zip.py.

## 2026-12-08: README in pgr3-nx's form, version 1.0.0

- The user: "i want our readme template is like this" (pgr3-nx and pgr3-nx-installer's READMEs). README.md rewritten in
  pgr3-nx's form (it was the base's Katamari README); the cover as docs/icon.jpg, as pgr3-nx shows its own. The
  installer's README and page icon the same way (its commit 6a74408).
- The user: "Make it 1.0.0". The NRO's NACP said 1.0.2, katamari-nx's version from the base's CMake: app/CMakeLists.txt
  now says 1.0.0. The release NRO was not rebuilt: nacptool --create with 1.0.2 gives rc6's NACP byte for byte, so the
  1.0.0 NACP (one byte different, NACP 0x3064) was put in its place, as elf2nro would. NRO sha256 c0fa2d57...e696 (the
  installer's release 1.0.0, commit 3731d40); E:\klpgo\use1's renut.nro and renut.nacp replaced with it.
- E:\klpgo\use1's .ninja_log is gone: a dry run with devkitPro's msys ninja (older log format than the VS ninja that
  built the folder) deleted it ("build log version is too old; starting over"). The next build there compiles
  everything again; build use1 with the VS ninja only.
- 2026-12-19/20: the rebase onto base 4618885d (ports 554-987), see docs/ultimate-sync.md: graft and merge (c62acfc6),
  transformers-nx's general fixes (3a7204c7), the natives library's memcpy / memset / memmove (c4cfffe1). PC verify:
  verify_rebase2 found one bulk copy (sub_82309D78) returning another r3, left out; verify_rebase3 0 differences,
  gameplay in the first mission.
- 2026-12-20: the rebase's Switch build: 338 shaders, the everyday NRO; DKSH cache tag now bnx7 (1.0.0's caches
  refused), a bnx7 cache from console run 2's pipeline list (616 variants). Ryujinx: boot, title, attract movie, save,
  main menu at 30 fps, no crash, the same as 1.0.0's NRO under the same script (neither takes player 1's scripted START
  today). tools/make_katamari_tomls.py restored (the base's toml tools import it). PGO: E:\klpgo\build_gen2.bat.
- 2026-12-20, the user's "Yes, copy it": the PGO training build on the card as kanelynch-nx.nro (E:\klpgo\gen2,
  111,926,099 bytes, sha256 69efd779...3781, build 3b565fe4, instrumented, LTO) and the bnx7 cache as
  deko3d_shaders.bin (out/rebase_cache, 2,088,440 bytes, sha256 98def7f0...7024), both hash matched. Replaced on the
  card, both with local copies checked first: the 1.0.0 NRO (c0fa2d57...e696 = app/out/rel100/renut.nro) and the
  installer's bnx6 cache (3aba0f89...ce88 = E:\klpgo\inst\card95b\deko3d_shaders.bin). Not touched: kanelynch.toml
  (1,784 bytes), pipeline_list.bin (7,483,236 bytes, sha256 27ba5f2d...9a23; the list version is still 9, so the
  training build appends to it), deko3d_shaders.bin.idx (checked against the cache's tag and length; rebuilt when it
  does not match). No pgo/ folder on the card yet: the session writes pgo/banjo_pgo_1.stream. To merge into
  E:\klpgo\pgo-inplace2. Put 1.0.0 and its cache back for the A/B afterwards.
- 2026-12-20, PGO for the rebase: the user's training session on the card (gen2): pgo/banjo_pgo_1.stream, 9,093,741
  bytes (sha256 a40a696b...c7f7c92b), copied to E:\klpgo\streams_gen2 by the user (sys-autopilot reads text only),
  with the card's pipeline_list.bin (8,770,971 bytes, e37e2a37...6637) and the session's bnx7 cache (3,594,332 bytes,
  4f1b0e53...7533) in E:\klpgo\card_gen2. tools/pgo_merge.py --gen-build E:/klpgo/gen2/renut.nro: 1 session, 604
  .gcda, summary runs = 1 (1.0.0: 596 from two sessions); copied to pgo-inplace/ in the repo (1.0.0's profile is in
  git history). The use build E:\klpgo\use2 (E:\klpgo\build_use2.bat; PGO use + LTO, in place, the everyday form with
  the shaders inside): 82,860,883 bytes, sha256 b34ad1d6...2cfc, build 3b565fe4; the build log's only "mismatch" lines
  are the four Vulkan-header LTO notes 1.0.0's had, no missing profile. Ryujinx emu_use2a (200 s, out/emu_rebase.toml):
  boot to the main menu, no crash, only the ResolvePath error.
- A bnx7 cache from both pipeline lists (card_backup's 8,905 pipelines and the new 5,987): 616 variants, the same set
  as out/rebase_cache (out/rebase_cache2/merged.bin). The session's own cache holds more (3.6 MB: what it compiled
  while playing), so the A/B's new build keeps that one.
- The console stopped answering after the session (asleep or off); the A/B's card swap waits for it: 1.0.0
  (c0fa2d57) with the bnx6 cache (3aba0f89) first, then use2 with the session's cache (4f1b0e53), same toml, same
  stretch; the card keeps use2 afterwards.
- 2026-12-20, console A/B 1 (console firmware now 23.6.0, Atmosphere 1.12.3; the user's toml with log_level info and
  log_file_writer on, frame_cap "60"; logs in out/console_ab1/):
  - 1.0.0 (c0fa2d57, bnx6 cache): the first start aborted about 12 s in, right after XamContentCreate of the DLC's
    ContentPack000: "Call to invalid or unregistered function at guest address 0x00000000", lr 822D676C (rex_crash
    build 5845aaae; an old bug of 1.0.0, not the rebase). The second start: M01_A, about 5 min, 31 windows.
  - use2 (b34ad1d6, the session's bnx7 cache): M01_A, crashed right after the first cutscene: a write of guest
    0x29400018 at 82301378's "stfs f0,24(r31)" (lr 82301398: r4 = 0x29400000 given to sub_82301378), on the main
    thread; guest chain 8230396C (sub_82303788's virtual call vtable+780 over a list at r28+0x10000+21300, a bulk
    copy), 82183E54, 82176A04, 82342A08, then the main loop. verify_rebase3 played M01_A on the PC with 0 differences,
    so the Switch-only parts (PGO use / LTO compile, timing) are suspects as much as the copies. Under investigation.
  - use2 again (the user's second start): got past the crash point; about 9 min of M01_A, no crash. So the crash is
    not every time (a race, or a stale entry in the list sub_82482200 walks: it loads r4 from r29+2120+4i, i <
    *(r29+2116), and sub_82482200 is a bulk copy, line 339 of localized_bulk.txt, its callee 82301378 inlined in it by
    LTO: the host pc image+0x8ba150 is in sub_82482200 by renut.map). Not solved; next: a PC verify aimed at it.
  - Result (tools/console_ab_compare.py, new; both aligned at the first M01A_Main.zip read, the 295 s both cover, the
    same clocks: GPU 460.8 MHz, memory 1600 MHz, frame_cap 60, hand played): 1.0.0 39.76 fps, the rebased PGO build
    43.27 fps (+8.8 %); under the 59 fps windows 38.32 vs 41.36; the mean 1 % low 22.64 vs 24.34; render thread 10.92
    vs 8.10 ms a frame (-26 %), GPU 16.39 vs 16.12 ms. The rebased run's whole 9 min: 41.25 fps. Hand played, so the
    route differs a little between the runs; the render thread's drop is the clearest part.
  - The card afterwards: use2 (b34ad1d6) with the session's bnx7 cache, the user's own toml back (6c96bdb6, hash
    matched).
- 2026-12-20, the crash's trigger: all four console starts' logs, the two crashes (1.0.0's call to 0, the rebased
  build's stale pointer) both fell in the same millisecond as an XamContentCreate of the DLC's ContentPack000 ending
  (1.0.0: the start's open; the rebased build: the reopen after M01_A's first cutscene; the game closes the pack at a
  mission's load and opens it again ~18 s later). That open took 0.7-1.1 s on the console (7-60 ms on the PC, 316 ms in
  Ryujinx): the mount walked every file's block chain through the level-0 hash tables, 662 reads of 4 KB at new places
  in the 463 MB package. A slow open that ends in the first frames of play is a timing the 360 never gives the game.
  (A PC run with kernel_deferred_overlapped_delay_ms 900, dlcslow1, did not crash: on the PC the reopen comes 2 s after
  the close, still in the load, so it did not reproduce the console's timing.)
- The fix (stfs_contiguous_fast, on): a file the directory entry marks contiguous gets its block list computed (block
  n + 1 after block n), no hash table read; Xenia's own TODO in ReadSTFS. stfs_contiguous_check (PC run stfs_check1,
  420 s, 0 differences): 85 of the package's 91 entries contiguous, every computed list the same as its chain, 0 differ,
  both opens. A [stfs] line now logs each mount (files, hash tables read, ms). Ryujinx emu_use2b (PGO use2 rebuilt,
  82,873,171 bytes, sha256 ff71ce19...cd84, build a951f460+changes): 1 hash table, mount 29.4 ms, the open 47 ms
  (316 ms before), no crash. The console's time and whether the crash is gone: the next console run.
- On the card for the crash test (the user's "Yes, copy it"): use2 with the STFS fix (ff71ce19...cd84, hash matched)
  over b34ad1d6 (no local copy left: E:\klpgo\use2 was rebuilt; c83216cd rebuilds it), the logging toml (bd9878d6)
  over the user's (6c96bdb6, kept in out/console_ab1/card_kanelynch.toml); the bnx7 cache as it was.
- Console run with the STFS fix (console_fix1, the first start): crashed again at the start's open, the same as
  1.0.0's (a call to 0, lr 822D676C, sub_822D6730's virtual call over the list at +140/+144) in the same millisecond
  the open ended, which now took 26 ms ([stfs] 6.7 ms, 1 hash table). So the open's length was not the cause.
- The cause: the game's DLC open (sub_8257DF98) calls XamContentCreateEx (through sub_8268F000) with an overlapped and
  the disposition and license mask pointers on its own stack (r7 = r1+88, r8 = r1+84), and returns at once. The
  deferred open wrote both when it ended, on the dispatch thread, into whatever frame the main thread had there by
  then (a 0 among them): the null call, and the stale list pointer of the rebased crash. The fix,
  xam_content_create_outputs_now (on, commit 4cf8bd86): the open runs in the call, only the overlapped's completion is
  deferred. PC verify xam_now1 (420 s): 0 differences, gameplay; the opens on the game's thread, 1-2 ms. The STFS
  change stays (the console's open 0.9 s -> 26 ms).
- PGO use2 rebuilt (82,889,555 bytes, sha256 6371d0dc...42ac, build 4cf8bd86, no profile mismatch). Ryujinx emu_use2c
  (MinCommitGB 9: 10 GB free that hour): both opens (34 and 7 ms), no crash.
- On the card (the user's "Yes, copy it"): build 4cf8bd86 (6371d0dc...42ac, hash matched) over ff71ce19 (the STFS-only test build, superseded; e7e9266d rebuilds it); the logging toml (bd9878d6) stays for the test, the user's own afterwards.
- Console test of 4cf8bd86 (console_fix2, the user, four starts into M01_A past the first cutscene): 4 of 4 clean,
  8 DLC opens (each start's and the reopen after the cutscene), mounts 6.0-8.9 ms, no crash, rex_crash.log
  untouched. Before the fix 3 of 6 starts had crashed (1.0.0 1 of 2, the rebased build 1 of 2, the STFS-only build
  1 of 1). The user's toml put back (6c96bdb6, hash matched); the card keeps 4cf8bd86 with the session's bnx7 cache.
- 1.0.0 has the same bug (its start crash): a 1.0.1 would want this fix. The A/B numbers (a951f460) stand: the fix
  is in XamContentCreate only.

## 2026-12-20: 1.0.1

The user: "update the installer to bnx7 and make 1.0.1 and send my switch the latest toml, its okay to replacing my
current toml".
- Version 1.0.1 (f0f14fb8). The player toml (dist/switch/kanelynch-nx/renut_play.toml) now lists kanelynch_fa_solo
  (on, as the NRO's default; e1ffd2e3); nothing else new for players since 1.0.0. On the card as kanelynch.toml
  (9ef9eeca...0165, hash matched) over the user's 1.0.0 one (6c96bdb6, kept in out/console_ab1/card_kanelynch.toml).
- The release NRO: E:\klpgo\build_use2_release.bat (use2 re-configured with BANJO_RENUT_RELEASE_SHADERS=ON:
  build_switch.bat passes CMAKE_EXTRA only to a new folder, so the first try built the everyday form, kept as
  E:\klpgo\use2_everyday_1.0.1.nro, 897fc603). Release form: 80,325,459 bytes, sha256 a4000b62...9249, build e1ffd2e3,
  NACP 1.0.1, no profile mismatch; copy E:\klpgo\use2_release_1.0.1.nro. renut_release_shaders.py --keep: the 338
  shaders' package is the everyday build's byte for byte. E:\klpgo\use2 is now the release form (build_use2.bat with
  -DBANJO_RENUT_RELEASE_SHADERS=OFF gives the everyday one back).
- The installer (kanelynch-nx-installer 3d47c94): py/ and shader_common.h synced from the port, wasm/uam and
  wasm/renut_hlsl rebuilt from it (E:/tools/emsdk, VS 2022 Build Tools' CMake), CACHE_TAG bnx7. The new wasm uam = the
  PC uam on 338 of 338 shaders; 1.0.0's wasm differed on 338 (uam patch 14). Pipeline lists merged
  (tools/pipeline_list_merge.py: card_backup 8,905 + card_gen2 882 new = 9,787, E:\klpgo\pred101), predicted 5,197
  pipelines; 1.0.0's cuts 95:0.1786, 99:0.0421 -> 1,580 / 4,073 variants (1.0.0: 1,479 / 4,060). full_node --reference
  and check_zip at both levels OK; check_release 6 of 6. Not run from the page on the console yet; nothing pushed.
- The page test (the user, a new user's install from the local page, 95 %, then play into M01_A): the card has the
  1.0.1 NRO (a4000b62) and toml (9ef9eeca), hash matched; deko3d_glsl.bin 15,833,208 bytes as the test zip's. The page's
  cache was kept: 23,299,964 -> 23,998,116 bytes (about 57 variants of 12 KB compiled in the session; 1.0.0's test about
  10), pipeline_list.bin 14,337,971 -> 14,576,766 (appended). Logging off in the player toml: no log of the session.
- Updating from 1.0.0 (README): the NRO, deko3d_glsl.bin (15,009,136 bytes in 1.0.0, the GLSL changed with the rebase)
  and deko3d_shaders.bin (bnx6 refused); pipeline_list.bin optional; the game files, dlc/, saves and the toml stay.
- Pushed (the user's "Push both"): kanelynch-nx ultimate -> master (2b7abd92..a7099683), kanelynch-nx-installer master (9accad2..3d47c94). The live page: version 1.0.1, check_release 6 of 6, cache tag bnx7. The GitHub release is the user's to make (the NRO: the installer's release/kanelynch-nx.nro, a4000b62).
- Release v1.0.1 published by the user (target master, latest, not a pre-release): kanelynch-nx.nro, 80,325,459 bytes, sha256 a4000b62...9249 (GitHub's digest), the same as the installer's release/kanelynch-nx.nro.
- 1.0.1's release command, for the next release (in kanelynch-nx-installer; Windows Python 3.14):
  `python tools/make_release.py --port ../kanelynch-nx --nro E:/klpgo/use2_release_1.0.1.nro --game ../game
  --file "../kanelynch-nx/dist/switch/kanelynch-nx/renut_play.toml:kanelynch.toml" --version 1.0.1 --update ../update
  --records ../kanelynch-nx/out/kanelynch_shader_records.json --pipeline-list E:/klpgo/pred101/pipeline_list.bin
  --predicted E:/klpgo/pred101/predicted.txt --coverage 95:0.1786 --coverage 99:0.0421 --variant-arg=--shipped-only
  --variant-arg=--code-copy --variant-arg=4:6 --variant-arg=--res-copies --variant-arg=--res-odd-heights`;
  then `node test/full_node.mjs ../game OUT.zip --update=../update --no-audio --no-movies
  --native-glsl=../kanelynch-nx/out/deko3d_shaders/glsl_opt --reference [--coverage=99]` and
  `python test/check_zip.py OUT.zip ../game ../update` per level. The predicted list: tools/deko3d_variant_predict.py
  --sample <merged list> --table out/deko3d_shaders/shader_cache_deko3d.cpp --glsl out/deko3d_shaders/glsl_opt.
- 2026-12-23: the installer's variant lists made again: 1.0.1's lack the raw vertex inputs' constants (ids 1430-1461,
  1470-1479; `pgr3_gpu_raw_vertex_inputs`, on by default), so every drawn vertex shader was compiled on the console the
  first time. The command above plus `--variant-arg=--raw-inputs=E:/klpgo/pred101/pipeline_list.bin
  --variant-arg=--generic` (same NRO, lists, levels; version still 1.0.1): 95 / 99 % 2,640 / 5,276 variants (were 1,580 /
  4,073; `--raw-inputs` alone 1,590 / 4,113); vertex lines with raw constants in the 95 % list 451 of 1,205 (were 0 of
  683). deko3d_shaders.bin 38.2 / 46.4 MB (were 23.3 / 30.9). full_node --reference and check_zip OK at both levels.
  The 95 % package in Ryujinx (270 s, co-op, chapter 1): 1.0.1's compiled 78 at run time, all vertex shaders with raw
  constants (16 `uam: BLOCKING`, 53 `blocking`, 9 `background`); the new one 0, with more played (2.27 against 1.42
  million draws). A first run of the new package stayed at the main menu (the scripted START fell into a 1.3 s hitch) and
  was not counted; the counted one holds START for 8 reads instead of 2. 116 (95 %) and 132 (99 %) vertex shaders that
  are only in predicted pipelines have no known layout: those may still compile. Not tried on the console, not pushed.
- 2026-12-23: 1.0.2 pushed at the user's word (installer ca79d9d, port 43a9566a): the variant lists above, the NRO still
  1.0.1's (a4000b62). The live page: version 1.0.2, check_release 6 of 6. Next: the user's v1.0.2 release on GitHub.
- 2026-12-23: v1.0.2 released on GitHub by the user (tag at 659fc72d, latest); its kanelynch-nx.nro downloaded and checked:
  80,325,459 bytes, sha256 a4000b62..., the NRO the installer ships.
