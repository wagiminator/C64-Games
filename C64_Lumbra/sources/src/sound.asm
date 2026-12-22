; =====================================================================
;  SID player: wavetables, pulse and filter sweeps, slides, vibrato,
;  arpeggios; sound effects on voice 3
; =====================================================================
        .virtual sndvars
mu_on   .byte ?
mu_speed .byte ?
mu_tick .byte ?
mu_sw   .byte ?         ; swing toggle
mu_t1   .byte ?
mu_t2   .byte ?
mu_vol  .byte ?
mu_fade .byte ?
mv_tpl  .fill 3
mv_tph  .fill 3
mv_ppl  .fill 3
mv_pph  .fill 3
mv_cnt  .fill 3
mv_dur  .fill 3
mv_ins  .fill 3
mv_note .fill 3
mv_wt   .fill 3
mv_wave .fill 3
mv_gate .fill 3
mv_pwl  .fill 3
mv_pwh  .fill 3
mv_pwd  .fill 3
mv_vib  .fill 3
mv_new  .fill 3
mv_stop .fill 3
mv_tr   .fill 3
mv_ol   .fill 3         ; slide offset
mv_oh   .fill 3
mv_fl   .fill 3
mv_fh   .fill 3
mv_sfl  .fill 3
mv_hold .fill 3         ; frames until a slide begins
fl_i    .byte ?         ; filter program position (0 = off)
fl_c    .byte ?         ; frames left in this step
fl_d    .byte ?
fl_cut  .byte ?
fl_res  .byte ?
fl_mode .byte ?
fl_rt   .byte ?
sfx_act .byte ?
sfx_new .byte ?
sfx_pr  .byte ?
        .cerror * > $c000
        .endv
mptr    = $92           ; IRQ zero page
iptr    = $94
sfxp    = $96
sotrk   = $98           ; song tables
sopl    = $9a
soph    = $9c

HARDR   = 2             ; frames of the hard restart
sid_init
        ldx #$18
        lda #0
-       sta $d400,x
        dex
        bpl -
        lda #0
        sta mu_on
        sta sfx_act
        sta fl_i
        sta fl_rt
        sta mu_fade
        lda #$0f
        sta mu_vol
        sta $d418
        rts

; song header at A (low) / Y (high): speed, swing, 3 track pointers,
; pattern table low, pattern table high
music_start
        php
        sei
        sta iptr
        sty iptr+1
        jsr sid_init
        ldy #0
        lda (iptr),y
        sta mu_speed
        iny
        lda (iptr),y
        sta mu_sw
        iny
        ldx #0
-       lda (iptr),y
        sta mv_tpl,x
        iny
        lda (iptr),y
        sta mv_tph,x
        iny
        inx
        cpx #3
        bne -
        lda (iptr),y
        sta sopl
        iny
        lda (iptr),y
        sta sopl+1
        iny
        lda (iptr),y
        sta soph
        iny
        lda (iptr),y
        sta soph+1
        ldx #2
-       lda #<mu_endpat
        sta mv_ppl,x
        lda #>mu_endpat
        sta mv_pph,x
        lda #1
        sta mv_cnt,x
        sta mv_dur,x
        lda #0
        sta mv_ins,x
        sta mv_stop,x
        sta mv_new,x
        sta mv_gate,x
        sta mv_wave,x
        sta mv_wt,x
        sta mv_tr,x
        sta mv_ol,x
        sta mv_oh,x
        sta mv_hold,x
        sta mv_note,x
        dex
        bpl -
        lda #0
        sta mu_tick
        lda #1
        sta mu_on
        plp
        rts
mu_endpat .byte $ff

music_stop
        lda #0
        sta mu_on
        sta $d404
        sta $d40b
        sta $d412
        rts

music_play
        lda mu_on
        bne +
        rts
+       lda mu_fade
        beq +
        lda frame
        and #7
        bne +
        lda mu_vol
        beq +
        dec mu_vol
+       dec mu_tick
        bpl _frames
        lda mu_sw
        beq +
        eor #$80                ; swing: alternate long and short steps
        sta mu_sw
        bmi +
        and #$7f
        clc
        adc mu_speed
        jmp ++
+       lda mu_sw
        and #$7f
        eor #$ff
        sec
        adc mu_speed
+       sec
        sbc #1
        sta mu_tick
        ldx #2
-       lda mv_stop,x
        bne +
        jsr tick_voice
+       dex
        bpl -
_frames ldx #2
-       jsr frame_voice
        dex
        bpl -
        ; ---- filter program
        ldx fl_i
        beq _nof
        lda fl_cut
        clc
        adc fl_d
        sta fl_cut
        dec fl_c
        bne _nof
_fnx    lda ft_cnt,x
        cmp #$ff
        bne +
        lda ft_val,x            ; jump
        tax
        jmp _fnx
+       cmp #$fe
        bne +
        lda ft_val,x            ; set cutoff
        sta fl_cut
        inx
        jmp _fnx
+       sta fl_c
        lda ft_val,x
        sta fl_d
        inx
        stx fl_i
