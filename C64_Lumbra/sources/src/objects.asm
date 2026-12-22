; =====================================================================
;  Objects: byte code scripts, movement, animation, collisions
; =====================================================================
objects
        lda #0
        sta ex
        sta nact
        lda late                ; no time: movement only
        bne +
        inc tick
        lda #1
        bne ++
+       lda #0
+       sta full
        ldx #NOB-1
_l      lda ob_t,x
        bne _act
        lda #$ff
        sta cy,x
_nx     dex
        bpl _l
_fin    ; extras not used in this frame
        ldy ex
        lda #$ff
-       cpy #NEX
        bcs +
        sta cy+ID_EX,y
        iny
        bne -
+       rts
_gone   lda #0
        sta ob_t,x
_hid    lda #$ff
        sta cy,x
        bne _nx
_neg    adc ob_x,x
        sta ob_x,x
        bcs _hx
        dec ob_xh,x
        jmp _hx
_act    ; ================ every frame: movement
        inc nact
        lda ob_yf,x
        clc
        adc ob_vyf,x
        sta ob_yf,x
        lda ob_y,x
        adc ob_vyi,x
        sta ob_y,x
        lda ob_xf,x
        clc
        adc ob_vxf,x
        sta ob_xf,x
        lda ob_vxi,x
        bmi _neg
        adc ob_x,x
        sta ob_x,x
        bcc _hx
        inc ob_xh,x
_hx     lda ob_pa,x
        beq _nosin
        tay
        lda ob_ph,x
        clc
        adc ob_pi,x
        sta ob_ph,x
        lsr
        lsr
        clc
        adc sinofs,y
        tay
        lda sintab,y            ; signed offset
        tay
        sec
        sbc ob_ps,x
        clc
        adc ob_y,x
        sta ob_y,x
        tya
        sta ob_ps,x
_nosin  lda ob_fl,x
        and #F_GROUND
        beq _ng
        lda ob_y,x              ; fixed to the ground or to the boss
        clc
        adc gdy
        sta ob_y,x
        lda gdx
        bmi _gn
        lda ob_x,x
        sec
        sbc gdx
        sta ob_x,x
        bcs _ng
        dec ob_xh,x
        jmp _ng
_gn     lda ob_x,x
        sec
        sbc gdx
        sta ob_x,x
        bcc _ng
        inc ob_xh,x
_ng     ; ================ every second frame: script, animation, collisions
        lda full
        beq _cheap
        txa
        eor tick
        lsr
        bcs _cheap
        jmp _full
_cheap  ; ---- limits, position of the sprite
        lda ob_y,x
        cmp #252
        bcs _gone3
        ldy ob_sz,x
        bne _bigj
        sta cy,x
        lda ob_x,x
        sta cxl,x
        lda ob_xh,x
        sta cxh,x
        bne _xt
_nx3    dex
        bmi +
        jmp _l
+       jmp _fin
_xt     bmi _gone3
        cmp #2
        bcs _hid3
        lda ob_x,x
        cmp #92
        bcc _nx3
        cmp #200                ; far right: gone (spawned at 88)
        bcs _gone3
_hid3   lda #$ff
        sta cy,x
        bne _nx3
_gone3  jmp _gone
_bigj   lda #0
        sta t3                  ; (no collision)
        jmp _big

_full   dec ob_w,x
        bne +
        jsr run_script
        lda ob_t,x
        beq _gone3
+       lda ob_ax,x
        beq +
        clc
        adc ob_vxf,x
        sta ob_vxf,x
        lda ob_ax,x
        jsr _sgn
        adc ob_vxi,x
        sta ob_vxi,x
+       lda ob_ay,x
        beq +
        clc
        adc ob_vyf,x
        sta ob_vyf,x
        lda ob_ay,x
        jsr _sgn
        adc ob_vyi,x
        sta ob_vyi,x
+       ; ---- animation
        ldy ob_t,x
        dec ob_at,x
        bne _noan
        lda td_ans,y
        sta ob_at,x
        lda ob_an,x
        cmp td_anm,y
        bcc +
        lda #$ff
+       adc #1                  ; (C = 0; or $ff + 1 + C)
        cmp #2
        bcs +
        and #1
+       sta ob_an,x
_noan   ; ---- colour, world
        lda ob_ht,x
        beq _nofl
        dec ob_ht,x
        lda #1
        sta cc,x
        lda #$ff
        bne _dm
