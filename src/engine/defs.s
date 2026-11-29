; ---------------------------------------------------------------------------
; Constants
; ---------------------------------------------------------------------------
COLS        = 16                      ; field cells across (16 px each)
ROWS        = 12                      ; field cells down
FIELD_H     = ROWS * 16               ; 192
FY          = 8                       ; screen y of field y 0 (table row 1)
X_MAX       = 243                     ; highest x of a body

; cell types (tools/gen_levels.py)
CT_EMPTY    = 0
CT_SKY2     = 1
CT_GROUND   = 2
CT_LEDGE    = 3
CT_SPRING   = 4
CT_THORN    = 5
CT_CRUMBLE  = 6
CT_DECOR1   = 7
CT_DECOR2   = 8
CT_BERRY    = 9
CT_GEM      = 10
CT_ICE      = 11
CT_DOOR     = 12                      ; engine: the door's two cells
CT_CRACK    = 13                      ; engine: a crumbling block about to go

; cell flags (type_flags)
F_TOP       = $01                     ; can be stood on
F_SOLID     = $02                     ; blocks sides and heads
F_HAZ       = $04                     ; thorns
F_ITEM      = $08                     ; berry or gem

; physics, 1/16 px per frame
WALK_MAX    = 24
ACCEL       = 2
DECEL       = 3
AIR_DECEL   = 1
TURN        = 4
GRAVITY     = 4
FALL_MAX    = 80
JUMP_V      = <-84
JUMP_CUT    = <-24
SPRING_HI   = <-124
SPRING_LO   = <-100
STOMP_HI    = <-72
STOMP_LO    = <-48
COYOTE      = 6
JBUF        = 5

; objects: 0 the player, 1-7 enemies
NOBJ        = 8
OS_NONE     = 0
OS_ALIVE    = 1
OS_POOF     = 2                       ; enemy: a puff of smoke, then gone
OS_STUN     = 3                       ; Thorne flattened for a while
OS_DYING    = 4                       ; player: hurt, falling off the screen
OS_CHEER    = 5                       ; player: in the door

EK_BEETLE   = 0
EK_HOPPER   = 1
EK_BEE      = 2
EK_THISTLE  = 3
EK_THORNE   = 4

; effects (sprites with no body)
NFX         = 6
FX_NONE     = 0
FX_SPARK    = 1
FX_POINTS   = 2

NCRUMB      = 8                       ; crumbling blocks at once
CRUMB_T     = 28                      ; frames from the first step to gone

NT0         = MIA_VIDEO_BG_NT_OFFSET
AT0         = MIA_VIDEO_BG_ATTR_OFFSET
OVNT        = MIA_VIDEO_OVERLAY_NT_OFFSET
OVAT        = MIA_VIDEO_OVERLAY_ATTR_OFFSET
OAM         = MIA_VIDEO_OAM_OFFSET
PAL_RAM     = $000100
IDX_T       = $00                     ; our descriptors: tiles (window A)
IDX_C       = $01                     ; attributes (window B)
IDX_S       = $02                     ; OAM stream (window A)
IDX_P       = $03                     ; palette RAM (window A)

ALT         = $80                     ; background attribute: alternate CHR bank
SP_FLIPX    = $20                     ; sprite attribute bits
SP_FLIPY    = $40

SPR_MAX     = 64                      ; OAM records the renderer scans

VOICE_SFX   = 3
SIGNATURE   = $0280                   ; 'S','P', mode for checks/automation

; modes (SIGNATURE+2)
MODE_TITLE  = 1
MODE_PLAY   = 2
MODE_INTRO  = 3
MODE_OVER   = 4
MODE_END    = 5
MODE_SELECT = 6
MODE_CLEAR  = 7

; music
MUS_NONE    = 0
MUS_TITLE   = 1
MUS_START   = 2
MUS_WORLD   = 3                       ; .. MUS_WORLD + 4
MUS_CLEAR   = 8
MUS_MISS    = 9
MUS_OVER    = 10
MUS_ENDING  = 11

; sound effects
SFX_ID_JUMP    = 0
SFX_ID_SPRING  = 1
SFX_ID_STOMP   = 2
SFX_ID_BERRY   = 3
SFX_ID_GEM     = 4
SFX_ID_DOOR    = 5
SFX_ID_CRUMBLE = 6
SFX_ID_LIFE    = 7
SFX_ID_PAUSE   = 8
SFX_ID_SELECT  = 9
SFX_ID_TICK    = 10

; HUD (table columns / rows)
HUD_COL     = 33
HUD_SCORE_ROW = 2
HUD_TOP_ROW = 5
HUD_STAGE_ROW = 8
HUD_TIME_ROW = 11
HUD_BERRY_ROW = 13
HUD_LIFE_ROW = 15
HUD_WORLD_ROW = 18
