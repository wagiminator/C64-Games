; =====================================================================
;  Boss arena: the landscape is wiped away, a huge character object is
;  drawn into the hidden screen and moves smoothly in all directions
; =====================================================================
; BOSSDEF: width, height (with a blank ring of 2), map pointer, number of
; characters, pointers: characters light / shadow, attributes light / shadow,
; path, sky colours (50 rows), row colour light / shadow, d022/d023 x2, hp (word),
; shifts for the energy bar, start y
bd_w    = BOSSDEF+0
bd_h    = BOSSDEF+1
bd_map  = BOSSDEF+2
bd_n    = BOSSDEF+4
bd_cl   = BOSSDEF+5
bd_cs   = BOSSDEF+7
bd_al   = BOSSDEF+9
bd_as   = BOSSDEF+11
bd_path = BOSSDEF+13
bd_sky  = BOSSDEF+15
bd_col  = BOSSDEF+17            ; $d800 colour light, shadow
bd_22   = BOSSDEF+19            ; light, shadow
bd_23   = BOSSDEF+21
bd_hp   = BOSSDEF+23
bd_sh   = BOSSDEF+25
bd_y    = BOSSDEF+26

        .virtual BUFX+$700      ; (free part of the strip buffer)
bo_xf   .byte ?                 ; position: 8.8 + high byte
bo_x    .byte ?
bo_xh   .byte ?
bo_yf   .byte ?
bo_y    .byte ?
bo_vxf  .byte ?
bo_vxi  .byte ?
bo_vyf  .byte ?
bo_vyi  .byte ?
bo_fx   .byte ?                 ; cell shown in the front buffer
bo_fy   .byte ?
bo_bx   .byte ?                 ; cell drawn (or being drawn) in the back buffer
bo_by   .byte ?
bo_row  .byte ?                 ; next row to draw ($ff: finished)
bo_pt   .byte ?                 ; path timer
bo_pp   .word ?
bo_ph   .byte ?                 ; phase of the fight
bo_tm   .byte ?
bo_ri   .byte ?
bo_px   .byte ?                 ; last pixel position (for attached objects)
bo_py   .byte ?
bo_fl   .byte ?                 ; hit flash
bo_hold .byte ?                 ; the old buffer is still on the screen
bo_late .byte ?
bo_d11  .byte ?                 ; $d011 for the current position
        .endv

; ---- called by the level when its map has ended
boss_start
        lda #0
        sta bo_ph
        sta bo_ri
        lda #1
        sta stopcol
        lda #100
        sta bo_tm
        lda lc_song1
        ldy lc_song1+1
        cmp lc_song             ; (the finale keeps its tune)
        beq +
        jsr music_start
        lda #SFX_WARN
        jmp sfx_start
+       rts

; ---- main frame routine of the fight, called by lv_frame
boss_frame
        ldx bo_ph
        lda _tl,x
        sta _j+1
        lda _th,x
        sta _j+2
_j      jmp $ffff
_tl     .byte <ph_wipe,<ph_chars,<ph_enter,<ph_fight,<ph_die,<ph_over
_th     .byte >ph_wipe,>ph_chars,>ph_enter,>ph_fight,>ph_die,>ph_over

; phase 0: two rows per frame become part of the arena (from both edges)
ph_wipe lda bo_tm
        cmp #60
        beq +
        dec bo_tm
        rts
+       jsr shots_erase         ; (they hold characters of the landscape)
        lda bo_ri
        jsr _row
        lda #24
        sec
        sbc bo_ri
        jsr _row
        lda #1
        sta zdirty
        inc bo_ri
        lda bo_ri
        cmp #13
        bne +
        lda #0
        sta bo_ri
        inc bo_ph
        lda #$1b
        sta bo_d11
        lda #0
        sta bo_hold
        lda #1                  ; from now on: 4 way arena
        sta arena
+       rts
_row    tay
        lda rowl,y
        sta _a+1
        sta _b+1
        lda rowh,y
        sta _a+2
        ora #4
        sta _b+2
        lda lc_mb
        sta rband,y
        lda #0
        sta rowt,y
        ldx #39
