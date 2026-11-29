; ===========================================================================
; Video setup, palettes, pacing, audio, utilities
; ===========================================================================

; Our descriptors: step 1 on write. Selects IDX_T in A and IDX_C in B.
setup_indexes:
  jsr cl_wait
  ldx #IDX_P
@each:
  stx IDXA_SELECT
  lda #CFG_IDXA_FLAGS
  sta CFG_SELECT
  lda #(1 << IDX_FLAG_W_STP_ENA)
  sta CFG_PORT
  lda #CFG_IDXA_STP_L
  sta CFG_SELECT
  lda #1
  sta CFG_PORT
  lda #CFG_IDXA_STP_H
  sta CFG_SELECT
  stz CFG_PORT
  lda #CFG_IDXA_ADDR_H
  sta CFG_SELECT
  stz CFG_PORT
  dex
  bpl @each
select_ours:
  lda #IDX_T
  sta IDXA_SELECT
  lda #IDX_C
  sta IDXB_SELECT
  rts

; title and panels: UI bank as the main background bank, world as alternate
screen_view:
  SetChrBanks #3, #4, #3, #3, #2
  SetScroll #0, #0
  jmp setup_indexes

; play: world tiles main, UI alternate
play_view:
  SetChrBanks #4, #3, #3, #3, #2
  SetScroll #0, #0
  jmp setup_indexes

; world (A = 0-4) tiles into CHR bank 4, unless they are there
use_world:
  cmp cur_world
  beq @rts
  sta cur_world
  cmp #0
  bne :+
  UseTileset CHR_WORLD1, #4
  jmp @done
: cmp #1
  bne :+
  UseTileset CHR_WORLD2, #4
  jmp @done
: cmp #2
  bne :+
  UseTileset CHR_WORLD3, #4
  jmp @done
: cmp #3
  bne :+
  UseTileset CHR_WORLD4, #4
  jmp @done
: UseTileset CHR_WORLD5, #4
@done:
  jsr cl_wait
@rts:
  rts

; A = palette RAM low byte (bank * 16 + colour * 2): window A's IDX_P there
pal_seek:
  pha
  lda #IDX_P
  sta IDXA_SELECT
  lda #CFG_IDXA_ADDR_H
  sta CFG_SELECT
  stz CFG_PORT
  lda #CFG_IDXA_ADDR_M
  sta CFG_SELECT
  lda #>PAL_RAM
  sta CFG_PORT
  lda #CFG_IDXA_ADDR_L
  sta CFG_SELECT
  pla
  sta CFG_PORT
  rts

; banks 4-9 from theme_pal for `world`
world_palettes:
  jsr setup_indexes
  lda #(PAL_SKY * 16)
  jsr pal_seek
  lda #<theme_pal
  sta ptr
  lda #>theme_pal
  sta ptr+1
  ldx world
  beq @copy
: clc
  lda ptr
  adc #96
  sta ptr
  lda ptr+1
  adc #0
  sta ptr+1
  dex
  bne :-
@copy:
  ldy #0
: lda (ptr),y
  sta IDXA_PORT
  iny
  cpy #96
  bne :-
  stz shine_ph
  jmp select_ours

; every 8 frames the berries' highlight turns
cycle_shine:
  lda frames
  and #7
  bne @rts
  lda shine_ph
  inc a
  and #3
  sta shine_ph
  lda world
  asl a
  asl a
  ora shine_ph
  asl a
  tay
  lda #(PAL_ITEM * 16 + 10)
  jsr pal_seek
  lda shine_pal,y
  sta IDXA_PORT
  lda shine_pal+1,y
  sta IDXA_PORT
  jmp select_ours
@rts:
  rts

; ---------------------------------------------------------------------------
; Frame pacing and input
; ---------------------------------------------------------------------------
frame_wait:
  WaitTick
fw_after:
  sta ticks
  inc frames
  TickSound #VOICE_SFX
  jsr tick_sfx
  ReadPad #0
  sta pad
  lda pad_prev
  eor #$FF
  and pad
  sta pad_new
  lda pad
  sta pad_prev
  jmp select_ours

; ---------------------------------------------------------------------------
; Sound effects (voice 3) with priorities
; ---------------------------------------------------------------------------
sfx_prio_tbl: .byte 1, 3, 3, 2, 4, 5, 2, 6, 6, 6, 1
sfx_len_tbl:  .byte SFX_LEN_JUMP, SFX_LEN_SPRING, SFX_LEN_STOMP, SFX_LEN_BERRY, SFX_LEN_GEM
              .byte SFX_LEN_DOOR, SFX_LEN_CRUMBLE, SFX_LEN_LIFE, SFX_LEN_PAUSE, SFX_LEN_SELECT
              .byte SFX_LEN_TICK

; A = SFX_ID_*
sfx:
  tax
  lda sfx_t
  beq @play
  lda sfx_prio_tbl,x
  cmp sfx_prio
  bcs @play
  rts
