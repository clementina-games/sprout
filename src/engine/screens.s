; ===========================================================================
; Start
; ===========================================================================
game_start:
  sei                                 ; we own the machine
  cld
  ldx #$FF
  txs
  jsr clear_bss
  lda #$FF
  sta pad_prev
  sta cur_world
  lda #$5A
  sta seed
  lda #$C3
  sta seed+1
  lda #'S'
  sta SIGNATURE
  lda #'P'
  sta SIGNATURE+1
  stz SIGNATURE+2
  lda #$02                            ; top score 020000
  sta top+2

  Load PAL_MAIN
  UsePalettes PAL_MAIN
  Load CHR_SPRITES
  UseTileset CHR_SPRITES, #2
  Load CHR_UI
  UseTileset CHR_UI, #3
  Load CHR_WORLD1
  Load CHR_WORLD2
  Load CHR_WORLD3
  Load CHR_WORLD4
  Load CHR_WORLD5
  Load BG_TITLE
  Load BG_PANEL
  Load SONG_TITLE
  Load SONG_START
  Load SONG_WORLD1
  Load SONG_WORLD2
  Load SONG_WORLD3
  Load SONG_WORLD4
  Load SONG_WORLD5
  Load SONG_CLEAR
  Load SONG_MISS
  Load SONG_GAMEOVER
  Load SONG_ENDING
  Load SFX_JUMP
  Load SFX_SPRING
  Load SFX_STOMP
  Load SFX_BERRY
  Load SFX_GEM
  Load SFX_DOOR
  Load SFX_CRUMBLE
  Load SFX_LIFE
  Load SFX_PAUSE
  Load SFX_SELECT
  Load SFX_TICK

  SetViewport #0, #0
  SetScroll #0, #0
  SetSpriteCount #SPR_MAX
  jsr setup_indexes
  jsr hide_all_sprites
  jsr clear_overlay
  SetLayers #(MIA_VIDEO_LAYER_BACKGROUND | MIA_VIDEO_LAYER_SPRITES | MIA_VIDEO_LAYER_OVERLAY)

; ===========================================================================
; Title
; ===========================================================================
title:
  lda #MODE_TITLE
  sta SIGNATURE+2
  stz world
  lda #0
  jsr use_world                       ; the meadow tiles for the scenery
  jsr world_palettes
  jsr screen_view
  DrawScreen BG_TITLE, #0, #0, #0
  jsr setup_indexes
  lda #PAL_HI
  sta text_attr
  ldx #TITLE_TOP_COL
  ldy #TITLE_TOP_ROW
  jsr set_cursor
  jsr put_top
  lda #MUS_TITLE
  jsr play_music
  lda #<-40
  sta tp_x
  lda #>-40
  sta tp_x+1
  stz tp_blink
  lda #$FF
  sta pad_prev
@loop:
  jsr frame_wait
  jsr rand
  jsr title_parade
  inc tp_blink
  lda tp_blink
  and #31
  bne @keys
  lda tp_blink
  and #32
  jsr title_press
@keys:
  lda pad_new
  and #(CL_PAD_START | CL_PAD_A)
  beq @loop
  lda #SFX_ID_SELECT
  jsr sfx
  jsr world_select
  jsr new_game
  jmp title

; A = 0: draw PUSH START, else blank it
title_press:
  pha
  jsr setup_indexes
  lda #PAL_HI
  sta text_attr
  ldx #(TITLE_PRESS_COL + (TITLE_PRESS_LEN - 10) / 2)
  ldy #TITLE_PRESS_ROW
  jsr set_cursor
  pla
  bne @blank
  lda #<str_push
  sta ptr
  lda #>str_push
  sta ptr+1
  jmp put_str
@blank:
  ldx #10
: lda #' '
  jsr put_char
  dex
  bne :-
  rts

; Sprout runs along the lane, Thorne and friends after him.
title_parade:
  inc tp_x
  bne :+
  inc tp_x+1
: lda tp_x+1
  cmp #>400
  bne @draw
  lda tp_x
  cmp #<400
  bcc @draw
  lda #<-40
  sta tp_x
  lda #>-40
  sta tp_x+1
@draw:
  jsr begin_sprites
  ldx #0
@one:
  phx
  sec
  lda tp_x
  sbc parade_off,x
  sta s_x
  lda tp_x+1
  sbc #0
  sta s_x+1
  lda #<TITLE_LANE_Y
  sta s_y
  lda #>TITLE_LANE_Y
  sta s_y+1
  cpx #3
  bne :+
  lda frames                          ; the bee bobs above the lane
  lsr a
  lsr a
  and #7
  tay
  lda s_y
  sec
  sbc #10
  sbc parade_bob,y
  sta s_y