_a      sta $ffff,x
_b      sta $ffff,x
        dex
        bpl _a
        ; sky and colour of the arena go into the level tables
        lda bd_sky
        sta p0
        lda bd_sky+1
        sta p0+1
        lda (p0),y
        sta lc_sky,y
        lda bd_col
        sta lc_rowc,y
        lda bd_col+1
        sta lc_rowc+25,y
        lda #0
        sta lc_bgb,y
        sty t7
        tya
        clc
        adc #25
        tay
        lda (p0),y
        ldy t7
        sta lc_sky+25,y
        lda rdim,y
        tax
        lda bd_col,x
        jmp fillrow

; phase 1: characters of the boss into both charsets, 2 per world and frame
ph_chars
        ldy #0
        sty lc_mr0
        ldy #24
        sty lc_mr1
        ldx #0
        ldy lc_mb
        lda bd_22
        sta lb_22,y
        lda bd_22+1
        sta lb_22+5,y
        lda bd_23
        sta lb_23,y
        lda bd_23+1
        sta lb_23+5,y
        lda #4
        sta t7
_l      lda bo_ri
        cmp bd_n
        beq _done
        ; attributes
        tay
        clc
        adc #C_TER
        tax
        lda bd_al
        sta p0
        lda bd_al+1
        sta p0+1
        lda (p0),y
        sta attrl,x
        lda bd_as
        sta p0
        lda bd_as+1
        sta p0+1
        lda (p0),y
        sta attrs,x
        ; character: source + 8n, target charset + 8(n+48)
        lda #0
        sta t1
        tya
        asl
        rol t1
        asl
        rol t1
        asl
        rol t1
        sta t0
        clc
        adc bd_cl
        sta p0
        lda t1
        adc bd_cl+1
        sta p0+1
        lda t0
        clc
        adc bd_cs
        sta p1
        lda t1
        adc bd_cs+1
        sta p1+1
        lda t0
        clc
        adc #<(CHL+C_TER*8)
        sta p2
        sta sp
        lda t1
        adc #>(CHL+C_TER*8)
        sta p2+1
        adc #8
        sta sp+1
        ldy #7
-       lda (p0),y
        sta (p2),y
        lda (p1),y
        sta (sp),y
        dey
        bpl -
        inc bo_ri
        dec t7
        bne _l
        rts
_done   ; ---- enter from the right
        lda #<330
        sta bo_x
        sta bo_px
        lda #>330
        sta bo_xh
        lda bd_y
        sta bo_y
        sta bo_py
        lda #0
        sta bo_xf
        sta bo_yf
        sta bo_fl
        sta bo_vyi
        sta bo_vyf
        lda #$ff                ; -1 pixel per frame
        sta bo_vxi
        lda #0
        sta bo_vxf
        lda #$ff
        sta bo_fx               ; nothing drawn
        sta bo_bx
        sta bo_row
        lda bd_hp
        sta bosshp
        lda bd_hp+1
        sta bosshp+1
        lda bd_sh
        sta bossmaxs
        lda #1
        sta bossact
        jsr hud_boss
        inc bo_ph
        lda #$ff
        jmp lv_boss             ; level hook: creates the parts

; phase 2: until the boss is completely visible
ph_enter
        lda bo_xh
        bne _go
        lda bo_x
        cmp bd_ex
        bcs _go
        inc bo_ph
        lda bd_path
        sta bo_pp
        lda bd_path+1
        sta bo_pp+1
        lda #1
        sta bo_pt
_go     jsr boss_move
        jmp lv_bossf
bd_ex   = BOSSDEF+27            ; x where the entry ends

; phase 3: fight; path = list of (frames, vx, vy), 0 = start again
ph_fight
        dec bo_pt
        bne _mv
        lda bo_pp
        sta p0
        lda bo_pp+1
        sta p0+1
        ldy #0
        lda (p0),y
        bne +
        lda bd_path
        sta bo_pp
        sta p0
        lda bd_path+1
        sta bo_pp+1
        sta p0+1
        lda (p0),y
+       sta bo_pt
        iny
        lda (p0),y
        pha
        iny
        lda (p0),y
        jsr vconv
        sta bo_vyi
        lda t0
        sta bo_vyf
        pla
        jsr vconv
        sta bo_vxi
        lda t0
        sta bo_vxf
        lda bo_pp
        clc
        adc #3
        sta bo_pp
        bcc _mv
        inc bo_pp+1
_mv     jsr boss_move
        jmp lv_bossf

