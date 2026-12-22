; =====================================================================
;  Bands (independent scroll zones), map generator, colour RAM shift,
;  character parallax, world switch wave
; =====================================================================
; ---- build the run time code (once per level)
gen_init
        ; one row of the main band one column to the left into the other buffer:
        ; 8 pieces of code (4 pages, A->B and B->A), X = row offset in the page
        ldx #7
_c0     lda rsl,x
        sta p0
        lda rsh,x
        sta p0+1
        txa
        and #3
        tay
        lda colbl,y
        sta p1
        sta p2
        lda colbh,y
        cpx #4
        bcc +
        ora #4                  ; source B
+       sta p1+1
        eor #4
        sta p2+1
        lda #39
        sta t0
_c1     inc p1                  ; source + 1
        bne +
        inc p1+1
+       lda #$bd                ; lda p1,x
        jsr gput
        lda p1
        jsr gput
        lda p1+1
        jsr gput
        lda #$9d                ; sta p2,x
        jsr gput
        lda p2
        jsr gput
        lda p2+1
        jsr gput
        inc p2
        bne +
        inc p2+1
+       dec t0
        bne _c1
        lda #$60
        jsr gput
        dex
        bpl _c0
        ; new column: genb -> column 39 of A / B
        lda #<RC_PA
        sta p0
        lda #>RC_PA
        sta p0+1
        lda #0
        jsr _pc
        lda #<RC_PB
        sta p0
        lda #>RC_PB
        sta p0+1
        lda #4
        jsr _pc
        ; rotation: 2 worlds x 4 rows of 8 characters, one page each
        lda #<(CHL+C_BG*8)
        sta p1
        lda #>(CHL+C_BG*8)
        sta p1+1
        lda #>RC_ROT
        sta t1
_r0     lda #0
        sta p0
        lda t1
        sta p0+1
        lda #7
        sta t2                  ; line
_r1     lda #$ad                ; lda c7+line
        jsr gput
        lda p1
        clc
        adc #56
        jsr gput
        lda p1+1
        adc #0
        jsr gput
        lda #$4a                ; lsr
        jsr gput
        lda p1
        sta p2
        lda p1+1
        sta p2+1
        lda #8
        sta t0
_r2     lda #$6e                ; ror ci+line
        jsr gput
        lda p2
        jsr gput
        lda p2+1
        jsr gput
        lda p2
        clc
        adc #8
        sta p2
        bcc +
        inc p2+1
+       dec t0
        bne _r2
        inc p1
        bne +
        inc p1+1
+       dec t2
        bpl _r1
        lda #$60
        jsr gput
        lda p1                  ; next row of characters
        clc
        adc #56
        sta p1
        bcc +
        inc p1+1
+       inc t1
        lda t1
        cmp #(>RC_ROT)+4
        bne +
        lda #<(CHS+C_BG*8)
        sta p1
        lda #>(CHS+C_BG*8)
        sta p1+1
+       cmp #(>RC_ROT)+8
        bne _r0
        rts
_pc     sta t3
        ldx lc_mr0
_p0     lda #$ad
        jsr gput
        txa
        clc
        adc #<genb
        jsr gput
        lda #>genb
        jsr gput
        lda #$8d
        jsr gput
        lda rowl,x
        clc
        adc #39
        jsr gput
        lda rowh,x
        adc #0
        ora t3
        jsr gput
        cpx lc_mr1
        inx
        bcc _p0
        lda #$60
        jmp gput
        ; fall through
gput    ldy #0
        sta (p0),y
        inc p0
        bne +
        inc p0+1
+       rts
        ; (gput keeps X and the carry)
        .cerror (>genb) != (>(genb+24)), "genb crosses a page"
rsl     .for i := 0, i < 8, i += 1
        .byte <(RC_ROW+235*i)
        .next
rsh     .for i := 0, i < 8, i += 1
        .byte >(RC_ROW+235*i)
        .next
colbl   .byte <SCRA,<(SCRA+240),<(SCRA+480),<(SCRA+720)
colbh   .byte >SCRA,>(SCRA+240),>(SCRA+480),>(SCRA+720)
rpage   .byte 0,0,0,0,0,0,1,1,1,1,1,1,2,2,2,2,2,2,3,3,3,3,3,3
roff    .byte 0,40,80,120,160,200,0,40,80,120,160,200,0,40,80,120,160,200,0,40,80,120,160,200
rowl    .for i := 0, i < 25, i += 1
        .byte <(SCRA+i*40)
        .next