_nof    lda fl_cut
        sta $d416
        lda fl_res
        ora fl_rt
        sta $d417
        lda fl_mode
        ora mu_vol
        sta $d418
        rts

tick_voice
        dec mv_cnt,x
        beq +
        rts
+       lda mv_ppl,x
        sta mptr
        lda mv_pph,x
        sta mptr+1
        ldy #0
tv_rd   lda (mptr),y
        iny
        cmp #$ff
        bne _notend
        ; ---- next pattern from the track
_trk    lda mv_tpl,x
        sta iptr
        lda mv_tph,x
        sta iptr+1
        ldy #0
        lda (iptr),y
        inc mv_tpl,x
        bne +
        inc mv_tph,x
+       cmp #$ff
        beq _stop
        cmp #$fe                ; jump: address follows
        bne +
        iny
        lda (iptr),y
        sta mv_tpl,x
        iny
        lda (iptr),y
        sta mv_tph,x
        jmp _trk
+       cmp #$c0                ; $c0-$fd: transpose -32..+29
        bcc +
        sbc #$e0
        sta mv_tr,x
        jmp _trk
+       tay
        lda (sopl),y
        sta mptr
        lda (soph),y
        sta mptr+1
        ldy #0
        jmp tv_rd
_stop   lda #1
        sta mv_stop,x
        lda #0
        sta mv_gate,x
        rts
_notend cmp #$c0
        bcc +
        and #$3f
        sta mv_ins,x
        jmp tv_rd
+       cmp #$80
        bcc +
        and #$3f                ; (carry is set by the compare)
        adc #0
        sta mv_dur,x
        jmp tv_rd
+       cmp #$60
        bne +
        lda #0
        sta mv_gate,x
        jmp _set
+       cmp #$61
        beq _set
        cmp #$62
        bne +
        jmp _slide
+
        ; ---- new note
        clc
        adc mv_tr,x
        sta mv_note,x
        lda #0
        sta mv_ol,x
        sta mv_oh,x
        sty mu_t1
        ldy mv_ins,x
        lda ins_wt,y
        sta mv_wt,x
        lda ins_pwl,y
        sta mv_pwl,x
        lda ins_pwh,y
        sta mv_pwh,x
        lda #0
        sta mv_vib,x
        sta mv_pwd,x
        lda #1
        sta mv_gate,x
        lda #HARDR+1
        sta mv_new,x
        lda ins_flt,y
        sta mv_sfl,x
        beq _nofl
        tay                     ; start of the filter program: mode, resonance
        lda ft_cnt,y
        sta fl_mode
        lda ft_val,y
        sta fl_res
        iny
        sty fl_i
        lda #HARDR+1
        sta fl_c
        lda #0
        sta fl_d
        lda fl_rt
        ora vbit,x
        sta fl_rt
        bne _fd
_nofl   lda vbit,x
        eor #$ff
        and fl_rt
        sta fl_rt
_fd     ldy mu_t1
_set    lda mv_dur,x
        sta mv_cnt,x
        tya
        clc
        adc mptr
        sta mv_ppl,x
        lda mptr+1
        adc #0
        sta mv_pph,x
        rts
_slide  ; glide to a new note without a new attack: offset = old - new
        lda (mptr),y
        iny
        sty mu_t1
        clc
        adc mv_tr,x
        pha
        ldy mv_note,x
        lda freq_lo,y
        clc
        adc mv_ol,x
        sta mv_ol,x
        lda freq_hi,y
        adc mv_oh,x
        sta mv_oh,x
        pla
        sta mv_note,x
        tay
        lda mv_ol,x
        sec
        sbc freq_lo,y
        sta mv_ol,x
        lda mv_oh,x
        sbc freq_hi,y
        sta mv_oh,x
        lda #1
        sta mv_gate,x
        lda #HARDR
        sta mv_hold,x
        ldy mu_t1
        jmp _set
vbit    .byte 1,2,4
sidofs  .byte 0,7,14

frame_voice
        ldy sidofs,x
        lda mv_new,x
        beq _cont
        dec mv_new,x
        beq _start
        ; hard restart: the envelope runs down before the new note, so that
        ; every attack comes at once (all notes start HARDR frames later)
        cpx #2
        bne +
        lda sfx_act
        bne _hr
+       lda #0
        sta $d405,y
        sta $d406,y
        lda mv_wave,x
        and #$fe
        sta $d404,y
_hr     rts
_start  cpx #2
        bne +
        lda sfx_act
        bne _cont
+       lda #$08
        sta $d404,y
        sty mu_t1
        ldy mv_ins,x
        lda ins_ad,y
        and #$f0                ; decay follows after the gate: the SID uses it for
        pha                     ;  the first cycle of the attack, which could be missed
        lda ins_sr,y
        ldy mu_t1
        sta $d406,y
        pla
        sta $d405,y
_cont   ; ---- wavetable
        ldy mv_wt,x
        lda wt_wave,y
        cmp #$ff
        bne +
        lda wt_note,y
        sta mv_wt,x
        tay
        lda wt_wave,y
+       sta mv_wave,x
        lda wt_note,y
        bmi _abs
        cmp #$40
        bcc +
        ora #$80                ; negative offset
