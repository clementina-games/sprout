; SPROUT - a single-screen garden platformer for the Clementina 6502 computer.
;
; The SDK's generated BASIC loader (BOOT.BAS) BRUNs this program, which then
; owns the machine. Graphics, screens, songs and sound effects come from the
; card's ASSETS folder through the Clementina library.
;
; Video: background table 0 holds the 16 x 12 field of 16 px cells (columns
; 0-31, rows 1-24) drawn from CHR bank 4 (the current world's tiles), and
; the HUD panel (columns 32-39) and top strip from the UI bank 3 as the
; alternate bank. Sprout, the enemies and effects are 16 x 16 metasprites
; (bank 2). The overlay carries PAUSE and STAGE CLEAR.
; Audio: songs play on all four voices; sound effects borrow voice 3.
;
; DESIGN.md is the contract with the generated art, music and stage data.
.setcpu "65C02"
.include "assets.inc"
.include "clementina.inc"
.include "gen/music.inc"
.import __BSS_RUN__, __BSS_SIZE__
.import cl_wait
.export game_start, frame_wait, fw_after

.ifndef CHEATS
CHEATS = 0
.endif

.include "engine/defs.s"
.include "engine/vars.s"

.segment "RODATA"
.include "gen/art.inc"
.include "gen/levels.inc"
.include "engine/tables.s"

.segment "CODE"
.include "engine/text.s"
.include "engine/screens.s"
.include "engine/play.s"
.include "engine/field.s"
.include "engine/body.s"
.include "engine/player.s"
.include "engine/enemies.s"
.include "engine/sprites.s"
.include "engine/system.s"