rowh    .for i := 0, i < 25, i += 1
        .byte >(SCRA+i*40)
        .next
        ; colour RAM high byte = rowh + COLRAM-SCRA
nz      .byte 0                 ; number of zones
zdirty  .byte 0
mspf    .byte 0                 ; main band speed (fraction, integer 0/1)
mspi    .byte 0
mfc     .byte 0
rf1     .byte 0
rf2     .byte 0
mapp    = p3                    ; map script pointer
stopcol .byte 0                 ; 1: main band stands still (arena)

; ---- set up all bands and draw the first screen (screen is off)
scroll_init
        ; clear both screens
        lda #0
        tax
-       sta SCRA,x
        sta SCRA+$100,x
        sta SCRA+$200,x
        sta SCRA+$2f0,x
        sta SCRB,x
        sta SCRB+$100,x
        sta SCRB+$200,x
        sta SCRB+$2f0,x
        inx
        bne -
        ldx #24
-       lda #0
        sta rowt,x
        lda lc_bgb,x            ; background rows are always copied
        sta rowa,x
        lda #0
        sta rowo,x
        lda lc_mb
        sta rband,x
        lda dim
        sta rdim,x
        dex
        bpl -
        ldx #NTR-1
        lda #$ff
-       sta tr_r,x
        dex
        bpl -
        ldx #7
        lda #0
-       sta mo_w,x
        dex
        bpl -
        ldx #NSH-1
-       sta sh_t,x
        sta sh_h,x
        dex
        bpl -
        ; expand the strips, assign rows to bands
        lda #<BUFX
        sta p1
        lda #>BUFX
        sta p1+1
        ldx #0
_b      lda #0
        sta bfr,x
        sta bfc,x
        sta bpo,x
        sta bpd,x
        lda #7
        sta bfi,x
        cpx lc_mb
        beq _nb
        lda p1
        sta bsl,x
        lda p1+1
        sta bsh,x
        lda lb_wm,x
        clc
        adc #41
        sta bsw,x
        lda lb_srcl,x
        sta p0
        lda lb_srch,x
        sta p0+1
        lda lb_r0,x
        sta t0
_rw     ldy t0
        txa
        sta rband,y
        ldy #0
_cp     tya
        and lb_wm,x
        sty t1
        tay
        lda (p0),y
        ldy t1
        sta (p1),y
        iny
        tya
        cmp bsw,x
        bne _cp
        lda p0
        sec                     ; + wm + 1
        adc lb_wm,x
        sta p0
        bcc +
        inc p0+1
+       lda p1
        clc
        adc bsw,x
        sta p1
        bcc +
        inc p1+1
+       inc t0
        lda lb_r1,x
        cmp t0
        bcs _rw
_nb     inx
        cpx lc_nb
        bne _b
        ; draw the strips into both buffers
        ldx #0
_d      cpx lc_mb
        beq _dn
        jsr strip_prep          ; buffer B: position 1
        lda #$10
        sta bfr,x
        dec bpo,x
        jsr strip_prep          ; buffer A: position 0
        lda #0
        sta bfr,x
        sta bpo,x
        jsr strip_begin         ; position 1 is in B already
        lda #0
        sta bpd,x
_dn     inx
        cpx lc_nb
        bne _d
        ; main band: fill with background, 40 columns
        lda lc_map
        sta mapp
        lda lc_map+1
        sta mapp+1
        lda #0
        sta genc
        sta genc+1
        sta mfc
        sta stopcol
        lda lc_ph1              ; phases of the parallax layers: not together
        sta rf1                 ; with a coarse step
        lda lc_ph2
        sta rf2
        lda #7
        sta xfine
        lda #0
        sta front
        lda #40
        sta t7
_f      jsr shift_all           ; A -> B
        jsr gencol
        jsr putcol              ; into B
        ; swap: copy B back by shifting roles
        lda front
        eor #4
        sta front
        dec t7
        bne _f
        ; front now holds 40 columns; prepare the next one
        lda lc_mr0
        sta mtw
        lda #1
        sta zdirty
        jsr recolor_all
        rts
shift_all
        ldy lc_mr0
-       jsr shiftrow
        iny
        cpy lc_mr1
        bcc -
        beq -
        rts
; row Y one column to the left into the back buffer (keeps Y)
shiftrow
        ldx rpage,y
        lda front
        beq +
        inx
        inx
        inx
        inx
+       lda rsl,x
        sta _j+1
        lda rsh,x
        sta _j+2
        ldx roff,y
_j      jmp $ffff

