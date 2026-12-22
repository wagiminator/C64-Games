; =====================================================================
;  Flow of the game: title, story pictures while loading, levels, ending
; =====================================================================
FL_VIC  = 2             ; files on the disk
FL_MAIN = 9
FL_PIC  = 16
FL_END  = 22
PICBUF  = LEVEL
PTEXT   = PICBUF+10001  ; text of a picture file: 2 pages of 200 characters
PSONG   = $8100         ; tune of a picture file
STXT    = $0200         ; the text while the level is loading
TROW    = SCRA+800      ; text rows below the picture

        .weak
TESTLEV = 0
        .endweak
flow
        .if TESTLEV > 0
        lda #TESTLEV
        sta curlev
        jsr new_game
        jsr load_level
        jsr picoff
        jsr play_level
        jmp flow
        .endif
        lda #0
        sta txon
        tax
-       sta SPRC,x
        sta SPRC+$100,x
        inx
        bne -
        jsr font_vic
        jsr pic_irq
        jmp title2              ; (the boot loader shows the picture already)
; ---------------------------------------------------- title
title   jsr screen_off
        ldx #0
        jsr ldfile
        jsr decrunch
        jsr showpic
        jsr pic_irq
title2  lda #<PSONG
        ldy #>PSONG
        jsr music_start
        lda #1
        sta curlev
        lda #0
        sta ttim
        sta tpage
        sta chidx
        sta cheat
        lda #$80
        sta brd                 ; border text on
_l      jsr wait_frame
        lda ttim
        bne +
        lda tpage               ; next page of text
        jsr brd_page
        inc tpage
        lda tpage
        cmp #NTPG
        bcc +
        lda #0
        sta tpage
+       inc ttim
        lda ttim
        cmp #200
        bcc +
        lda #0
        sta ttim
+       jsr cheat_input
        jsr read_joy
        lda joy
        and #16
        beq _l
        lda joyo
        and #16
        bne _l
        jsr new_game
        lda #SFX_SHIFT
        jsr sfx_start
; ---------------------------------------------------- levels
_level  jsr story
_again  jsr play_level
        lda #0
        sta $d01a
        sta $d015
        lda gmode
        cmp #1
        beq _over
        lda lives               ; every world gives a ship
        cmp #9
        bcs +
        inc lives
+       inc curlev
        lda curlev
        cmp #7
        bcc _level
        jmp ending
_over   ; ---- game over: ten seconds to go on
        jsr game_over
        bcs _quit
        lda #4
        sta lives
        lda #0
        sta score
        sta score+1
        sta score+2
        jmp _level
_quit   jsr new_high
        jmp title

new_game
        lda #4
        sta lives
        lda #MAXEN
        sta energy
        lda #0
        sta score
        sta score+1
        sta score+2
        sta nova
        sta wlev
        sta wlev+1
        sta carry_n
        rts

new_high
        lda score
        cmp high
        lda score+1
        sbc high+1
        lda score+2
        sbc high+2
        bcc +
        lda score
        sta high
        lda score+1
        sta high+1
        lda score+2
        sta high+2
+       rts

screen_off
        lda #0
        sta brd
        sta txon
        sta $d015
        jmp picoff

wait_frame
        lda frame
-       cmp frame
        beq -
        rts

; ---- story picture of the level curlev, loads the level meanwhile
story
        jsr screen_off
        jsr font_vic
        lda #<story_song
        ldy #>story_song
        jsr music_start
        jsr pic_irq
        lda curlev
        clc
        adc #FL_PIC-1
        tax
        jsr show_story
        jsr load_level
story_ready
        lda #$80
        sta brd
        lda #NTPG               ; "PRESS FIRE"
        jsr brd_page
-       jsr wait_frame
        jsr read_joy
        lda joy
        and #16
        beq -
        lda joyo
        and #16
        bne -
        jsr screen_off
        jmp music_stop

; ---- picture file X: picture, text (typed by the interrupt)
show_story
        jsr ldfile
        jsr decrunch
        ldx #0
-       lda PTEXT,x
        sta STXT,x
        lda PTEXT+144,x
        sta STXT+144,x
        inx
        bne -
        jsr showpic
        jsr clr_text
        ldx #199
        lda #1
-       sta COLRAM+800,x
        dex
        cpx #$ff
        bne -
        lda #0
        sta tx_pos
        sta tx_page
        sta tx_wait
        lda #1
        sta txon
        jmp pic_irq

clr_text
        ldx #0
        txa
-       sta TROW,x
        inx
        cpx #200
        bne -
        rts

