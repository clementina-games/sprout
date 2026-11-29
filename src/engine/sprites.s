; ===========================================================================
; Sprites: streamed into OAM every frame
; ===========================================================================
draw_sprites:
  jsr begin_sprites
  ; enemies first, so Sprout and the effects draw over them
  ldx #1
@obj:
  stx ob
  lda o_state,x
  bne :+
  jmp @next
: jsr obj_xy
  lda o_state,x
  cmp #OS_POOF
  bne @alive
  lda #18
  sec
  sbc o_timer,x
  ldy #0
: cmp #6
  bcc :+
  sbc #6
  iny
  bra :-
: tya
  asl a
  asl a
  adc #SP_POOF
  sta s_t
  lda #PAL_FX
  sta s_a
  stz s_f
  jsr emit_meta
  jmp @next
@alive:
  lda o_dir,x
  sta s_f
  ldy o_kind,x
  lda kind_pal,y
  sta s_a
  lda kind_tile,y
  sta s_t
  ; frame by kind
  cpy #EK_BEETLE
  bne :+
  lda o_anim,x
  lsr a
  lsr a
  lsr a
  bra @f2
: cpy #EK_THISTLE
  bne :+
  lda frames
  lsr a
  lsr a
  lsr a
  lsr a
  bra @f2
: cpy #EK_BEE
  bne :+
  lda frames
  lsr a
  lsr a
  bra @f2
: cpy #EK_HOPPER
  bne @thorne
  lda o_ground,x
  beq @f_2
  lda o_timer,x
  cmp #10
  bcs @f_0
  lda #1
  bra @fset
@thorne:
  lda o_state,x
  cmp #OS_STUN
  bne :+
  lda #3
  bra @fset
: lda o_ground,x
  beq @f_2
  lda o_anim,x
  lsr a
  lsr a
  lsr a
@f2:
  and #1
  bra @fset
@f_2:
  lda #2
  bra @fset
@f_0:
  lda #0
@fset:
  asl a
  asl a
  clc
  adc s_t
  sta s_t
  jsr emit_meta
@next:
  ldx ob
  inx
  cpx #NOBJ
  beq :+
  jmp @obj
: ; Sprout
  ldx #0
  lda o_state
  beq @fx
  lda o_y
  cmp #200
  bcs @fx
  jsr obj_xy
  lda o_dir
  sta s_f
  lda #PAL_PLAYER
  sta s_a
  jsr player_frame
  asl a
  asl a
  adc #SP_PLAYER
  sta s_t
  jsr emit_meta
@fx:
  ldx #NFX - 1
@f:
  stx ob
  lda fx_kind,x
  beq @fnext
  cmp #FX_SPARK
  bne @points
  lda fx_x,x
  sta s_x
  stz s_x+1
  lda fx_y,x
  clc
  adc #FY
  sta s_y
  stz s_y+1
  lda fx_t,x
  and #4
  adc #SP_SPARK
  sta s_t
  lda #PAL_FX
  sta s_a
  stz s_f
  jsr emit_meta
  bra @fnext
@points:
  lda fx_x,x
  sta e_x
  stz e_x+1
  lda fx_y,x
  clc
  adc #FY + 4
  sta e_y
  stz e_y+1
  lda #PAL_SPARK
  sta e_attr
  lda fx_aux,x
  asl a
  adc #SP_POINTS
  sta s_t
  jsr emit_rec
  lda e_x
  clc
  adc #8
  sta e_x
  lda s_t
  inc a
  jsr emit_rec
@fnext:
  ldx ob
  dex
  bpl @f
  jmp end_sprites

kind_pal:   .byte PAL_CRITTER, PAL_CRITTER, PAL_CRITTER, PAL_SPIKY, PAL_THORNE
kind_tile:  .byte SP_BEETLE, SP_HOPPER, SP_BEE, SP_THISTLE, SP_THORNE

; X = object: s_x, s_y its screen place
obj_xy:
  lda o_x,x
  sta s_x
  stz s_x+1
  lda o_y,x
  clc
  adc #FY
  sta s_y
  lda #0
  adc #0
  sta s_y+1
  rts

; A = Sprout's frame (PF_*)
player_frame:
  lda o_state
  cmp #OS_DYING
  bne :+
  lda #PF_HURT
  rts
: cmp #OS_CHEER
  bne :+
  lda #PF_CHEER
  rts
: lda o_ground
  bne @ground
  lda o_vy
  bmi :+
  lda #PF_FALL
  rts
: lda #PF_JUMP
  rts
@ground:
  lda o_vx
  bne :+
  lda #PF_STAND
  rts
: lda frames
  lsr a
  lsr a
  lsr a
  and #1
  clc
  adc #PF_WALK1
  rts

; ---------------------------------------------------------------------------
; The emitter
; ---------------------------------------------------------------------------

; Points window A at OAM record 0.
begin_sprites:
  stz spr_n
  lda #IDX_S
  sta IDXA_SELECT
  lda #CFG_IDXA_ADDR_H
  sta CFG_SELECT
  lda #^OAM
  sta CFG_PORT
  lda #CFG_IDXA_ADDR_M
  sta CFG_SELECT
  lda #>OAM
  sta CFG_PORT
  lda #CFG_IDXA_ADDR_L
  sta CFG_SELECT
  lda #<OAM
  sta CFG_PORT
  rts

; Hides the records used last frame but not this one.
end_sprites:
  lda spr_n
  pha
@hide:
  lda spr_n
  cmp spr_prev
  bcs @done
  jsr emit_hidden
  bra @hide
@done:
  pla
  sta spr_prev
  jmp select_ours

emit_hidden:
  stz IDXA_PORT
  stz IDXA_PORT
  stz IDXA_PORT
  stz IDXA_PORT
  lda #MIA_VIDEO_SPRITE_EXT_DISABLE
  sta IDXA_PORT
  inc spr_n
  rts

hide_all_sprites:
  jsr cl_wait
  jsr begin_sprites
  ldx #SPR_MAX
: jsr emit_hidden
  dex
  bne :-
  stz spr_prev
  jmp select_ours

; A = tile: one record at e_x, e_y (16-bit) with e_attr. Keeps X and Y.
emit_rec:
  sta IDXA_PORT
  lda e_x
  sta IDXA_PORT
  lda e_y
  sta IDXA_PORT
  lda e_attr
  sta IDXA_PORT
  lda e_y+1
  and #1
  asl a
  asl a
  sta tmp
  lda e_x+1
  and #3
  ora tmp
  sta IDXA_PORT
  inc spr_n
  rts

; A 16 x 16 metasprite: tiles s_t..+3 (TL TR BL BR) at s_x, s_y (16-bit),
; palette s_a, s_f bit 0 mirror x, bit 1 mirror y. Keeps X.
emit_meta:
  lda s_a
  ldy s_f
  beq :+
  ora meta_flip,y
: sta e_attr
  ldy #0
@q:
  tya
  and #1
  beq :+
  lda #8
: clc
  adc s_x
  sta e_x
  lda s_x+1
  adc #0
  sta e_x+1
  tya
  and #2
  asl a
  asl a
  clc
  adc s_y
  sta e_y
  lda s_y+1
  adc #0
  sta e_y+1
  tya
  eor s_f
  clc
  adc s_t
  jsr emit_rec
  iny
  cpy #4
  bne @q
  rts

meta_flip:  .byte 0, SP_FLIPX, SP_FLIPY, SP_FLIPX | SP_FLIPY
