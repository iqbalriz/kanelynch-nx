<p align=center><img src="docs/icon.jpg" width=256 alt=""></p>

<h1 align=center>kanelynch-nx</h1>

<p align=center>Kane &amp; Lynch: Dead Men (Xbox 360) on the Nintendo Switch, as homebrew.<br>
Version 1.0.2 by Iqbalriz.</p>

## Install

Use the web installer with your own copy of the game (the disc, as an `.iso` or its extracted folder) and Title
Update #2; the DLC "The Dope Bag" is optional:
**https://iqbalriz.github.io/kanelynch-nx-installer/**

It makes the whole `switch/kanelynch-nx/` folder for your SD card, in your browser: nothing is uploaded. The NRO alone
is on the [releases page](https://github.com/iqbalriz/kanelynch-nx/releases), for updating an installed copy
(the shader files matter too, below).

Updating from 1.0.1: 1.0.2 has the same NRO, with more of the shaders compiled on the page instead of while you play.
Build the zip on the page again (untick the sound and movie re-encoding) and copy only `deko3d_shaders.bin` over the one
in your `switch/kanelynch-nx/`.

Updating from 1.0.0: build the zip on the page again (untick the sound and movie re-encoding: you will not copy
those), then copy only these over your `switch/kanelynch-nx/`: `kanelynch-nx.nro`, `deko3d_glsl.bin` and
`deko3d_shaders.bin` (since 1.0.1 the shaders are translated differently, and 1.0.0's shader cache is refused), and if you like
`pipeline_list.bin`. Keep your game files, `dlc/`, saves and `kanelynch.toml`.

## Features

- The whole game with Title Update #2: the campaign, two-player co-op in split screen (a second controller or Joy-Con
  joins as a guest), and Fragile Alliance on its own through System Link, The Dope Bag's four maps included when you
  have it (1 to 3 players, after Reflocs's PC mod "Solo Fragile Alliance").
- A native Switch renderer (Renut on deko3d): the 3D image at 1280x720 handheld and docked, up to 60 frames a second
  (the game's own cap is 30), with dynamic resolution in co-op. MSAA and SMAA are there, off by default: the Xbox 360
  shows no anti-aliasing.
- The game menu (hold A+B+X+Y+L+R): language, frame cap, resolution and dynamic resolution for each mode, MSAA and SMAA,
  brightness, rumble, the button layout, sideways Joy-Cons and the menu's own look.
- Smaller on the SD card: the sound as Opus and the movies as H.265 (played by the Switch's video hardware) when the
  installer re-encodes them.
- Built with PGO and LTO (trained again for 1.0.1, on the latest ReXGlue/Renut base), with the hot functions as
  machine copies; logging off.

## Building

This repository holds no game files: the build makes the recompiled code and the shaders from your own copy.
See [docs/building.md](docs/building.md) (the base's build, which this port follows); every finding of this port is in
[docs/kanelynch-notes.md](docs/kanelynch-notes.md), and its day-by-day log in [docs/progress-log.md](docs/progress-log.md).

## Credits

- **Iqbalriz**: this port.
- **ChanseyIsTheBest**: the base it is built on,
  [renut_nx_ultimate_base](https://github.com/ChanseyIsTheBest/renut_nx_ultimate_base), and the ports whose fixes and
  tools it carries ([docs/ultimate-fixes.md](docs/ultimate-fixes.md)), among them
  [culdcept-nx](https://github.com/ChanseyIsTheBest/culdcept-nx) (the WMV movie hook and its H.265 path) and
  [pgr3-nx](https://github.com/ChanseyIsTheBest/pgr3-nx) (the installer's shaders and README).
- **Reflocs**: the "Solo Fragile Alliance" PC mod, whose idea the solo matches follow.
- **reNut and [masterspike52](https://github.com/masterspike52/reNut)**: Renut's Direct3D-level renderer (reused with
  its author's permission).
- **[Tom Clay](https://github.com/rexglue/rexglue-sdk)**: the ReXGlue SDK, built on the work of the
  **[Xenia](https://xenia.jp)** team.
- **[StevensND](https://github.com/StevensND/nfsmw-nx)**, **[nebadasSwifty](https://github.com/nebadasSwifty/masseffect-nx)**,
  **[hedge-dev](https://github.com/hedge-dev/XenosRecomp)**, **[plume](https://github.com/renderbag/plume)**,
  **[deko3d](https://github.com/devkitPro/deko3d)** and **[uam](https://github.com/devkitPro/uam)** by fincs,
  **[devkitPro](https://devkitpro.org)**, **[switchbrew](https://github.com/switchbrew/libnx)**,
  **[KhronosGroup](https://github.com/KhronosGroup/SPIRV-Cross)**, **[FFmpeg](https://ffmpeg.org)**, and the other
  libraries in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Legal

No affiliation with IO Interactive, Square Enix, Eidos, Microsoft or Nintendo. Kane & Lynch is a trademark of IO
Interactive. You must provide your own legally obtained copy of the game. Running homebrew requires custom firmware,
which violates Nintendo's terms of service and can get a console banned.

The source code is under the GPL-3.0 License ([LICENSE](LICENSE)), like the ports it builds on; the SDK keeps its
BSD-3-Clause license ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