; phase 4: the boss breaks up
ph_die  lda #0
        sta bo_vxi
        sta bo_vxf
        sta bo_vyi
        lda #$30                ; sinks slowly
        sta bo_vyf
        lda bo_tm
        and #3
        bne +
        jsr boss_move
+       ; random holes in the characters
        ldy #20
-       jsr random
        sta p0
        and #7
        ora #$e0
        cmp #$e1
        bcs +
        ora #1
+       ldx dim
        beq +
        ora #8
+       sta p0+1
        sty t7
        jsr random
        and rnd+1
        ldy #0
        and (p0),y
        sta (p0),y
        ldy t7
        dey
        bne -
        lda bo_tm
        and #7
        bne +
        ; explosions all over it
        jsr random
        and #127
        clc
        adc bo_x
        sta t4
        lda bo_xh
        adc #0
        sta t5
        jsr random
        and #63
        adc bo_y
        adc #20
        sta t6
        lda #T_EXB
        jsr spawn_at
        lda #SFX_BIG
        jsr sfx_start
        lda #12
        sta shk
        jsr random
        and #1
        beq +
        lda #$81
        sta skyfl
        bne ++
+       lda #0
        sta skyfl
+       dec bo_tm
        bne +
        inc bo_ph
        lda #90
        sta bo_tm
        lda #0
        sta skyfl
        ldy #24                 ; empty screen
-       sty t6
        lda rowl,y
        sta p0
        lda rowh,y
        sta p0+1
        ora #4
        sta p1+1
        lda p0
        sta p1
        lda #0
        ldy #39
-       sta (p0),y
        sta (p1),y
        dey
        bpl -
        ldy t6
        dey
        bpl --
        lda #40
        sta novat
        lda #SFX_NOVA
        jsr sfx_start
+       rts
ph_over dec bo_tm
        bne +
        lda #2
        sta gmode
+       rts

; ---------------------------------------------------- damage A to the boss
boss_damage
        sta t1
        lda bo_ph
        cmp #3
        bne _r
        lda bosshp
        sec
        sbc t1
        sta bosshp
        bcs +
        dec bosshp+1
        bmi _dead
+       ora bosshp+1
        beq _dead
        lda #3
        sta bo_fl
        lda #9
        ora hudd
        sta hudd
        lda #SFX_HIT
        jmp sfx_start
_r      rts
_dead   lda #0
        sta bosshp
        sta bosshp+1
        lda #9
        ora hudd
        sta hudd
        lda #4
        sta bo_ph
        lda #180
        sta bo_tm
        sta pinv
        stx _x+1
        ldx #NBU-1
        lda #0
-       sta bu_t,x
        dex
        bpl -
        ldx #NOB-1              ; its parts explode, too
-       lda ob_t,x
        beq +
        lda ob_fl,x
        and #F_PICK
        bne +
        stx t7
        lda #1
        jsr ob_boom
        ldx t7
+       dex
        bpl -
        lda #$50
        jsr add_score
        lda #$50
        jsr add_score
_x      ldx #0
        rts

; ---------------------------------------------------- movement and drawing
; The position moves by the velocity. The cell that will be needed next is
; drawn into the hidden screen in advance; without it the boss waits.
boss_move
        lda bo_fl               ; hit flash
        beq +
        dec bo_fl
        lda #1
+       sta flash22
        ; new position in t0-t4
        lda bo_xf
        clc
        adc bo_vxf
        sta t0
        lda bo_x
        adc bo_vxi
        sta t1
        lda bo_vxi
        and #$80
        beq +
        lda #$ff
+       adc bo_xh
        sta t2
        lda bo_yf
        clc
        adc bo_vyf
        sta t3
        lda bo_y
        adc bo_vyi
        sta t4
        jsr cell                ; -> Y = column (signed), A = row
        cpy bo_fx
        bne _new
        cmp bo_fy
        beq _ok
_new    ; another cell: is it finished in the back buffer?
        cpy bo_bx
        bne _wait
        cmp bo_by
        bne _wait
        ldx bo_row
        bpl _wait2
        ; flip
        sty bo_fx
        sta bo_fy
        lda front
        eor #4
        sta front
        lda #1                  ; the screen changes at the end of the next frame:
        sta bo_hold             ;  do not draw into the old one before that
