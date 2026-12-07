kanelynch-nx: Kane & Lynch: Dead Men (Xbox 360, title 534307E0) on the Nintendo Switch
=========================================================================================

A ReXGlue static recompilation, built from the Renut ultimate base (renut_nx_ultimate_base): its SDK fork, its
post-codegen CPU passes and Renut's Direct3D-level renderer on plume's deko3d back end. Your own game files are
needed; nothing of the game is in this package except the recompiled code.

Credits: Renut's renderer (its author permits its reuse in these ports), the Renut ultimate base and the ports whose
fixes it carries (its README, THIRD_PARTY_NOTICES.md and docs/ultimate-fixes.md name them), renut-nx, sa2-nx,
NetherSX2_nx, battd_nx, and the bejeweled3-nx / zuma ports (the hot-function method). GPL-3.0 where the sources are.

SD card layout
--------------
sdmc:/switch/kanelynch-nx/kanelynch-nx.nro     the program (start it from the homebrew menu, or from a forwarder
                                               that launches this path)
sdmc:/switch/kanelynch-nx/kanelynch.toml       your options, the only toml the NRO reads (see "The tomls")
sdmc:/switch/kanelynch-nx/game_root/           the disc's files: default.xex and everything beside it (extract your
                                               disc image; the image itself is not read)
sdmc:/switch/kanelynch-nx/update_root/         REQUIRED: the title update's files (default.xexp, KaneAndLynch.zip,
                                               data.zip). Without them the game stops at its dirty-disc message.
sdmc:/switch/kanelynch-nx/dlc/                 optional: the DLC packages (The Dope Bag), installed at the first
                                               start (not tested on the console yet)
sdmc:/switch/kanelynch-nx/logs/                written by the game: renut_NNN.log, logs/rex/rex_profile.log and
                                               rex_crash.log when something goes wrong

The tomls
---------
The settings are compiled into the NRO, and it reads one file over them: kanelynch.toml (the package's is
configs/renut_play.toml: your options, every diagnostic off). Delete kanelynch.toml and the next start writes the
short default one. A toml under any other name does nothing, so to use one of configs/, copy it over kanelynch.toml:
  configs/renut_play.toml   for playing (the same as the shipped kanelynch.toml)
  configs/renut.toml        the log, the CPU stack profiler and the GPU profile on (see "A console profile")
  configs/renut_ab.toml     renut.toml with an in-run A/B: each listed renderer target off and on for 30 s halves;
                            target 1 does nothing on the Switch (the control)

The built-in settings
---------------------
- The picture is the Xbox 360's: 1280x720 in handheld and docked (the console scales it to the TV), no MSAA and no
  SMAA (the game's own render targets have none), the bloom / depth-of-field buffers and shadow maps at the
  console's sizes. The game menu (hold A+B+X+Y+L+R together) turns on MSAA, SMAA or docked dynamic resolution
  if you want them; each costs GPU time.
- Up to 60 fps (frame_cap = "60"): 60 where the console keeps up, else below it. The game's own cap is 30 fps
  (frame_cap = "Game", or "Game" / "30 fps" in the game menu): a steadier pace.
- Measured on a console at handheld clocks (CPU 1020 MHz, GPU 460.8 MHz): 30 fps through the first mission; its
  heaviest stretch takes 18.5-28 ms of GPU time a frame (SMAA then still on: ~1.6 ms less now).

A console profile
-----------------
Copy configs/renut.toml over kanelynch.toml, play the part to measure, close the game (HOME, X, A), and take
logs/renut_NNN.log (the newest) and logs/rex/rex_profile.log. The ELF beside this README (kanelynch-nx.elf) is the
one this NRO was built from: profile addresses ("image+0x...") map to source lines with
  aarch64-none-elf-addr2line -f -C -e kanelynch-nx.elf 0x<offset>
and source_<commit>.tgz is the source of that commit. Copy configs/renut_play.toml back over kanelynch.toml for
playing: the profiler costs CPU time.

Known
-----
- The DLC installer is the base's (reNut upstream's); The Dope Bag (four Fragile Alliance maps) is not tested on the
  console.
- Online play is not supported.
