; =====================================================================
;  Raster interrupts: event chain (multiplexer + zones), HUD in the
;  opened lower border, music
; =====================================================================
; ---- CIA timer A runs in step with the raster line (63 cycles). tcal is
;      its value at the start of a line, so a split can be placed exactly.
irq_init
        sei
        lda #$4c
        sta irqv
        lda #<irqv
        sta $fffe
        lda #0
        sta $ffff
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda #0
        sta $d015
        sta $d01a
        lda #$0b
        sta $d011
        jsr waitvb
        jsr waitvb              ; (no badlines any more)
        lda #62
        sta $dc04
        lda #0
        sta $dc05
        ; start it a bit after a line change
        lda $d012
-       cmp $d012
        beq -
        ldy #8                  ; (phase: about 50 at the start of a line)
-       dey
        bne -
        lda #$11
        sta $dc0e
        ; calibrate: largest timer value of the first read after a line change
        lda #0
        sta tcal
        ldx #0
_cal    lda $d012
-       cmp $d012
        beq -
        lda $dc04
        cmp tcal
        bcc +
        sta tcal
+       txa                     ; vary the phase
        and #7
        tay
-       dey
        bpl -
        inx
        bne _cal
        lda #<irqev
        sta irqv+1
        lda #>irqev
        sta irqv+2
        rts
tcal    .byte 0

waitvb
-       bit $d011
        bpl -
-       bit $d011
        bmi -
        rts

; ---- switch the raster chain on (game screens)
irq_game
        sei
        lda #0
        sta ready
        sta evr
        lda #$40
        sta evw
        ldx #0                  ; empty lists
        jsr _mt
        ldx #$40
        jsr _mt
        lda #0
        sta evi
        lda #<irqbot
        sta irqv+1
        lda #>irqbot
        sta irqv+2
        lda #BOTLINE
        sta $d012
        lda $d011
        and #$7f
        sta $d011
        lda #1
        sta $d01a
        sta $d019
        cli
        rts
_mt     lda #BOTLINE
        sta ev_l,x
        lda #$ff
        sta ev_h,x
        rts

; ---------------------------------------------------- events
; The hardware sprites 1..7 are used in turn, so every one has its own code and
; the next sprite event is always the next piece of code.
irqev   sta za
        stx zx
        sty zy
irqgo   ldx evi
irqnext ldy ev_h,x
        bmi _z
        lda irqsl-1,y
        sta _j+1
        lda irqsh-1,y
        sta _j+2
_j      jmp $ffff
_z      jmp irqzone
irqs0   lda ev_y,x
        sta $d003+0
        lda ev_x,x
        sta $d002+0
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        ldy ev_p,x              ; candidate
        lda cp,y
        sta SCRA+$3f9+0
        sta SCRB+$3f9+0
        lda cc,y
        sta $d028+0
        inx
        lda ev_l,x
        beq +                   ; preloaded
        sec
        sbc #3
        cmp $d012
        bcc +                   ; due already
        jmp irqend
+       ldy ev_h,x
        bpl irqs1
        jmp irqzone
irqs1   lda ev_y,x
        sta $d003+2
        lda ev_x,x
        sta $d002+2
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        ldy ev_p,x              ; candidate
        lda cp,y
        sta SCRA+$3f9+1
        sta SCRB+$3f9+1
        lda cc,y
        sta $d028+1
        inx
        lda ev_l,x
        beq +                   ; preloaded
        sec
        sbc #3
        cmp $d012
        bcc +                   ; due already
        jmp irqend
+       ldy ev_h,x
        bpl irqs2
        jmp irqzone
irqs2   lda ev_y,x
        sta $d003+4
        lda ev_x,x
        sta $d002+4
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        ldy ev_p,x              ; candidate
        lda cp,y
        sta SCRA+$3f9+2
        sta SCRB+$3f9+2
        lda cc,y
        sta $d028+2
        inx
        lda ev_l,x
        beq +                   ; preloaded
        sec
        sbc #3
        cmp $d012
        bcc +                   ; due already
        jmp irqend
+       ldy ev_h,x
        bpl irqs3
        jmp irqzone
irqs3   lda ev_y,x
        sta $d003+6
        lda ev_x,x
        sta $d002+6
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        ldy ev_p,x              ; candidate
        lda cp,y
        sta SCRA+$3f9+3
        sta SCRB+$3f9+3
        lda cc,y
        sta $d028+3
        inx
        lda ev_l,x
        beq +                   ; preloaded
        sec
        sbc #3
        cmp $d012
        bcc +                   ; due already
        jmp irqend
+       ldy ev_h,x
        bpl irqs4
        jmp irqzone
irqs4   lda ev_y,x
        sta $d003+8
        lda ev_x,x
        sta $d002+8
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        ldy ev_p,x              ; candidate
        lda cp,y
        sta SCRA+$3f9+4
        sta SCRB+$3f9+4
        lda cc,y
        sta $d028+4
        inx
        lda ev_l,x
        beq +                   ; preloaded
        sec
        sbc #3
        cmp $d012
        bcc +                   ; due already
        jmp irqend