; ---- one strip band: draw position+1 into its back buffer (X = band), all rows
strip_prep
        jsr strip_begin
-       jsr strip_row
        lda bpd,x
        bne -
        rts
; start: address of the new position, number of rows
strip_begin
        inc bpo,x
        lda bpo,x
        and lb_wm,x
        sta bpo,x
        clc
        adc bsl,x
        sta bcl,x
        lda bsh,x
        adc #0
        sta bch,x
        lda lb_r0,x
        sta bcr,x
        lda lb_r1,x
        sec
        sbc lb_r0,x
        clc
        adc #1
        sta bpd,x
        rts
strip_row
        lda bcl,x
        sta _s1+1
        sta _s2+1
        sta _s3+1
        sta _s4+1
        lda bch,x
        sta _s1+2
        sta _s2+2
        sta _s3+2
        sta _s4+2
        ldy bcr,x
        lda rowl,y
        sta _d1+1
        sta _d2+1
        sta _d3+1
        sta _d4+1
        lda bfr,x               ; front 0 -> draw into B
        eor #$10
        lsr
        lsr
        clc
        adc rowh,y
        sta _d1+2
        sta _d2+2
        sta _d3+2
        sta _d4+2
        ldy #39
_s1     lda $ffff,y
_d1     sta $ffff,y
        dey
_s2     lda $ffff,y
_d2     sta $ffff,y
        dey
_s3     lda $ffff,y
_d3     sta $ffff,y
        dey
_s4     lda $ffff,y
_d4     sta $ffff,y
        dey
        bpl _s1
        inc bcr,x
        dec bpd,x
        lda bcl,x
        clc
        adc bsw,x
        sta bcl,x
        bcc +
        inc bch,x
+       rts

; ---- move all bands by one frame (called while the next frame is prepared)
bands_move
        lda #0
        sta colp
        ldx arena
        bne +                   ; (nstep belongs to the boss)
        sta nstep
        ldx stopcol
        beq ++
+       rts
+
        ldx lc_nb
        dex
_l      cpx lc_mb
        beq _main
        lda bfc,x
        clc
        adc lb_spf,x
        sta bfc,x
        lda lb_spi,x
        adc #0
        beq _n
        sta t0
        lda bfi,x
        sec
        sbc t0
        bcs +
        and #7
        sta bfi,x
-       lda bpd,x               ; not prepared yet: do it now
        beq _ok
        jsr strip_row
        jmp -
_ok     lda bfr,x
        eor #$10
        sta bfr,x
        jsr strip_begin
        jmp _n
+       sta bfi,x
_n      dex
        bpl _l
        rts
        ; ---- main band
_main   lda stopcol
        bne _n
        lda mfc
        clc
        adc mspf
        sta mfc
        lda mspi
        adc #0
        beq _n
        sta nstep
        dec xfine
        bpl _n
        lda #7
        sta xfine
        ; coarse step: finish the preparation if necessary, flip
        stx t5
-       lda mtw
        cmp #40
        bcs +
        jsr shift_work
        jmp -
+       lda front
        eor #4
        sta front
        inc colp
        lda lc_mr0
        sta mtw
        ldx t5
        jmp _n

; ---- prepare the strips: one row per band and frame
strip_work
        lda stopcol
        bne _r
        ldx lc_nb
        dex
-       lda bpd,x
        beq +
        jsr strip_row
+       dex
        bpl -
_r      rts

; ---- some rows of the back buffer of the main band; empty rows are skipped.
;      mtw: next row, 30 = new column, 40 = finished
shift_work
        ldy mtw
        cpy #30
        bcs _late
        lda #3
        sta t0
_l      lda rowa,y
        beq _nx
        sec
        sbc #1
        sta rowa,y
        jsr shiftrow
        dec t0
_nx     iny
        cpy lc_mr1
        beq +
        bcs _end
+       lda t0
        bne _l
        sty mtw
_r      rts
_end    ldy #30
        sty mtw
        lda t0                  ; (time left: the new column at once)
        cmp #3
        bcc _r
_late   bne _r
        jsr gencol
        jsr putcol
        jsr colour_edges
        lda #40
        sta mtw
        rts

; ---- generated column -> column 39 of the back buffer
putcol
        lda front
        bne +
        jmp RC_PB
+       jmp RC_PA

; ---- compose the next map column
gencol
        ldx lc_mr0
_bg     lda lc_bgb,x
        beq +
        lda genc
        clc
        adc lc_bgp,x
        and #7
        ora lc_bgb,x            ; (bgb = 8*k, codes 8*k..8*k+7 + 1)
        and #$3f
        clc
        adc #1
