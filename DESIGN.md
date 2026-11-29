# SPROUT — design and integration contract

An original single-screen garden platformer for the Clementina 6502
computer, in the spirit of late-1980s console games where a little hero
gathers every item on a screen, avoids or stomps the creatures there, and
then reaches the goal that opens. Everything here (name, characters, story,
art, music, stages) is original to this project.

The engine is 65C02 assembly (`src/main.s` and `src/engine/*.s`). The only
BASIC is the SDK-generated loader (`BOOT.BAS` BRUNs `SPROUT.PRG`), which then
owns the machine and loads everything else from the card's `ASSETS` folder
with the Clementina library.

## Story

Sprout, a seedling with a leaf on his head, gathers the berries of five
gardens before winter. Thorne, a bramble imp, wants the harvest for himself
and chases Sprout through the later stages. Each stage's door opens once
every berry is picked. Five worlds of six stages: MEADOW, ORCHARD, BURROW,
CANOPY and FROST (30 stages).

## Parts and ownership

| Part | Files | Produces |
| --- | --- | --- |
| Art | `tools/gen_art.py` (+ `tools/_artlib.py`) | palettes, palette config, `tileset:sprites`, `tileset:ui`, `tileset:world1..5`, `background:title`, `background:panel`, `src/gen/art.inc`, `tools/previews/` |
| Music | `tools/gen_music.py` | instruments, 11 songs, 11 sounds, `src/gen/music.inc` |
| Stages | `tools/levels.txt`, `tools/gen_levels.py` | `src/gen/levels.inc`, `tools/previews/levels/` |
| Engine | `src/main.s`, `src/engine/*.s`, `link.cfg`, `tools/manifest.tmpl`, `tools/make_manifest.py` | the program |
| Tests | `tools/plan.py`, `tools/playplan.mjs`, `tools/drive.mjs`, `checks/code.json` | routes and replays |

Generated `.inc` files say so on their first line; regenerate, never edit.
Generators are Python 3 (standard library only) and deterministic.

## Screen

- 320 x 200, background table 0, viewport mode 0 (40 x 25 tiles), no scroll.
- **Field**: 16 x 12 cells of 16 x 16 px = 256 x 192, table columns 0-31,
  rows 1-24. Cell (c, r) is tiles (2c, 2r+1), (2c+1, 2r+1), (2c, 2r+2),
  (2c+1, 2r+2). Field pixel (x, y) is screen pixel (x, y + 8).
- Row 0 and columns 32-39 are the dark HUD panel (UI tiles, alternate CHR
  bit, `PAL_HUD`): score, top, stage, time, berries left, lives, world.
- During play: `SetChrBanks bg=4, bgAlt=3, sprites=2`. Title and panels:
  `bg=3, bgAlt=4`.

## CHR banks

| Bank | Tileset | Use |
| --- | --- | --- |
| 2 | `tileset:sprites` | every sprite |
| 3 | `tileset:ui` | font (ASCII 32-95), HUD icons, frame, logo (96+) |
| 4 | current world | copied from `tileset:world1..5` (kept in MIA RAM) with `UseTileset` |

World tiles (same layout in every world; a block is 4 tiles TL TR BL BR):
`T_SKY` 0, `T_SKY2` 4 (cloud / roots / stars / snow), `T_GROUND` 8 (8
variants: v = above-open | left-open<<1 | right-open<<2, at `T_GROUND + 4v`),
`T_LEDGE` 40, `T_SPRING` 44, `T_SPRING_DN` 48, `T_THORN` 52, `T_CRUMBLE` 56,
`T_CRACK` 60, `T_DECOR1` 64 (plant), `T_DECOR2` 68 (hanging), `T_BERRY` 72,
`T_GEM` 76, `T_DOOR` 80 (16 x 32: top block then bottom block), `T_DOOR_OPEN`
88, `T_ICE` 96.

## Palettes (16 banks x 8 RGB565)