+       ldy ev_h,x
        bpl irqs5
        jmp irqzone
irqs5   lda ev_y,x
        sta $d003+10
        lda ev_x,x
        sta $d002+10
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        ldy ev_p,x              ; candidate
        lda cp,y
        sta SCRA+$3f9+5
        sta SCRB+$3f9+5
        lda cc,y
        sta $d028+5
        inx
        lda ev_l,x
        beq +                   ; preloaded
        sec
        sbc #3
        cmp $d012
        bcc +                   ; due already
        jmp irqend
+       ldy ev_h,x
        bpl irqs6
        jmp irqzone
irqs6   lda ev_y,x
        sta $d00f
        lda ev_x,x
        sta $d00e
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        ldy ev_p,x
        lda cp,y
        sta SCRA+$3ff
        sta SCRB+$3ff
        lda cc,y
        sta $d02e
        ; fall through
irqadv  inx
        lda ev_l,x
        sec
        sbc #3
        cmp $d012
        bcs irqend
        jmp irqnext
irqend  lda ev_l,x
        sta $d012
        stx evi
        lda #$ff
        sta $d019
        lda $d012               ; missed it meanwhile?
        cmp ev_l,x
        bcc +
        jmp irqnext
+       lda za
        ldx zx
        ldy zy
        rti
irqsl   .byte <irqs0,<irqs1,<irqs2,<irqs3,<irqs4,<irqs5,<irqs6
irqsh   .byte >irqs0,>irqs1,>irqs2,>irqs3,>irqs4,>irqs5,>irqs6
irqsky  ldy ev_p,x              ; short version: only the sky colour
        stx irq_sx+1
        lda ev_l,x
        clc
skyw    adc #1                  ; (3 in the arena: a badline may come before)
-       cmp $d012
skbr    beq irq_k               ; (arena, this line is a badline: irq_s2 at once,
        bcs -                   ;  the CPU gets the bus back just in time)
        bcc irq_s2
irq_k   lda #0
        sec
        sbc $dc04               ; cycles late (0: early in the line)
        cmp #59-20              ; rather late, or in the next line already
        bcs irq_sl
        cmp #30
        bcc +
        lda #30
+       sta irq_sb+1
        clc
irq_sb  bcc *+2
        .fill 30,$c9
        .byte $c5,$ea
        .cerror (>irq_sb) != (>*), "slide crosses a page"
irq_s2  sty $d021
irq_sx  ldx #0
        jmp irqadv
irq_sl  jmp irq_s2              ; (3 cycles)
irqzone iny
        bne +
        jmp irqbot2             ; end of the list = bottom of the screen
+       cpy #$82
        beq irqsky
        ldy ev_y,x              ; band
        lda b16s,y
        sta irq_z16+1
        lda b18s,y
        ora ev_x,x              ; screen, charset
        sta irq_y+1
        lda ev_c,x
        sta irq_z22+1
        lda ev_10,x
        sta irq_z23+1
        lda ev_p,x
        sta irq_z21+1
        stx irq_zx+1
irq_y   ldy #0                  ; $d018
        lda ev_l,x
        clc
bndw    adc #2                  ; (3 in the arena)
-       cmp $d012
bnbr    beq irq_bn              ; (badline: irq_bb)
        bcs -
        sty $d018               ; too late: at once
        lda ev_p,x
        sta $d021
        lda irq_z22+1
        sta $d022
        lda irq_z23+1
        sta $d023
        jmp irq_z16
irq_bn  sty $d018
irq_z21 ldy #0                  ; $d021
zk2o    lda #0
        sec
        sbc $dc04
        cmp #49-16              ; rather late: at once
        bcs irq_bl
        cmp #28
        bcc +
        lda #28
+       sta irq_b+1
irq_z23 ldx #0
irq_z22 lda #0                  ; (N = 0)
irq_b   bpl *+2
        .fill 28,$c9
        .byte $c5,$ea
        .cerror (>irq_b) != (>*), "slide crosses a page"
irq_bw  sty $d021
        sta $d022
        stx $d023
irq_z16 lda #0
        sta $d016
irq_zx  ldx #0
        jmp irqadv
irq_bb  sty $d018
        ldy irq_z21+1
        jmp irq_bm
irq_bl  nop
        nop
irq_bm  sty $d021
        lda irq_z22+1
        sta $d022
        lda irq_z23+1
        sta $d023
        jmp irq_z16

zk2     = zk2o+1

hudspr  .macro
        lda #32+(\1)
        sta SCRA+$3f8+(\1)
        sta SCRB+$3f8+(\1)
        lda hudcol+(\1)
        sta $d027+(\1)
        lda hudx+(\1)
        sta $d000+2*(\1)
        sty $d001+2*(\1)
        .endm
