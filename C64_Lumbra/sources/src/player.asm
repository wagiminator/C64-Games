; =====================================================================
;  Ship, world switch, shots, nova, score, status display
; =====================================================================
MAXEN   = 5
MAXNOVA = 24                    ; 6 cells of 4

player_reset                    ; new life or new level
        lda #60
        sta pxl
        lda #0
        sta pxh
        sta pst
        sta holdt
        sta novat
        lda #130
        sta py
        lda #100
        sta pinv
        lda #1
        sta firet
        rts

; ---- joystick port 2 (and keys for the cheat)
read_joy
        lda joy
        sta joyo
        lda #$ff
        sta $dc00
        lda $dc00
        eor #$ff
        and #$1f
        .if DEBUG
        ora $03fe
        .endif
        sta joy
        rts

player
        lda pinv
        beq +
        dec pinv
+       lda pinv2
        beq +
        dec pinv2
+       lda shiftcd
        beq +
        dec shiftcd
+       lda pst
        beq _alive
        ; ---- exploding / waiting
        lda #0
        sta shp_on
        dec ptm
        bne _r
        lda pst
        cmp #1
        bne _back
        lda #2
        sta pst
        lda #50
        sta ptm
        dec lives
        lda #8
        sta hudd
        lda lives
        bne _r
        lda #1                  ; game over
        sta gmode
        rts
_back   lda lives
        beq _r
        lda #MAXEN
        sta energy
        lda #2
        ora hudd
        sta hudd
        jsr player_reset
_r      rts
_alive  ; ---- movement
        ldy #0                  ; tilt
        lda joy
        and #1
        beq +
        iny
        lda py
        cmp lc_ymin
        bcc +
        dec py
        dec py
+       lda joy
        and #2
        beq +
        ldy #2
        lda py
        cmp lc_ymax
        bcs +
        inc py
        inc py
+       sty pfr
        lda joy
        and #4
        beq +
        lda pxh
        bne _ml
        lda pxl
        cmp #34
        bcc +
_ml     lda pxl
        sec
        sbc #2
        sta pxl
        bcs +
        dec pxh
+       lda joy
        and #8
        beq +
        lda pxh
        beq _mr
        lda pxl
        cmp #50
        bcs +
_mr     lda pxl
        clc
        adc #2
        sta pxl
        bcc +
        inc pxh
+       ; ---- centre for all collision tests
        lda pxh
        lsr
        lda pxl
        ror
        clc
        adc #6
        sta sx2
        lda py
        clc
        adc #10
        sta syy
        ; ---- fire button: press = change the world, hold = nova
        lda noshift
        bne _nosh
        lda joy
        and #16
        beq _norel
        lda joyo
        and #16
        bne _hold
        lda shiftcd
        bne _nosh
        jsr do_shift
        jmp _nosh
_hold   inc holdt
        lda holdt
        cmp #24
        bcc _nosh
        lda #0
        sta holdt
        lda nova
        cmp #MAXNOVA
        bcc _nosh
        jsr do_nova
        jmp _nosh
_norel  lda #0
        sta holdt
_nosh   ; ---- automatic fire
        dec firet
        bne +
        jsr fire_weapon
+       ; ---- terrain
        jsr terrain_test
        ; ---- picture
        lda pinv
        beq +
        lda frame
        and #2
        beq +
        lda #0
        sta shp_on
        rts
+       lda pxl
        sta shp_x
        lda pxh
        sta shp_xh
        lda py
        sta shp_y
        lda pfr
        ldx dim
        beq +
        clc
        adc #3
+       clc
        adc #SPR_SHIP
        sta shp_p
        lda lc_ship,x
        sta shp_c
        lda #1
        sta shp_on
        rts

; ---- the world changes: wave from the row of the ship
do_shift
        lda dim
        eor #1
        sta dim
        tax
        lda lc_mc1,x
        sta vb25
        lda lc_mc2,x
        sta vb26
        lda syy
        sec
        sbc #50
        lsr
        lsr
        lsr
        sta irb
        sec
        sbc #1
        sta irt
        lda #1
        sta irx
        lda #CTRANS+3
        sta shiftcd
        lda #0
        sta holdt
        lda pinv                ; short protection while the wave starts
        cmp #6
        bcs +
        lda #6
        sta pinv2
