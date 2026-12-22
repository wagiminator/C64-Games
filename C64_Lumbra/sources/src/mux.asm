; =====================================================================
;  Sprite candidates -> sorted, allocated, merged with the raster zones
; =====================================================================
mux_init
        ldx #NC
-       txa
        sta sord,x
        lda #$ff
        sta cy,x
        dex
        bpl -
        rts

; ---- insertion sort by Y; the order of the last frame is almost right
mux_sort
        ldy sord
        lda cy,y
        sta t0
        .for i := 1, i < NC, i += 1
        ldy sord+i
        lda cy,y
        cmp t0
        bcs +
        ldx #i
        jsr mx_ins
        bmi ++                  ; (always)
+       sta t0
+
        .next
        rts
mx_ins  sta t1
        sty t2
-       lda sord-1,x
        sta sord,x
        dex
        beq +
        ldy sord-1,x
        lda cy,y
        cmp t1
        beq +
        bcs -
+       lda t2
        sta sord,x
        lda #$80
        rts

; ---- event list for the next frame
mux_build
        lda zdirty
        beq +
        jsr zones_build
+       lda d011n               ; vertical position: zones move with it
        and #7
        ldx arena
        beq +
        lda #2                  ; (the sky of the arena stands still; one line earlier)
+       clc
        adc #45
        sta w0                  ; zone line = 8*row + w0
        lda #0
        sta zi
        sta r10
        sta r1c
        jsr next_zone
        lda evw
        tax
        ; ---- the ship: hardware sprite 0
        lda shp_on
        beq _noship
        lda #0
        sta ev_l,x
        sta ev_h,x
        lda shp_x
        sta ev_x,x
        lda shp_xh
        sta r10
        sta ev_10,x
        lda shp_y
        sta ev_y,x
        lda shp_p
        sta ev_p,x
        lda shp_c
        sta ev_c,x
        lda #1
        sta r1c
        sta ev_1c,x
        inx
_noship lda #20
        sta mtw2
        lda #0                  ; the hardware sprites are used in turn: 1..7, free at once
        sta sii                 ; position in the sorted list
        .for k := 0, k < NHW, k += 1
        sta qfree+k
        .next
mx_turn .for k := 0, k < NHW, k += 1
        #slot k
        .next
        jmp mx_turn
slot    .macro
        .block
_nxt    ldy sii
        lda sord,y
        tay
        lda cy,y
        cmp #228
        bcc +
        jmp mx_tail
+       inc sii
        sta ty
        lda qfree+\1            ; the oldest hardware sprite is free from here
        beq _put
_again  cmp mtw2
        bcs +
        lda mtw2
+       sta t1
        adc #2                  ; (+1/2)
        cmp zline               ; a zone split would be delayed?
        bcs _zf
        sta mtw2
        lda t1
        cmp ty
        bcs _nxt                ; too late: dropped
_put    sta ev_l,x
        lda #(\1)+1
        sta ev_h,x
        lda ty
        sta ev_y,x
        clc
        adc #24
        sta qfree+\1
        lda cxl,y
        sta ev_x,x
        tya
        sta ev_p,x              ; (pointer and colour are read by the interrupt)
        lda cm,y
        beq _hir
        lda r1c
        ora #2<<(\1)
        bne +
_hir    lda r1c
        and #255-(2<<(\1))
+       sta r1c
        sta ev_1c,x
        lda cxh,y
        beq _lo
        lda r10
        ora #2<<(\1)
        bne +
_lo     lda r10
        and #255-(2<<(\1))
+       sta r10
        sta ev_10,x
        inx
        bne _end
_zf     sty t0
        jsr put_zone
        ldy t0
        lda t1
        jmp _again
_end
        .bend
        .endm
        ; ---- rest of the zones, end mark
mx_tail lda zline
        cmp #BOTLINE-3
        bcs +
        jsr put_zone
        jmp mx_tail
+       lda #BOTLINE
        sta ev_l,x
        lda #$ff
        sta ev_h,x
        lda #1
        sta ready
        rts

; ---- scroll registers of every band for the next frame
band_regs
        ldy lc_nb               ; registers of every band
        dey
-       lda bfr,y
        sta b18,y
        lda bfi,y
        ora #$10
        sta b16,y
        dey
        bpl -
        ldy lc_mb
        lda front               ; 0 / 4 -> 0 / $10
        asl
        asl
        sta b18,y
        lda xfine
        ora #$10
        sta b16,y
        rts
; ---- raster zone -> event X
put_zone
        ldy zi
        dey
        lda zline
        sta ev_l,x
        clc
        adc #5
        sta mtw2
        lda zn_h,y
        sta ev_h,x
        lda zn_s,y
        sta ev_p,x
        lda zn_22,y
        ora flash22
        sta ev_c,x
        lda zn_23,y
        ora flash22
        sta ev_10,x
        lda zn_d,y
        sta ev_x,x              ; charset
        lda zn_b,y
        sta ev_y,x              ; band
        lda skyfl
        beq +
        sta ev_p,x
+       inx
        ; fall through
next_zone
        ldy zi
        cpy nz
        bcs _none
        lda zn_r,y
        inc zi
        ; (zi now points behind the zone; put_zone uses zi-1)
        clc
        adc w0
        sta zline
        rts
_none   lda #$ff
        sta zline
        rts
flash22 .byte 0
skyfl   .byte 0                 ; sky colour override ($80 | colour), 0 = off
shp_on  .byte 0
shp_x   .byte 0
shp_xh  .byte 0
shp_y   .byte 0
shp_p   .byte 0
shp_c   .byte 0
