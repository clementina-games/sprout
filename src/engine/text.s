; Text through IDX_T / IDX_C on table 0
; ---------------------------------------------------------------------------

; X = column, Y = row: both windows at that cell of table 0.
set_cursor:
  txa
  clc
  adc row40_lo,y
  sta tmp
  lda row40_hi,y
  adc #0
  sta tmp+1
  lda #CFG_IDXA_ADDR_H
  sta CFG_SELECT
  stz CFG_PORT
  lda #CFG_IDXB_ADDR_H
  sta CFG_SELECT
  stz CFG_PORT
  clc
  lda tmp
  adc #<NT0
  tax
  lda tmp+1
  adc #>NT0
  ldy #CFG_IDXA_ADDR_M
  sty CFG_SELECT
  sta CFG_PORT
  lda #CFG_IDXA_ADDR_L
  sta CFG_SELECT
  stx CFG_PORT
  clc
  lda tmp
  adc #<AT0
  tax
  lda tmp+1
  adc #>AT0
  ldy #CFG_IDXB_ADDR_M
  sty CFG_SELECT
  sta CFG_PORT
  lda #CFG_IDXB_ADDR_L
  sta CFG_SELECT
  stx CFG_PORT
  rts

; X = column, Y = row: both windows at that cell of the overlay.
ov_cursor:
  txa
  clc
  adc row40_lo,y
  sta tmp
  lda row40_hi,y
  adc #0
  sta tmp+1
  lda #CFG_IDXA_ADDR_H
  sta CFG_SELECT
  lda #^OVNT
  sta CFG_PORT
  lda #CFG_IDXB_ADDR_H
  sta CFG_SELECT
  lda #^OVAT
  sta CFG_PORT
  clc
  lda tmp
  adc #<OVNT
  tax
  lda tmp+1
  adc #>OVNT
  ldy #CFG_IDXA_ADDR_M
  sty CFG_SELECT
  sta CFG_PORT
  lda #CFG_IDXA_ADDR_L
  sta CFG_SELECT
  stx CFG_PORT
  clc
  lda tmp
  adc #<OVAT
  tax
  lda tmp+1
  adc #>OVAT
  ldy #CFG_IDXB_ADDR_M
  sty CFG_SELECT
  sta CFG_PORT
  lda #CFG_IDXB_ADDR_L
  sta CFG_SELECT
  stx CFG_PORT
  rts

; A = tile, written with text_attr
put_char:
  sta IDXA_PORT
  lda text_attr
  sta IDXB_PORT
  rts

; ptr = zero-terminated string
put_str:
  ldy #0
: lda (ptr),y
  beq :+
  jsr put_char
  iny
  bra :-
: rts

; A = BCD byte: two digits
put_bcd:
  pha
  lsr a
  lsr a
  lsr a
  lsr a
  ora #'0'
  jsr put_char
  pla
  and #$0F
  ora #'0'
  jmp put_char

; A = 0-9: one digit
put_dec:
  cmp #10
  bcc :+
  lda #9
: ora #'0'
  jmp put_char

; A = 0-99: two digits
put_dec2:
  ldx #'0'
: cmp #10
  bcc :+
  sbc #10
  inx
  bra :-
: pha
  txa
  jsr put_char
  pla
  ora #'0'
  jmp put_char

put_score:
  lda score+2
  jsr put_bcd
  lda score+1
  jsr put_bcd
  lda score
  jmp put_bcd

put_top:
  lda top+2
  jsr put_bcd
  lda top+1
  jsr put_bcd
  lda top
  jmp put_bcd

; ---------------------------------------------------------------------------
; ---------------------------------------------------------------------------
; Overlay
; ---------------------------------------------------------------------------
clear_overlay:
  jsr select_ours
  ldx #0
  ldy #0
  jsr ov_cursor
  lda #PAL_HI
  sta text_attr
  ldx #250
: lda #' '
  jsr put_char
  jsr put_char_blank
  jsr put_char_blank
  jsr put_char_blank
  dex
  bne :-
  rts
put_char_blank:
  lda #' '
  jmp put_char

; ptr = string, X = column, Y = row: on the overlay in PAL_HI
ov_text:
  phx
  phy
  jsr select_ours
  lda #PAL_HI
  sta text_attr
  ply
  plx
  jsr ov_cursor
  jmp put_str

ov_pause:
  lda #<str_pause
  sta ptr
  lda #>str_pause
  sta ptr+1
  ldx #13
  ldy #12
  jmp ov_text

; ptr = string, Y = row: centred, in text_attr
print_center:
  phy
  ldy #0
: lda (ptr),y
  beq :+
  iny
  bra :-
: tya
  eor #$FF
  sec
  adc #40                             ; 40 - len
  lsr a
  tax
  ply
  jsr set_cursor
  jmp put_str

.macro PRINTC str, prow, pal
  lda #pal
  sta text_attr
  lda #<str
  sta ptr
  lda #>str
  sta ptr+1
  ldy #prow
  jsr print_center
.endmacro

.macro PRINTAT str, pcol, prow, pal
  lda #pal
  sta text_attr
  ldx #pcol
  ldy #prow
  jsr set_cursor
  lda #<str
  sta ptr
  lda #>str
  sta ptr+1
  jsr put_str
.endmacro