_nofl   lda ob_dim,x
        cmp #2
        bcs _real
        cmp dim
        beq _real
        ldy dim
        lda lc_gh,y             ; other world: only its ghost
        sta cc,x
        lda #0
        beq _dm
_real   lda dim
        bne +
        lda td_cl,y
        jmp ++
+       lda td_cs,y
+       sta cc,x
        lda #$ff
_dm     sta cm,x
        ldy ob_t,x
        lda td_siz,y
        sta ob_sz,x
        bne _bigf
        lda td_spr,y
        clc
        adc ob_an,x
        sta cp,x
        lda ob_y,x
        cmp #252
        bcs _gone2
        sta cy,x
        lda ob_x,x
        sta cxl,x
        lda ob_xh,x
        sta cxh,x
        beq _v
        bmi _gone2
        cmp #2
        bcs _hid2
        lda ob_x,x
        cmp #92
        bcs _far
_v      lda ob_xh,x
        lsr
        lda ob_x,x
        adc #12                 ; (C = bit 8)
        ror
        jmp _c2
_far    cmp #200
        bcs _gone2
_hid2   jmp _hid
_gone2  jmp _gone
_bigf   lda #1
        sta t3
        ; ---- objects of 4 or 2 sprites
_big    lda ob_xh,x
        beq _bvis
        bmi _left
        cmp #2
        bcs _hid2
        lda ob_x,x
        cmp #92
        bcc _bvis
        cmp #200
        bcs _gone2
        bcc _hid2
_left   lda ob_x,x
        cmp #200
        bcc _gone2
_bvis   lda ob_sz,x             ; 1: 2x2, 2: 2x1
        sta t7
        cmp #2
        lda ob_an,x
        rol                     ; *2 (+1 for 2x1: removed below)
        ldy t7
        cpy #1
        bne +
        asl
        bne ++
        beq ++
+       and #$fe
+       ldy ob_t,x
        clc
        adc td_spr,y
        sta t6                  ; first sprite
        lda ob_y,x
        sta cy,x
        lda ob_x,x
        sta cxl,x
        lda ob_xh,x
        sta cxh,x
        bpl +
        lda #$ff
        sta cy,x                ; left half is out
+       lda t6
        sta cp,x
        ; right half
        lda ob_x,x
        clc
        adc #24
        sta t4
        lda ob_xh,x
        adc #0
        sta t5
        bmi _norh
        lsr
        bcc +
        lda t4
        cmp #88
        bcs _norh
+       lda ob_y,x
        ldy t6
        iny
        jsr _extra
_norh   lda t7
        cmp #1
        bne _bc
        ; lower row
        lda ob_y,x
        cmp #205
        bcs _bc
        adc #21
        pha
        lda t5
        bmi _nor2
        lsr
        bcc +
        lda t4
        cmp #88
        bcs _nor2
+       pla
        pha
        ldy t6
        iny
        iny
        iny
        jsr _extra
_nor2   lda ob_xh,x
        bmi _pla
        sta t5
        lda ob_x,x
        sta t4
        pla
        ldy t6
        iny
        iny
        jsr _extra
        jmp _bc
_pla    pla
_bc     lda t3
        bne +
        jmp _nx
+       lda ob_x,x
        clc
        adc #24
        sta t0
        lda ob_xh,x
        adc #0
        lsr
        lda t0
        ror
        jmp _c2
_sgn    ; sign extension of A for a 16 bit add, carry kept
        bmi +
        lda #0
        rts
+       lda #$ff
        rts
_extra  sta t1                  ; Y = pointer, A = y position
        sty t2
        ldy ex
        cpy #NEX
        bcs +
        lda t1
        sta cy+ID_EX,y
        lda t4
        sta cxl+ID_EX,y
        lda t5
        sta cxh+ID_EX,y
        lda t2
        sta cp+ID_EX,y
        lda cc,x
        sta cc+ID_EX,y
        lda cm,x
        sta cm+ID_EX,y
        inc ex
+       rts
        ; ---- collisions
_c2     sta cx2
        ldy ob_dim,x
        cpy #2
        bcs +
        cpy dim
        bne _nx2                ; ghost: nothing touches it
+       ldy ob_t,x
        lda td_siz,y
        tay
        lda ob_y,x
        clc
        adc szhy,y
        sta cyy
        lda ob_fl,x
        and #F_HARMLESS
        bne _nocs
        ; ship
        lda cx2
        sec
        sbc sx2
        bcs +
        eor #$ff
        adc #1
