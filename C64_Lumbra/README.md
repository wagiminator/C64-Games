# LUMBRA - Two Worlds Shoot'em-up for the Commodore C64
LUMBRA is a horizontally scrolling shoot'em-up for the Commodore C64 with a twist: every level exists twice, as a world of light and as its own shadow, and a press of the fire button changes between them. A shock wave runs from the ship across the screen and turns the landscape, the sky, the enemies and even the end boss into their counterparts. Walls, foes and shots of one world are only grey ghosts in the other. Six worlds with their own theme, enemies, music and end boss, a story told in pictures and a playable final scene fit on one disk side. The game is written from scratch in 6502 assembler; all graphics, characters and music are original. The pictures, the bosses and the landscapes were drawn with [Higgsfield](https://higgsfield.ai/) image generation and converted into C64 graphics by the scripts in `sources/tools`.

- Six worlds, each one in a light and a shadow version, plus a playable final scene
- World change at any time with a wave that runs over the screen line by line
- Six huge end bosses made of characters, with a different body in each world
- Background story with full screen pictures and text that is typed while the next world is loading
- Up to four landscape bands with independent speeds plus two character parallax layers
- Flicker-free sprite multiplexer, status display in the opened lower border
- Eleven tunes and sound effects with an own SID player; the music goes on while loading
- Weapons that are upgraded separately in each world, and the Nova, a discharge that clears both worlds
- Own fastloader with random access, about 130 KB of crunched data on one disk side

![lumbra_cover.jpg](documentation/lumbra_cover.jpg)
![lumbra_title.png](documentation/lumbra_title.png)

# How to Play
## Story
The star Lumbra gave two worlds their day: one of light, one of shadow. Then a dark heart tore the star in two. Your ship is the only one that can cross the tear. Fly through six worlds, find the heart and put the star together again.

## Controls
Plug a joystick into **port 2**.

| Input | Action |
|:-|:-|
| Joystick | move the ship in eight directions |
| Fire (press) | change between light and shadow |
| Fire (hold) | fire the Nova when the NOVA bar is full |

The ship shoots by itself all the time, so the fire button is free for the change of the world.

## Two Worlds
What you see in grey belongs to the other world: it cannot hurt you, and you cannot hit it. This is a shield and a weapon at the same time. If a wall blocks the way, change the world. If a swarm of bullets comes towards you, change the world. But the other side has its own walls and its own enemies, and some of them exist in both. Right after a change the ship is protected for a very short moment.

![lumbra_world1_light.png](documentation/lumbra_world1_light.png)
![lumbra_world1_shadow.png](documentation/lumbra_world1_shadow.png)

## Weapons and Capsules
The ship has two weapons: a straight, strong gun in the light and a fan in the shadow. Both have four levels. Carriers leave a capsule behind when they are shot.

| Capsule | Effect |
|:-|:-|
| Power | upgrades the weapon of the world you are in; if it is complete, the weapon of the other world |
| Energy (every third capsule) | gives back one unit of energy and charges the Nova |

Destroyed enemies charge the **Nova**. When the bar is full, hold the fire button for half a second: the discharge hits everything on the screen, in both worlds.

The ship has five units of energy. You start with four ships and get another one for every finished world. After the last ship you have ten seconds to press fire and go on in the same world with a new score.

## Worlds
| World | Name | Light | Shadow | End boss |
|:-:|:-|:-|:-|:-|
| 1 | Coral Sky | islands in the sunset | glowing night | golden dragon / its skeleton |
| 2 | Clockwork Foundry | brass machine | molten furnace | mechanical giant / its burning core |
| 3 | Tempest Sea | storm above the waves | the deep below them | angler fish with a lantern |
| 4 | Ink World | ink on white paper | chalk on a blackboard | the hand of the author |
| 5 | READY. | BASIC screen | machine code | the chip that dreams all this |
| 6 | The Seam | a field of stars | a sea of light | the dark heart |

World 6 shows both sides at the same time, divided by a moving line. Every world has its own rule. Pistons exist in one world only, walls are drawn in the light while they are rubbed out in the shadow, and in the last world the fire button swaps the two halves of the screen. The bosses have a weak point, which can be in a different place in each world. What happens after the dark heart is not told here.

![lumbra_worlds.png](documentation/lumbra_worlds.png)
![lumbra_bosses.png](documentation/lumbra_bosses.png)

## Hidden Cheat
Type `MANFRED` on the title screen. Your ship is now invincible, the keys `1` to `6` on the title screen select the start world and `N` during the game skips to the next one.

