; ---- loading picture, streamed to its places by the loader:
;      bitmap $e000, screen $c000 (background colour at $c3e8), colours $d800
showpic lda $c3e8
        sta $d021
        lda $dd00               ; VIC bank 3
        and #$fc
        sta $dd00
        lda #$08                ; screen $c000, bitmap $e000
        sta $d018
        lda #$18                ; multicolour
        sta $d016
        lda #$3b                ; bitmap mode, display on
        sta $d011
        lda #$80
        sta picon
        rts

; ---- before the game starts: screen off, normal text mode
picoff  lda #$0b
        sta $d011
        lda #$08
        sta $d016
        rts
