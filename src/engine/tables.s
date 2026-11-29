; ---------------------------------------------------------------------------
; Tables and strings
; ---------------------------------------------------------------------------
row40_lo:
  .repeat 25, i
    .byte <(i * 40)
  .endrepeat
row40_hi:
  .repeat 25, i
    .byte >(i * 40)
  .endrepeat

; per cell type: flags, first tile, palette bank
type_flags:
  .byte 0, 0, F_TOP | F_SOLID, F_TOP, F_TOP, F_HAZ, F_TOP | F_SOLID, 0, 0, F_ITEM, F_ITEM
  .byte F_TOP | F_SOLID, 0, F_TOP | F_SOLID, 0, 0
cell_tile:
  .byte T_SKY, T_SKY2, T_GROUND, T_LEDGE, T_SPRING, T_THORN, T_CRUMBLE, T_DECOR1, T_DECOR2
  .byte T_BERRY, T_GEM, T_ICE, T_DOOR, T_CRACK, T_SKY, T_SKY
cell_pal:
  .byte PAL_SKY, PAL_SKY, PAL_GROUND, PAL_LEDGE, PAL_LEDGE, PAL_THORN, PAL_GROUND, PAL_SKY, PAL_SKY
  .byte PAL_ITEM, PAL_DOOR, PAL_GROUND, PAL_DOOR, PAL_GROUND, PAL_SKY, PAL_SKY

str_world_lo: .lobytes str_w1, str_w2, str_w3, str_w4, str_w5
str_world_hi: .hibytes str_w1, str_w2, str_w3, str_w4, str_w5
str_w1:     .byte "MEADOW", 0
str_w2:     .byte "ORCHARD", 0
str_w3:     .byte "BURROW", 0
str_w4:     .byte "CANOPY", 0
str_w5:     .byte "FROST", 0

str_push:   .byte "PUSH START", 0
str_score:  .byte "SCORE", 0
str_top:    .byte "TOP", 0
str_stage:  .byte "STAGE", 0
str_world:  .byte "WORLD", 0
str_lives:  .byte "SPROUTS ", 0
str_ready:  .byte "GET READY!", 0
str_choose: .byte "CHOOSE A GARDEN", 0
str_start:  .byte "PRESS START", 0
str_pause:  .byte "PAUSE", 0
str_clear:  .byte "  STAGE CLEAR!  ", 0
str_over1:  .byte "GAME OVER", 0
str_over2:  .byte "THORNE KEEPS THE HARVEST", 0
str_newtop: .byte "A NEW TOP SCORE!", 0
str_end1:   .byte "THE HARVEST IS HOME!", 0
str_end2:   .byte "EVERY BERRY IS GATHERED", 0
str_end3:   .byte "AND THE GARDEN SLEEPS SAFE.", 0
str_end4:   .byte "THANK YOU, SPROUT!", 0
str_end5:   .byte "PRESS START", 0