# How it Works
## Memory Map
| Address | Content |
|:-|:-|
| `$0400-$07FF` | resident loader |
| `$0800-$56FF` | engine: game flow, scrolling, multiplexer, objects, player, boss arena, sound |
| `$5800-$9DFF` | level block: tables, map, events, enemy scripts, boss, music, level code (picture buffer while loading) |
| `$9E00-$AEFF` | speed code, generated at the start of every level |
| `$B000-$B3FF` | event lists of the raster interrupts (double buffered) |
| `$B400-$BFFF` | strip and boss buffers, variables |
| `$C000-$C7FF` | screens A and B (VIC bank 3) |
| `$C800-$DFFF` | sprites (partly in the RAM below the I/O area) |
| `$E000-$EFFF` | two charsets: light and shadow |
| `$F000-$FFBF` | more sprites |

## The Change of the World
Both worlds use the same screen codes. Only the charset, the character attributes (colour, solid, weak) and the colours are different, so the map exists only once. A row of the screen shows the light or the shadow world, depending on the charset that is selected in `$D018` when the raster beam gets there. The wave starts at the row of the ship and grows by some rows per frame in both directions. The list of raster zones is built again from the state of the rows, and the rows that changed get their new colours in the colour RAM. In world 6 the same technique runs all the time: the border between the worlds moves over the screen like a slow wave.

## Scrolling and Parallax
The screen is divided into up to four bands with an own speed. Each band has its own fine scroll register, its own buffer state and its own multicolours; the raster interrupts write `$D016`, `$D018`, `$D021`, `$D022` and `$D023` at the border of a band. The main band contains the landscape. Its next position is prepared in the hidden screen with generated copy code while the visible screen is fine scrolled. The other bands are strips that repeat: clouds, waves, gears, reefs. Behind the landscape two more layers move at a half and a quarter of the speed. They consist of characters whose definition is rotated pixel by pixel in the charset.

The colour RAM cannot be double buffered. The background characters have one colour per row, and only the places where the colour changes from landscape to background have to be written after a coarse step. The engine keeps a list of these places instead of moving 1000 colour cells.

## Stable Colour Changes
CIA timer A counts in step with the raster lines (63 cycles). An interrupt that has to change a colour reads this timer, knows how late it is and waits in a slide of one-cycle steps, so the write happens in the invisible part of the line. If the CPU is late because of the sprites, it skips the slide. In the boss arena the picture moves vertically, so a badline can fall on the line of a colour change. In this case the write is placed right behind the stolen cycles.

## Sprite Multiplexer
Sprite 0 always belongs to the ship, the other seven are used again and again for enemies, bullets, capsules and explosions. The main loop sorts the objects by their Y coordinate (an insertion sort that starts with the order of the last frame) and merges the sprite changes and the raster zones into one list of events. The interrupts only play this list, so a colour change and a sprite change can never get into each other's way. The list is double buffered. If the main loop does not finish in time, the scroll registers are still updated and only the sprites wait for a frame. The status display consists of sprites in the opened lower border.

## End Bosses
The bosses are not sprites but objects of up to 22 x 16 characters, with a separate picture for each world. They move freely in all directions with the fine scroll registers. The next position is drawn into the hidden screen in advance, seven rows per frame. The flight paths were checked with a simulation (`tools/bosspath.py`), so that the next picture is always finished in time and the boss never has to wait. The colour bands of the sky stand still meanwhile.

## Enemies
Every enemy is a small program in a byte code with commands like `VEL`, `SIN`, `WAIT`, `FIRE`, `HOMEY`, `AIM`, `IFDIM` and `LOOP`. The programs are written as readable text in the level files. Shots of the ship are characters that are drawn into the landscape and taken out again in every frame.

## Sound
The music player in `sound.asm` plays the data of the music compiler (`tools/music.py`) with instruments, pulse width modulation, filter sweeps, arpeggios, vibrato, slides and drums. A hard restart two frames before each note makes sure that no attack is delayed by the envelope generator of the SID. The sound effects take over voice 3 for a moment.

