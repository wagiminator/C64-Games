; =====================================================================
;  LUMBRA disk boot: drive code upload, resident random access loader
;  (2 bit transfer, music and picture may run while loading), start
; =====================================================================
        .cpu "6502i"
        .include "loader.inc"
SETLFS  = $ffba
SETNAM  = $ffbd
OPEN    = $ffc0
CHKOUT  = $ffc9
CHROUT  = $ffd2
CLRCHN  = $ffcc
GAMESTART = $0800
PICBUF  = $5800

        * = $0801
        .word (+), 2026
        .null $9e, format("%d", boot)
+       .word 0
boot
        lda #0
        sta $d020
        sta $d021
        ldx #0
-       lda msg,x
        beq +
        jsr CHROUT
        inx
        bne -
+       lda #15
        ldx $ba
        bne +
        ldx #8
+       ldy #15
        jsr SETLFS
        lda #0
        jsr SETNAM
        jsr OPEN
        lda #<drivecode
        sta $fb
        lda #>drivecode
        sta $fc
        lda #<DRVADDR
        sta $fd
        lda #>DRVADDR
        sta $fe
_mw     ldx #15
        jsr CHKOUT
        lda #$4d
        jsr CHROUT
        lda #$2d
        jsr CHROUT
        lda #$57
        jsr CHROUT
        lda $fd
        jsr CHROUT
        lda $fe
        jsr CHROUT
        lda #32
        jsr CHROUT
        ldy #0
-       lda ($fb),y
        jsr CHROUT
        iny
        cpy #32
        bne -
        jsr CLRCHN
        lda $fb
        clc
        adc #32
        sta $fb
        bcc +
        inc $fc
+       lda $fd
        clc
        adc #32
        sta $fd
        bcc +
        inc $fe
+       lda $fd
        cmp #<(DRVADDR+DRVLEN)
        lda $fe
        sbc #>(DRVADDR+DRVLEN)
        bcc _mw
        ldx #15
        jsr CHKOUT
        ldx #0
-       lda mecmd,x
        jsr CHROUT
        inx
        cpx #5
        bne -
        jsr CLRCHN
        sei
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #$0b
        sta $d011
        lda #0
        sta $d015
        sta $d01a
        lda #$35
        sta $01
        ldx #0
-       lda lblock,x
        sta LDBASE,x
        lda lblock+$100,x
        sta LDBASE+$100,x
        lda lblock+$200,x
        sta LDBASE+$200,x
        lda lblock+$300,x
        sta LDBASE+$300,x
        inx
        bne -
        lda #$04                ; all lines free, then give the drive time to start
        sta $dd00
        ldy #0
        ldx #0
-       dex
        bne -
        dey
        bne -
        jmp start2

msg     .byte 147, 5, 13, 13, 13, 13, 13, 13, 13, 13, 13
        .text "        two worlds. one heartbeat."
        .byte 13, 0
mecmd   .byte $4d,$2d,$45,<DRVADDR,>DRVADDR

; ---------------------------------------------------- resident part
lblock
        .logical LDBASE
        .fill 64,0
        jmp r_ldfile
        jmp r_ldfile_to
        jmp tsdecrunch_
        jmp r_showpic
        jmp r_picoff
r_picon  .byte 0
        .cerror r_picon != picon, "loader interface"

nmi     rti
start2  lda #<nmi               ; RESTORE key: ignored
        sta $fffa
        lda #>nmi
        sta $fffb
        ldx #0                  ; title picture first
        jsr ldfile
        jsr decrunch
        jsr showpic
        ldx #1                  ; then the engine
        jsr ldfile
        jsr decrunch
        jmp GAMESTART

r_ldfile lda #0
r_ldfile_to
        sta ovr
        ; ---- send track and sector to the drive
        lda LDTAB,x
        sta cmd
        lda LDTAB+32,x
        sta cmd+1
        php
        sei
        lda #$14                ; CLK low: attention
        sta $dd00
-       bit $dd00               ; drive answers with DATA low
        bmi -
        lda #$04
        sta $dd00
-       bit $dd00               ; and releases it
        bpl -
        ldx #15
_bit    lsr cmd+1               ; 16 bits, LSB of the sector first
        ror cmd                 ;  (cmd = track in the low byte: sent first)
        lda #$04
        bcc +
        ora #$20
+       sta tmpl
        txa
        and #1
        beq +
        lda #$10                ; odd counts: CLK low, even counts: CLK high
+       ora tmpl
        sta $dd00
        ldy #14
-       dey
        bne -
        dex
        bpl _bit
        lda #$24                ; DATA low = ready to receive
        sta $dd00
        plp
        ; ---- receive
        lda #2
        sta hdr
gblk    jsr getbyte
        beq geof
        sta cnt
gbyt   jsr getbyte
        ldy #0
        ldx hdr
        beq _st
        dec hdr
        cpx #2
        bne +
        sta ldput+1
        sta tsget
        jmp gnb
+       ldx ovr
        beq +
        txa
+       sta ldput+2
        sta tsget+1
        jmp gnb
_st
ldput   sta $ffff
        inc ldput+1
        bne gnb
        inc ldput+2
gnb     dec cnt
        bne gbyt
        beq gblk
geof    lda #$04
        sta $dd00
        rts

; ---- one byte, the drive waits for us: interrupts between two bytes are harmless
getbyte
_rs     sei
        bit r_picon
        bpl _tight
        lda $d012               ; display on: no badline in this and the next 2 lines
        and #7
        beq _tight
        cmp #4
        bcs _tight
        cli
        bcc _rs
