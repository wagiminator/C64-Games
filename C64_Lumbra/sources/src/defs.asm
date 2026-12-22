; =====================================================================
;  LUMBRA - constants, memory map, variables
; =====================================================================
        .cpu "6502i"
        .include "loader.inc"
SCRA    = $c000
SCRB    = $c400
SPRC    = $c800         ; common sprites 32..63
SPRL    = $d000         ; level sprites 64..127 (RAM below the I/O area)
CHL     = $e000         ; charset light world
CHS     = $e800         ; charset shadow world
SPRX    = $f000         ; more level sprites 192..254
COLRAM  = $d800
LEVEL   = $5800         ; level block / overlay
VICBUF  = $9e00         ; crunched VIC data while loading, afterwards run time code:
RC_ROT  = $9e00         ;  parallax rotation
RC_ROW  = $a600         ;  row copies (8 x 235)
RC_PA   = $ad60         ;  new column into A / B
RC_PB   = $adf8
NTR     = 32            ; colour changes on the screen
RC_FREE = $ae90         ;  free: 368 bytes
EVBASE  = $b000         ; raster event lists (8 x 128)
BUFX    = $b400         ; free for levels / bosses (3 KB)

NOB     = 16            ; objects
NEX     = 8             ; extra candidates (parts of big objects)
NBU     = 8            ; enemy bullets
NC      = NOB+NEX+NBU
ID_EX   = NOB
ID_BU   = NOB+NEX
NSH     = 9             ; player shots
NHW     = 7             ; multiplexed hardware sprites (sprite 0 = ship)
NBAND   = 5
MAXZ    = 14            ; raster zones

BOTLINE = 247
VBLINE  = 278-256
TOPLINE = 38

; ---- characters
C_BG    = 1             ; 32 parallax characters (4 rows of 8)
C_FX    = 33            ; shots and effects
C_TER   = 48            ; terrain from here

; ---- level block layout
lv_init  = LEVEL+0      ; jmp
lv_frame = LEVEL+3
lv_boss  = LEVEL+6      ; boss start
lv_bossf = LEVEL+9      ; boss frame
lv_shift = LEVEL+12     ; called after a dimension shift was started
LC       = LEVEL+$20
lc_mr0   = LC+0
lc_mr1   = LC+1
lc_nb    = LC+2
lc_mb    = LC+3         ; index of the main band
lc_s1f   = LC+4         ; parallax layer speeds (relative shift per frame, fraction)
lc_s2f   = LC+5
lc_map   = LC+6         ; map script
lc_ev    = LC+8         ; event script
lc_objl  = LC+10        ; map object pointers: lo table, hi table
lc_song  = LC+12
lc_songb = LC+13
lc_song1 = LC+30
lc_ter   = LEVEL+$7a     ; terrain colour light, shadow
lc_ph1   = LEVEL+$7c
lc_ph2   = LEVEL+$7d
lc_mc1   = LC+14        ; $d025 light, shadow
lc_mc2   = LC+16        ; $d026
lc_shc   = LC+18        ; shot colour light, shadow (0-7: hires)
lc_ship  = LC+20        ; ship colour
lc_ymin  = LC+22
lc_ymax  = LC+23
lc_num   = LC+24        ; level number
lc_flash = LC+25
lc_gh    = LC+26        ; ghost colour light, shadow
lc_bu    = LC+28        ; bullet colour of light and shadow bullets
lb_r0    = LC+$20       ; bands: 5 bytes each table
lb_r1    = lb_r0+5
lb_spf   = lb_r1+5
lb_spi   = lb_spf+5
lb_srcl  = lb_spi+5
lb_srch  = lb_srcl+5
lb_wm    = lb_srch+5    ; strip width - 1
lb_22    = lb_wm+5      ; $d022: 5 light, 5 shadow
lb_23    = lb_22+10
lc_sky   = LEVEL+$80    ; $d021 per row: 25 light, 25 shadow
lc_rowc  = lc_sky+50    ; colour of background cells per row: 25 + 25
lc_bgb   = lc_rowc+50   ; parallax character base per row (0 = none)
lc_bgp   = lc_bgb+25    ; phase per row
TD       = LEVEL+$140   ; object types: 32 entries per table
td_spr   = TD
td_anm   = TD+32        ; frames-1 (mask or modulo)
td_ans   = TD+64        ; ticks per frame
td_cl    = TD+96        ; colour light
td_cs    = TD+128       ; colour shadow
td_dim   = TD+160       ; 0 light, 1 shadow, 2 both
td_hp    = TD+192
td_sc    = TD+224       ; score (x10, BCD)
td_lo    = TD+256
td_hi    = TD+288
td_siz   = TD+320       ; 0: 24x21, 1: 48x42, 2: 48x21
td_die   = TD+352       ; explosion type
td_fl    = TD+384       ; bit0 harmless, bit1 no hit (invulnerable), bit2 pickup, bit3 ground
attrl    = LEVEL+$300   ; char attributes: colour | $80 solid | $40 weak spot
attrs    = LEVEL+$400
LEVDATA  = LEVEL+$500
BOSSDEF  = LEVEL+$500   ; boss: see arena.asm

