; ===========================================================================
; The field: 16 x 12 cells of 16 px. fld holds each cell's type, ffl its
; flags (kept in step by set_cell). Cell index = row * 16 + column; the
; cell (c, r) is drawn at table columns 2c, 2c+1 and rows 2r+1, 2r+2.
; ===========================================================================

; Reads stage `level`: world, time, player, door, enemies and cells.
load_level:
  ldx level
  lda level_lo,x
  sta ptr
  lda level_hi,x
  sta ptr+1
  ldy #0
  lda (ptr),y
  sta world
  iny
  lda (ptr),y
  jsr bin_bcd
  sta time
  stx time+1
  ; player
  ldy #2
  lda (ptr),y
  pha
  and #$0F
  asl a
  asl a
  asl a
  asl a
  sta o_home_x
  pla
  and #$F0
  sta o_home_y
  iny
  lda (ptr),y
  sta door_cell
  iny
  lda (ptr),y
  sta berries
  iny
  lda (ptr),y
  sta cnt                             ; enemies
  iny
  ; objects 1-7: clear, then the stage's enemies
  ldx #NOBJ - 1
: stz o_state,x
  stz o_home_x,x
  stz o_home_y,x
  dex
  bne :-
  ldx #1
@enemy:
  lda cnt
  beq @cells
  lda (ptr),y
  sta o_kind,x
  iny
  lda (ptr),y
  iny
  pha
  and #$0F
  asl a
  asl a
  asl a
  asl a
  sta o_home_x,x
  pla
  and #$F0
  sta o_home_y,x
  inx
  dec cnt
  bra @enemy
@cells:
  ; 96 bytes, two cells each, high nibble first
  ldx #0
@unpack:
  lda (ptr),y
  lsr a
  lsr a
  lsr a
  lsr a
  sta fld,x
  inx
  lda (ptr),y
  and #$0F
  sta fld,x
  inx
  iny
  cpx #(ROWS * COLS)
  bne @unpack
  ; the rest of the page, and the door's two cells
: stz fld,x
  inx
  bne :-
  ldx door_cell
  lda #CT_DOOR
  sta fld,x
  sta fld - 16,x
  ; flags
  ldx #0
: ldy fld,x
  lda type_flags,y
  sta ffl,x
  inx
  bne :-
  rts

; A = 0-255: A = BCD low two digits, X = hundreds
bin_bcd:
  ldx #0
: cmp #100
  bcc :+
  sbc #100
  inx
  bra :-
: ldy #0
: cmp #10
  bcc :+
  sbc #10
  iny
  bra :-
: sta tmp
  tya
  asl a
  asl a
  asl a
  asl a
  ora tmp
  rts

; Puts each enemy at its home, alive. Called at the stage start.
place_enemies:
  ldx #1
@e:
  lda o_home_x,x
  ora o_home_y,x
  beq @next                           ; unused slot (no enemy at cell 0)
  lda #OS_ALIVE
  sta o_state,x
  lda o_home_x,x
  sta o_x,x
  lda o_home_y,x
  sta o_y,x
  stz o_xf,x
  stz o_yf,x
  stz o_vx,x
  stz o_vy,x
  stz o_ground,x
  lda #40
  sta o_timer,x
  lda o_home_x,x                      ; face the middle
  cmp #128
  lda #0
  rol a
  sta o_dir,x
  stz o_anim,x
@next:
  inx
  cpx #NOBJ
  bne @e
  rts

; ---------------------------------------------------------------------------
; Cell queries
; ---------------------------------------------------------------------------

; A = pixel x, q_y = pixel y: A = that cell's flags (0 below the field),
; Y = its index. Keeps X.
flags_at:
  lsr a
  lsr a
  lsr a
  lsr a
  sta q_x
  lda q_y
  cmp #FIELD_H
  bcs @out
  and #$F0
  ora q_x
  tay
  lda ffl,y
  rts
@out:
  ldy #$FF                            ; an always-empty cell
  lda #0
  rts

; Y = cell, A = type: sets it and redraws it. Keeps X.
set_cell:
  sta fld,y
  phx
  tax
  lda type_flags,x
  sta ffl,y
  plx
  ; fall through