_tight  bit $dd00
        bvc _go
        bit $dd00
        bvc _go
        bit $dd00
        bvc _go
        bit $dd00
        bvc _go
        bit $dd00
        bvc _go
        cli
        jmp _rs
_go     lda #$04                ; T = 0
        sta $dd00
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        nop
        lda $dd00               ; T = 20
        sta r0
        nop
        nop
        bit $ff
        lda $dd00               ; T = 34
        sta r1
        nop
        nop
        bit $ff
        lda $dd00               ; T = 48
        sta r2
        nop
        nop
        bit $ff
        lda $dd00               ; T = 62
        sta r3
        lda #$24
        sta $dd00
        cli
        lda r3
        lsr
        lsr
        eor r2
        and #$3f
        eor r2
        lsr
        lsr
        eor r1
        and #$3f
        eor r1
        lsr
        lsr
        eor r0
        and #$3f
        eor r0
        cmp #0
        rts
r0 = $f4
r1 = $f5
r2 = $f6
r3 = $f7

r_showpic
        jsr r_picoff
        ldx #0
-
        .for i := 0, i < 31, i += 1
        lda PICBUF+i*256,x
        sta $e000+i*256,x
        .next
        inx
        beq +
        jmp -
+       ldx #63
-       lda PICBUF+$1f00,x
        sta $ff00,x
        dex
        bpl -
        ldx #0
-
        .for i := 0, i < 4, i += 1
        lda PICBUF+8000+i*250,x
        sta $c000+i*250,x
        lda PICBUF+9000+i*250,x
        sta $d800+i*250,x
        .next
        inx
        cpx #250
        bne -
        lda PICBUF+10000
        sta $d021
        lda #0
        sta $d020
        lda #$08
        sta $d018
        lda #$18
        sta $d016
-       bit $d011
        bpl -
        lda #$3b
        sta $d011
        lda #$80
        sta r_picon
        rts
r_picoff
-       bit $d011
        bpl -
        lda #$0b
        sta $d011
        lda #0
        sta r_picon
        rts

tsdecrunch_
        .include "decrunch.asm"
ovr     .byte 0
hdr     .byte 0
cnt     .byte 0
cmd     .byte 0,0
tmpl    .byte 0
        .cerror * > $0800, "loader too big: ", *
        .here
        .fill 4*256 - (* - lblock), 0

; ---------------------------------------------------- 1541 drive code
DRVADDR = $0500
drivecode
        .logical DRVADDR
drv     lda #0
        sta $1800
        ; The KERNAL may still hold CLK after the M-E command (it depends on the ROM):
        ; the first command counts only after CLK was free for a while
_free   ldx #0
-       lda $1800
        and #4
        bne _free
        dex
        bne -
_cmd    cli
-       lda $1800               ; wait for attention: CLK low
        and #4
        beq -
        sei
        lda #2                  ; answer: DATA low
        sta $1800
-       lda $1800
        and #4
        bne -
        sta $1800               ; release DATA
        ldx #16
        ldy #4                  ; next CLK state (bit 2): low first
        sty _want
_bit
-       lda $1800
        and #4
        cmp _want
        bne -
        eor #4
        sta _want
        nop
        lda $1800
        lsr                     ; DATA low = 1
        ror $07                 ; sector
        ror $06                 ; track
        dex
        bne _bit
        cli
_next   jsr rdsec
        lda $0300
        beq _last
        lda #$ff
        bne +
_last   lda $0301
+       sta lastidx
        sec
        sbc #1
        jsr send
        ldx #2
-       lda $0300,x
        jsr send
        cpx lastidx
        beq +
        inx
        bne -
+       lda $0300
        beq _eof
        sta $06
        lda $0301
        sta $07
        jmp _next
_eof    lda #0
        jsr send
        lda #0
        sta $1800
-       lda $1800               ; wait until the C64 has released DATA
        and #1
        bne -
        jmp _cmd
_want   .byte 0

rdsec   ldy #8
-       lda #$80
        sta $00
        cli
-       lda $00
        bmi -
        cmp #1
        beq +
        dey
        bne --
+       rts

send    sta sbyte
        and #3
        tay
        lda enc,y
        sta o3
        lda sbyte
        lsr
        lsr
        and #3
        tay
        lda enc,y
        sta o2
        lda sbyte
        lsr
        lsr
        lsr
        lsr
        and #3
        tay
        lda enc,y
        sta o1
        lda sbyte
        lsr
        lsr
        lsr
        lsr
        lsr
        lsr
        tay
        lda enc,y
        sta o0
-       lda $1800               ; wait until C64 holds DATA
        lsr
        bcc -
        sei                     ; no drive IRQ between "ready" and the transfer
        lda #$08                ; CLK low = byte ready
        sta $1800
        lda #$01
-       bit $1800               ; wait for DATA release
        bne -
        lda o0                  ; +10
        sta $1800
        nop
        nop
        nop
        lda o1                  ; +24
        sta $1800
        nop
        nop
        nop
        lda o2                  ; +38
        sta $1800
        nop
        nop
        nop
        lda o3                  ; +52
        sta $1800
        nop
        nop
        nop
        nop
        lda #0                  ; release
        sta $1800
        cli
        rts
enc     .byte $0a,$02,$08,$00
sbyte   .byte 0
lastidx .byte 0
o0      .byte 0
o1      .byte 0
o2      .byte 0
o3      .byte 0
        .here
DRVLEN = * - drivecode
        .cerror DRVLEN > $300, "drive code"