+       cmp szdx,y
        bcs _nocs
        lda cyy
        sec
        sbc syy
        bcs +
        eor #$ff
        adc #1
+       cmp szdy,y
        bcs _nocs
        lda ob_fl,x
        and #F_PICK
        bne _pick
        jsr ship_hit
        lda ob_fl,x
        and #F_NOHIT|F_BOSS
        bne _nocs
        lda #4
        jsr ob_damage
        jmp _nx
_pick   jsr pickup
        lda #0
        sta ob_t,x
_nx2    jmp _nx
_nocs   ; shots
        lda nsh
        beq _nx2
        lda ob_fl,x
        and #F_NOHIT|F_PICK
        bne _nx2
        lda cyy
        clc
        adc #26
        bcs +
        cmp shy0
        bcc _nx2
+       lda cyy
        sbc #25
        bcc +
        cmp shy1
        bcs _nx2
+       lda szsx,y
        sta t1
        lda szsy,y
        sta t2
        ldy #NSH-1
_sl     lda sh_t,y
        beq _sn
        lda sh_x2,y
        sec
        sbc cx2
        bcs +
        eor #$ff
        adc #1
+       cmp t1
        bcs _sn
        lda sh_y,y
        sec
        sbc cyy
        bcs +
        eor #$ff
        adc #1
+       cmp t2
        bcs _sn
        lda #0
        sta sh_t,y
        dec nsh
        lda shdmg
        jsr ob_damage
        lda ob_t,x
        beq _nx2
        lda ob_fl,x
        and #F_NOHIT
        bne _nx2
_sn     dey
        bpl _sl
        jmp _nx
        ;      24x21 48x42 48x21
szhy    .byte 10,21,10
szdx    .byte 8,14,14
szdy    .byte 11,20,11
szsx    .byte 11,18,18
szsy    .byte 14,25,14
sinofs  .byte 0,0,64,128,192

; ---- damage A to object X
ob_damage
        sta t0
        lda ob_fl,x
        and #F_BOSS
        beq +
        lda t0
        jsr boss_damage
        lda #2
        sta ob_ht,x
        rts
+       lda ob_hp,x
        sec
        sbc t0
        sta ob_hp,x
        beq ob_kill
        bcc ob_kill
        lda #2
        sta ob_ht,x
        lda #SFX_HIT
        jmp sfx_start
ob_kill ldy ob_t,x
        lda td_sc,y
        jsr add_score
        inc kills
        lda ob_fl,x
        and #F_CARRY
        beq _nocar
        ; ---- carrier: becomes a capsule
        inc carry_n
        lda carry_n
        cmp #3
        bcc +
        lda #0
        sta carry_n
        sec
+       lda #T_PPOW
        bcc +
        lda #T_PEN
+       sta t0
        lda ob_x,x
        sta t4
        lda ob_xh,x
        sta t5
        lda ob_y,x
        sta t6
        lda t0
        jsr spawn_at            ; (keeps X)
_nocar  ldy ob_t,x
        lda td_die,y
        ; ---- turn into an explosion (A: 0 small, 1 big, 2 big + debris)
ob_boom sta t3
        cmp #0
        bne _bg
        ldy ob_t,x
        lda td_siz,y
        beq +
        lda #12
        jsr _off
+       lda #T_EXS
        jsr _set
        lda #SFX_EXPL
        jmp sfx_start
_bg     ldy ob_t,x
        lda td_siz,y
        bne +
        lda #$f4                ; centre the 48x42 picture
        jsr _off
+       lda #T_EXB
        jsr _set
        lda t3
        cmp #2
        bcc +
        lda #12
        sta shk
+       lda #SFX_BIG
        jmp sfx_start
_off    pha                     ; move x by A, y by A
        clc
        adc ob_y,x
        sta ob_y,x
        pla
        bmi +
        clc
        adc ob_x,x
        sta ob_x,x
        bcc _or
        inc ob_xh,x
_or     rts
+       clc
        adc ob_x,x
        sta ob_x,x
        bcs _or
        dec ob_xh,x
        rts
_set    jsr ob_type
        lda ob_vxi,x            ; half speed
        cmp #$80
        ror
        sta ob_vxi,x
        ror ob_vxf,x
        lda #0
        sta ob_vyi,x
        sta ob_vyf,x
        sta ob_ax,x
        sta ob_ay,x
        sta ob_pa,x
        sta ob_ht,x
        lda #<exp_scr
        sta ob_sl,x
        lda #>exp_scr
        sta ob_sh,x
        lda #1
        sta ob_w,x
        rts