_ok     lda t0
        sta bo_xf
        lda t1
        sta bo_x
        lda t2
        sta bo_xh
        lda t3
        sta bo_yf
        lda t4
        sta bo_y
        lda t1
        and #7
        sta xfine
        lda t4
        and #7
        ora #$18
        sta bo_d11              ; (goes to d011n together with xfine and front)
        jmp _look
_wait   sty bo_bx               ; draw exactly this cell now
        sta bo_by
        lda #0
        sta bo_row
_wait2  inc bo_late             ; (for tests)
        inc bo_pt               ; the path waits, too: it always stays the same
        jmp _att
_look   ; ---- look ahead: first cell change within the next 7 steps
        lda bo_row
        bpl _att                ; (still drawing)
        lda #7
        sta t7
_lk     lda t0
        clc
        adc bo_vxf
        sta t0
        lda t1
        adc bo_vxi
        sta t1
        lda bo_vxi
        and #$80
        beq +
        lda #$ff
+       adc t2
        sta t2
        lda t3
        clc
        adc bo_vyf
        sta t3
        lda t4
        adc bo_vyi
        sta t4
        jsr cell
        cpy bo_fx
        bne _need
        cmp bo_fy
        bne _need
        dec t7
        bne _lk
        beq _att
_need   cpy bo_bx
        bne +
        cmp bo_by
        beq _att
+       sty bo_bx
        sta bo_by
        lda #0
        sta bo_row
_att    ; ---- movement for attached objects
        lda bo_px
        sec
        sbc bo_x
        sta nstep
        lda bo_x
        sta bo_px
        lda bo_y
        sec
        sbc bo_py
        clc
        adc gdy
        sta gdy
        lda bo_y
        sta bo_py
        rts
; cell of position t1/t2 (x), t4 (y); keeps t0-t4
cell    lda t2
        lsr
        sta t5
        lda t1
        ror
        lsr t5
        ror
        lsr t5
        ror
        tay
        lda t4
        lsr
        lsr
        lsr
        rts

; ---- draw a part of the boss into the back buffer
AROWS   = 7                     ; rows per frame
arena_work
        lda bo_ph
        cmp #2
        bcc _r0
        lda bo_hold
        beq +
        dec bo_hold
        rts
+       ldx bo_row
        bpl +
_r0     rts
+       lda #AROWS
        sta t7
_l      ldx bo_row
        ; source row
        txa
        asl
        tay
        lda bd_rows
        sta p0
        lda bd_rows+1
        sta p0+1
        lda (p0),y
        sta _s+1
        sta _s2+1
        iny
        lda (p0),y
        sta _s+2
        sta _s2+2
        ; target row = by + row - 2
        txa
        clc
        adc bo_by
        sec
        sbc #2
        tay
        cpy bd_clip
        bcs _nx                 ; (also above the screen)
        lda rowl,y
        sta _d+1
        sta _d2+1
        lda front
        eor #4
        clc
        adc rowh,y
        sta _d+2
        sta _d2+2
        ; columns: screen x = bx - 2 + i, clipped to 0..39
        lda bo_bx
        sec
        sbc #2
        bcs +                   ; (bx is never negative)
        lda #0
+       cmp #40
        bcs _nx
        sta t0
        ; target pointer += t0
        clc
        adc _d+1
        sta _d+1
        sta _d2+1
        bcc +
        inc _d+2
        inc _d2+2
+       lda #39
        sec
        sbc t0
        cmp bd_w
        bcc +
        ldx bd_w
        dex
        txa
+       tax
        lsr
        bcs _odd
        jmp _d0
_odd
_s      lda $ffff,x
_d      sta $ffff,x
        dex
        bmi _nx
_d0
_s2     lda $ffff,x
_d2     sta $ffff,x
        dex
        bpl _s
_nx     inc bo_row
        lda bo_row
        cmp bd_h
        bcs +
        dec t7
        beq ++
        jmp _l
+       lda #$ff                ; finished
        sta bo_row
+       rts
bd_rows = BOSSDEF+28            ; pointer to the row pointers
bd_clip = BOSSDEF+30            ; first row that is not drawn

hud_boss ldx #18                ; "BOSS" instead of "SHIPS"
        ldy #0
-       lda hudb,y
        jsr hud_chr
        iny
        cpy #6
        bne -
        lda #9
        ora hudd
        sta hudd
        rts