; ---- font for the text rows: RAM below the colour RAM ($d800)
font_vic
        sei
        lda #$34
        sta $01
        ldx #0
-       lda font,x
        sta $d800,x
        lda font+$100,x
        sta $d900,x
        lda font+$180,x
        sta $d980,x
        inx
        bne -
        lda #$35
        sta $01
        cli
        rts

; ---------------------------------------------------- interrupts of the picture screens
pic_irq sei
        lda #1
        jsr hud_layout
        lda #0
        sta d011v
        lda #<irqp1
        sta irqv+1
        lda #>irqp1
        sta irqv+2
        lda #30
        sta $d012
        lda $d011
        and #$7f
        sta $d011
        lda #1
        sta $d01a
        lda #$ff
        sta $d019
        cli
        rts
; line 30: bitmap, music, text output
irqp1   sta za
        stx zx
        sty zy
        lda #$ff
        sta $d019
        lda picon
        bpl +
        lda #$3b
        sta $d011
        lda #$08
        sta $d018
        lda #$18
        sta $d016
+       lda #209
        sta $d012
        lda #<irqp2
        sta irqv+1
        lda #>irqp2
        sta irqv+2
        inc frame
        lda za
        pha
        lda zx
        pha
        lda zy
        pha
        cli
        jsr music_play
        jsr sfx_play
        jsr type_text
        pla
        tay
        pla
        tax
        pla
        rti
; line 209: text rows
irqp2   sta za
        stx zx
        sty zy
        lda txon
        beq +
        lda picon
        bpl +
-       lda $d012
        cmp #210
        bcc -
        lda #$7b                ; invalid mode = black line
        sta $d011
        lda #$06
        sta $d018
        lda #$08
        sta $d016
        ldx #$1b
        lda #210
-       cmp $d012
        beq -
        stx $d011
+       lda #247
        sta $d012
        lda #<irqp3
        sta irqv+1
        lda #>irqp3
        sta irqv+2
        jmp irqpx
; line 247: text in the border
irqp3   sta za
        stx zx
        sty zy
        lda brd
        bmi +
        jmp _no
+
-       lda $d012
        cmp #248
        bcc -
        lda $d011
        and #$77
        sta $d011
        ldy #254
        .for i := 0, i < 8, i += 1
        #hudspr i
        .next
        lda hud10
        sta $d010
        lda #0
        sta $d01c
        lda #$ff
        sta $d015
-       lda $d012
        cmp #252
        bcc -
        lda $d011
        and #$7f
        ora #8
        sta $d011
_no     lda #30
        sta $d012
        lda #<irqp1
        sta irqv+1
        lda #>irqp1
        sta irqv+2
irqpx   lda #$ff
        sta $d019
        lda za
        ldx zx
        ldy zy
        rti

; ---- one character of the story every second frame
type_text
        lda txon
        beq _r
        lda tx_wait
        beq +
        dec tx_wait
        bne _r
        jmp clr_text            ; (after the pause: next page)
+       lda frame
        and #1
        beq _r
_next   ldx tx_pos
        cpx #200
        beq _end
        lda tx_page
        bne _p2
        lda STXT,x
        jmp _put
_p2     lda STXT+200,x
_put    sta TROW,x
        inc tx_pos
        cmp #0
        beq +                   ; (blanks are typed faster)
        lda sfx_act
        bne _r
        lda #SFX_TYPE
        jmp sfx_start
+       lda tx_pos
        and #7
        bne _next
_r      rts
_end    lda tx_page
        bne _r
        inc tx_page
        lda #0
        sta tx_pos
        lda #200
        sta tx_wait
        rts

; ---- 2 lines of 24 characters into the border sprites (page A)
brd_page
        sta _pg+1
        lda #0
        sta p2+1
_pg     lda #0
        asl
        asl
        asl
        rol p2+1
        asl
        rol p2+1
        sta p2                  ; *16
        sta t6
        lda p2+1
        sta t7
        asl p2
        rol p2+1                ; *32
        lda p2
        clc
        adc t6
        sta p2
        lda p2+1
        adc t7
        sta p2+1
        lda p2
        clc
        adc #<pages
        sta p2
        lda p2+1
        adc #>pages
        sta p2+1
        ldy #0
        ldx #0
-       lda (p2),y
        jsr hud_chr
        iny
        cpy #48
        bne -
        lda _pg+1
        cmp #1                  ; page 1: high score
        bne +
        ldx #24+16
        lda high+2
        jsr bcd2
        lda high+1
        jsr bcd2
        lda high
        jmp bcd2
