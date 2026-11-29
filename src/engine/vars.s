; ---------------------------------------------------------------------------
; Zero page
; ---------------------------------------------------------------------------
.segment "ZEROPAGE"
ptr:        .res 2
ptr2:       .res 2
tmp:        .res 4
seed:       .res 2
pad:        .res 1
pad_new:    .res 1
pad_prev:   .res 1
ticks:      .res 1
frames:     .res 1
text_attr:  .res 1
q_y:        .res 1                    ; cell queries: pixel y
q_x:        .res 1
cnt:        .res 1
hitwall:    .res 1                    ; move_x: blocked
landed:     .res 1                    ; move_y: cell type landed on, $FF none
bumped:     .res 1
land_cell:  .res 1
; sprite emitter
e_x:        .res 2
e_y:        .res 2
e_attr:     .res 1
s_t:        .res 1
s_x:        .res 2
s_y:        .res 2
s_a:        .res 1
s_f:        .res 1                    ; bit 0 flip x
spr_n:      .res 1
dtmp:       .res 2
col:        .res 1
row:        .res 1
ob:         .res 1                    ; object being updated

; ---------------------------------------------------------------------------
; Variables (cleared at start)
; ---------------------------------------------------------------------------
.segment "BSS"
; objects (0 player, 1-7 enemies)
o_state:    .res NOBJ
o_kind:     .res NOBJ
o_x:        .res NOBJ
o_xf:       .res NOBJ
o_y:        .res NOBJ
o_yf:       .res NOBJ
o_vx:       .res NOBJ
o_vy:       .res NOBJ
o_ground:   .res NOBJ
o_dir:      .res NOBJ                 ; 0 right, 1 left
o_timer:    .res NOBJ
o_anim:     .res NOBJ
o_home_x:   .res NOBJ
o_home_y:   .res NOBJ

; the player
p_coyote:   .res 1
p_jbuf:     .res 1
p_frame:    .res 1
p_ice:      .res 1
p_cut:      .res 1
p_t:        .res 2                    ; dying / cheering timer

; effects
fx_kind:    .res NFX
fx_x:       .res NFX
fx_y:       .res NFX
fx_t:       .res NFX
fx_aux:     .res NFX

; crumbling blocks
cr_cell:    .res NCRUMB
cr_t:       .res NCRUMB
; a spring pressed down: cell, frames left
spr_cell:   .res 1
spr_t:      .res 1

lives:      .res 1
score:      .res 3                    ; BCD, low first
top:        .res 3
next_life:  .res 1                    ; BCD ten-thousands of the next extra life
hud_dirty:  .res 1

; the stage
level:      .res 1                    ; 0-29
world:      .res 1                    ; 0-4
cur_world:  .res 1                    ; world whose tileset is in bank 4, or $FF
berries:    .res 1                    ; left to pick
door_cell:  .res 1
door_open:  .res 1
time:       .res 2                    ; BCD seconds, low first
sec_t:      .res 1
result:     .res 1                    ; 0 playing, 1 cleared, 2 lost
paused:     .res 1
music:      .res 1
sfx_prio:   .res 1
sfx_t:      .res 1
sel_world:  .res 1
shine_ph:   .res 1
; title
tp_x:       .res 2
tp_blink:   .res 1
spr_prev:   .res 1

; the field: 12 rows of 16 cells, page aligned
.segment "FIELD"
fld:        .res 256
ffl:        .res 256
