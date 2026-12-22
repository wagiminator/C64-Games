; =====================================================================
;  LUMBRA - resident engine
; =====================================================================
        .include "defs.asm"
        .weak
DEBUG   = 0
        .endweak
        * = $0800
start   jmp game_start
        .include "irq.asm"
        .include "scroll.asm"
        .include "mux.asm"
        .include "objects.asm"
        .include "player.asm"
        .include "sound.asm"
        .include "arena.asm"

game_start
        sei
        ldx #$ff
        txs
        cld
        lda #$35
        sta $01
        lda #$ff
        sta $dc02
        lda #0
        sta $dc03
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda #<nmi_rti
        sta $fffa
        lda #>nmi_rti
        sta $fffb
        lda #$04
        sta $dd00
        lda #0
        sta $d01b
        sta $d017
        sta $d01d
        sta $d020
        lda #$3f
        sta $dd02
        jsr sid_init
        jsr irq_init
        lda tcal                ; split position inside the line
        clc
        adc #SPLITK&255
        sta zk2
        clc
        adc #4                  ; (the short version: other slide length, other code)
        sta irq_k+1
        jmp flow
nmi_rti rti
SPLITK  = 15-16

; ---------------------------------------------------- loading
; files of world n (1..6): FL_VIC+n-1, FL_MAIN+n-1
load_level
        lda curlev
        clc
        adc #FL_VIC-1
        tax
        lda #>VICBUF
        jsr ldfile_to
        lda $f8
        sta vicsrc
        lda $f9
        sta vicsrc+1
        lda curlev
        clc
        adc #FL_MAIN-1
        tax
        jsr ldfile
        jsr decrunch            ; -> LEVEL
        rts
unpack_vic
        lda vicsrc
        sta $f8                 ; tsget
        lda vicsrc+1
        sta $f9
        sei
        lda #$34
        sta $01
        jsr decrunch
        lda #$35
        sta $01
        rts

; ---------------------------------------------------- one level
play_level
        lda #$0b
        sta $d011
        jsr unpack_vic
        lda #0
        sta dim
        sta irx
        sta colp
        sta nstep
        sta shk
        sta skyfl
        sta flash22
        sta noshift
        sta shiftcd
        sta pinv2
        sta gmode
        sta mu_fade
        sta bo_ph
        sta bossact
        sta arena
        sta nsh
        sta ready
        sta evtp
        sta mspf
        sta kills
        sta gdy
        sta gdx
        sta pend
        ldx #NOB-1
-       sta ob_t,x
        dex
        bpl -
        ldx #NBU-1
-       sta bu_t,x
        dex
        bpl -
        lda #1
        sta mspi
        lda lc_ev
        sta evp
        lda lc_ev+1
        sta evp+1
        lda #$1b
        sta d011n
        sta d011v
        lda lc_mc1
        sta vb25
        lda lc_mc2
        sta vb26
        jsr gen_init
        jsr scroll_init
        jsr mux_init
        jsr player_reset
        jsr hud_text
        jsr lv_init
        jsr waitvb
        lda #$ff
        sta $d015
        lda #0
        sta $d021
        lda #$1b
        sta $d011
        jsr irq_game
        lda lc_song
        ldy lc_songb
        jsr music_start
        cli
        jsr mux_sort
        jsr band_regs
        jsr mux_build
        ; ---- main loop
game_loop
-       lda ready
        bne -
        .if DEBUG
        inc $03fc
        lda $03fd               ; test: boss at once
        beq +
        lda #0
        sta $03fd
        jsr lv_boss
        lda #1
        sta cheat
+
        .endif
        jsr shots_erase
        lda colp
        beq +
        jsr colour_shift
        jmp ++
+       lda arena
        bne +
        lda stopcol
        bne +
        jsr shift_work
+       jsr wave_step
        jsr shots_draw
        lda arena
        bne +
        jsr parallax
        jsr strip_work