; ---------------------------------------------------- bottom: HUD, latch
irqbot  sta za
        stx zx
        sty zy
irqbot2
        lda #$ff
        sta $d019
-       lda $d012
        cmp #248
        bcc -
        lda d011v               ; open the border
        and #$f7
        sta $d011
        ldy #254
        .for i := 0, i < 5, i += 1
        #hudspr i
        .next
-       lda $d012
        cmp #251
        bcc -
        lda #0
        sta $d021
        sta $d01c
        .for i := 5, i < 8, i += 1
        #hudspr i
        .next
        lda hud10
        sta $d010
        lda d011v
        sta $d011
        ; ---- latch the next frame
        lda ready
        beq _nol
        cmp #2                  ; 2: the scroll values only, sprites as before
        beq +
        lda evw
        sta evr
        eor #$40
        sta evw
+       ldx #NBAND-1
-       lda b16,x
        sta b16s,x
        lda b18,x
        sta b18s,x
        dex
        bpl -
        lda d011n
        sta d011v
        ldy #0
        and #7
        eor #2                  ; the zones of the arena stand still, the badlines move
        beq +
        lda #1
+       ldx arena
        beq +
        eor #1
        tay
        lda #3
        sta bndw+1
        bne ++
+       lda #2
        sta bndw+1
        lda #1
+       sta skyw+1
        ldx #<(irq_k-skbr-2)
        lda #<(irq_bn-bnbr-2)
        cpy #0
        beq +
        ldx #<(irq_s2-skbr-2)
        lda #<(irq_bb-bnbr-2)
+       stx skbr+1
        sta bnbr+1
        .cerror irq_s2-skbr-2>127 || irq_bb-bnbr-2>127, "branch"
        lda #0
        sta ready
_nol    lda #VBLINE
        sta $d012
        lda d011v
        ora #$80
        sta $d011
        lda #<irqvb
        sta irqv+1
        lda #>irqvb
        sta irqv+2
        inc frame
        lda za
        ldx zx
        ldy zy
        rti

; ---------------------------------------------------- line 278: first sprites, music
irqvb   sta za
        stx zx
        sty zy
        lda #255
        ldx #14
-       sta $d001,x
        dex
        dex
        bpl -
        lda #$ff
        sta $d015
        lda #0
        sta $d010
        lda vb25
        sta $d025
        lda vb26
        sta $d026
        ldx evr
        ldy ev_l,x              ; ship
        bne _end
        lda ev_h,x
        bne _nx
        lda ev_y,x
        sta $d001
        lda ev_x,x
        sta $d000
        ldy ev_p,x
        sty SCRA+$3f8
        sty SCRB+$3f8
        lda ev_c,x
        sta $d027
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        inx
_nx     ldy ev_l,x
        bne _end
        ldy ev_h,x
        tya
        asl
        sta _d1+1               ; $d000+2*n
        sta _d2+1
        inc _d2+1
        lda ev_x,x
_d1     sta $d000
        lda ev_y,x
_d2     sta $d001
        lda ev_10,x
        sta $d010
        lda ev_1c,x
        sta $d01c
        lda ev_p,x
        clc
        adc #<cp
        sta _p+1
        lda ev_p,x
        adc #<cc
        sta _c+1
_p      lda cp
        sta SCRA+$3f8,y
        sta SCRB+$3f8,y
_c      lda cc
        sta $d027,y
        inx
        bne _nx
_end    stx evi
        sty $d012
        lda d011v
        and #$7f
        sta $d011
        lda #<irqev
        sta irqv+1
        lda #>irqev
        sta irqv+2
        lda #$ff
        sta $d019
        lda za
        pha
        lda zx
        pha
        lda zy
        pha
        cli
        jsr music_play
        jsr sfx_play
        pla
        tay
        pla
        tax
        pla
        rti
b16s    .fill NBAND,0
b18s    .fill NBAND,0
d011v   .byte $1b
d011n   .byte $1b
vb25    .byte 0
vb26    .byte 0
hudcol  .byte 1,1,13,13,7,7,3,3
hudx    .byte 52,76,124,148,196,220,<268,<292
hud10   .byte $c0
hudl_x  .byte 52,76,124,148,196,220,<268,<292, 88,112,136,160,184,208,232,<256
hudl_c  .byte 1,1,13,13,7,7,3,3, 1,1,1,1,1,1,1,1
hudl_h  .byte $c0,$80
; layout of the border text: A = 0 status display, 1 continuous text
hud_layout
        tay
        lda hudl_h,y
        sta hud10
        tya
        asl
        asl
        asl
        ora #7
        tax
        ldy #7
-       lda hudl_x,x
        sta hudx,y
        lda hudl_c,x
        sta hudcol,y
        dex
        dey
        bpl -
        rts
        .cerror (>cp) != (>(cc+NC)), "cp/cc cross a page"