+       lda #SFX_SHIFT
        jsr sfx_start
        jmp lv_shift

; ---- big discharge: everything on the screen, both worlds
do_nova
        lda #0
        sta nova
        lda #4
        ora hudd
        sta hudd
        lda #40
        sta novat
        lda #30
        sta shk
        lda #SFX_NOVA
        jsr sfx_start
        lda sx2
        asl
        sta t4
        lda #0
        rol
        sta t5
        lda t4
        sec
        sbc #24
        sta t4
        bcs +
        dec t5
+       lda syy
        sbc #20
        sta t6
        lda #T_NOVA
        jsr spawn_at
        rts
nova_run
        lda novat
        bne +
        rts
+       dec novat
        ; flash of the sky
        and #7
        tay
        lda _nfl,y
        ldx novat
        bne +
        lda #0
+       sta skyfl
        lda novat
        and #7
        cmp #3
        bne _r
        ldx #NBU-1
        lda #0
-       sta bu_t,x
        dex
        bpl -
        ldx #NOB-1
_l      lda ob_t,x
        beq _n
        lda ob_fl,x
        and #F_NOHIT|F_PICK
        bne _n
        lda ob_xh,x
        bmi _n
        beq +
        lda ob_x,x
        cmp #88
        bcs _n
+       txa                     ; not all in the same frame
        eor novat
        and #8
        bne _n
        lda #6
        jsr ob_damage
_n      dex
        bpl _l
_r      rts
_nfl    .byte $81,$81,$87,$87,$8a,$84,$80,$80

; ---- damage
ship_hit
        lda pst
        ora pinv
        ora pinv2
        ora cheat
        bne _r
        lda #2
        ora hudd
        sta hudd
        dec energy
        beq _dead
        lda #90
        sta pinv
        lda #14
        sta shk
        lda #SFX_HURT
        jmp sfx_start
_r      rts
_dead   ; explosion of the ship: burst of fire
        lda #1
        sta pst
        lda #80
        sta ptm
        lda #30
        sta shk
        stx _x+1
        ldy #1                  ; the weapons lose one step
-       lda wlev,y
        beq +
        sec
        sbc #1
        sta wlev,y
+       dey
        bpl -
        ldy #4
_e      sty _y+1
        lda pxl
        clc
        adc _dx,y
        sta t4
        lda pxh
        adc #0
        sta t5
        lda py
        clc
        adc _dy,y
        sta t6
        lda #T_EXB
        cpy #2
        bcs +
        lda #T_EXS
+       jsr spawn_at
        bcs _y
        lda _w,y
_y      ldy #0
        dey
        bpl _e
_x      ldx #0
        lda #SFX_DEATH
        jmp sfx_start
_dx     .byte 0,20,0,24,8
_dy     .byte 246,18,240,250,4
_w      .byte 1,1,1,1,1

; ---- capsule collected (X = object)
pickup  lda ob_t,x
        cmp #T_PEN
        beq _en
        ldy dim
        lda wlev,y
        cmp #3
        bcs +
        adc #1
        sta wlev,y
        jmp _s
+       tya                     ; full: upgrade the other weapon
        eor #1
        tay
        lda wlev,y
        cmp #3
        bcs _en
        adc #1
        sta wlev,y
_s      lda #8
        ora hudd
        sta hudd
_snd    lda #$25
        jsr add_score
        lda #SFX_POWER
        jmp sfx_start
_en     lda energy
        cmp #MAXEN
        bcs +
        inc energy
        lda #2
        ora hudd
        sta hudd
+       lda nova
        adc #8
        cmp #MAXNOVA
        bcc +
        lda #MAXNOVA
+       sta nova
        lda #4
        ora hudd
        sta hudd
        jmp _snd

