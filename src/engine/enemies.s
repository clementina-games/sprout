; ===========================================================================
; Enemies (objects 1-7)
; ===========================================================================
update_enemies:
  ldx #1
@e:
  stx ob
  lda o_state,x
  beq @next
  cmp #OS_POOF
  bne :+
  dec o_timer,x
  bne @next
  stz o_state,x
  bra @next
: cmp #OS_STUN
  bne :+
  jsr thorne_stunned
  bra @next
: lda o_kind,x
  beq @beetle
  cmp #EK_HOPPER
  beq @hopper
  cmp #EK_BEE
  beq @bee
  cmp #EK_THISTLE
  beq @thistle
  jsr ai_thorne
  bra @next
@beetle:
  ldy world
  lda beetle_speed,y
  jsr ai_walker
  bra @next
@thistle:
  ldy world
  lda thistle_speed,y
  jsr ai_walker
  bra @next
@hopper:
  jsr ai_hopper
  bra @next
@bee:
  jsr ai_bee
@next:
  ldx ob
  inx
  cpx #NOBJ
  bne @e
  rts

beetle_speed:  .byte 8, 9, 10, 11, 12
thistle_speed: .byte 6, 6, 7, 8, 9
thorne_speed:  .byte 11, 12, 13, 14, 15

; Gone below the field: an ordinary enemy is lost, Thorne comes back from
; the top at his home column.
below_field:
  lda o_y,x
  cmp #FIELD_H
  bcc @rts
  lda o_kind,x
  cmp #EK_THORNE
  beq :+
  stz o_state,x
@rts:
  rts
: lda o_home_x,x
  sta o_x,x
  stz o_y,x
  stz o_vy,x
  stz o_ground,x
  rts

; Walks along a platform at A (1/16 px a frame), turning at walls and
; at edges; falls when the floor goes.
ai_walker:
  sta tmp+2
  lda o_ground,x
  bne @walk
  stz o_vx,x
  jsr fall
  jmp below_field
@walk:
  inc o_anim,x
  ; floor ahead?
  lda o_y,x
  clc
  adc #16
  sta q_y
  lda o_dir,x
  bne :+
  lda o_x,x
  clc
  adc #13
  bra :++
: lda o_x,x
  clc
  adc #2
: jsr flags_at
  and #F_TOP
  bne :+
  jsr turn
: lda tmp+2
  ldy o_dir,x
  beq :+
  eor #$FF
  inc a
: sta o_vx,x
  jsr move_x
  lda hitwall
  beq :+
  jsr turn
: jmp check_support

turn:
  lda o_dir,x
  eor #1
  sta o_dir,x
  lda o_vx,x
  eor #$FF
  inc a
  sta o_vx,x
  rts

; Sits, then leaps toward Sprout.
ai_hopper:
  lda o_ground,x
  beq @air
  stz o_vx,x
  dec o_timer,x
  bne @sit
  ; leap
  lda #<-64
  sta o_vy,x
  stz o_ground,x
  ldy #16
  lda o_x
  cmp o_x,x
  bcs :+
  ldy #<-16
: tya
  sta o_vx,x
  asl a
  lda #0
  rol a
  sta o_dir,x
  jsr rand
  and #31
  adc #50
  sta o_timer,x
  rts
@sit:
  jmp check_support
@air:
  jsr move_x
  lda hitwall
  beq :+
  jsr turn
: jsr fall
  jmp below_field

; Flies across, bobbing on a sine, turning at walls and the sides.
ai_bee:
  lda #12
  ldy o_dir,x
  beq :+
  lda #<-12
: sta o_vx,x
  jsr move_x
  lda hitwall
  beq :+
  jsr turn
: inc o_timer,x
  lda o_timer,x
  lsr a
  and #31
  tay
  lda o_home_y,x
  clc
  adc bob_tbl,y
  sta o_y,x
  rts

bob_tbl:
  .byte 0, 1, 2, 3, 4, 5, 5, 6, 6, 6, 5, 5, 4, 3, 2, 1
  .byte 0, <-1, <-2, <-3, <-4, <-5, <-5, <-6, <-6, <-6, <-5, <-5, <-4, <-3, <-2, <-1

; Thorne: runs at Sprout, jumps up after him and over walls.
ai_thorne:
  inc o_anim,x
  ; face Sprout now and then
  lda o_timer,x
  beq :+
  dec o_timer,x
  bra @run
: lda #20
  sta o_timer,x
  lda o_x
  sec
  sbc o_x,x
  bcs :+
  eor #$FF
  inc a