: lda parade_pal,x
  sta s_a
  lda frames
  lsr a
  lsr a
  lsr a
  and #1
  asl a
  asl a
  clc
  adc parade_tile,x
  sta s_t
  stz s_f
  jsr emit_meta
  plx
  inx
  cpx #4
  bne @one
  jmp end_sprites

parade_off:  .byte 0, 36, 60, 84
parade_tile: .byte SP_PLAYER + PF_WALK1 * 4, SP_THORNE, SP_BEETLE, SP_BEE
parade_pal:  .byte PAL_PLAYER, PAL_THORNE, PAL_CRITTER, PAL_CRITTER
parade_bob:  .byte 0, 1, 2, 3, 3, 2, 1, 0

; ---------------------------------------------------------------------------
; World selection (left / right, start)
; ---------------------------------------------------------------------------
world_select:
  lda #MODE_SELECT
  sta SIGNATURE+2
  jsr panel
  PRINTC str_choose, 6, PAL_UI
  PRINTC str_start, 18, PAL_HI
  jsr select_show
  lda #$FF
  sta pad_prev
@loop:
  jsr frame_wait
  jsr rand
  lda pad_new
  and #(CL_PAD_START | CL_PAD_A)
  beq :+
  lda sel_world
  asl a
  adc sel_world
  asl a                               ; * 6
  sta level
  lda #SFX_ID_SELECT
  jmp sfx
: lda pad_new
  and #(CL_PAD_LEFT | CL_PAD_UP)
  beq @right
  lda sel_world
  bne :+
  lda #5
: dec a
  sta sel_world
  bra @moved
@right:
  lda pad_new
  and #(CL_PAD_RIGHT | CL_PAD_DOWN)
  beq @loop
  lda sel_world
  inc a
  cmp #5
  bcc :+
  lda #0
: sta sel_world
@moved:
  lda #SFX_ID_TICK
  jsr sfx
  jsr select_show
  bra @loop

; "< WORLD n >" and its name
select_show:
  jsr setup_indexes
  ldx #5
  ldy #10
  jsr clear_line
  ldx #5
  ldy #12
  jsr clear_line
  lda #PAL_HI
  sta text_attr
  ldx #13
  ldy #10
  jsr set_cursor
  lda #UI_ARROW_L
  jsr put_char
  lda #' '
  jsr put_char
  lda #<str_world
  sta ptr
  lda #>str_world
  sta ptr+1
  jsr put_str
  lda #' '
  jsr put_char
  lda sel_world
  clc
  adc #'1'
  jsr put_char
  lda #' '
  jsr put_char
  lda #UI_ARROW_R
  jsr put_char
  ldx sel_world
  lda str_world_lo,x
  sta ptr
  lda str_world_hi,x
  sta ptr+1
  lda #PAL_UI
  sta text_attr
  ldy #12
  jmp print_center

; X = first column, Y = row: 30 blanks
clear_line:
  jsr set_cursor
  ldx #30
: lda #' '
  jsr put_char
  dex
  bne :-
  rts

; ===========================================================================
; A game
; ===========================================================================
new_game:
  lda #3
  sta lives
  stz score
  stz score+1
  stz score+2
  lda #$02
  sta next_life
@stage:
  jsr stage_intro
  jsr play_stage
  lda result
  cmp #1
  bne @lost
  jsr stage_clear
  inc level
  lda level
  cmp #NUM_LEVELS
  bcc @stage
  jsr ending
  stz sel_world
  rts
@lost:
  dec lives
  bne @stage
  jmp game_over

; ---------------------------------------------------------------------------
; Panel screens
; ---------------------------------------------------------------------------
panel:
  jsr stop_music
  jsr hide_all_sprites
  jsr clear_overlay
  jsr screen_view
  DrawScreen BG_PANEL, #0, #0, #0
  jmp setup_indexes

stage_intro:
  lda #MODE_INTRO
  sta SIGNATURE+2
  jsr load_level                      ; for the world and the name
  jsr panel
  ; WORLD w-s
  lda #PAL_HI
  sta text_attr
  ldx #15
  ldy #6
  jsr set_cursor
  lda #<str_world
  sta ptr
  lda #>str_world
  sta ptr+1
  jsr put_str
  lda #' '
  jsr put_char
  jsr put_stage_id
  ; world name
  ldx world
  lda str_world_lo,x
  sta ptr
  lda str_world_hi,x
  sta ptr+1
  lda #PAL_UI
  sta text_attr
  ldy #8
  jsr print_center
  ; stage name
  ldx level
  lda level_name_lo,x
  sta ptr
  lda level_name_hi,x
  sta ptr+1
  lda #PAL_HI
  sta text_attr
  ldy #11
  jsr print_center
  ; lives
  lda #PAL_UI
  sta text_attr
  ldx #16
  ldy #15
  jsr set_cursor
  lda #<str_lives
  sta ptr
  lda #>str_lives
  sta ptr+1
  jsr put_str
  lda lives
  jsr put_dec
  PRINTC str_ready, 18, PAL_HI
  ; Sprout waves from the middle
  jsr begin_sprites
  lda #152
  sta s_x
  stz s_x+1
  lda #13 * 8 - 4
  sta s_y
  stz s_y+1
  lda #SP_PLAYER + PF_CHEER * 4
  sta s_t
  lda #PAL_PLAYER
  sta s_a
  stz s_f
  jsr emit_meta
  jsr end_sprites
  lda #MUS_START
  jsr play_music
  lda #<JINGLE_START_FRAMES
  ldx #>JINGLE_START_FRAMES
  jmp wait_frames