@play:
  lda sfx_prio_tbl,x
  sta sfx_prio
  lda sfx_len_tbl,x
  sta sfx_t
  txa
  asl a
  tax
  jmp (sfx_jump,x)
sfx_jump:
  .addr @jump, @spring, @stomp, @berry, @gem, @door, @crumble, @life, @pause, @select, @tick
@jump:
  PlaySound SFX_JUMP, #VOICE_SFX
  jmp select_ours
@spring:
  PlaySound SFX_SPRING, #VOICE_SFX
  jmp select_ours
@stomp:
  PlaySound SFX_STOMP, #VOICE_SFX
  jmp select_ours
@berry:
  PlaySound SFX_BERRY, #VOICE_SFX
  jmp select_ours
@gem:
  PlaySound SFX_GEM, #VOICE_SFX
  jmp select_ours
@door:
  PlaySound SFX_DOOR, #VOICE_SFX
  jmp select_ours
@crumble:
  PlaySound SFX_CRUMBLE, #VOICE_SFX
  jmp select_ours
@life:
  PlaySound SFX_LIFE, #VOICE_SFX
  jmp select_ours
@pause:
  PlaySound SFX_PAUSE, #VOICE_SFX
  jmp select_ours
@select:
  PlaySound SFX_SELECT, #VOICE_SFX
  jmp select_ours
@tick:
  PlaySound SFX_TICK, #VOICE_SFX
  jmp select_ours

; counts sfx_t down once a frame
tick_sfx:
  lda sfx_t
  beq :+
  dec sfx_t
: rts

; ---------------------------------------------------------------------------
; Music
; ---------------------------------------------------------------------------

; A = MUS_*: plays it unless it is playing
play_music:
  cmp music
  bne play_music_force
  rts
play_music_force:
  pha
  jsr stop_music
  pla
  sta music
  asl a
  tax
  jmp (play_jump,x)
play_jump:
  .addr @none, @title, @start, @w1, @w2, @w3, @w4, @w5, @clear, @miss, @over, @ending
@title:
  PlaySong SONG_TITLE
  jmp setup_indexes
@start:
  PlaySong SONG_START
  jmp setup_indexes
@w1:
  PlaySong SONG_WORLD1
  jmp setup_indexes
@w2:
  PlaySong SONG_WORLD2
  jmp setup_indexes
@w3:
  PlaySong SONG_WORLD3
  jmp setup_indexes
@w4:
  PlaySong SONG_WORLD4
  jmp setup_indexes
@w5:
  PlaySong SONG_WORLD5
  jmp setup_indexes
@clear:
  PlaySong SONG_CLEAR
  jmp setup_indexes
@miss:
  PlaySong SONG_MISS
  jmp setup_indexes
@over:
  PlaySong SONG_GAMEOVER
  jmp setup_indexes
@ending:
  PlaySong SONG_ENDING
@none:
  jmp setup_indexes

stop_music:
  StopSound #VOICE_SFX
  stz sfx_t
  lda music
  stz music
  asl a
  tax
  jmp (stop_jump,x)
stop_jump:
  .addr @none, @title, @start, @w1, @w2, @w3, @w4, @w5, @clear, @miss, @over, @ending
@title:
  StopSong SONG_TITLE
  jmp setup_indexes
@start:
  StopSong SONG_START
  jmp setup_indexes
@w1:
  StopSong SONG_WORLD1
  jmp setup_indexes
@w2:
  StopSong SONG_WORLD2
  jmp setup_indexes
@w3:
  StopSong SONG_WORLD3
  jmp setup_indexes
@w4:
  StopSong SONG_WORLD4
  jmp setup_indexes
@w5:
  StopSong SONG_WORLD5
  jmp setup_indexes
@clear:
  StopSong SONG_CLEAR
  jmp setup_indexes
@miss:
  StopSong SONG_MISS
  jmp setup_indexes
@over:
  StopSong SONG_GAMEOVER
  jmp setup_indexes
@ending:
  StopSong SONG_ENDING
@none:
  jmp setup_indexes

; ---------------------------------------------------------------------------
; Utilities
; ---------------------------------------------------------------------------

; 16-bit xorshift: A = next random byte. Keeps X and Y.
rand:
  lda seed+1
  lsr a
  lda seed
  ror a
  eor seed+1
  sta seed+1
  ror a
  eor seed
  sta seed
  eor seed+1
  sta seed+1
  lda seed
  eor frames
  rts

clear_bss:
  lda #<__BSS_RUN__
  sta ptr
  lda #>__BSS_RUN__
  sta ptr+1
  ldx #>__BSS_SIZE__
  ldy #0
  lda #0
@pages:
  cpx #0
  beq @tail
: sta (ptr),y
  iny
  bne :-
  inc ptr+1
  dex
  bra @pages
@tail:
  cpy #<__BSS_SIZE__
  beq @done
  sta (ptr),y
  iny
  bra @tail
@done:
  rts