: cmp #6
  bcc @run
  lda o_x
  cmp o_x,x
  lda #0
  bcs :+
  lda #1
: sta o_dir,x
@run:
  ldy world
  lda thorne_speed,y
  ldy o_dir,x
  beq :+
  eor #$FF
  inc a
: sta o_vx,x
  jsr move_x
  lda o_ground,x
  beq @air
  ; on the ground: jump at walls, and after Sprout when he is above
  lda hitwall
  bne @jump
  lda o_timer,x
  cmp #10
  bne @stay
  lda o_y,x
  sec
  sbc o_y
  bcc @stay                           ; Sprout is lower
  cmp #20
  bcc @stay
  lda o_x
  sec
  sbc o_x,x
  bcs :+
  eor #$FF
  inc a
: cmp #56
  bcs @stay
@jump:
  lda #JUMP_V
  sta o_vy,x
  stz o_ground,x
  rts
@stay:
  jmp check_support
@air:
  jsr fall
  jmp below_field

; Thorne flattened: still, falling if in the air, then up again.
thorne_stunned:
  lda o_ground,x
  bne :+
  jsr fall
  jsr below_field
: jsr check_support
  dec o_timer,x
  bne :+
  lda #OS_ALIVE
  sta o_state,x
  lda #20
  sta o_timer,x
: rts

; ---------------------------------------------------------------------------
; Sprout against the enemies: a stomp from above, or a hurt
; ---------------------------------------------------------------------------
check_hits:
.if CHEATS
  rts                                 ; the test build: enemies never hurt
.endif
  lda o_state
  cmp #OS_ALIVE
  bne @rts
  ldx #1
@e:
  lda o_state,x
  cmp #OS_ALIVE
  bne @next
  lda o_x
  sec
  sbc o_x,x
  bcs :+
  eor #$FF
  inc a
: cmp #11
  bcs @next
  lda o_y,x
  sec
  sbc o_y                             ; enemy y - Sprout y
  bcc @below
  cmp #13
  bcs @next
  cmp #6
  bcc @hurt
  lda o_vy                            ; coming down (or resting) on it
  bmi @hurt
  lda o_kind,x
  cmp #EK_THISTLE
  beq @hurt
  jmp stomp
@below:
  eor #$FF
  inc a
  cmp #13
  bcs @next
@hurt:
  jmp kill_player
@next:
  inx
  cpx #NOBJ
  bne @e
@rts:
  rts

stomp_pts:  .byte $01, $02, $05, 0, $02     ; BCD hundreds per kind
stomp_fx:   .byte 0, 1, 2, 0, 1             ; SP_POINTS index

; X = the enemy Sprout lands on
stomp:
  lda o_kind,x
  tay
  cmp #EK_THORNE
  bne @poof
  lda #OS_STUN
  sta o_state,x
  lda #150
  sta o_timer,x
  stz o_vx,x
  bra @score
@poof:
  lda #OS_POOF
  sta o_state,x
  lda #18
  sta o_timer,x
@score:
  phy
  lda stomp_pts,y
  jsr add_score_hi
  ply
  lda stomp_fx,y
  pha
  lda o_y,x
  tay
  lda o_x,x
  tax
  lda #FX_POINTS
  jsr add_fx
  pla
  sta fx_aux,x
  ; bounce off
  ldx #0
  stz o_ground
  stz o_yf
  lda #STOMP_LO
  ldy pad
  tya
  and #(CL_PAD_A | CL_PAD_B)
  beq :+
  lda #STOMP_HI
  bra :++
: lda #STOMP_LO
: sta o_vy
  lda #SFX_ID_STOMP
  jmp sfx

; ---------------------------------------------------------------------------
; Effects
; ---------------------------------------------------------------------------

; A = FX_*, X = x, Y = y (field pixels): X = its slot (the oldest goes
; when all are busy)
add_fx:
  pha
  phx
  ldx #NFX - 1
: lda fx_kind,x
  beq @slot
  dex
  bpl :-
  ldx #0
@slot:
  pla
  sta fx_x,x
  tya
  sta fx_y,x
  pla
  sta fx_kind,x
  lda #40
  sta fx_t,x
  stz fx_aux,x
  rts

update_fx:
  ldx #NFX - 1
@f:
  lda fx_kind,x
  beq @next
  dec fx_t,x
  bne :+
  stz fx_kind,x
  bra @next
: cmp #FX_POINTS
  bne @next
  lda fx_t,x
  and #1
  bne @next
  lda fx_y,x
  beq @next
  dec fx_y,x
@next:
  dex
  bpl @f
  rts
