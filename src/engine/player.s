; ===========================================================================
; Sprout (object 0)
; ===========================================================================
spawn_player:
  ldx #0
  lda #OS_ALIVE
  sta o_state
  lda o_home_x
  sta o_x
  lda o_home_y
  sta o_y
  stz o_xf
  stz o_yf
  stz o_vx
  stz o_vy
  stz o_dir
  stz p_coyote
  stz p_jbuf
  stz p_ice
  stz p_cut
  lda #1
  sta o_ground
  rts

update_player:
  ldx #0
  lda o_state
  cmp #OS_ALIVE
  beq @alive
  cmp #OS_DYING
  bne :+
  jmp player_dying
: cmp #OS_CHEER
  bne :+
  jmp player_cheer
: rts
@alive:
  ; --- run left / right ---------------------------------------------------
  lda #ACCEL
  sta tmp+2                           ; acceleration
  lda #TURN
  sta tmp+3                           ; acceleration against the motion
  lda p_ice
  beq :+
  lda #1
  sta tmp+2
  sta tmp+3
: lda pad
  and #CL_PAD_RIGHT
  bne @right
  lda pad
  and #CL_PAD_LEFT
  bne @left
  ; no direction: slow down
  ldy #DECEL
  lda o_ground
  bne :+
  ldy #AIR_DECEL
: lda p_ice
  beq :+
  ldy #1                              ; ice: slow to stop
: sty tmp
  lda o_vx
  beq @hdone
  bmi @slowneg
  sec
  sbc tmp
  bpl @setvx
  lda #0
  bra @setvx
@slowneg:
  clc
  adc tmp
  bmi @setvx
  lda #0
  bra @setvx
@right:
  stz o_dir
  ldy tmp+2
  lda o_vx
  bpl :+
  lda o_ground
  beq :+
  ldy tmp+3
: sty tmp
  lda o_vx
  clc
  adc tmp
  bmi @setvx
  cmp #WALK_MAX
  bcc @setvx
  lda #WALK_MAX
  bra @setvx
@left:
  lda #1
  sta o_dir
  ldy tmp+2
  lda o_vx
  beq :+
  bmi :+
  lda o_ground
  beq :+
  ldy tmp+3
: sty tmp
  lda o_vx
  sec
  sbc tmp
  bpl @setvx
  cmp #<-WALK_MAX
  bcs @setvx
  lda #<-WALK_MAX
@setvx:
  sta o_vx
@hdone:
  ; --- jump -----------------------------------------------------------------
  lda pad_new
  and #(CL_PAD_A | CL_PAD_B)
  beq :+
  lda #JBUF
  sta p_jbuf
: lda p_jbuf
  beq @nojump
  dec p_jbuf
  lda o_ground
  ora p_coyote
  beq @nojump
  lda #JUMP_V
  sta o_vy
  stz o_yf
  stz o_ground
  stz p_coyote
  stz p_jbuf
  lda #1
  sta p_cut
  lda #SFX_ID_JUMP
  jsr sfx
  ldx #0
@nojump:
  lda p_coyote
  beq :+
  dec p_coyote
: ; --- move ------------------------------------------------------------------
  jsr move_x
  lda hitwall
  beq :+
  stz o_vx
: jsr check_support
  bcc :+
  lda #COYOTE
  sta p_coyote
: lda o_ground
  bne @onground
  ; jump cut: let go early, fall sooner
  lda p_cut
  beq @grav
  lda o_vy
  bpl @grav
  cmp #JUMP_CUT
  bcs @grav
  lda pad
  and #(CL_PAD_A | CL_PAD_B)
  bne @grav
  lda #JUMP_CUT
  sta o_vy
@grav:
  jsr fall
  lda o_ground
  beq :+
  stz p_cut
: lda landed
  cmp #CT_SPRING
  bne @pit
  stz o_ground
  stz p_cut
  lda #SPRING_LO
  ldy pad
  tya
  and #(CL_PAD_A | CL_PAD_B)
  beq :+
  lda #SPRING_HI
  bra :++
: lda #SPRING_LO
: sta o_vy
  ldy land_cell
  jsr spring_press
  lda #SFX_ID_SPRING
  jsr sfx
  ldx #0
@pit:
  lda o_y
  cmp #FIELD_H
  bcc @onground
  jmp kill_player
@onground:
  ; --- what the feet stand on: crumbling blocks, ice -----------------------
  stz p_ice
  lda o_ground
  beq @hazards
  jsr feet_flags
  ldy tmp
  jsr crumble_start
  ldy tmp+1
  jsr crumble_start
  ldy tmp
  lda fld,y
  cmp #CT_ICE
  beq @ice
  ldy tmp+1
  lda fld,y
  cmp #CT_ICE
  bne @hazards
@ice:
  lda #1
  sta p_ice