; Y = cell: draws its four tiles. Keeps X and Y.
draw_cell:
  phx
  sty dtmp
  ldx fld,y
  lda cell_pal,x
  sta text_attr
  lda cell_tile,x
  sta dtmp+1
  cpx #CT_GROUND
  bne @door
  ; edges: above (or the top row), left, right open
  stz tmp
  tya
  sec
  sbc #16
  bcc @top
  tax
  lda ffl,x
  and #F_SOLID
  bne @left
@top:
  lda #1
  sta tmp
@left:
  tya
  and #15
  beq @right
  ldx dtmp
  lda ffl - 1,x
  and #F_SOLID
  bne @right
  lda tmp
  ora #2
  sta tmp
@right:
  tya
  and #15
  cmp #15
  beq @gdone
  ldx dtmp
  lda ffl + 1,x
  and #F_SOLID
  bne @gdone
  lda tmp
  ora #4
  sta tmp
@gdone:
  lda tmp
  asl a
  asl a
  adc #T_GROUND
  sta dtmp+1
  bra @place
@door:
  cpx #CT_DOOR
  bne @spring
  lda #T_DOOR
  ldx door_open
  beq :+
  lda #T_DOOR_OPEN
: cpy door_cell
  bne :+
  clc
  adc #4
: sta dtmp+1
  bra @place
@spring:
  cpx #CT_SPRING
  bne @place
  lda spr_t
  beq @place
  cpy spr_cell
  bne @place
  lda #T_SPRING_DN
  sta dtmp+1
@place:
  lda dtmp
  and #15
  asl a
  sta col
  lda dtmp
  lsr a
  lsr a
  lsr a
  and #$1E
  inc a
  sta row
  ldx col
  ldy row
  jsr set_cursor
  lda dtmp+1
  jsr put_char
  lda dtmp+1
  inc a
  jsr put_char
  ldx col
  ldy row
  iny
  jsr set_cursor
  lda dtmp+1
  clc
  adc #2
  jsr put_char
  lda dtmp+1
  clc
  adc #3
  jsr put_char
  ldy dtmp
  plx
  rts

; Draws every cell.
draw_field:
  ldy #0
: jsr draw_cell
  iny
  cpy #(ROWS * COLS)
  bne :-
  rts

; Y = cell: redraws its ground neighbours (left, right, below), whose
; edges may have changed. Keeps X.
redraw_around:
  phy
  tya
  and #15
  beq :+
  dey
  jsr redraw_if_ground
  iny
: tya
  and #15
  cmp #15
  beq :+
  iny
  jsr redraw_if_ground
  dey
: tya
  clc
  adc #16
  cmp #(ROWS * COLS)
  bcs :+
  tay
  jsr redraw_if_ground
: ply
  rts
redraw_if_ground:
  lda fld,y
  cmp #CT_GROUND
  bne :+
  jmp draw_cell
: rts

; ---------------------------------------------------------------------------
; Crumbling blocks, springs, the door
; ---------------------------------------------------------------------------

; Y = cell: if it is a crumbling block, it starts to crack. Keeps X.
crumble_start:
  lda fld,y
  cmp #CT_CRUMBLE
  bne @rts
  phx
  ldx #NCRUMB - 1
: lda cr_t,x
  beq @slot
  dex
  bpl :-
  plx
@rts:
  rts
@slot:
  tya
  sta cr_cell,x
  lda #CRUMB_T
  sta cr_t,x
  lda #CT_CRACK
  jsr set_cell
  plx
  rts

update_crumbles:
  ldx #NCRUMB - 1
@c:
  lda cr_t,x
  beq @next
  dec cr_t,x
  bne @next
  ldy cr_cell,x
  lda #CT_EMPTY
  jsr set_cell
  jsr redraw_around
  lda #SFX_ID_CRUMBLE
  phx
  jsr sfx
  plx
@next:
  dex
  bpl @c
  rts

; Y = cell: the spring there presses down for a moment
spring_press:
  sty spr_cell
  lda #8
  sta spr_t
  jmp draw_cell