+       sta genb,x
        inx
        cpx lc_mr1
        bcc _bg
        beq _bg
        ; new objects
_new    ldy #0
        lda (mapp),y
        cmp genc
        bne _draw
        iny
        lda (mapp),y
        cmp genc+1
        bne _draw
        ldx #7
-       lda mo_w,x
        beq +
        dex
        bpl -
        bmi _skip               ; (no free slot)
+       iny
        lda (mapp),y
        sta mo_y,x
        iny
        lda (mapp),y
        tay
        lda lc_objl
        sta p0
        lda lc_objl+1
        sta p0+1
        lda (p0),y
        pha
        tya
        clc
        adc #64
        tay
        lda (p0),y
        sta p0+1
        pla
        sta p0
        ldy #0
        lda (p0),y
        sta mo_w,x
        iny
        lda (p0),y
        sta mo_h,x
        lda p0
        clc
        adc #2
        sta mo_l,x
        lda p0+1
        adc #0
        sta mo_h2,x
_skip   lda mapp
        clc
        adc #4
        sta mapp
        bcc _new
        inc mapp+1
        bne _new
_draw   ldx #0
_o      lda mo_w,x
        beq _on
        dec mo_w,x
        lda mo_l,x
        sta p0
        lda mo_h2,x
        sta p0+1
        stx t2
        lda mo_h,x
        sta t3
        lda mo_y,x
        tax
        ldy #0
-       lda (p0),y
        beq +
        sta genb,x
+       inx
        iny
        cpy t3
        bne -
        ldx t2
        tya
        clc
        adc mo_l,x
        sta mo_l,x
        bcc _on
        inc mo_h2,x
_on     inx
        cpx #8
        bne _o
        inc genc
        bne +
        inc genc+1
+       rts

; ---- colour RAM of the main band after a coarse step. A row has only two colours
;      (background / terrain), so only the places where they change are written.
colour_shift
        ldx #NTR-1
_l      ldy tr_r,x
        bmi _nx                 ; unused
        lda rowl,y
        sta p1
        lda rowh,y
        clc
        adc #>(COLRAM-SCRA)
        sta p1+1
        lda tr_k,x
        bne _ter
        jsr rowcol
        jmp +
_ter    lda rdim,y
        tay
        lda lc_ter,y
+       ldy tr_c,x
        sta (p1),y
        dec tr_c,x
        bpl _nx
        lda #$ff
        sta tr_r,x
_nx     dex
        bpl _l
        ldy lc_mr0              ; rows with more changes than the list can hold
-       lda rowo,y
        beq +
        sec
        sbc #1
        sta rowo,y
        jsr recolor_row         ; (keeps Y)
+       iny
        cpy lc_mr1
        bcc -
        beq -
        rts
; new column (genb): look for changes in the rows with background characters
colour_edges
        ldy lc_mr0
_l      lda lc_bgb,y
        bne +
        lda genb,y              ; empty rows: nothing to copy after 42 steps
        beq _nx
        lda #42
        sta rowa,y
        bne _nx
+       lda #$80
        sta rowa,y
        lda genb,y
        cmp #C_TER
        lda #0
        rol
        cmp rowt,y
        beq _nx
        sta rowt,y
        sta t0
        ldx #NTR-1
-       lda tr_r,x
        bmi +
        dex
        bpl -
        lda #41
        sta rowo,y
        bne _nx
+       tya
        sta tr_r,x
        lda t0
        sta tr_k,x
        lda #39
        sta tr_c,x
_nx     iny
        cpy lc_mr1
        bcc _l
        beq _l
        rts

; background colour of row Y in the current world
rowcol  lda rdim,y
        bne +
        lda lc_rowc,y
        rts
+       lda lc_rowc+25,y
        rts

; ---- colours of one row from its characters, new world (Y = row, kept)
recolor_row
        sty t0
        ldx rband,y
        cpx lc_mb
        bne _const
        lda lc_bgb,y
        beq _const
        lda rowl,y
        sta _a+1
        sta _d+1
        sta _d2+1
        lda rowh,y
        tax
        clc
        adc #>(COLRAM-SCRA)
        sta _d+2
        sta _d2+2
        txa
        clc
        adc front
        sta _a+2
        lda rdim,y
        tax
        lda #>attrl
        cpx #0
        beq +
        lda #>attrs
+       sta _t+2
        jsr rowcol
        sta _bgc+1
        ldx #39