; ---------------------------------------------------------------------------
; Stage clear: the time left turns into points (10 a second)
; ---------------------------------------------------------------------------
stage_clear:
  lda #MODE_CLEAR
  sta SIGNATURE+2
  lda #<str_clear
  sta ptr
  lda #>str_clear
  sta ptr+1
  ldx #10
  ldy #11
  jsr ov_text
  lda #MUS_CLEAR
  jsr play_music
  lda #20
  ldx #0
  jsr wait_frames
@count:
  lda time
  ora time+1
  beq @done
  sed
  sec
  lda time
  sbc #1
  sta time
  lda time+1
  sbc #0
  sta time+1
  cld
  lda #$10
  jsr add_score_lo
  lda time
  and #3
  bne :+
  lda #SFX_ID_TICK
  jsr sfx
: jsr frame_wait
  jsr draw_hud_values
  bra @count
@done:
  jsr draw_hud_values
  lda #<JINGLE_CLEAR_FRAMES
  ldx #>JINGLE_CLEAR_FRAMES
  jsr wait_frames
  jmp clear_overlay

game_over:
  lda #MODE_OVER
  sta SIGNATURE+2
  jsr panel
  PRINTC str_over1, 7, PAL_HI
  PRINTC str_over2, 10, PAL_UI
  jsr show_final_score
  lda #MUS_OVER
  jsr play_music
  lda #<JINGLE_GAMEOVER_FRAMES
  ldx #>JINGLE_GAMEOVER_FRAMES
  jsr wait_frames
  lda level
  ldx #0
: cmp #6
  bcc :+
  sbc #6
  inx
  bra :-
: stx sel_world
  jmp wait_start

ending:
  lda #MODE_END
  sta SIGNATURE+2
  jsr panel
  PRINTC str_end1, 5, PAL_HI
  PRINTC str_end2, 7, PAL_UI
  PRINTC str_end3, 8, PAL_UI
  PRINTC str_end4, 10, PAL_HI
  PRINTC str_end5, 19, PAL_UI
  jsr show_final_score
  ; Sprout cheers
  jsr begin_sprites
  lda #152
  sta s_x
  stz s_x+1
  lda #12 * 8
  sta s_y
  stz s_y+1
  lda #SP_PLAYER + PF_CHEER * 4
  sta s_t
  lda #PAL_PLAYER
  sta s_a
  stz s_f
  jsr emit_meta
  jsr end_sprites
  lda #MUS_ENDING
  jsr play_music
  lda #180
  ldx #0
  jsr wait_frames
  jmp wait_start

; score on row 14, top on 16; updates the top score
show_final_score:
  lda #PAL_UI
  sta text_attr
  ldx #13
  ldy #14
  jsr set_cursor
  lda #<str_score
  sta ptr
  lda #>str_score
  sta ptr+1
  jsr put_str
  lda #' '
  jsr put_char
  lda #PAL_HI
  sta text_attr
  jsr put_score
  lda score+2
  cmp top+2
  bne :+
  lda score+1
  cmp top+1
  bne :+
  lda score
  cmp top
: bcc @show
  beq @show
  lda score
  sta top
  lda score+1
  sta top+1
  lda score+2
  sta top+2
  PRINTC str_newtop, 16, PAL_HI
  rts
@show:
  lda #PAL_UI
  sta text_attr
  ldx #13
  ldy #16
  jsr set_cursor
  lda #<str_top
  sta ptr
  lda #>str_top
  sta ptr+1
  jsr put_str
  lda #' '
  jsr put_char
  jsr put_char
  jsr put_char
  jmp put_top

wait_start:
  lda #$FF
  sta pad_prev
: jsr frame_wait
  lda pad_new
  and #(CL_PAD_START | CL_PAD_A)
  beq :-
  lda #SFX_ID_SELECT
  jmp sfx

; A/X = frames to wait (lo/hi)
wait_frames:
  sta dtmp+1
  stx tmp+2
: lda dtmp+1
  ora tmp+2
  beq :+
  jsr frame_wait
  lda dtmp+1
  bne @lo
  dec tmp+2
@lo:
  dec dtmp+1
  bra :-
: rts