update_spring:
  lda spr_t
  beq :+
  dec spr_t
  bne :+
  ldy spr_cell
  jmp draw_cell
: rts

open_door:
  lda #1
  sta door_open
  ldy door_cell
  jsr draw_cell
  tya
  sec
  sbc #16
  tay
  jsr draw_cell
  lda #SFX_ID_DOOR
  jsr sfx
  ; sparkles on the door
  lda door_cell
  and #$0F
  asl a
  asl a
  asl a
  asl a
  sta tmp
  lda door_cell
  and #$F0
  sec
  sbc #16
  sta tmp+1
  lda #FX_SPARK
  ldx tmp
  ldy tmp+1
  jsr add_fx
  lda tmp+1
  clc
  adc #16
  tay
  lda #FX_SPARK
  ldx tmp
  jmp add_fx

; ---------------------------------------------------------------------------
; The play screen: field, top strip and the HUD panel
; ---------------------------------------------------------------------------
draw_play_screen:
  jsr setup_indexes
  ; row 0 and the panel (columns 32-39): the dark panel tile
  lda #(PAL_HUD | ALT)
  sta text_attr
  ldx #0
  ldy #0
  jsr set_cursor
  ldx #40
: lda #UI_PANEL
  jsr put_char
  dex
  bne :-
  lda #1
  sta row
@prow:
  ldx #32
  ldy row
  jsr set_cursor
  ldx #8
: lda #UI_PANEL
  jsr put_char
  dex
  bne :-
  inc row
  lda row
  cmp #25
  bne @prow
  jsr draw_field
  ; labels
  PRINTAT str_score, HUD_COL, HUD_SCORE_ROW - 1, PAL_HUD | ALT
  PRINTAT str_top, HUD_COL, HUD_TOP_ROW - 1, PAL_HUD | ALT
  PRINTAT str_stage, HUD_COL, HUD_STAGE_ROW - 1, PAL_HUD | ALT
  ldx #HUD_COL
  ldy #HUD_TIME_ROW
  jsr set_cursor
  lda #UI_CLOCK
  jsr put_char
  ldx #HUD_COL
  ldy #HUD_BERRY_ROW
  jsr set_cursor
  lda #UI_BERRY
  jsr put_char
  ldx #HUD_COL
  ldy #HUD_LIFE_ROW
  jsr set_cursor
  lda #UI_LIFE
  jsr put_char
  ; stage w-s
  ldx #HUD_COL + 1
  ldy #HUD_STAGE_ROW
  jsr set_cursor
  jsr put_stage_id
  ; world name
  ldx world
  lda str_world_lo,x
  sta ptr
  lda str_world_hi,x
  sta ptr+1
  ldx #HUD_COL
  ldy #HUD_WORLD_ROW
  jsr set_cursor
  jsr put_str
  ldx #HUD_COL
  ldy #HUD_TOP_ROW
  jsr set_cursor
  jsr put_top
draw_hud_values:
  stz hud_dirty
  lda #(PAL_HUD | ALT)
  sta text_attr
  ldx #HUD_COL
  ldy #HUD_SCORE_ROW
  jsr set_cursor
  jsr put_score
  ldx #HUD_COL + 2
  ldy #HUD_TIME_ROW
  jsr set_cursor
  lda time+1
  ora #'0'
  jsr put_char
  lda time
  jsr put_bcd
  ldx #HUD_COL + 2
  ldy #HUD_BERRY_ROW
  jsr set_cursor
  lda berries
  jsr put_dec2
  ldx #HUD_COL + 2
  ldy #HUD_LIFE_ROW
  jsr set_cursor
  lda lives
  jsr put_dec2
  rts

; "w-s" for `level`, at the cursor in text_attr
put_stage_id:
  lda level
  ldx #0
: cmp #6
  bcc :+
  sbc #6
  inx
  bra :-
: pha
  txa
  clc
  adc #'1'
  jsr put_char
  lda #'-'
  jsr put_char
  pla
  clc
  adc #'1'
  jmp put_char
