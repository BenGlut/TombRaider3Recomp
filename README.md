<h1 align="center">Tomb Raider III Recompiled</h1>

<p align="center">
  <b>Lara Croft's third adventure, PlayStation version, running as a native program on your computer.</b><br>
  Original speed, sound from your disc, HD textures made on your computer, no BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider-3/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider-3/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider-3/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider-3/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/TombRaider3Recomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/TombRaider3Recomp?label=version&color=3fa37a" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/TombRaider3Recomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/TombRaider3Recomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Lara Croft in the Jungle. A line moves across the picture: the resolution of the console on its left, the recompiled game on its right" width="760">
</p>

<p align="center"><sub>Recorded from this port, 30 pictures a second as on the console. Left of the line: the resolution of the console. Right: the recompiled game, 4x, HD textures on.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/hd.svg" width="36" height="36" alt=""> | <img src="docs/readme/resolution.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|:---:|
| <img src="docs/readme/i-hd.svg" width="24" height="24" alt=""> | **HD textures** | The launcher switch makes level and cutscene textures four times larger from your disc. Version 0.3.0 also adds nine title, legal and loading pictures. Moving menu-ring objects, other menu pages, credits, end pictures and films retain their original artwork. Existing level and cutscene pack pictures are unchanged. |

</div>

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/tomb-raider-3/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/tomb-raider-3/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/tomb-raider-3/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/tomb-raider-3/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/tomb-raider-3/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/tomb-raider-3/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/tomb-raider-3/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/tomb-raider-3/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/tomb-raider-3/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/tomb-raider-3/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="The title menu of Tomb Raider III"> | <img src="docs/screenshots/jungle.jpg" alt="Lara on the slope at the start of the Jungle"> | <img src="docs/screenshots/inventory.jpg" alt="The inventory, with the Savegame Crystal"> |
| <img src="docs/screenshots/camp.jpg" alt="The camp scene at the end of the Jungle"> | <img src="docs/screenshots/statistics.jpg" alt="The statistics of the Jungle"> | <img src="docs/screenshots/cave.jpg" alt="Lara running towards a cave in the Jungle"> |

<p align="center"><sub>Pictures from this port, at four times the console's resolution. The one of Lara on the slope: HD textures on.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Levels** | The Jungle was played by a script, then ended with the game's own level-skip buttons; the camp scene, the statistics and the next level follow. No level was played through by hand, and the other levels are not tested |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed** | Kit 0.3.0, Apple M4: five uninterrupted minutes of living Jungle movement in each mode, original and HD, at 60.00 VBlanks/s, with no sound-device underruns or dropped samples. The update from 0.2.0 preserved cards, two living save states and settings; the launcher upgraded the old HD pack. These are scripted first-level tests with the real audio device muted, not acoustic listening tests. |
| <img src="docs/readme/i-hd.svg" width="24" height="24" alt=""> | **HD textures** | The launcher switch makes level and cutscene textures four times larger from your disc. Version 0.3.0 also adds nine title, legal and loading pictures. Moving menu-ring objects, other menu pages, credits, end pictures and films retain their original artwork. Existing level and cutscene pack pictures are unchanged. |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Sound** | Music and effects from your disc; the music was measured at the disc's own level |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | A game saved with a Savegame Crystal, then loaded after a restart |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | Supported program: SLUS-00691. English title lettering was observed in the tested disc. Its region is identified by the disc and program, not by an artwork filename. Other serials are not tested. |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |

On a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a script built the 0.1.0 kit and ran Lara in the bedroom of Lara's Home (speed and sound were not measured there). On Linux: installed from the kit on a fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts. Speed, sound and a
graphics card were not tested there.

This is an **early version**. A script played it on macOS (Apple Silicon); no person has played it yet, and a real controller
is not tested. Some menu pages (the passport, the watch of the statistics) are drawn as plain colour gradients, not yet compared
with the console. Tell us how far you get:
[open an issue](https://github.com/BenGlut/TombRaider3Recomp/issues) with your system and the place in the game.

## Play in four steps

### 1. Download the game for your system

| <img src="https://img.shields.io/badge/-macOS-000000?style=flat-square&logo=apple&logoColor=white" alt="macOS"> | <img src="https://img.shields.io/badge/-Windows-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows"> | <img src="https://img.shields.io/badge/-Linux-FCC624?style=flat-square&logo=linux&logoColor=black" alt="Linux"> |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | First minutes played by a script | Starts on Ubuntu 24.04, not yet played |

All three are on the **[latest release page](https://github.com/BenGlut/TombRaider3Recomp/releases/latest)**. Unzip yours into a
folder of its own, for example `Documents/TombRaider3`.

### 2. Have your disc image ready

You need the **American (NTSC) disc, SLUS-00691**, as a `.cue` file with its `.bin` file beside it. To make an image from your
own disc, use [redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer and some libraries: the Ubuntu 24.04 command below installs them. On another system, install the same packages under the names they have there. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

**Ubuntu 24.04:**

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Tomb_Raider_III`** (`Tomb_Raider_III.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait a few minutes (80 seconds on a recent Mac mini). The folder grows to about 1.3 GB.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

On the title screen, the ring opens on *Lara's Home* (the training house). Press **Left** for the passport: *New Game* or
*Load Game*. A game is saved during a level only, with a Savegame Crystal from the inventory.

**To update:** close the game, unzip the new kit over the same folder and replace the files, then open **`Tomb_Raider_III`**: the
window names the version it found. Click **Generate & rebuild** again; it compiles the whole game again (a few minutes). Your memory
cards, save states and settings stay. If you moved or renamed the folder after installing it, unzip into a new one.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/TombRaider3
> ```

## Controls

The buttons of the original pad, on the keyboard:

| Pad | Key | In the game (the console's own layout) |
|:---:|:---:|---|
| D-pad | Arrow keys | Run, turn, step back |
| Cross | `X` | Action, fire; choose in the menus |
| Square | `Z` | Jump |
| Triangle | `A` | Draw or put away the weapons; go back in the menus |
| Circle | `S` | Roll |
| R1 | `W` | Walk |
| L1 | `Q` | Look around |
| R2 | `R` | Sprint |
| L2 | `E` | Crouch |
| Select | Right `Shift` | Inventory |

Every key can be changed in the launcher's **Controller** page.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the American version, SLUS-00691, is supported. Choose the `.cue` file, not the `.bin`, and keep both in the same folder,
with their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>A demonstration starts by itself in the menu</b></summary>

The game does that when nobody touches the pad for a while, as on the console. Press a button to come back.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/TombRaider3Recomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/TombRaider3Recomp
```

```bash
cd TombRaider3Recomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Tomb_Raider_III
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) says what was measured and how.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/` | Configuration of the game and list of its functions |
| `tools/` | Checks, and the scripts that play the game and measure it |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md) | What was tested, with its figures |

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- **[Stella's Tomb Raider site](https://tombraiders.net/stella/)**: the level-skip buttons of the console version, used by the tests.

This port uses no code from other studies or remakes of the game.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by the owners of Tomb Raider. Names and pictures belong to
their owners. No game data is distributed here: use a disc you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
