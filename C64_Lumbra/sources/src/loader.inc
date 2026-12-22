; =====================================================================
;  LUMBRA - resident loader interface ($0400-$07ff, always in memory)
; =====================================================================
LDBASE   = $0400
LDTAB    = $0400        ; 32 x track, 32 x sector (patched by the disk builder)
ldfile   = $0440        ; X = file number; loads to its own address, IRQs stay on
ldfile_to= $0443        ; the same, but to address A (high byte)
decrunch = $0446        ; decrunches the block that was just loaded
showpic  = $0449        ; picture block at $4000 -> VIC, screen on
picoff   = $044c        ; screen off
picon    = $044f        ; bit 7: display is on while loading (badline gate)
