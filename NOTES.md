# Tomb Raider III (USA (NTSC)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 747,357,408 bytes, MD5 1cc915bfd7a2db4e3a32fd811cfbc14a, SHA-1 fb3a481625a7b56def3235852949e984dfc2bbc7, CRC-32 ed5f793d.
- Serial SLUS-00691, volume SLUS_00691. Program SLUS_006.91: load 0x80010000, entry 0x80013D6C, size 0x5800.

## Programs (read on the disc, 2026-12-28)

- `SLUS_006.91` (= `PSX.EXE`, byte for byte): 0x5800-byte loader at 0x80010000.
- `MAIN.EXE`: 0x80018000, 0x37800 bytes, bss 0x8004F034 + 0x6800. Legal screens, `\MOVIES\*.STR`, then `cdrom:\TOMB3.EXE;1`. The 512,000-byte file is longer than the program.
- `TOMB3.EXE`: the game, 0x89800 bytes at 0x10000 (no KSEG0 bit), entry 0x7660C, over the loader, so `overlay_region_floor = "0x10000"`.
- The French disc has no loader: `SLES_016.82` (0x10000, 0x89800 bytes, entry 0x764A4) is the boot program; it is a different build from `TOMB3.EXE` (one more function).

## Code loaded later

- **Relocatable modules** in `DATA/*.PSX` and `DATA/FMV.MOD` (the video player, loaded by `TOMB3.EXE` as `DATA\FMV.MOD`): `[u32 size][image][u32 stream bytes][stream]`,
  stream words = image offset | kind (0 ABS32, 1 HI16 + addend word, 2 LO16, 3 J26), no terminator. 40 distinct modules on the US disc (39 in levels, 1 video player).
  The loader calls them at addresses chosen at run time (not read yet).
- `CUTS/*.PSX` hold one more small piece of code (offsets 0x34..0x10FC, the same in each): its format is not the one above, not read yet.
- psxrecomp has `tools/mips_tagged_relocations.py` (AOT `tagged_relocated_files`) with the same four kinds but another frame (terminator `0xFFFFFFFF`, whole file): TR3 needs an image method, or these modules stay interpreted / compiled at run time.
- AOT profile (`aot/overlays.json`): not written yet, so the first build translates the loader only. The generic discoverer accepts `TOMB3.EXE` (it sets the KSEG0 bit);
  the declared `psx_exe` method refuses it (`image outside RAM`): declare `MAIN.EXE` only, and read the recipe count from the first run (`expected_records`).

## Saves, sound, video (read, not seen running)

- Memory card: `TOMB3.EXE` opens `bu00:*` (the save code is in the game program).
- No CD audio track: music and voices are XA (`\XA\F%d.XA;1`, F1 to F16). Video: `FMV/*.FMV` and `MOVIES/*.STR`.

## To study

Module load addresses, frame step, pads.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4478. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh tombraider3-gen tools/run/generate.sh
tools/heavy_lock.sh tombraider3-build tools/run/build.sh
tools/heavy_lock.sh tombraider3-first tools/run/run.sh build-release tools/run/first_run.py
```