exp_scr .byte 1,8,0            ; WAIT 14, END (animation length)

; ---- object X gets type A
ob_type sta ob_t,x
        tay
        lda td_fl,y
        sta ob_fl,x
        lda td_siz,y
        sta ob_sz,x
        lda td_dim,y
        sta ob_dim,x
        lda td_hp,y
        sta ob_hp,x
        lda td_ans,y
        sta ob_at,x
        lda #0
        sta ob_an,x
        rts

; ---- new object: A = type, t4/t5 = x, t6 = y. C = 1: no room. Keeps X.
;      Y = the new object
spawn_at
        sta t0
        stx t1
        ldx #NOB-1
-       lda ob_t,x
        beq +
        dex
        bpl -
        ldx t1
        sec
        rts
+       lda t0
        jsr ob_type
        lda td_lo,y
        sta ob_sl,x
        lda td_hi,y
        sta ob_sh,x
        lda t4
        sta ob_x,x
        lda t5
        sta ob_xh,x
        lda t6
        sta ob_y,x
        lda #0
        sta ob_xf,x
        sta ob_yf,x
        sta ob_vxf,x
        sta ob_vxi,x
        sta ob_vyf,x
        sta ob_vyi,x
        sta ob_ax,x
        sta ob_ay,x
        sta ob_ph,x
        sta ob_pa,x
        sta ob_ps,x
        sta ob_ht,x
        sta ob_cn,x
        lda #1
        sta ob_w,x
        txa
        tay
        ldx t1
        clc
        rts

; ---------------------------------------------------- byte code
run_script
        lda ob_sl,x
        sta sp
        lda ob_sh,x
        sta sp+1
rs_next ldy #0
        lda (sp),y
        asl
        adc #<optab
        sta rs_j+1
        iny
rs_j    jmp (optab)
        .align 64
optab   .word op_end,op_wait,op_vel,op_acc,op_sin,op_goto,op_fire,op_loop
        .word op_spawn,op_dim,op_sfx,op_type,op_homey,op_flags,op_aim,op_call
        .word op_phase,op_ifdim,op_ifrnd,op_hp,op_pos
        .cerror (<optab) > 256-42, "optab crosses a page"
; advance the script by A bytes and go on
adv     clc
        adc sp
        sta sp
        bcc rs_next
        inc sp+1
        jmp rs_next
op_end  lda #0
        sta ob_t,x
        rts
op_wait lda (sp),y
        sta ob_w,x
        lda sp
        clc
        adc #2
        sta ob_sl,x
        lda sp+1
        adc #0
        sta ob_sh,x
        rts
; signed byte (1/32 pixel) -> 8.8 in t0 (fraction), A (integer)
vconv   sta t0
        ldy #0
        cmp #$80
        bcc +
        ldy #$ff
+       sty t1
        asl
        rol t1
        asl
        rol t1
        asl
        rol t1
        sta t0
        lda t1
        rts
op_vel  lda (sp),y
        jsr vconv
        sta ob_vxi,x
        lda t0
        sta ob_vxf,x
        ldy #2
        lda (sp),y
        jsr vconv
        sta ob_vyi,x
        lda t0
        sta ob_vyf,x
        lda #3
        bne adv
op_acc  lda (sp),y
        sta ob_ax,x
        iny
        lda (sp),y
        sta ob_ay,x
        lda #3
        bne adv
op_sin  lda (sp),y
        sta ob_pi,x
        iny
        lda (sp),y
        sta ob_pa,x
        lda #3
        bne adv
op_goto lda (sp),y
        pha
        iny
        lda (sp),y
        sta sp+1
        pla
        sta sp
        jmp rs_next
op_fire lda (sp),y              ; pattern, speed
        sta t2
        iny
        lda (sp),y
        sta t3
        lda sp
        pha
        lda sp+1
        pha
        jsr fire
        pla
        sta sp+1
        pla
        sta sp
        lda #3
        jmp adv
op_loop lda ob_cn,x             ; LOOP n,addr
        bne +
        lda (sp),y
        sta ob_cn,x
+       dec ob_cn,x
        beq +
        iny
        bne op_goto
+       lda #4
        jmp adv
op_spawn
        lda (sp),y              ; type
        pha
        iny
        lda (sp),y              ; dx (signed)
        ldy #0
        cmp #0
        bpl +
        dey
