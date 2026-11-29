; ===========================================================================
; A stage. Leaves result = 1 when cleared, 2 when Sprout is lost.
; ===========================================================================
play_stage:
  lda #MODE_PLAY
  sta SIGNATURE+2
  jsr stop_music
  jsr hide_all_sprites
  jsr clear_overlay
  jsr load_level
  lda world
  jsr use_world
  jsr world_palettes
  jsr play_view
  ldx #NFX - 1
: stz fx_kind,x
  dex
  bpl :-
  ldx #NCRUMB - 1
: stz cr_t,x
  dex
  bpl :-
  stz spr_t
  stz door_open
  stz result
  stz paused
  lda #60
  sta sec_t
  jsr draw_play_screen
  jsr spawn_player
  jsr place_enemies
  lda world
  clc
  adc #MUS_WORLD
  jsr play_music
  lda #$FF
  sta pad_prev
@loop:
  jsr frame_wait
  jsr game_frame
  lda result
  beq @loop
  rts

; One frame of play.
game_frame:
  lda paused
  beq @run
  lda pad_new
  and #CL_PAD_START
  beq @rts
  stz paused
  lda #SFX_ID_PAUSE
  jsr sfx
  jmp clear_overlay
@rts:
  rts
@run:
  lda pad_new
  and #CL_PAD_START
  beq @nopause
  lda o_state
  cmp #OS_ALIVE
  bne @nopause
  lda #1
  sta paused
  lda #SFX_ID_PAUSE
  jsr sfx
  jmp ov_pause
@nopause:
.if CHEATS
  lda pad_new
  and #CL_PAD_SELECT
  beq :+
  lda o_state
  cmp #OS_ALIVE
  bne :+
  lda #1
  sta result
  rts
:
.endif
  jsr update_player
  jsr update_enemies
  jsr check_hits
  jsr update_crumbles
  jsr update_spring
  jsr update_fx
  jsr update_time
  jsr cycle_shine
  lda hud_dirty
  beq :+
  jsr draw_hud_values
: jmp draw_sprites

; The clock: one second every 60 frames while Sprout is about; at 0 he is lost.
update_time:
  lda o_state
  cmp #OS_ALIVE
  bne @rts
  dec sec_t
  bne @rts
  lda #60
  sta sec_t
  sed
  sec
  lda time
  sbc #1
  sta time
  lda time+1
  sbc #0
  sta time+1
  cld
  lda #1
  sta hud_dirty
  lda time
  ora time+1
  bne @rts
  jmp kill_player
@rts:
  rts