+       rts

; ---- cheat on the title screen: MANFRED, then 1-6 = level
cheat_input
        lda cheat
        bne _num
        ldx chidx
        lda ch_row,x
        sta $dc00
        lda $dc01
        ldy #$ff
        sty $dc00
        and ch_bit,x
        bne _r
        inc chidx
        lda chidx
        cmp #7
        bcc _r
        lda #1
        sta cheat
        lda #SFX_CHEAT
        jsr sfx_start
        lda #NTPG+1
        jsr brd_page
        lda #1
        sta ttim
_r      rts
_num    ldx #5
-       lda nu_row,x
        sta $dc00
        lda $dc01
        and nu_bit,x
        beq _hit
        dex
        bpl -
        lda #$ff
        sta $dc00
        rts
_hit    lda #$ff
        sta $dc00
        inx
        cpx curlev
        beq _r
        stx curlev
        lda #SFX_BLIP
        jsr sfx_start
        lda #NTPG+1
        jsr brd_page
        ldx #24+22
        lda curlev
        clc
        adc #16
        jsr hud_chr
        lda #1
        sta ttim
        rts
ch_row  .byte $ef,$fd,$ef,$fb,$fb,$fd,$fb       ; M A N F R E D
ch_bit  .byte $10,$04,$80,$20,$02,$40,$04
nu_row  .byte $7f,$7f,$fd,$fd,$fb,$fb           ; 1 2 3 4 5 6
nu_bit  .byte $01,$08,$01,$08,$01,$08

; ---------------------------------------------------- game over: C = 0 continue
game_over
        jsr screen_off
        lda #<over_song
        ldy #>over_song
        jsr music_start
        jsr new_high
        jsr pic_irq
        lda #0
        sta $d021
        lda #$0b
        sta $d011
        lda #NTPG+2
        jsr brd_page
        lda #$80
        sta brd
        lda #9
        sta ttim
_l      ldx #24+18
        lda ttim
        clc
        adc #16
        jsr hud_chr
        ldx #60
        stx tpage
-       jsr wait_frame
        jsr read_joy
        lda joy
        and #16
        beq +
        lda joyo
        and #16
        beq _yes
+       dec tpage
        bne -
        dec ttim
        bpl _l
        sec
        rts
_yes    clc
        rts

; ---------------------------------------------------- ending
ending  ; ---- the sun rises: a level of its own
        lda #7
        sta curlev
        jsr story_off
        jsr load_level
        lda cheat
        pha
        lda #1
        sta cheat
        jsr play_level
        pla
        sta cheat
        lda #0
        sta $d01a
        sta $d015
        jsr new_high
        ; ---- last picture
        jsr screen_off
        jsr font_vic
        ldx #FL_END
        jsr show_story
        lda #<PSONG
        ldy #>PSONG
        jsr music_start
        lda #0
        sta ttim
        ldx #250
-       jsr wait_frame
        dex
        bne -
        lda #NTPG+3
        jsr brd_page
        lda #$80
        sta brd
-       jsr wait_frame
        jsr read_joy
        lda joy
        and #16
        beq -
        jmp title
story_off
        jsr screen_off
        lda #<story_song
        ldy #>story_song
        jsr music_start
        jmp pic_irq

high    .byte $00,$05,$00
ttim    .byte 0
tpage   .byte 0
chidx   .byte 0
brd     .byte 0                 ; bit 7: text in the border
txon    .byte 0
tx_pos  .byte 0
tx_page .byte 0
tx_wait .byte 0
        .enc "scr"
NTPG    = 6
pages
        .text " WAGIMINATOR.GITHUB.IO  "
        .text "  PRESS FIRE TO START   "
        .text "       TWO WORLDS       "
        .text "  HIGH SCORE            "
        .text "FIRE  CHANGES THE WORLD "
        .text "WHAT KILLS YOU THERE ..."
        .text "... DOES NOT EXIST HERE "
        .text " SO CHANGE. AND CHANGE. "
        .text "    HOLD FIRE  NOVA     "
        .text " WHEN ITS POWER IS FULL "
        .text "  CODE MUSIC GRAPHICS   "
        .text " MADE FOR THE C64  2026 "
        .text "                        "
        .text "       PRESS FIRE       "
        .text " MANFRED FLIES WITH YOU "
        .text " KEYS 1-6    LEVEL    1 "
        .text "       GAME OVER        "
        .text " CONTINUE  FIRE   9     "
        .text "    LIGHT AND SHADOW    "
        .text "  ARE ONE.  THANK YOU!  "
        .enc "none"