+       sty t5
        clc
        adc ob_x,x
        sta t4
        lda t5
        adc ob_xh,x
        sta t5
        ldy #3
        lda (sp),y
        clc
        adc ob_y,x
        sta t6
        pla
        jsr spawn_at
        lda #4
        jmp adv
op_dim  lda (sp),y
        sta ob_dim,x
        lda #2
        jmp adv
op_sfx  lda (sp),y
        jsr sfx_start
        lda #2
        jmp adv
op_type lda (sp),y              ; new look, script goes on
        sta ob_t,x
        lda #0
        sta ob_an,x
        lda #1
        sta ob_at,x
        lda #2
        jmp adv
op_homey                        ; vertical speed towards the ship
        lda (sp),y
        sta t2
        lda ob_y,x
        cmp py
        bcc +
        lda #0
        sec
        sbc t2
        jmp ++
+       lda t2
+       jsr vconv
        sta ob_vyi,x
        lda t0
        sta ob_vyf,x
        lda #2
        jmp adv
op_flags
        lda (sp),y
        sta ob_fl,x
        lda #2
        jmp adv
op_aim  lda (sp),y              ; fly towards the ship, speed 0-3
        sta t3
        jsr aim
        jsr dirvel
        lda t4
        sta ob_vxf,x
        lda t5
        sta ob_vxi,x
        lda t6
        sta ob_vyf,x
        lda t7
        sta ob_vyi,x
        lda #2
        jmp adv
op_call lda (sp),y
        sta _c+1
        iny
        lda (sp),y
        sta _c+2
        lda sp
        pha
        lda sp+1
        pha
_c      jsr $ffff               ; X = object, must be kept
        pla
        sta sp+1
        pla
        sta sp
        lda #3
        jmp adv
op_phase
        lda (sp),y
        sta ob_ph,x
        lda #2
        jmp adv
op_ifdim                        ; IFDIM d,addr
        lda (sp),y
        cmp dim
        bne +
        iny
        jmp op_goto
+       lda #4
        jmp adv
op_ifrnd                        ; IFRND limit,addr
        jsr random
        cmp (sp),y
        bcs +
        iny
        jmp op_goto
+       lda #4
        jmp adv
op_hp   lda (sp),y
        sta ob_hp,x
        lda #2
        jmp adv

op_pos  lda (sp),y              ; POS x,xh,y
        sta ob_x,x
        iny
        lda (sp),y
        sta ob_xh,x
        iny
        lda (sp),y
        sta ob_y,x
        lda #4
        jmp adv

random  lda rnd
        asl
        rol rnd+1
        bcc +
        eor #$2d
+       eor rnd+1
        sta rnd
        inc rnd+1
        lda rnd
        eor frame
        rts

; ---------------------------------------------------- aiming: direction 0-31 (0 right, 8 down)
aim     lda ob_xh,x             ; object centre / 2
        lsr
        lda ob_x,x
        ror
        clc
        adc #6
        sta t0
        lda sx2
        sec
        sbc t0
        php                     ; C = 1: ship is to the right
        bcs +
        eor #$ff
        adc #1
+       sta t0                  ; |dx|/2
        lda ob_y,x
        clc
        adc #10
        sta t1
        lda syy
        sec
        sbc t1
        php
        bcs +
        eor #$ff
        adc #1
+       lsr
        sta t1                  ; |dy|/2
        cmp t0
        bcc _flat
        ; steep: 8 - angle(dx/dy)
        lda t0
        ldy t1
        jsr _ratio
        sta t2
        lda #8
        sec
        sbc t2
        jmp _q
_flat   lda t1
        ldy t0
        jsr _ratio
_q      ; A = 0..8 in the first quadrant (right/down)
        plp
        bcs +
        eor #$ff                ; up: -a
        adc #1
+       plp
        bcs +
        eor #$ff                ; left: 16 - a
        adc #17
+       and #31
        rts
_ratio  ; A / Y -> 0..4
        sty _m+1
        ldy #0
        asl
        bcs _r4
        asl
        bcs _r4
_m      cmp #0                  ; 4A/Y: <0.4 0, <1.2 1, <2.1 2, <3.3 3
        bcc +
        iny
        sbc _m+1
        bcs _m
+       lda _rt,y
        rts
_r4     lda #4
        rts
_rt     .byte 0,2,3,4,4,4,4,4