; ---- walls: three points of the ship
terrain_test
        ldy ttp                 ; one of the points per frame
        dey
        bpl +
        ldy #2
+       sty ttp
        lda pxl
        clc
        adc _px,y
        sta t0
        lda pxh
        adc #0
        sta t1
        lda t0
        sec
        sbc xfine
        bcs +
        dec t1
+       lsr t1
        ror
        lsr
        lsr
        sec
        sbc #3
        cmp #40
        bcs _n
        sta t0
        lda d011n
        and #7
        sta t2
        lda py
        clc
        adc _py,y
        sec
        sbc t2
        lsr
        lsr
        lsr
        tax
        cpx #25
        bcs _n
        cpx lc_mr0
        bcc _n
        lda rowl,x
        clc
        adc t0
        sta p0
        lda rowh,x
        adc front
        sta p0+1
        ldy #0
        lda (p0),y
        cmp #C_TER
        bcc _n
        tay
        lda dim
        beq +
        lda attrs,y
        jmp ++
+       lda attrl,y
+       bmi _hit
_n      rts
_hit    jmp ship_hit
ttp     .byte 0
_px     .byte 4,12,20
_py     .byte 256-47+11,256-47+7,256-47+12
        ; (row = (y + dy - 50) / 8)

; ---------------------------------------------------- shots (characters)
shots_erase
        ldx #0                  ; (reverse order: shots may overlap)
_l      lda sh_h,x
        beq _n
        sta p0+1
        ora #$18                ; $c0-$c7 -> $d8-$db
        and #$db
        sta p1+1
        lda sh_l,x
        sta p0
        sta p1
        ldy #0
        lda sh_a,x
        sta (p0),y
        lda sh_ca,x
        sta (p1),y
        lda sh_b,x
        cmp #$ff
        beq +
        iny
        sta (p0),y
        lda sh_cb,x
        sta (p1),y
+       lda #0
        sta sh_h,x
_n      inx
        cpx #NSH
        bne _l
        rts
shots_draw
        lda nsh
        beq _r
        ldy dim
        lda lc_shc,y
        sta shcol
        ldx #NSH-1
_l      lda sh_t,x
        beq _n
        ldy sh_r,x
        lda rowl,y
        clc
        adc sh_c,x
        sta p0
        sta p1
        lda rowh,y
        adc front
        sta p0+1
        ora #$18
        and #$db
        sta p1+1
        lda rdim,y
        sta t1
        ldy #0
        lda (p0),y
        cmp #C_TER
        bcs _wall
_ok     sta sh_a,x
        lda #$ff
        sta sh_b,x
        lda p0
        sta sh_l,x
        lda p0+1
        sta sh_h,x
        ldy #0
        lda (p1),y
        sta sh_ca,x
        lda shcol
        sta (p1),y
        lda sh_t,x
        sta (p0),y
        lda sh_c,x
        cmp #39
        bcs _n
        iny
        lda (p0),y
        cmp #C_TER
        bcs _n                  ; (next frame: wall)
        sta sh_b,x
        lda (p1),y
        sta sh_cb,x
        lda shcol
        sta (p1),y
        lda sh_t,x
        adc #1                  ; (C = 0)
        sta (p0),y
_n      dex
        bpl _l
_r      rts
_wall   sta t2
        tay
        lda t1
        beq +
        lda attrs,y
        jmp ++
+       lda attrl,y
+       and #$c0
        bne +
        lda t2                  ; scenery only: fly in front of it
        ldy #0
        jmp _ok
+       asl
        bpl _solid
        lda shdmg               ; weak spot of a boss
        jsr boss_damage
_solid  lda #0
        sta sh_t,x
        dec nsh
        jsr spark
        jmp _n

; ---- small flash where shot X hit something
spark   lda sh_x2,x
        asl
        sta t4
        lda #0
        rol
        sta t5
        lda t4
        sec
        sbc #12
        sta t4
        bcs +
        dec t5
+       lda sh_y,x
        sbc #10
        sta t6
        lda #T_SPARK
        jmp spawn_at