| Bank | Use |
| --- | --- |
| 0 `PAL_UI`, 1 `PAL_HI` | text on dark screens (font 5-7) |
| 2 `PAL_HUD` | HUD panel and icons |
| 3 `PAL_LOGO` | title logo (colour 0 = meadow sky) |
| 4-9 | world banks `PAL_SKY`, `PAL_GROUND`, `PAL_LEDGE`, `PAL_THORN`, `PAL_ITEM`, `PAL_DOOR`; rewritten per world from `theme_pal`; colour 0 of all six is the sky |
| 10 `PAL_PLAYER` | Sprout |
| 11 `PAL_CRITTER` | beetle, hopper, bee |
| 12 `PAL_SPIKY` | thistle |
| 13 `PAL_THORNE` | Thorne |
| 14 `PAL_FX` | puffs, sparkles |
| 15 `PAL_SPARK` | score numbers |

Colour 5 of `PAL_ITEM` cycles (`shine_pal`) so berries glint.

## Sprites (bank 2, all facing right; the engine mirrors for left)

`SP_PLAYER` 0 (frames `PF_STAND, PF_WALK1, PF_WALK2, PF_JUMP, PF_FALL,
PF_HURT, PF_CHEER`), `SP_BEETLE` 32 (walk 2, flat), `SP_HOPPER` 48 (sit,
crouch, leap), `SP_BEE` 64 (2), `SP_THISTLE` 80 (2), `SP_THORNE` 96 (walk 2,
jump, stunned), `SP_POOF` 112 (3), `SP_SPARK` 128 (2), `SP_POINTS` 136 (100,
200, 500, 1000, 1UP; 16 x 8 each).

## Stages (`tools/levels.txt` → `src/gen/levels.inc`)

Text, 16 x 12 characters per stage (see the legend at the top of the file):
open, ground, ledge (one-way), spring, thorns, crumbling block, ice, two
decorations, berry, gem, Sprout's start, the door (bottom cell; the cell
above must be open), and the enemies beetle, hopper, bee, thistle, Thorne
(at most 7). Encoded per stage: world, time (s), player cell, door cell,
berry count, enemy count, (kind, cell) pairs, 96 bytes of cells (two
nibbles each). `gen_levels.py` rejects a stage whose berries or door the
player physics cannot reach.

## Rules (engine)

- Physics in 1/16 px per frame: walk 24, acceleration 2 (4 when turning on
  the ground), stopping 3 (1 in the air, 1 on ice), gravity 4, falls at most
  80, jump -84 (about 3 cells; releasing the button early cuts the jump to
  -24), springs -100 or -124 with the button held (about 7 cells). Ledges
  are stood on and jumped through; ground, crumbling blocks and ice are
  solid. A crumbling block cracks when stood on and is gone 28 frames later.
  Coyote time 6 frames, jump buffer 5.
- Picking every berry opens the door; entering it clears the stage and the
  time left scores 10 a second. Berries 50, gems 1000.
- Stomping: beetle 100, hopper 200, bee 500; Thorne is only flattened for
  2.5 s (200). Thistles cannot be stomped. Touching an enemy, the lower part
  of thorns, falling into a pit or running out of time loses a Sprout.
- 3 Sprouts, one more every 20,000 points. A lost Sprout restarts the stage.
- Start pauses. Cheats build (`make_manifest.py --cheats`): Select clears the
  stage and enemies never hurt.

## Audio

Every song uses all four voices: 0 lead, 1 harmony, 2 bass, 3 percussion
(pan 0). Sound effects borrow voice 3. Songs: `Title`, `Start`, `World1-5`
(loops), `Clear`, `Miss`, `GameOver`, `Ending`. Sounds: `Jump`, `Spring`,
`Stomp`, `Berry`, `Gem`, `Door`, `Crumble`, `Life`, `Pause`, `Select`,
`Tick`.

## Controls

Arrows / WASD / d-pad move; Z, Space or X (pad A or B) jump; Enter (Start)
starts and pauses. On the world screen Left/Right choose the garden.
