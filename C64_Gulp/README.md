# GULP! - Eat or be Eaten on the Commodore C64
GULP! is an underwater feeding game for the Commodore C64, written from scratch in 6502 assembler. You are a small and very hungry fish. Eat the fish that are smaller than you, grow bigger and avoid everything that is bigger than you. Three zones from the coral reef to the deep sea are waiting, each one ending in a boss level against a giant hunter. The game is a tribute to the casual classic of 2004, all fish, graphics and music are original. The player, all fish, predators, the jellyfish, the three bosses and the loading picture were drawn with [Higgsfield](https://higgsfield.ai/) image generation and converted into C64 multicolour data by the scripts in `tools/art`.

- Three zones with two feeding levels and one boss level each
- Grow in three sizes, smooth movement with inertia in eight directions
- Nine kinds of fish, predators, jellyfish, golden fish and a clam with pearls
- FRENZY multiplier for quick bites in a row
- Three bosses: BIG BRUTUS, the GIANT SQUID and the LANTERN BEAST
- Sprite multiplexer with up to 32 virtual sprites, animated water surface
- Ending sequence and hiscore table
- Multicolour loading picture on disk and tape, shown while the game is loading
- Disk version with fastloader, Magic Desk cartridge, single PRG and turbo tape

![gulp_cover.jpg](documentation/gulp_cover.jpg)
![gulp_title.png](documentation/gulp_title.png)

# How to Play
## Controls
Plug a joystick into **port 2**.

| Input | Action |
|:-|:-|
| Joystick | swim in eight directions (with inertia) |
| `P` | pause |
| `RUN/STOP` (during pause) | quit the game and return to the title screen |

## The Game
Eat fish that are at most as big as you, flee from the bigger ones. Every bite fills the growth bar (SIZE). Twice during a level you grow to the next size, when the bar is full the level is complete.

- Jellyfish sting and stun you for a moment, you drift helplessly towards the ground.
- Predators (barracuda, shark, eel) hunt you, always keep out of their way.
- Quick bites in a row raise the FRENZY multiplier up to x4.
- A golden fish is worth 250 points and lots of growth.
- The clam on the sea floor opens from time to time: its pearl is worth 500 points.
- An extra life is awarded every 10000 points.

| Zone | Name | Boss |
|:-:|:-|:-|
| 1 | The Coral Reef | BIG BRUTUS, a giant grouper |
| 2 | The Kelp Forest | the GIANT SQUID |
| 3 | The Deep Sea | the LANTERN BEAST, an anglerfish |

In the boss level you are already big. Fill the bar and you start to blink: POWER BITE! Now you can bite the boss (3, 4 or 5 bites are needed). Without power, every contact with the boss is deadly. After the last boss the ending follows. Good scores are entered into the hall of fame with your initials; the table is kept until the computer is switched off.

## Hidden Cheat
Type `SUSHI` on the title screen. A red message confirms the cheat mode. You are now invincible, the keys `1` to `3` on the title screen select the start zone and `N` during the game skips the current level or boss.

![gulp_level1.png](documentation/gulp_level1.png)

# How it Works
## Memory Map
| Address | Content |
|:-|:-|
| `$0810-$3FFF` | game code |
| `$4000-$47FF` | multicolour charset for the seabed scenery and the HUD (VIC bank 1) |
| `$4800-$4BFF` | screen |
| `$4C00-$7FFF` | sprite data (139 frames) |
| `$8000-$BFFF` | title/ending screens, music player, scenery, generated tables, music |

## Sprites
Everything that swims is a sprite: the player in three sizes, nine kinds of fish, predators made of two sprites, bosses made of four sprites (48 x 42 pixels), jellyfish, clam, pearls and bubbles. The creatures come from generated images (see below), the clam, pearls, bubbles, bones and bursts are drawn procedurally by `tools/ggfx.py`; all 139 sprite frames are automatically mirrored for both swimming directions. Outlines use the shared multicolour register `$D025`, highlights `$D026`, the body colour is the individual sprite colour.

## Graphics from Generated Images
The player, the nine kinds of fish, the three predators, the jellyfish and the three bosses started as pixel art images generated with Higgsfield, all facing right. Each prompt asks for chunky pixels on a black background in exactly three colours: dark grey, a body colour and white. These three colours match the three colours of a multicolour sprite: dark grey becomes the black outline in `$D025`, white the highlight colour in `$D026` and the body colour the individual sprite colour, so the same fish can change its colour from zone to zone. `tools/art/c64conv.py` classifies every pixel to the nearest of the three colours, cuts out the creature and scales it into a box of double-wide multicolour pixels. Predators (24 x 21) and bosses (24 x 42) use the boxes of the original sprites. The edible fish and the player are sized by a ladder instead, so it is always clear what can be eaten: a player of size p eats fish up to tier p + 1, and every step of the ladder is about 1.35 times the area of the one before:

| Step | Zone 1 | Zone 2 | Zone 3 | Area (pixels) |
| :--- | :--- | :--- | :--- | ---: |
| fish tier 1 | minnow | sardine | glowfish | ~35 |
| player size 1 | | | | ~42 |
| fish tier 2 | stripy | angelfish | hatchetfish | ~65 |
| player size 2 | | | | ~83 |
| fish tier 3 | puffer | snapper | fangtooth | ~113 |
| player size 3 | | | | ~141 |

`build_art.py` tries every height for each fish, keeps the conversion closest to the target area and prints the matching collision boxes, which are the tables `kbx0`/`kbx1`/`kby0`/`kby1` in `fish.asm` (eat box and smaller death box per tier) and `pbox_*` in `player.asm`. Every target pixel takes the colour that covers most of its area if that colour covers at least 42% of it, with white weighted a little higher, so thin highlights survive. Animation frames are derived from the converted frame: the tail end of every fish beats up and down, the player opens its mouth with a wedge cut into the front, the bell of the jellyfish pulses and the tentacles of the giant squid sway. `tools/art/build_art.py` writes all frames into `tools/art/sprites.json`, which `tools/ggfx.py` uses in place of the procedural creatures. The source images are kept in `tools/art/src` (downscaled), so the conversion can be repeated and tuned.

The converted sprites were then touched up by hand in [C64 Pixel Studio](https://wagiminator.github.io/apps/pixel-studio/). Its project file `tools/art/gulp_sprites.json` holds all 139 sprites by name (for example `snapper right 0` or `angler right 1 top left`) together with animations that put the predators and bosses together. `tools/ggfx.py` takes every right-facing frame, the jellyfish and the clam from this project file first, before `sprites.json` and the procedural sprites, and mirrors them for the left direction itself. To change a sprite, open the project in Pixel Studio, edit the right-facing frames, save the project over `tools/art/gulp_sprites.json` and build; the left-facing frames in the file are refreshed from the game data. The table above gives the areas of the touched-up sprites, the collision boxes follow them.

The loading picture is converted by `tools/art/koala.py` into a multicolour bitmap: the image is cropped to 16:10, scaled to 160 x 200 double-wide pixels and dithered with a 4 x 4 Bayer matrix; for every 4 x 8 cell the best three colours out of the six most frequent are chosen, black is the common background.

## Sprite Multiplexer
Up to 32 virtual sprites are sorted per frame with a bucket sort by their Y coordinate and distributed to the eight hardware sprites by a chain of raster interrupts. The sprite lists are double buffered: the main loop prepares the next frame while the interrupts display the current one. A separate raster interrupt draws the black HUD rows at the top of the screen. It is triggered two lines before the end of the HUD, waits for raster line 67, where text row 2 and the play area begin, and switches the background colour on cycle 6 to 12 of that line, in the left border before the display window and before the badline halts the CPU.

## Fish Behaviour
Each fish has a type, a size class, a speed and a swimming pattern. Normal fish cross the screen on a gently wobbling sine path, jellyfish bob up and down, predators follow the height of the player. Eating is decided by comparing the size classes, the bounding boxes are tested in software. The growth bar, the size changes and the FRENZY timer are handled in `player.asm` and `fish.asm`.

## Scenery
The seabed of each zone (corals, kelp, tube worms, rocks, treasure chest) is made of multicolour characters. `tools/gscene.py` draws the scenery, cuts it into characters, removes duplicates and stores the result compactly. The water surface at the top is animated as well.

## Loaders
All three loaders share the same crunched game image. The game is packed with [TSCrunch](https://github.com/tonysavon/TSCrunch) into an image that can be decrunched in place, i.e. it is loaded directly below its final position and unpacked onto itself.

- **Disk:** the boot file transfers its drive code into the 1541 via `M-W` commands and starts it. The drive reads the sectors of the data file and sends every byte as four 2-bit pairs over the CLK and DATA lines of the serial bus. Each byte starts with a handshake, the four pairs follow with cycle-exact timing. The drive disables its interrupts before it signals that it is ready, so no drive IRQ can delay the transfer. Until the loading picture appears, the screen is off and the C64 waits for the handshake in a tight loop. With the picture on, badlines would steal the cycles of a transfer, so the C64 only starts a byte on raster lines that are not followed by a badline within the transfer time. The loader works on PAL and NTSC machines. Both files are written with a sector interleave matched to the transfer speed.
- **Cartridge:** the boot code in bank 0 is started via the `CBM80` signature, copies the crunched image bank by bank from `$8000-$9FFF` into RAM, disables the cartridge by setting bit 7 of `$DE00` and jumps into the decruncher.
- **Tape:** a small boot program in standard KERNAL format is loaded first. It contains the turbo loader, which distinguishes short and long pulses with a CIA timer (threshold 280 cycles), assembles the bytes and verifies the loaded data with an XOR checksum. If the checksum does not match, the motor is stopped and the border turns red. Since the turbo loader measures the pulses with a timer, badlines do not disturb it.

On disk and tape, the data file starts with the loading picture, followed by the crunched game. The loaders do not copy the picture, they write it straight to its final places while it streams in: the bitmap to `$E000-$FFFF`, the screen to `$C000-$C3FF` (with the background colour at `$C3E8`) and the colours directly into the colour RAM at `$D800`. The pointer is switched at three page boundaries, which costs nothing in the byte loop. After the colours, `showpic.asm` switches the VIC to bank 3 and multicolour bitmap mode, and the rest of the file, the crunched game, goes to its normal load address. Before the game is decrunched, the screen is switched off again. A long copy routine in the middle of the stream is not possible: the tape loader would miss pulses, and on disk the drive would have to wait.

![gulp_boss1.png](documentation/gulp_boss1.png)

# Source Code
## Assembler Sources
The game is written in 6502 assembler for [64tass](https://sourceforge.net/projects/tass64/). `main.asm` includes all other files.

| File | Lines | Content |
|:-|-:|:-|
| `src/main.asm` | 283 | memory map, constants, variables, segment layout, includes |
| `src/game.asm` | 695 | game flow: zones, levels, boss levels, lives, pause, cheat keys |
| `src/player.asm` | 374 | player fish: inertia movement, three sizes, stun, death |
| `src/fish.asm` | 806 | fish: spawning, swimming patterns, eating, jellyfish, clam, bubbles |
| `src/boss.asm` | 271 | the giant hunters (4 sprites, 48 x 42 pixels) and the POWER BITE |
| `src/hud.asm` | 218 | score, lives, level, growth bar and messages |
| `src/irq.asm` | 447 | menu IRQ, game IRQ with sprite multiplexer and HUD rows |
| `src/screens.asm` | 932 | title screen, stage intro, game over, ending, credits, hiscore entry |
| `src/sound.asm` | 495 | SID music player (3 voices, instruments, arpeggios, vibrato) and sound effects on voice 3 |
| `src/util.asm` | 227 | text output, BCD score handling, random numbers, keyboard scan, joystick |

## Python Tools
The Python scripts generate all data of the game and package the distribution formats.

| File | Content |
|:-|:-|
| `tools/ggen.py` | build script for all generated data: charset, sprites, scenery, tables |
| `tools/gfx.py` | shared graphics helpers and font |
| `tools/ggfx.py` | original sea creatures: player, fish, predators, bosses, jellyfish, clam, title logo; takes the creatures from `tools/art/sprites.json` if present |
| `tools/gscene.py` | seabed scenery per zone (multicolour characters, deduplicated) |
| `tools/music.py` | music and sound effect compiler |
| `tools/gmusic.py` | all compositions of GULP! |
| `tools/package.py` | crunches the game and builds D64, BIN and CRT |
| `tools/d64.py` | minimal D64 image writer with custom sector interleave |
| `tools/crt.py` | writes the VICE CRT container for the Magic Desk ROM |
| `tools/mktap.py` | TAP v1 writer: KERNAL boot file plus turbo data block |
| `tools/art/build_art.py` | converts the generated images in `tools/art/src` into all creature frames (`sprites.json`) |
| `tools/art/c64conv.py` | image to multicolour sprite converter (three colour classes, coverage scaling) |
| `tools/art/koala.py` | image to multicolour bitmap converter for the loading picture (`loading_bmp.bin`, `loading_scr.bin`) |

# Compiling the Source Code
## Requirements
- [64tass](https://sourceforge.net/projects/tass64/) cross assembler (version 1.59 or newer)
- [Python 3](https://www.python.org/) (only the standard library is needed for the build)
- [TSCrunch](https://github.com/tonysavon/TSCrunch) by Antonio Savona for crunching the game

## Building
The charsets, the scenery, all tables and the music are generated by Python scripts at build time. The creatures and the loading picture come from the converted files in `tools/art` (`sprites.json`, `loading_bmp.bin`, `loading_scr.bin`), which are part of the repository. To convert the images again, run `python3 tools/art/build_art.py` and `python3 tools/art/koala.py tools/art/src/loading.png tools/art/loading` (needs Pillow and NumPy). A single script creates the game and all five distribution formats:
```
cd sources
./build.sh
```
If `tscrunch` is not in your `PATH`, pass its location: `TSCRUNCH=/path/to/tscrunch ./build.sh`. The finished files are placed in `sources/build/release`. Intermediate files (listings, label files, generated data) remain in `sources/build`, the label file `gulp.lbl` is handy for debugging with the VICE monitor.

The build runs the following steps:
1. `tools/ggen.py` generates the charset, the sprites, all tables, the level data and the music into `build/`.
2. `64tass` assembles `src/main.asm` into the uncompressed game `build/gulp.prg` (start address `$0810`).
3. `tools/package.py` crunches the game with TSCrunch into an in-place decrunching image, puts the loading picture in front of it for disk and tape and builds the D64 (with boot loader), the BIN and the CRT.
4. TSCrunch creates the self-extracting single file PRG.
5. The tape boot loader is assembled and `tools/mktap.py` writes the TAP image.

## Folder Structure
```
sources/
├── build.sh            build script for all formats
├── src/                6502 assembler sources (64tass)
│   ├── main.asm        memory map, includes
│   ├── game.asm        game flow
│   ├── fish.asm        fish behaviour
│   ├── player.asm      player fish
│   ├── ...             see table above
│   └── loader/
│       ├── boot.asm    disk boot program + 1541 drive code (2-bit fastloader)
│       ├── cart.asm    Magic Desk cartridge boot code
│       ├── tapeboot.asm turbo tape boot loader
│       ├── showpic.asm  switches the loading picture on and off
│       └── decrunch.asm TSCrunch in-place decruncher
└── tools/              Python build tools
    ├── ggen.py         generates all game data
    ├── ggfx.py         sprites
    ├── gscene.py       scenery
    ├── gmusic.py       music
    ├── gfx.py          graphics helpers
    ├── music.py        music compiler
    ├── package.py      crunching, D64, BIN and CRT creation
    ├── d64.py          minimal D64 writer with custom sector interleave
    ├── crt.py          Magic Desk CRT file writer
    ├── mktap.py        TAP image writer (KERNAL boot file + turbo blocks)
    └── art/            generated images and their C64 conversion
        ├── src/        source images (downscaled)
        ├── build_art.py, c64conv.py, koala.py
        ├── gulp_sprites.json  C64 Pixel Studio project with the hand-edited sprites
        └── sprites.json, loading_bmp.bin, loading_scr.bin
```

# Using the Binaries
The [binaries](binaries/) folder contains the game in five ready-to-use formats. All of them start the same game; they only differ in the medium and the loader.

| File | Format | Loader | Typical use |
|:-|:-|:-|:-|
| `gulp.d64` | 1541 disk image | own 2-bit fastloader with loading picture (~18 s) | emulators, real 1541 floppy, Ultimate 64/II |
| `gulp.crt` | Magic Desk cartridge (VICE CRT) | copies from ROM, starts in ~1 s | emulators, Ultimate 64/II, Kung Fu Flash |
| `gulp.bin` | raw 64 KB Magic Desk ROM | as above | burning an (E)EPROM for a real cartridge |
| `gulp.prg` | single self-extracting PRG | standard KERNAL loader | emulators, SD2IEC, any file based device |
| `gulp.tap` | tape image (TAP v1) | own turbo loader with loading picture (~1:25 min) | emulators, Tapuino, real datasette |

## D64 - Disk Image with Fastloader
Load and start the game with:
```
LOAD"*",8,1
RUN
```
The first file is a tiny boot program. It uploads its own drive code into the 1541, which then sends the crunched game file (the second directory entry, `gulp data`) with a 2-bit protocol to the C64. The loading picture appears after a few seconds, then the game is decrunched in place and starts automatically. Loading takes about 18 seconds including the picture, instead of about a minute with the standard loader.

Because the fastloader runs code inside the floppy drive, it needs a real 1541/1541-II/1571 or an accurate drive emulation (VICE with "True Drive Emulation", Ultimate 64/II, Pi1541). Pure file-based devices like the [SD2IEC](https://github.com/wagiminator/C64-Collection/tree/master/C64_SD2IEC_LP) cannot run drive code; please use the PRG file there.

**In an emulator:** drag and drop the D64 onto [VICE](https://vice-emu.sourceforge.io/) or open it in the [C64 Emulator Web App](https://wagiminator.github.io/apps/c64-emulator/) directly in your browser.

**On a real floppy disk:** write the D64 to a disk with a [DiskBuddy64](https://github.com/wagiminator/C64-Collection/tree/master/C64_DiskBuddy64), [DiskMaster64](https://github.com/wagiminator/C64-Collection/tree/master/C64_DiskMaster64) or [DumpMaster64](https://github.com/wagiminator/C64-Collection/tree/master/C64_DumpMaster64) adapter, either with the Python tools of the respective adapter or directly from the browser with the [C64 Disk Transfer Web App](https://wagiminator.github.io/apps/d64-transfer/). Alternatively, an [xu1541](https://github.com/wagiminator/C64-Collection/tree/master/C64_xu1541) with OpenCBM can be used. If you want to have a look at the disk structure or add the game to your own disk image, use the [C64 Disk Viewer](https://wagiminator.github.io/apps/d64-viewer/) and the [C64 Disk Editor](https://wagiminator.github.io/apps/d64-editor/).

## CRT and BIN - Magic Desk Cartridge
The game is also available as a 64 KB cartridge in Magic Desk format (eight 8 KB banks, bank register at `$DE00`). After switching on, the boot code in bank 0 copies the crunched game into RAM, switches the cartridge off and decrunches the game. It is ready about one second after power-on.

**In an emulator or on modern hardware:** the CRT file can be attached in VICE (`File` -> `Attach cartridge image`), in the [C64 Emulator Web App](https://wagiminator.github.io/apps/c64-emulator/), on an Ultimate 64/II or a Kung Fu Flash.

**As a real cartridge:** the BIN file is the raw 64 KB ROM image. Burn it into a 27C512/28C512 (E)EPROM and plug it into the [C64 64k/256k Cartridge](https://github.com/wagiminator/C64-Collection/tree/master/C64_Cartridge_64k_256k). For programming the (E)EPROM, a TL866/T48 programmer can be used together with the [XGecu Memory Programmer Web App](https://wagiminator.github.io/apps/tinypro/) or the Python tool [tinypro](https://pypi.org/project/tinypro/). If you want to combine several games on one cartridge with a selection menu, put the PRG files into the [C64 Cartridge Builder Web App](https://wagiminator.github.io/apps/cart-builder/).

## PRG - Single File
The PRG is the complete game as one self-extracting file. Load it with:
```
LOAD"GULP",8
RUN
```
It works with every device that can load files with the standard KERNAL routines, e.g. an [SD2IEC](https://github.com/wagiminator/C64-Collection/tree/master/C64_SD2IEC_LP), an Ultimate 64/II, a Kung Fu Flash or a real floppy disk (copy it onto a disk with the [C64 Disk Editor](https://wagiminator.github.io/apps/d64-editor/) and the [C64 Disk Transfer Web App](https://wagiminator.github.io/apps/d64-transfer/)). Since the standard loader is slow, loading from a real 1541 takes considerably longer than the D64 version. A fastload cartridge like the [C64 FreeLoad Cartridge](https://github.com/wagiminator/C64-Collection/tree/master/C64_Cartridge_FreeLoad) speeds this up nicely. In emulators the PRG can simply be autostarted.

## TAP - Tape Image with Turbo Loader
Insert the tape (or attach the TAP file in your emulator), then press `SHIFT` + `RUN/STOP` (or type `LOAD` and later `RUN`) and press PLAY on the datasette. The KERNAL first loads a small boot loader. This turbo loader then switches the datasette motor on again and reads the crunched game in its own pulse format (bit 0 = 208 cycles, bit 1 = 352 cycles). Coloured stripes in the border show the loading progress until the loading picture is complete, a red border indicates a loading error. The whole process takes about 1:25 minutes instead of about eight minutes with the standard KERNAL loader.

**In an emulator:** attach the TAP file to the datasette in VICE or load it into the [C64 Emulator Web App](https://wagiminator.github.io/apps/c64-emulator/).

**With a datasette emulator:** copy the TAP file onto the SD card of a [Tapuino](https://github.com/wagiminator/C64-Collection/tree/master/C64_Tapuino).

**On a real cassette:** record the TAP file onto a tape with a [TapeBuddy64](https://github.com/wagiminator/C64-Collection/tree/master/C64_TapeBuddy64), [TapeDump64](https://github.com/wagiminator/C64-Collection/tree/master/C64_TapeDump64) or [DumpMaster64](https://github.com/wagiminator/C64-Collection/tree/master/C64_DumpMaster64), either with the Python tools of the respective adapter or directly from the browser with the [C64 Tape Transfer Web App](https://wagiminator.github.io/apps/tap-transfer/).

# References, Links and Notes
1. [64tass Cross Assembler](https://sourceforge.net/projects/tass64/)
2. [TSCrunch by Antonio Savona](https://github.com/tonysavon/TSCrunch)
3. [VICE - the Versatile Commodore Emulator](https://vice-emu.sourceforge.io/)
4. [C64 Emulator Web App](https://wagiminator.github.io/apps/c64-emulator/)
5. [C64 Disk Transfer Web App](https://wagiminator.github.io/apps/d64-transfer/)
6. [C64 Tape Transfer Web App](https://wagiminator.github.io/apps/tap-transfer/)
7. [C64 Cartridge Builder Web App](https://wagiminator.github.io/apps/cart-builder/)
8. [XGecu Memory Programmer Web App](https://wagiminator.github.io/apps/tinypro/)
9. [C64 Collection (adapters and cartridges)](https://github.com/wagiminator/C64-Collection)
10. [Christian Bauer: The MOS 6567/6569 video controller (VIC-II)](https://www.zimmers.net/cbmpics/cbm/c64/vic-ii.txt)
11. [Codebase64 Wiki](https://codebase64.org/)
12. [Higgsfield (image generation for the creatures and the loading picture)](https://higgsfield.ai/)

![gulp_loading.png](documentation/gulp_loading.png)
![gulp_level2a.png](documentation/gulp_level2a.png)
![gulp_boss3.png](documentation/gulp_boss3.png)

# License
![license.png](https://i.creativecommons.org/l/by-sa/3.0/88x31.png)

This work is licensed under Creative Commons Attribution-ShareAlike 3.0 Unported License.
(http://creativecommons.org/licenses/by-sa/3.0/)