shots_move
        lda #0
        sta nsh
        sta shy1
        lda #255
        sta shy0
        ldx #NSH-1
_l      lda sh_t,x
        beq _n
        lda sh_c,x
        clc
        adc #2
        cmp #40
        bcs _off
        sta sh_c,x
        lda sh_v,x
        beq _st
        clc
        adc sh_f,x              ; row * 16 (8 bit fraction part)
        sta sh_f,x
        lda sh_v,x
        bmi _up
        bcc _st
        inc sh_r,x
        lda sh_r,x
        cmp lc_mr1
        beq _st
        bcs _off
        bcc _st
_up     bcs _st
        dec sh_r,x
        bmi _off
        lda sh_r,x
        cmp lc_mr0
        bcc _off
_st     inc nsh
        lda sh_c,x
        asl
        asl
        clc
        adc #20                 ; (24 + 8c + 16) / 2
        sta sh_x2,x
        lda sh_r,x
        asl
        asl
        asl
        clc
        adc #54
        sta sh_y,x
        cmp shy0
        bcs +
        sta shy0
+       cmp shy1
        bcc +
        sta shy1
+
_n      dex
        bpl _l
        rts
_off    lda #0
        sta sh_t,x
        beq _n

fire_weapon
        lda pxl                 ; first column
        sec
        sbc xfine
        sta t0
        lda pxh
        sbc #0
        lsr
        lda t0
        ror
        lsr
        lsr
        sbc #0
        sta t0
        cmp #38
        bcs _none
        lda syy
        sec
        sbc #50
        lsr
        lsr
        lsr
        sta t1
        ldx dim
        lda wlev,x
        tay
        cpx #0
        beq +
        iny
        iny
        iny
        iny
+       lda w_rate,y
        sta firet
        lda w_dmg,y
        sta shdmg
        lda w_chr,y
        sta t2
        ldx w_lst,y             ; list of (row offset, row speed), end $80
_l      lda w_tab,x
        cmp #$80
        beq _r
        clc
        adc t1
        sta t3
        ldy #NSH-1
-       lda sh_t,y
        beq +
        dey
        bpl -
        rts
+       lda t3
        bmi _nx
        cmp lc_mr0
        bcc _nx
        cmp lc_mr1
        beq +
        bcs _nx
+       sta sh_r,y
        lda t0
        sta sh_c,y
        lda w_tab+1,x
        sta sh_v,y
        lda #$80
        sta sh_f,y
        lda t2
        sta sh_t,y
        inc nsh
_nx     inx
        inx
        bne _l
_none   lda #4
        sta firet
_r      rts
w_rate  .byte 9,9,8,7, 12,11,11,9
w_dmg   .byte 2,2,3,3, 1,2,2,2
w_chr   .byte C_FX,C_FX,C_FX+2,C_FX+2, C_FX+4,C_FX+4,C_FX+6,C_FX+6
w_lst   .byte 0,3,3,8,15,22,29,29
w_tab
              .byte 0,0,$80
              .byte 0,0,1,0,$80
              .byte 255,0,0,0,1,0,$80
              .byte 0,0,255,256-60,1,60,$80
             .byte 0,0,255,256-90,1,90,$80
              .byte 0,0,255,256-50,1,50,255,256-110,1,110,$80

; ---------------------------------------------------- score (BCD, 6 digits x10)
add_score                       ; A = BCD, tens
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
        inc novap
        lda novap
        and #3
        bne +
        lda nova
        cmp #MAXNOVA
        bcs +
        inc nova
        lda #5
        ora hudd
        sta hudd
        rts
+       lda #1
        ora hudd
        sta hudd
        rts

; ---------------------------------------------------- status display: one field per frame
hud
        lda hudd
        beq _r
        ldx #0
        lsr
        bcs _score
        lsr
        bcs hud_en
        lsr
        bcc +
        jmp hud_no