_a      ldy $ffff,x
        cpy #C_TER
        bcc _bgc
_t      lda attrl,y
_d      sta $ffff,x
        dex
        bpl _a
        ldy t0
        rts
_bgc    lda #0
_d2     sta $ffff,x
        dex
        bpl _a
        ldy t0
        rts
_const  jsr rowcol
fillrow pha
        lda rowl,y
        sta _x+1
        sta _x1+1
        sta _x2+1
        sta _x3+1
        lda rowh,y
        clc
        adc #>(COLRAM-SCRA)
        sta _x+2
        sta _x1+2
        sta _x2+2
        sta _x3+2
        pla
        ldx #39
_x      sta $ffff,x
        dex
_x1     sta $ffff,x
        dex
_x2     sta $ffff,x
        dex
_x3     sta $ffff,x
        dex
        bpl _x
        rts
recolor_all
        ldy #0
-       jsr recolor_row
        iny
        cpy #25
        bne -
        rts

; ---- character parallax: pending steps of the active world (or of both)
parallax
        lda nstep
        beq _r
        lda dim
        sta t2
        lda lc_flash
        beq +
        jsr _one
        lda t2
        eor #1
        sta t2
        jmp _second
+
_one    lda rf1
        clc
        adc lc_s1f
        sta rf1
        ror r1f
        bpl +
        lda #0
        jsr _rot
+       lda rf2
        clc
        adc lc_s2f
        sta rf2
        ror r2f
_r2     bpl _r
        lda #1
        jsr _rot
        lda #2
        jsr _rot
        lda #3
_rot    ldx t2
        beq +
        ora #4
+       clc
        adc #>RC_ROT
        sta _j+2
_j      jmp RC_ROT
_r      rts
_second lda r1f
        bpl +
        lda #0
        jsr _rot
+       lda r2f
        jmp _r2
r1f     .byte 0
r2f     .byte 0

; ---- world wave: the rows whose zones changed in the last frame get their colours
;      now, then the wave grows by two rows in both directions
wave_step
        lda irx
        bne +
        rts
+       cmp #1
        beq _grow               ; first frame: nothing to colour yet
        ldy wpt
        bmi +
        jsr recolor_row
        ldy wpt
        dey
        bmi +
        jsr recolor_row
+       ldy wpb
        cpy #25
        bcs +
        jsr recolor_row
        ldy wpb
        iny
        cpy #25
        bcs +
        jsr recolor_row
+       lda irt
        bpl _grow
        lda irb
        cmp #25
        bcc _grow
        lda #0
        sta irx
        rts
_grow   lda #2
        sta irx
        sta zdirty
        lda irt
        sta wpt
        lda irb
        sta wpb
        ldx dim
        ldy #2
-       txa
        sty t0
        ldy irt
        bmi +
        sta rdim,y
        dec irt
+       ldy irb
        cpy #25
        bcs +
        sta rdim,y
        inc irb
+       ldy t0
        dey
        bne -
        rts
wpt     .byte 0
wpb     .byte 0

; ---- list of raster zones from rband/rdim and the sky colours
zones_build
        lda #0
        sta zdirty
        sta nz
        ldx #0                  ; zone
        ldy #0                  ; row
        lda #$ff
        sta t0
        sta t1
        sta t2
_l      lda rdim,y
        sta t3
        beq +
        lda lc_sky+25,y
        jmp ++
+       lda lc_sky,y
+       sta t4
        cmp t2
        bne _new
        lda t3
        cmp t1
        bne _new
        lda rband,y
        cmp t0
        beq _nx
_new    lda #$81                ; only another sky colour?
        sta zn_h,x
        lda rband,y
        cmp t0
        bne +
        lda t3
        cmp t1
        beq ++
+       lda #$80
        sta zn_h,x
+       lda t4
        sta t2
        sta zn_s,x
        lda t3
        sta t1
        asl
        ora #8
        sta zn_d,x              ; charset
        lda rband,y
        sta t0
        sta zn_b,x
        tya
        asl
        asl
        asl
        sta zn_r,x
        lda arena
        bne +
        lda zn_h,x
        lsr
        bcc +
        inc zn_r,x              ; (the short interrupt starts one line later)
+
        lda t3
        beq +
        lda #5
+       clc
        adc t0
        sty t3
        tay
        lda lb_22,y
        sta zn_22,x
        lda lb_23,y
        sta zn_23,x
        ldy t3
        inx
        cpx #MAXZ
        beq _e
_nx     iny
        cpy #25
        beq _e
        jmp _l
_e      stx nz
        rts
