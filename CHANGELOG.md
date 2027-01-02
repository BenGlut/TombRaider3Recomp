# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.3.0

- Setup kits exclude fixture memory-card and save-state data; all other source, test, build and program files are unchanged.

- HD textures from your disc now include nine title, legal and loading pictures. Menu-ring objects, other menu pages,
  credits, end pictures and films retain their original artwork.
- Existing level and cutscene pictures are unchanged. A pack made by 0.2.0 can be extended; its existing pictures are preserved.
- Kit validation on Apple M4: a copied card written by public 0.2.0 loaded, then living Jungle movement ran
  continuously for five minutes without HD and five minutes with HD at 60.00 VBlanks/s, with no sound-device gaps or dropped samples.
  The 0.2.0 update preserved cards, two living save states and settings and automatically upgraded the HD pack.
  Windows generated, built and opened; Linux generated, built and reached frame 6,496 under Docker. The macOS sound device was muted.

## 0.2.0

- HD textures (from your disc): a switch on the launcher's Mods page. The textures of the levels and cutscenes, four times larger in two
  passes, are made on your computer before the next start. No artwork is in the download.
- Menus, lettering, loading screens and films keep their original pictures.
- No slowdowns with HD textures on; the game then takes about 1 to 1.2 GB of memory.
- A new kit unzipped over an older folder rebuilds the game: the setup window names the version the folder holds and asks for
  Generate & rebuild (before, the old game would have started without a word).

## 0.1.0

First public version.

- Tomb Raider III (USA (NTSC), SLUS-00691), built on your computer from your own disc, for macOS, Windows and Linux.
- The opening films, the title menu, a new game, the Jungle with sound, saving with a Savegame Crystal and loading.
- No BIOS to find: the free OpenBIOS is built in.
- HD textures are not in this version; they are planned for 0.2.0.

