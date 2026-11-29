; ===========================================================================
; Bodies: the movement every object shares (X = object). The box of a body
; at (x, y) is x+3..x+12 by y+2..y+15; its feet test the row at y+16.
; tools/gen_levels.py runs a Python port of the player's half of this.
; ===========================================================================

; A = a signed speed + subpixel sum: A = it >> 4, arithmetic
asr4:
  cmp #$80
  ror a
  cmp #$80
  ror a
  cmp #$80
  ror a
  cmp #$80
  ror a
  rts

; Moves by o_vx (1/16 px) a pixel at a time; walls and the field's sides
; stop it (hitwall = 1, o_xf = 0; the caller decides about o_vx).
move_x:
  stz hitwall
  lda o_vx,x
  clc
  adc o_xf,x
  pha
  and #15
  sta o_xf,x
  pla
  jsr asr4
  cmp #0
  beq @rts
  bmi @left
  sta cnt
@r:
  lda o_x,x
  cmp #X_MAX
  bcs @wall
  clc
  adc #13
  and #15
  bne @rfree
  lda o_x,x
  clc
  adc #13
  jsr side_solid
  bne @wall
@rfree:
  inc o_x,x
  dec cnt
  bne @r
@rts:
  rts
@left:
  eor #$FF
  inc a
  sta cnt
@l:
  lda o_x,x
  beq @wall
  clc
  adc #3
  and #15
  bne @lfree
  lda o_x,x
  clc
  adc #2
  jsr side_solid
  bne @wall
@lfree:
  dec o_x,x
  dec cnt
  bne @l
  rts
@wall:
  lda #1
  sta hitwall
  stz o_xf,x
  rts

; A = pixel column: Z clear when the cell there at the body's head row
; (y+2) or foot row (y+15) is solid
side_solid:
  sta tmp+2
  lda o_y,x
  clc
  adc #2
  sta q_y
  lda tmp+2
  jsr flags_at
  and #F_SOLID
  bne @rts
  lda o_y,x
  clc
  adc #15
  sta q_y
  lda tmp+2
  jsr flags_at
  and #F_SOLID
@rts:
  rts

; Moves by o_vy. Landing on a standable top sets o_ground and o_vy = 0,
; landed = the cell's type (a spring wins over the other foot) and
; land_cell = its index; otherwise landed = $FF. A solid head bump sets
; o_vy = 0 and bumped = 1.
move_y:
  lda #$FF
  sta landed
  stz bumped
  lda o_vy,x
  clc
  adc o_yf,x
  pha
  and #15
  sta o_yf,x
  pla
  jsr asr4
  cmp #0
  beq @rts
  bmi @up
  sta cnt
@d:
  lda o_y,x
  clc
  adc #16
  cmp #FIELD_H
  bcs @dfree
  and #15
  bne @dfree
  jsr feet_flags
  and #F_TOP
  bne @land
@dfree:
  inc o_y,x
  lda o_y,x
  cmp #FIELD_H
  bcs @rts                            ; out of the field: the caller sees it
  dec cnt
  bne @d
@rts:
  rts
@land:
  ; pick the cell: a spring under either foot, else the left one if it
  ; holds, else the right one
  ldy tmp+1
  lda fld,y
  cmp #CT_SPRING
  beq @take
  ldy tmp
  lda fld,y
  cmp #CT_SPRING
  beq @take
  lda ffl,y
  and #F_TOP
  bne @take
  ldy tmp+1
@take:
  sty land_cell
  lda fld,y
  sta landed
  stz o_vy,x
  stz o_yf,x
  lda #1
  sta o_ground,x
  rts
@up:
  eor #$FF
  inc a
  sta cnt
@u:
  lda o_y,x
  beq @bump
  clc
  adc #2
  and #15
  bne @ufree
  lda o_y,x
  inc a
  sta q_y
  lda o_x,x
  clc
  adc #3
  jsr flags_at
  and #F_SOLID
  bne @bump
  lda o_x,x
  clc
  adc #12
  jsr flags_at
  and #F_SOLID
  bne @bump
@ufree:
  dec o_y,x
  dec cnt
  bne @u
  rts
@bump:
  stz o_vy,x
  stz o_yf,x
  lda #1
  sta bumped
  rts

; The two cells under the body's feet (row at y+16): A = their flags
; together, tmp = the left cell's index, tmp+1 the right one's. Keeps X.
feet_flags:
  lda o_y,x
  clc
  adc #16
  sta q_y
  lda o_x,x
  clc
  adc #3
  jsr flags_at
  sty tmp
  sta tmp+3
  lda o_x,x
  clc
  adc #12
  jsr flags_at
  sty tmp+1
  ora tmp+3
  rts

; Gravity (capped) and a vertical move.
fall:
  lda o_vy,x
  clc
  adc #GRAVITY
  bmi :+
  cmp #FALL_MAX
  bcc :+
  lda #FALL_MAX
: sta o_vy,x
  jmp move_y

; On the ground with nothing under the feet: starts falling (C set).
; Otherwise C clear.
check_support:
  lda o_ground,x
  beq @no
  jsr feet_flags
  and #F_TOP
  bne @no
  stz o_ground,x
  stz o_vy,x
  sec
  rts
@no:
  clc
  rts