@hazards:
  ; --- thorns: the lower part of a thorn cell hurts -------------------------
  lda o_y
  clc
  adc #14
  sta q_y
  and #15
  cmp #6
  bcc @mid
  lda o_x
  clc
  adc #4
  jsr flags_at
  and #F_HAZ
  bne @hurt
  lda o_x
  clc
  adc #11
  jsr flags_at
  and #F_HAZ
  bne @hurt
@mid:
  lda o_y
  clc
  adc #8
  sta q_y
  and #15
  cmp #6
  bcc @items
  lda o_x
  clc
  adc #8
  jsr flags_at
  and #F_HAZ
  beq @items
@hurt:
  jmp kill_player
@items:
  ; --- berries and gems ------------------------------------------------------
  lda o_y
  clc
  adc #5
  sta q_y
  lda o_x
  clc
  adc #8
  jsr flags_at
  and #F_ITEM
  beq :+
  jsr take_item
: lda o_y
  clc
  adc #12
  sta q_y
  lda o_x
  clc
  adc #8
  jsr flags_at
  and #F_ITEM
  beq :+
  jsr take_item
: ; --- the door ---------------------------------------------------------------
  lda door_open
  beq @rts
  lda o_y
  clc
  adc #10
  sta q_y
  lda o_x
  clc
  adc #8
  jsr flags_at
  lda fld,y
  cmp #CT_DOOR
  bne @rts
  jmp enter_door
@rts:
  rts

; Y = cell with a berry or a gem
take_item:
  lda fld,y
  pha
  lda #CT_EMPTY
  jsr set_cell
  ; effect at the cell
  tya
  and #$0F
  asl a
  asl a
  asl a
  asl a
  sta tmp
  tya
  and #$F0
  tay
  ldx tmp
  pla
  cmp #CT_GEM
  beq @gem
  lda #FX_SPARK
  jsr add_fx
  lda #$50
  jsr add_score_lo
  dec berries
  lda #1
  sta hud_dirty
  lda #SFX_ID_BERRY
  jsr sfx
  ldx #0
  lda berries
  bne :+
  jsr open_door
  ldx #0
: rts
@gem:
  lda #FX_POINTS
  jsr add_fx
  lda #3                              ; 1000
  sta fx_aux,x
  lda #$10
  jsr add_score_hi
  lda #SFX_ID_GEM
  jsr sfx
  ldx #0
  rts

enter_door:
  lda #OS_CHEER
  sta o_state
  lda #50
  sta p_t
  ; stand in the doorway
  lda door_cell
  and #$0F
  asl a
  asl a
  asl a
  asl a
  sta o_x
  lda door_cell
  and #$F0
  sta o_y
  jsr stop_music
  lda #SFX_ID_DOOR
  jsr sfx
  ldx #0
  rts

player_cheer:
  dec p_t
  bne :+
  lda #1
  sta result
: rts

kill_player:
  ldx #0
  lda #OS_DYING
  sta o_state
  stz p_t
  stz p_t+1
  lda #<-64
  sta o_vy
  stz o_yf
  jsr stop_music
  lda #MUS_MISS
  jsr play_music
  ldx #0
  rts

; Hurt: a moment still, then a hop and a fall off the screen, while the
; jingle plays.
player_dying:
  inc p_t
  bne :+
  inc p_t+1
: lda p_t+1
  bne @move
  lda p_t
  cmp #24
  bcc @rts
@move:
  lda o_y
  cmp #208
  bcs @wait
  lda o_vy
  clc
  adc #GRAVITY
  bmi :+
  cmp #FALL_MAX
  bcc :+
  lda #FALL_MAX
: sta o_vy
  clc
  adc o_yf
  pha
  and #15
  sta o_yf
  pla
  jsr asr4
  clc
  adc o_y
  ; going up past the top wraps: keep it on screen
  ldy o_vy
  bpl :+
  bcs :+
  lda #0
: sta o_y
@wait:
  lda p_t
  cmp #<(JINGLE_MISS_FRAMES + 30)
  lda p_t+1
  sbc #>(JINGLE_MISS_FRAMES + 30)
  bcc @rts
  lda #2
  sta result
@rts:
  rts

; ---------------------------------------------------------------------------
; Score
; ---------------------------------------------------------------------------

; A = BCD 0-99 added to the score's last two digits
add_score_lo:
  sed
  clc
  adc score
  sta score
  lda score+1
  adc #0
  sta score+1
  lda score+2
  adc #0
  sta score+2
  cld
  bra score_after

; A = BCD hundreds (0-99) added
add_score_hi:
  sed
  clc
  adc score+1
  sta score+1
  lda score+2
  adc #0
  sta score+2
  cld
score_after:
  lda #1
  sta hud_dirty
  ; an extra Sprout every 20,000
  lda score+2
  cmp next_life
  bcc @rts
  sed
  clc
  lda next_life
  adc #$02
  sta next_life
  cld
  lda lives
  cmp #9
  bcs @rts
  inc lives
  phx
  phy
  lda #SFX_ID_LIFE
  jsr sfx
  ply
  plx
@rts:
  rts
