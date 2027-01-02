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

## Strict title, legal and loading pictures (0.3.0)

- The nine exact supported paths are `PIX/INITLOAD.RAW`, `PIX/HOUSE.RAW`, `PIX/INDIA.RAW`, `PIX/LONDON.RAW`,
  `PIX/NEVADA.RAW`, `PIX/SOUTHPAC.RAW`, `PIX/ANTARC.RAW`, `PIXUS/TITLEUS.RAW` and `PIXUS/LEGALUS.RAW`.
  `MENU.FF`, credits/end pictures and unknown paths are excluded even when explicitly requested.
- Synthetic tests passed. Fresh and copied-pack extension produced 40,720 PNG names for 20,936 drawings; all 40,702 old
  PNGs were byte-identical, and source old-pack hashes and modification times were unchanged. These are not coverage percentages.
- Apple M4: a cold original/HD/original title comparison was visually reviewed. The title logo and background were sharper;
  moving ring objects remain excluded. English title lettering was observed in both captures. The disc serial and program,
  not the artwork filename, establish the tested disc identity.
- A card genuinely written by public 0.2.0 loaded through its unchanged passport route in the candidate. A fresh copy then
  passed 300.212 s of living Jungle movement without HD: 60.0009 VBlanks/s, slowest half-minute 59.9811, zero sound underruns,
  drops or unknown dispatches, health 1000 throughout, 192 changed-position samples. Real muted CoreAudio clock: 99.99955%.
  Beginning/middle/end pictures were reviewed. This is not acoustic listening, a full-level playthrough or a kit-update proof.
- Same binary, card and route with HD: 301.401 s, 60.0032 VBlanks/s, slowest interval 59.9740, health 1000, 191 changed-position
  samples, zero sound underruns/drops/unknown dispatches, muted CoreAudio clock 100.00585%. Both modes passed visual review.
  This checks the existing HD route too; its applied-draw count is not a new 0.3.0 gain over 0.2.0.
- The final clean-kit update and platform checks are recorded below; Historical 0.2.0 measurements below do not count as those
  gates. No dithering change is part of this version.

## HD textures (0.2.0, branch work-0.2.0)

- Level files (`DATA/*.PSX`, `CUTS/*.PSX`) hold one texture block: page count, pages of 32768 bytes (4 bpp 256x256), palette count,
  palettes of 16 colours. No fixed place: `tools/assets/tr3_textures.py` finds it (palette smoothness). Jungle: 12 pages, 693 palettes.