+       clc
        adc mv_note,x
        jmp _nt
_abs    and #$7f
_nt     cmp #96
        bcc +
        lda #95
+       tay
        lda freq_lo,y
        sta mv_fl,x
        lda freq_hi,y
        sta mv_fh,x
        inc mv_wt,x
        ; ---- slide offset, gets smaller by 1/4 per frame
        lda mv_oh,x
        ora mv_ol,x
        beq _nosl
        lda mv_fl,x
        clc
        adc mv_ol,x
        sta mv_fl,x
        lda mv_fh,x
        adc mv_oh,x
        sta mv_fh,x
        lda mv_hold,x
        beq +
        dec mv_hold,x
        bpl _nosl
+       lda mv_oh,x
        sta mu_t2
        cmp #$80
        ror mu_t2
        lda mv_ol,x
        ror
        sta mu_t1
        lda mu_t2
        cmp #$80
        ror mu_t2
        ror mu_t1
        lda mv_ol,x
        sec
        sbc mu_t1
        sta mv_ol,x
        lda mv_oh,x
        sbc mu_t2
        sta mv_oh,x
        bne _nosl
        lda mv_ol,x
        cmp #4
        bcs _nosl
        lda #0
        sta mv_ol,x
_nosl   ; ---- vibrato
        ldy mv_ins,x
        lda ins_vib,y
        beq _novib
        sta mu_t1
        inc mv_vib,x
        bne +
        dec mv_vib,x
+       lda mv_vib,x
        cmp ins_vdel,y
        bcc _novib
        lda #0
        ldy mu_t1
-       clc
        adc mv_fh,x
        dey
        bne -
        lsr
        lsr
        sta mu_t1
        lda frame
        and #7
        tay
        lda vibtab,y
        beq _novib
        bmi _vneg
        tay
-       lda mv_fl,x
        clc
        adc mu_t1
        sta mv_fl,x
        bcc +
        inc mv_fh,x
+       dey
        bne -
        jmp _novib
_vneg   eor #$ff
        tay
        iny
-       lda mv_fl,x
        sec
        sbc mu_t1
        sta mv_fl,x
        bcs +
        dec mv_fh,x
+       dey
        bne -
_novib  ; ---- pulse modulation
        ldy mv_ins,x
        lda ins_pws,y
        beq _nopw
        sta mu_t1
        lda mv_pwd,x
        bne _pdn
        lda mv_pwl,x
        clc
        adc mu_t1
        sta mv_pwl,x
        bcc _nopw
        inc mv_pwh,x
        lda mv_pwh,x
        cmp #$0d
        bcc _nopw
        sta mv_pwd,x
        bcs _nopw
_pdn    lda mv_pwl,x
        sec
        sbc mu_t1
        sta mv_pwl,x
        bcs _nopw
        dec mv_pwh,x
        lda mv_pwh,x
        cmp #$03
        bcs _nopw
        lda #0
        sta mv_pwd,x
_nopw   ; ---- write SID
        cpx #2
        bne +
        lda sfx_act
        beq _v3
        rts
_v3     ldy mv_ins,x
        lda ins_sr,y
        sta $d414
+       ldy sidofs,x
        lda mv_fl,x
        sta $d400,y
        lda mv_fh,x
        sta $d401,y
        lda mv_pwl,x
        sta $d402,y
        lda mv_pwh,x
        sta $d403,y
        lda mv_wave,x
        and #$fe
        sta mu_t1
        lda mv_gate,x
        and mv_wave,x
        and #1
        ora mu_t1
        sta $d404,y
        ldy mv_ins,x
        lda ins_ad,y
        ldy sidofs,x
        sta $d405,y
        rts
vibtab  .byte 0,1,2,1,0,$ff,$fe,$ff

; ---------------------------------------------------- sound effects
; A = effect (keeps X, Y)
sfx_start
        stx _x+1
        tax
        lda sfx_act
        beq +
        lda sfx_prio,x
        cmp sfx_pr
        bcc _x
+       php
        sei
        lda sfx_prio,x
        sta sfx_pr
        lda sfx_lo,x
        sta sfxp
        lda sfx_hi,x
        sta sfxp+1
        lda #1
        sta sfx_new
        sta sfx_act
        plp
_x      ldx #0
        rts

sfx_play
        lda sfx_act
        bne +
        rts
+       ldy #0
        lda sfx_new
        beq _frm
        lda #0
        sta sfx_new
        lda fl_rt               ; effects are not filtered
        and #$fb
        sta fl_rt
        lda #$08
        sta $d412
        lda (sfxp),y
        sta $d413
        iny
        lda (sfxp),y
        sta $d414
        iny
        lda (sfxp),y
        sta $d411
        lda sfxp
        clc
        adc #3
        sta sfxp
        bcc +
        inc sfxp+1
+       ldy #0
_frm    lda (sfxp),y
        bne +
        sta $d412
        sta sfx_act
        rts
+       pha
        iny
        lda (sfxp),y
        sta $d40f
        lda #0
        sta $d40e
        pla
        sta $d412
        lda sfxp
        clc
        adc #2
        sta sfxp
        bcc +
        inc sfxp+1
+       rts