+
        ; ---- ships / weapon or boss
        lda hudd
        and #7
        sta hudd
        lda bossact
        bne _boss
        ldx #48+18-24
        lda #'x'-'x'+27
        lda lives
        clc
        adc #48-32
        jsr hud_chr
        lda #0
        jsr hud_chr
        lda #G_WEAP
        jsr hud_chr
        ldy dim
        lda wlev,y
        clc
        adc #49-32
        jsr hud_chr
        lda #0
        jsr hud_chr
        jmp hud_chr
_r      rts
_boss   ldx #48+18-24
        lda bosshp+1
        sta t2
        lda bosshp
        ldy bossmaxs            ; scale: shifts
-       lsr t2
        ror
        dey
        bne -
        jmp hud_bar
_score  lda hudd
        and #$fe
        sta hudd
        ldx #24
        lda score+2
        jsr bcd2
        lda score+1
        jsr bcd2
        lda score
bcd2    pha
        lsr
        lsr
        lsr
        lsr
        ora #16
        jsr hud_chr
        pla
        and #15
        ora #16
        jmp hud_chr
hud_en  lda hudd
        and #$fd
        sta hudd
        ldx #24+6
        ldy #0
-       lda #G_EN0
        cpy energy
        bcs +
        lda #G_EN1
+       jsr hud_chr
        iny
        cpy #MAXEN
        bne -
        rts
hud_no  lda hudd
        and #$fb
        sta hudd
        ldx #24+12
        lda nova
hud_bar sta t0                  ; 0..24: 6 characters of 4 steps
        lda #6
        sta t1
-       lda t0
        cmp #4
        bcc +
        lda #4
+       sta t2
        lda t0
        sec
        sbc t2
        sta t0
        lda t2
        clc
        adc #G_BAR
        jsr hud_chr
        dec t1
        bne -
        rts

; ---- character A (screen code - 32) at position X (0..47); X+1, keeps Y
hud_chr sty _y+1
        stx _x+1
        sta p0
        lda #0
        asl p0
        asl p0
        rol
        asl p0
        rol
        sta p0+1
        lda p0
        adc #<font
        sta p0
        lda p0+1
        adc #>font
        sta p0+1
        ldy #0
        lda hposh,x
        bne _pg1
        lda hposl,x
        tax
        .for i := 0, i < 8, i += 1
        lda (p0),y
        sta SPRC+i*3,x
        iny
        .next
        bne _x
_pg1    lda hposl,x
        tax
        .for i := 0, i < 8, i += 1
        lda (p0),y
        sta SPRC+$100+i*3,x
        iny
        .next
_x      ldx #0
        inx
_y      ldy #0
        rts
hposl   .for i := 0, i < 24, i += 1
        .byte <((i/3)*64 + (i%3))
        .next
        .for i := 0, i < 24, i += 1
        .byte <((i/3)*64 + (i%3) + 27)
        .next
hposh   .for i := 0, i < 24, i += 1
        .byte i/12
        .next
        .for i := 0, i < 24, i += 1
        .byte i/12
        .next
hud_text                        ; 24 characters of row 0 from hudt
        lda #0
        jsr hud_layout
        ldx #0
-       lda hudt,x
        jsr hud_chr
        cpx #24
        bne -
        lda #15
        sta hudd
        rts
        .enc "scr"
        .cdef " _",0
hudt    .text "SCORE ENERGYNOVA  SHIPS "
hudb    .text "BOSS  "
        .enc "none"
sh_ca   .fill NSH,0
sh_cb   .fill NSH,0
shcol   .byte 0
score   .byte 0,0,0
lives   .byte 4
energy  .byte 5
nova    .byte 0
novap   .byte 0
novat   .byte 0
wlev    .byte 0,0
shdmg   .byte 1
firet   .byte 1
holdt   .byte 0
shiftcd .byte 0
noshift .byte 0
pinv2   .byte 0
cheat   .byte 0
hudd    .byte 0
gmode   .byte 0                 ; 0 play, 1 game over, 2 level done, 3 skip, 4 quit
kills   .byte 0
carry_n .byte 0
bossact .byte 0
bosshp  .word 0
bossmaxs .byte 1