; ---------------------------------------------------- zero page
        .virtual $02
frame   .byte ?
ready   .byte ?         ; next frame is complete
za      .byte ?
zx      .byte ?
zy      .byte ?
evi     .byte ?         ; event index (IRQ)
evr     .byte ?         ; list base shown by the IRQ
evw     .byte ?         ; list base being built
tpr     .byte ?
tpw     .byte ?
t0      .byte ?
t1      .byte ?
t2      .byte ?
t3      .byte ?
t4      .byte ?
t5      .byte ?
t6      .byte ?
t7      .byte ?
p0      .word ?
p1      .word ?
p2      .word ?
p3      .word ?
irqv    .fill 3         ; jmp to the interrupt routine
sp      .word ?         ; script pointer
dim     .byte ?         ; current world 0 light, 1 shadow
irx     .byte ?         ; iris active
irt     .byte ?
irb     .byte ?
joy     .byte ?
joyo    .byte ?
fired   .byte ?
pxl     .byte ?
pxh     .byte ?
py      .byte ?
pst     .byte ?         ; 0 alive, 1 exploding, 2 waiting
ptm     .byte ?
pinv    .byte ?
pfr     .byte ?
scrl    .byte ?         ; main scroll on
genc    .word ?         ; column being generated (map)
colp    .byte ?         ; coarse step pending
xfine   .byte ?
front   .byte ?         ; screen of the main band
mtw     .byte ?
qi      .byte ?
sii     .byte ?
zi      .byte ?
w0      .byte ?
ty      .byte ?
r10     .byte ?
r1c     .byte ?
evx     .byte ?
ex      .byte ?         ; extra candidate counter
rnd     .word ?
cx2     .byte ?         ; centre of the current object
cyy     .byte ?
sx2     .byte ?         ; centre of the ship
syy     .byte ?
nsh     .byte ?         ; active shots
tick    .byte ?         ; logic tick (stands still in frames with a colour shift)
full    .byte ?
nact    .byte ?         ; active objects and bullets
zline   .byte ?
mtw2    .byte ?
shk     .byte ?         ; screen shake
arena   .byte ?         ; boss arena mode (constant colours, 4-way)
evp     .word ?
gdx     .byte ?         ; ground movement since the last object pass
gdy     .byte ?         ; vertical movement of the boss
nstep   .byte ?         ; pixels moved this frame (main band)
rot1    .byte ?         ; pending parallax steps
rot2    .byte ?
bacc1   .byte ?
bacc2   .byte ?
        .cerror * > $92

        .endv

; ---- variables
        .virtual $0200
ob_t    .fill NOB
ob_xf   .fill NOB
ob_x    .fill NOB
ob_xh   .fill NOB
ob_yf   .fill NOB
ob_y    .fill NOB
ob_vxf  .fill NOB
ob_vxi  .fill NOB
ob_vyf  .fill NOB
ob_vyi  .fill NOB
ob_ax   .fill NOB
ob_ay   .fill NOB
ob_hp   .fill NOB
ob_dim  .fill NOB
ob_an   .fill NOB
ob_at   .fill NOB
ob_sl   .fill NOB
ob_sh   .fill NOB
ob_w    .fill NOB
ob_ph   .fill NOB       ; sine phase
ob_pi   .fill NOB       ; sine speed
ob_pa   .fill NOB       ; sine amplitude (0 off, 1..4)
ob_ps   .fill NOB       ; last sine offset
ob_fl   .fill NOB
ob_cn   .fill NOB       ; loop counter
        .cerror * > $0400
        .endv
        .virtual $bc00
