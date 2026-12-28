# Tomb Raider III (USA (NTSC)): notes

"Read" means read in the code or on the disc; "run" means seen in the running game, with its figures.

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
- AOT profile (`aot/overlays.json`): `MAIN.EXE` (code only, 0x1EED4 bytes) and `TOMB3.EXE` as fixed extents with `allow_missing`; 2 images, 2 recipes. Named whole, `MAIN.EXE` fails the generated-C audit
  (7845 unsupported instructions: the tables after 0x80036ED4). The generic detector does not give these two (`Generic extractor missed required image: TOMB3.EXE` when excluded and not allowed missing).

## Runs (US disc)

- 2026-12-28, `tools/run/route_jungle.py` on SKYNET (Apple M6): Eidos and Core Design films, menu, New Game, loading screen (India), Jungle; Lara walks and turns. 59.8 VBlanks a second in the level,
  unknown dispatches 0, 0 audio underruns. Guest instructions: 70.7 % native, 29.3 % interpreted (1,425,457,739), first run with an empty run-time cache.
- 2026-12-28, `tools/run/save_load.sh` on SKYNET: New Game, Jungle, save with the crystal Lara starts with (card1.mcd, `BASLUS-00691TOMB3`), game stopped, started again, "Load Game" from the title ring: the Jungle is back,
  the crystal is gone from the inventory. Unknown dispatches 0 and 0 audio underruns in both runs. With the run-time cache filled by earlier runs: 7,658,616 instructions interpreted in the save run, 1,515,900 in the load run.
- 2026-12-28, `tools/run/gate.sh` on BB8 (Apple M4), 0.1.0 kit installed as a new player, real sound device at volume 0: 30.0 minutes of
  random moves in the Jungle, 3 games (two deaths). 60.00 VBlanks a second, slowest half minute 59.98, the device took 1801 s of sound in
  1801 s, 0 sound gaps, 0 dropped samples, unknown dispatches 0, 171 to 195 MB of memory, 2,969,694,361 instructions interpreted.
- Saving: the passport in a level only offers "Load Game" and "Exit to Title"; the "Savegame Crystal" of the inventory saves. Its "Are you sure?" starts on "No".
- Menu: the ring starts on "Lara's Home"; left is "Game" (the passport, opens on "Load Game", right is "New Game"). The ring is drawn while its loading bar still runs: presses are lost until it ends.
  A menu left alone about 7 s after that starts the demonstration.
- To compare with real hardware: the passport pages are drawn as plain gradients.
- To check: the host audio peak reached 32768 in two runs (clipping?).
- Not tested yet: the video scenes beyond the two films at the start, the other levels.

## Saves, sound, video (read)

- Memory card: `TOMB3.EXE` opens `bu00:*` (the save code is in the game program); save and load run (see Runs).
- No CD audio track: music and voices are XA (`\XA\F%d.XA;1`, F1 to F16). Video: `FMV/*.FMV` and `MOVIES/*.STR`.

## To study

Module load addresses, frame step, pads; how much of a first run is interpreted (29 % with an empty run-time cache) and whether the 40 modules should be translated ahead of time.

Engine 042dc5e4 (2026-12-28, on a Mac mini shared with other work, not published speeds): save in the Jungle, restart and load
passed (card `BASLUS-00691TOMB3`), 0 unknown dispatches, 3.1 million instructions interpreted in the load run. Then the Jungle
route: 59.8 VBlanks a second, 0 unknown dispatches, 0 audio underruns, 6.0 million instructions interpreted; host sound peak 32768
(full scale). To watch: the save run that filled the cache after the engine change had 13 audio underruns, the load run 3.

End of a level (2026-12-28, `tools/run/route_end.py`): the Jungle was ended with the game's own level-skip buttons (L2 R2 L2 L2 R2 L2 R2
L2 R2 L2 L2 L2 L2 R2 L2 R2 R2 R2 R2 L2, during play, the published PlayStation sequence), not played through. The camp scene, the offer to
save and the next level followed; 0 unknown dispatches, 0 audio underruns.

## Commands

Generate, build and runs go through the shared pool of machines (`pool.py`, in the owner's common notes), tags `tr3-*`. On the machine itself:

```bash
tools/run/generate.sh
tools/run/build.sh
tools/run/run.sh build-release tools/run/route_jungle.py
tools/run/save_load.sh
```

Debug port 4478. The disc is read from `ISO/`, which git ignores.

## HD textures (0.2.0, branch work-0.2.0)

- Level files (`DATA/*.PSX`, `CUTS/*.PSX`) hold one texture block: page count, pages of 32768 bytes (4 bpp 256x256), palette count,
  palettes of 16 colours. No fixed place: `tools/assets/tr3_textures.py` finds it (palette smoothness). Jungle: 12 pages, 693 palettes.
- Face records have Tomb Raider 1's 16-byte layout; sprite records too. The tables are found by runs of records that parse.
- Video memory: file pages 0..6 at (512 + 64k, 0), 7..11 at (512 + 64(k-7), 256); palette i at (960 + 16(i % 4), 338 + i // 4).
- A see-through picture must be named `texupload-STP4-...`: under `P4` the engine draws it opaque on a see-through face
  (Lara's shadow became a grey disc). The colours keep bit 15.
- `tools/assets/tr3_hdpack.py` + the common `dualpass.py`; `tools/run/hd.sh` (pack, two pictures with and without, share of draws),
  `tools/run/hd_film.sh` (film). Start them from the project folder.
- Jungle, start of the level: 2095 pictures, 68 MB, made in 26 s on an M6; 98.8 % of texture draws replaced; 61 of the 94 textures
  drawn are in the pack (the rest are not from the level's pages: menus, effects).
- Not done: the other levels, the mod that makes the pack at start (as Tomb Raider 1's), menus and effects.
- The first run down the Jungle ends in a mud slide into spikes: a script has to jump (SQUARE) 44 to 80 VBlanks after the walk.