## Loader
The boot program uploads its own code into the 1541. This code can load any file on request: the C64 sends the track and sector of the first block over the CLK and DATA lines, the drive reads the file and sends every byte as four 2-bit pairs. The transfer is interrupted between two bytes only, so the music, the text and the picture can go on. While a picture is visible, a byte is only started on raster lines that are not followed by a badline. All blocks are packed with [TSCrunch](https://github.com/tonysavon/TSCrunch) and decrunched in place.

![lumbra_story.png](documentation/lumbra_story.png)

# Source Code
## Assembler Sources
The game is written in 6502 assembler for [64tass](https://sourceforge.net/projects/tass64/). `main.asm` includes the other files of the engine.

| File | Lines | Content |
|:-|-:|:-|
| `src/main.asm` | 409 | level start, main loop, level events, cheat keys |
| `src/defs.asm` | 317 | constants, memory map, variables |
| `src/front.asm` | 648 | game flow, title, story pictures, continue, ending |
| `src/irq.asm` | 630 | raster event chain, stable splits, HUD border, frame handover |
| `src/mux.asm` | 246 | sprite sorting, event list of the next frame |
| `src/scroll.asm` | 1052 | bands, map, colour RAM, character parallax, world wave, raster zones |
| `src/objects.asm` | 1193 | enemies, byte code interpreter, enemy bullets, collisions |
| `src/player.asm` | 996 | ship, world change, weapons, Nova, score, status display |
| `src/arena.asm` | 754 | boss arena: drawing, movement and phases of the end bosses |
| `src/sound.asm` | 672 | SID music player and sound effects |
| `src/boot.asm` | 533 | boot program, resident loader, 1541 drive code |
| `src/decrunch.asm` | 149 | TSCrunch in-place decruncher |

## Python Tools
| File | Content |
|:-|:-|
| `tools/build.py` | main build script: engine, levels, story pictures and texts, disk image |
| `tools/lum.py` | level compiler: tiles, sprites, map, events, enemy byte code |
| `tools/lvl.py` | building blocks for the levels: parallax layers, bands, landscape, bosses |
| `levels/level1.py` ... `level7.py` | the six worlds and the final scene |
| `tools/pics.py` | converts pictures into multicolour bitmaps and into the character bosses |
| `tools/gfx.py`, `common.py`, `enemies.py`, `font.py` | ship, enemies, explosions, capsules and characters |
| `tools/music.py`, `songs.py` | music compiler and all tunes |
| `tools/bosspath.py` | simulation of the boss movement |
| `tools/tables.py` | sine and other tables |
| `tools/d64.py` | D64 writer with custom sector interleave |
| `tools/art/src/` | source images (downscaled) |

# Compiling the Source Code
## Requirements
- [64tass](https://sourceforge.net/projects/tass64/) cross assembler (version 1.59 or newer)
- [Python 3](https://www.python.org/) with NumPy, SciPy and Pillow (the pictures are converted during the build)
- [TSCrunch](https://github.com/tonysavon/TSCrunch) by Antonio Savona

## Building
```
cd sources
./build.sh
```
If `tscrunch` is not in your `PATH`, pass its location: `TSCRUNCH=/path/to/tscrunch ./build.sh`. The finished disk image is `sources/build/release/lumbra.d64`. For tests, `python3 tools/build.py -d -t 3` creates `build/test.d64`, which starts in world 3 at once.

# Using the Binary
The game loads its worlds from disk while you play, therefore it is available as disk image only (no cartridge, tape or single file). Load and start it with:
```
LOAD"*",8,1
RUN
```
The title picture appears after a few seconds, and the game is ready after about 13 seconds. A world is loaded in about 7 seconds while the story is told. Leave the disk in the drive. LUMBRA needs a **PAL** machine.

Because the loader runs code inside the floppy drive, it needs a real 1541 or an accurate drive emulation as **device 8**. Pure file-based devices like the [SD2IEC](https://github.com/wagiminator/C64-Collection/tree/master/C64_SD2IEC_LP) cannot run drive code. The game was tested in the [C64 Emulator Web App](https://wagiminator.github.io/apps/c64-emulator/) and in VICE with true drive emulation.

**In an emulator:** drag and drop the D64 onto [VICE](https://vice-emu.sourceforge.io/) (with true drive emulation) or [start it directly in your browser](https://wagiminator.github.io/apps/c64-emulator/?file=https://raw.githubusercontent.com/wagiminator/C64-Games/main/C64_Lumbra/binaries/lumbra.d64).

**On a real floppy disk:** write the D64 to a disk with a [DiskBuddy64](https://github.com/wagiminator/C64-Collection/tree/master/C64_DiskBuddy64), [DiskMaster64](https://github.com/wagiminator/C64-Collection/tree/master/C64_DiskMaster64) or [DumpMaster64](https://github.com/wagiminator/C64-Collection/tree/master/C64_DumpMaster64) adapter, either with the Python tools of the respective adapter or directly from the browser with the [C64 Disk Transfer Web App](https://wagiminator.github.io/apps/d64-transfer/).

# References, Links and Notes
1. [64tass Cross Assembler](https://sourceforge.net/projects/tass64/)
2. [TSCrunch by Antonio Savona](https://github.com/tonysavon/TSCrunch)
3. [VICE - the Versatile Commodore Emulator](https://vice-emu.sourceforge.io/)
4. [C64 Emulator Web App](https://wagiminator.github.io/apps/c64-emulator/)
5. [C64 Disk Transfer Web App](https://wagiminator.github.io/apps/d64-transfer/)
6. [C64 Collection (adapters and cartridges)](https://github.com/wagiminator/C64-Collection)
7. [Christian Bauer: The MOS 6567/6569 video controller (VIC-II)](https://www.zimmers.net/cbmpics/cbm/c64/vic-ii.txt)
8. [Codebase64 Wiki](https://codebase64.org/)
9. [Higgsfield (image generation for the pictures, bosses and landscapes)](https://higgsfield.ai/)

# License
![license.png](https://i.creativecommons.org/l/by-sa/3.0/88x31.png)

This work is licensed under Creative Commons Attribution-ShareAlike 3.0 Unported License.
(http://creativecommons.org/licenses/by-sa/3.0/)