- Face records have Tomb Raider 1's 16-byte layout; sprite records too. The tables are found by runs of records that parse.
- Video memory: file pages 0..6 at (512 + 64k, 0), 7..11 at (512 + 64(k-7), 256); palette i at (960 + 16(i % 4), 338 + i // 4).
- A see-through picture must be named `texupload-STP4-...`: under `P4` the engine draws it opaque on a see-through face
  (Lara's shadow became a grey disc). The colours keep bit 15.
- `tools/assets/tr3_hdpack.py` + the common `dualpass.py`; the launcher runs it through the mod `tr3.hd-textures`
  (`mods/plugins/tr3_hd_textures.cpp`, Tomb Raider 1's with this game's names). Tools, started from the project folder:
  `tools/run/hd.sh` (two pictures with and without), `hd_film.sh` (film), `hd_scenes.sh` (builds with the mod, counts by scene).
  For a test, `TR3_HD_LEVELS` limits the levels and `TR3_HD_TINT=1` makes every picture magenta.
- Whole disc (38 level and cutscene files, all read): 40,702 pictures (20,918 drawings, 1 damaged by the GPU keeps pass 1),
  1,068 MB, 181 to 225 s on an M6, up to 2.7 GB of memory while it is made.
- Counted 2026-12-28 (`docs/hd-coverage.json`): Jungle 99 % of texture draws replaced, menus and films about 40 %. Of 287 textures
  drawn, 64 are not in the pack: title background, lettering and the menu ring's pictures (`MENU.FF`, `PIX`, `PIXUS` not read), and a
  few level tiles drawn as rectangles the level tables do not list.
- Jungle, picture 60 of the old take: with every pack picture tinted, all that is textured turns magenta. The rock at the top left and
  the far vegetation are replaced; they look coarse because their source textures have very little detail.
- Speed and memory with the pack on (`tools/run/hd_speed.sh`, 2026-12-29, BB8 (M4), the 0.1.0 kit and the whole-disc pack, 10 minutes
  by a script, the same route with and without): with the pack 59.75 VBlanks a second, one half-minute at 55.60 (near a loading screen)
  with 6 sound underruns (7 gaps in all), 1,115 to 1,191 MB of memory; without it 60.00, slowest half-minute 59.99, 0 gaps, 219 to
  225 MB. The same half-minute was slow in two earlier runs (55.72 and 54.88). The engine preloads 14,896 of the 40,702 pictures
  (512 MiB cap) and decodes the rest on demand; that this is the cause is not shown. In time: 2.2 to 2.6 s of play are lost in that
  half-minute (three runs).
- Update over the public 0.1.0 (`tools/run/update.sh`, 2026-12-29, BB8 (M4), kit built from 88ccef3, sha256 d4d29bd3db004d56): the
  setup window says the folder holds 0.1.0, Generate & rebuild takes 122 s, the program is new, the card is unchanged, the save state
  made with 0.1.0 loads, the volume is kept; 5 minutes: 60.00 VBlanks a second, slowest half-minute 59.97, 0 sound gaps, unknown 0,
  234 to 244 MB. Then HD Textures on, the pack made by the launcher in 233 s, 5 minutes: 59.75, two half-minutes at 58.78 (first
  one, right after the level starts) and 58.81 (at 158 s, no death or return to the title; cause not looked at), 6 sound underruns
  (3 around each), 1,088 to 1,174 MB. Real-ESRGAN was copied into the cache beforehand: its download is not tested.
- Cause of those half-minutes and its repair (2026-12-29): the engine kept only 256 pictures put together from several replacements;
  a view that asks for more got each one dropped just before asking again, up to 5,700 builds and card uploads a second, 24 VBlanks a
  second. Not the decoding: a pack of the first level only, all preloaded (`tools/run/hd_decode.sh`), was as slow (58.99, slowest
  half-minute 54.79, 14 gaps). Engine f2051c92 bounds that cache by bytes (64 MiB; the worst second asks for 561 pictures, 32 MiB).
  Same route and small pack with it (BB8, alone): 60.00, slowest half-minute 59.99, 0 gaps, 516 to 595 MB, 1,587 builds in 5 minutes.
- **Real play only (rule C98, 2026-12-29).** The soak before this did not see Lara die and sat on the Game Over menus for most of
  each run (sound heard 20 s of 300): the speeds and gaps above, and 0.1.0's 30 minutes, are partly menu figures (the cache counters
  were taken while in play). `soak.py` now reads Lara's health and loads the level's start again on a death. Final kit (3976b77,
  macOS zip sha256 920a6a5e9eb0f3e6), SKYNET (M6), beside other jobs: full pack 20 minutes, 14.3 in play, 24 deaths, 59.82 VBlanks a
  second, slowest half-minute 59.80, 0 gaps, 965 to 990 MB; first-level pack 5 minutes, 3.8 in play, 9 deaths, 59.80, 1 sound gap
  (before 255 s, not looked at).
- Update over 0.1.0 with that kit (SKYNET): rebuild 116 s, the card unchanged, the save state of 0.1.0 loads, the volume is kept, the
  launcher makes the pack in 194 s. Its two 5-minute runs were made before the change above.
- The console's dithering is kept in 0.2.0; compared for 0.3.0 (rule C92, `tools/run/dither.py`).
- Kit trial 0.2.0 (c37a8da, macOS, cloned from this Mac): installs as a new player in 76 s, `tr3.hd-textures` is on the mods page's
  folder, no disc data in the zip. The launcher's own run of the tool from that kit was not driven.
- Film (`tools/run/film.py`, 21 s, unknown 0): after the first pit Lara slides on her own into a second one about 450 VBlanks later;
  the take ends before it. The first pit needs a jump (SQUARE) 44 to 80 VBlanks after the walk.

## What the interpreter runs (0.1.0, measured 2026-12-28 on SKYNET, new install, empty run-time cache)

- 2,745 million instructions in 525 s (films, menu, 6 minutes of the Jungle). By frame of the console (565,000 processor cycles):
  about 193,000 per frame up to the level, 95,000 in the first minute of play, 32,000 in the fourth, under 100 from the fifth on.
- Of the 2,342 million that the address table holds (85 %): **96.2 % TOMB3.EXE**, 3.3 % the module code of `DATA/JUNGLE.PSX`
  (0xE4F20..0xE6D48), 0.5 % not looked for; none seen from `FMV.MOD`.
- **Why TOMB3.EXE:** it runs at 0x00010000 (KUSEG). The engine uses code translated ahead of time only at KSEG0 addresses
  (`psx_overlay_static_find_variant`: "A KUSEG or KSEG1 alias ... stays in the interpreter"), so the 23,169 entries translated for
  TOMB3.EXE (declared at 0x80010000 in `aot/overlays.json`) are never used. The run-time compiler does make KUSEG code, and takes
  over in the first minutes; its cache stays on disk. The program in memory is the disc's (the hot functions are identical).
- **What would fix it:** static variants for KUSEG in psxrecomp (`docs/SEGMENT_AWARE_CODE.md` §5.7 plans it; upstream master has not
  done it: `aot_overlay_pipeline.py` `RAM_WINDOW` and the static dispatcher are KSEG0 only). An engine change, not tried here.
- **The 40 modules:** they can only be translated ahead once psxrecomp reads their frame (a new image method) and handles code whose
  address is chosen at run time. For 3 % of the interpreted instructions in the Jungle, that comes after TOMB3.EXE.


## 0.3.0 final clean-kit gates (2027-01-02)

- Update tested from a verified public 0.2.0 installed program and copied genuine card; the old public ZIP was not installed.
- Two save-state slots were made with living, moving Lara; both restored health and position after Generate & rebuild.
- Cards and settings survived; the launcher upgraded the old HD pack from 40,702 to 40,720 names with old PNG bytes unchanged.
- Actual-kit original and HD runs each passed five continuous living minutes on Apple M4, real audio device muted.
- Windows 11 generated, built and opened. Ubuntu 24.04 Docker generated, built and reached frame 6,496; no Linux speed/audio claim.
- A small disc-index sample did not establish missing half-size copies; far-wall runtime coverage remains unproven and is deferred to 0.4.0.