+
        ; ---- next frame
        jsr bands_move
        jsr read_joy
        jsr player
        lda gdx
        clc
        adc nstep
        sta gdx
        ; ---- The scrolling must never wait. If there is not enough time left in
        ;      this frame, the sprite work is spread over two frames.
        jsr band_regs
        lda arena
        beq +
        lda bo_d11              ; vertical position of the boss: belongs to the same
        sta d011n               ;  frame as the registers of the bands
+       lda pend
        bne _build              ; objects are done, the list is not
        lda #LATE1
        jsr is_late
        bcs _pause
        jsr shots_move
        lda #0
        sta late
        jsr objects
        lda #0
        sta gdx
        sta gdy
        jsr bullets
        jsr mux_sort
        jsr nova_run
        inc pend
        lda #LATE2
        jsr is_late
        bcs _pause
_build  jsr shake
        jsr mux_build
        lda #0
        sta pend
        beq _rest
_pause  .if DEBUG
        inc $03fb
        .endif
        lda #2
        sta ready
_rest
        .if DEBUG
        ldy $03fa
        lda frame
        sta $af10,y
        lda $d012
        sta $af50,y
        lda $d011
        and #$80
        ora ready
        sta $ae90,y
        iny
        tya
        and #63
        sta $03fa
        .endif
        lda arena
        beq +
        jsr arena_work          ; draws into the hidden screen: not urgent
+       jsr lv_frame
        jsr hud
        jsr cheat_keys
        lda gmode
        bne +
        jmp game_loop
+       rts

; C = 1: the raster beam is below line A already (the frame ends at line 251)
;        minus 5 lines per active object
is_late sta t0
        lda nact
        cmp #28
        bcc +
        lda #28
+       sta t1
        asl
        asl
        adc t1
        sta t1
        lda t0
        sec
        sbc t1
        sta t0
        lda $d011
        bmi _no
        lda $d012
        cmp #248
        bcs _no
        cmp t0
        rts
_no     clc
        rts
shake   lda d011n
        and #$f8
        ora #3
        ldx arena
        beq +
        lda d011n
+       ldx shk
        beq _s
        dec shk
        ldx arena
        bne _s
        sta t0
        lda shk
        lsr
        and #3
        tax
        lda t0
        and #$f8
        ora _t,x
_s      sta d011n
        rts
_t      .byte 3,4,3,2

; ---------------------------------------------------- event list of the level
; entries: column low, high, code, argument
events  ; genc >= entry ?
        ldy #0
        lda genc
        sec
        sbc (evp),y
        iny
        lda genc+1
        sbc (evp),y
        bcc _r
        iny
        lda (evp),y
        cmp #$ff
        beq _r
        pha
        iny
        lda (evp),y
        sta t6
        lda evp
        clc
        adc #4
        sta evp
        bcc +
        inc evp+1
+       pla
        cmp #32
        bcs _cmd
        pha
        lda #<344
        sta t4
        lda #>344
        sta t5
        pla
        jmp spawn_at
_cmd    and #$1f
        asl
        tax
        lda _tab,x
        sta _j+1
        lda _tab+1,x
        sta _j+2
        lda t6
_j      jmp $ffff
_r      rts
_tab    .word ev_speed,ev_call,ev_done
ev_speed                        ; speed of the main band / 16
        pha
        lsr
        lsr
        lsr
        lsr
        sta mspi
        pla
        asl
        asl
        asl
        asl
        sta mspf
        rts
ev_call jmp lv_boss             ; A = argument: hook of the level
ev_done lda #2
        sta gmode
        rts

cheat_keys
        lda cheat
        beq _r
        lda #$ef                ; N: next level
        sta $dc00
        lda $dc01
        ldx #$ff
        stx $dc00
        and #$80
        bne +
        lda nkey
        bne _r
        lda #1
        sta nkey
        lda #3
        sta gmode
        rts
+       lda #0
        sta nkey
_r      rts
vicsrc  .word 0
nkey    .byte 0
evtp    .byte 0
late    .byte 0
pend    .byte 0
LATE1   = 218
LATE2   = 232
curlev  .byte 1

        .include "front.asm"
        .include "../build/tables.inc"
        .cerror * > LEVEL, "engine too big: ", *