; ---- direction A, speed t3 -> 8.8 velocity t4/t5 (x), t6/t7 (y). Keeps X
dirvel  sta t0
        lda t3
        asl
        asl
        asl
        asl
        asl
        ora t0
        tay
        lda dirx,y
        pha
        lda diry,y
        jsr vconv
        sta t7
        lda t0
        sta t6
        pla
        jsr vconv
        sta t5
        lda t0
        sta t4
        rts

; ---- object X fires: t2 = pattern, t3 = speed
fire    lda ob_xh,x
        bne _r
        lda pst
        bne _r
        lda ob_dim,x
        clc
        adc #1
        sta t2h                 ; world of the bullet
        ldy t2
        lda firecnt,y
        sta firen
        lda firestep,y
        sta fires
        lda firebase,y
        bpl +
        jsr aim
        ldy t2
        clc
        adc fireofs,y
        and #31
+       sta fired_
_l      lda fired_
        jsr one_bullet
        lda fired_
        clc
        adc fires
        and #31
        sta fired_
        dec firen
        bne _l
_r      rts
one_bullet
        jsr dirvel
        ldy #NBU-1
-       lda bu_t,y
        beq +
        dey
        bpl -
        rts
+       lda t2h
        sta bu_t,y
        lda t5                  ; half of the speed
        cmp #$80
        ror
        sta bu_vxi,y
        lda t4
        ror
        sta bu_vxf,y
        lda t6
        sta bu_vyf,y
        lda t7
        sta bu_vyi,y
        lda ob_x,x
        clc
        adc fox
        ror
        sta bu_x,y
        lda #0
        sta bu_xf,y
        sta bu_yf,y
        lda ob_y,x
        clc
        adc foy
        sta bu_y,y
        rts
t2h     .byte 0
firen   .byte 0
fires   .byte 0
fired_  .byte 0
fox     .byte 0                 ; muzzle offset (bosses)
foy     .byte 0
        ;     0 aimed 1 left 2 aimed 3-way 3 ring 8 4 down 5 up 6 left 3-way 7 aimed 5-way
firecnt .byte 1,1,3,8,1,1,3,5,16
firestep .byte 0,0,3,4,0,0,3,2,2
firebase .byte $80,16,$80,0,8,24,13,$80,1
fireofs .byte 0,0,29,0,0,0,0,28,0

; ---------------------------------------------------- enemy bullets
bullets
        ldx #NBU-1
_l      lda bu_t,x
        bne +
        lda #$ff
        sta cy+ID_BU,x
_nx     dex
        bpl _l
        rts
_off    lda #0
        sta bu_t,x
        lda #$ff
        sta cy+ID_BU,x
        bne _nx
+       inc nact
        lda bu_xf,x             ; x in units of 2 pixels
        clc
        adc bu_vxf,x
        sta bu_xf,x
        lda bu_x,x
        adc bu_vxi,x
        sta bu_x,x
        cmp #174                ; (left of 0 = above 174, too)
        bcs _off
        tay
        lda bu_xf,x
        asl
        tya
        rol
        sta cxl+ID_BU,x
        lda #0
        rol
        sta cxh+ID_BU,x
        lda bu_yf,x
        clc
        adc bu_vyf,x
        sta bu_yf,x
        lda bu_y,x
        adc bu_vyi,x
        sta bu_y,x
        cmp #236
        bcs _off
        cmp #20
        bcc _off
        sta cy+ID_BU,x
        txa
        eor frame
        lsr
        bcs _nxj
        lda bu_t,x
        cmp #3
        bcs _re
        adc #$ff                ; world + 1
        cmp dim
        beq _re
        ldy dim
        lda lc_gh,y
        sta cc+ID_BU,x
        lda #0
        sta cm+ID_BU,x
        lda #SPR_BUL
        sta cp+ID_BU,x
_nxj    jmp _nx
_re     lda frame
        lsr
        lsr
        and #1
        ora #SPR_BUL
        sta cp+ID_BU,x
        ldy bu_t,x
        lda lc_bu-1,y
        sta cc+ID_BU,x
        lda #$ff
        sta cm+ID_BU,x
        ; ship?
        lda bu_x,x
        clc
        adc #6
        sec
        sbc sx2
        bcs +
        eor #$ff
        adc #1
+       cmp #4
        bcs _nx3
        lda bu_y,x
        adc #10
        sec
        sbc syy
        bcs +
        eor #$ff
        adc #1
+       cmp #7
        bcs _nx3
        jsr ship_hit
        jmp _off
_nx3    jmp _nx