rband   .fill 25                ; band of each row
rdim    .fill 25                ; world shown in each row
rowt    .fill 25                ; >0: terrain in this row (colour shift needed)
genb    .fill 25                ; column being generated
bfr     .fill NBAND             ; front buffer 0 / $10
bfi     .fill NBAND             ; fine scroll
bfc     .fill NBAND             ; fraction
bpo     .fill NBAND             ; strip position
bpd     .fill NBAND             ; preparation pending
bsl     .fill NBAND             ; expanded strip address
bsh     .fill NBAND
bsw     .fill NBAND             ; bytes per row of the expanded strip
zn_r    .fill MAXZ
zn_b    .fill MAXZ
zn_d    .fill MAXZ
zn_s    .fill MAXZ
mo_w    .fill 8                 ; active map objects: columns left
mo_h    .fill 8
mo_y    .fill 8
mo_l    .fill 8
mo_h2   .fill 8
sh_t    .fill NSH               ; shots: 0 off, else type
sh_c    .fill NSH               ; column
sh_r    .fill NSH               ; row
sh_v    .fill NSH               ; row speed (1/16 rows)
sh_f    .fill NSH
sh_l    .fill NSH               ; address where it is drawn (0 = not drawn)
sh_h    .fill NSH
sh_a    .fill NSH               ; characters below
sh_b    .fill NSH
        ; candidates
cy      .fill NC+1
cxl     .fill NC+1
cxh     .fill NC+1
cp      .fill NC+1
cc      .fill NC+1
cm      .fill NC+1      ; $ff multicolour, 0 hires (ghost)
sord    .fill NC+1
qfree   .fill NC+9
ob_ht   .fill NOB       ; hit flash
ob_sz   .fill NOB
bu_t    .fill NBU       ; bullets: 0 off, else 1 light, 2 shadow, 3 both
bu_xf   .fill NBU
bu_x    .fill NBU
bu_yf   .fill NBU
bu_y    .fill NBU
bu_vxf  .fill NBU
bu_vxi  .fill NBU
bu_vyf  .fill NBU
bu_vyi  .fill NBU
sh_x2   .fill NSH       ; shot centre x/2, y
sh_y    .fill NSH
shy0    .byte ?         ; vertical range of the shots
shy1    .byte ?
zn_22   .fill MAXZ
zn_23   .fill MAXZ
b18     .fill NBAND
b16     .fill NBAND
bcl     .fill NBAND
bch     .fill NBAND
bcr     .fill NBAND
zn_h    .fill MAXZ
tr_r    .fill NTR
tr_c    .fill NTR
tr_k    .fill NTR
rowo    .fill 25                ; >0: colour the whole row after each step
rowa    .fill 25                ; >0: row has something to copy
sndvars
        .cerror * > $c000
        .endv
ev_l    = EVBASE        ; line
ev_h    = EVBASE+$80    ; hardware sprite, $80 zone, $ff end
ev_x    = EVBASE+$100
ev_y    = EVBASE+$180
ev_p    = EVBASE+$200
ev_c    = EVBASE+$280
ev_10   = EVBASE+$300
ev_1c   = EVBASE+$380

T_EXS   = 1             ; common object types
T_EXB   = 2
T_PPOW  = 3
T_PEN   = 4
T_SPARK = 5
T_NOVA  = 6
T_WARN  = 7
F_HARMLESS = 1
F_NOHIT = 2
F_PICK  = 4
F_GROUND = 8
F_CARRY = 16
F_BOSS  = 32            ; hits go to the boss

SPR_SHIP = 40           ; 3 light, 3 shadow
SPR_BUL  = 46
SPR_POW  = 48
SPR_EN   = 50
SPR_EXS  = 52
CTRANS   = 12           ; frames of the world wave
