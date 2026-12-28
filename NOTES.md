# Tomb Raider III (USA (NTSC)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 747,357,408 bytes, MD5 1cc915bfd7a2db4e3a32fd811cfbc14a, SHA-1 fb3a481625a7b56def3235852949e984dfc2bbc7, CRC-32 ed5f793d.
- Serial SLUS-00691, volume SLUS_00691. Program SLUS_006.91: load 0x80010000, entry 0x80013D6C, size 0x5800.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80015800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4478. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh tombraider3-gen tools/run/generate.sh
tools/heavy_lock.sh tombraider3-build tools/run/build.sh
tools/heavy_lock.sh tombraider3-first tools/run/run.sh build-release tools/run/first_run.py
```
