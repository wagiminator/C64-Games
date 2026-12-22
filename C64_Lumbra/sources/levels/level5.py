# 5 READY.: inside the computer. Text and code are the landscape
from lvl import *
from font import FONT
def build():
    L = Level(5, 'READY.'); base(L); rnd = random.Random(55)
    L.d22, L.d23 = (14, 11), (3, 13); L.terc = (1, 5)
    L.mr = (2, 21); L.par = (.5, .25); L.ymin, L.ymax = 60, 212; L.mc1 = (0, 0); L.mc2 = (1, 1); L.shotc = (7, 7); L.shipc = (14, 10); L.ghost = (14, 11); L.bul = (7, 10)
    L.sky = ([0]*2+[6]*20+[0]*3, [0]*25)
    g8 = lambda ch: bytes(FONT[(ord(ch)-32)*8:(ord(ch)-32)*8+8])
    inv = lambda b: bytes(255-x for x in b)
    HEX = '0123456789ABCDEF'
    def T(ch):          # letter / hex digit
        if ch == ' ': return 0
        if ch == '#': return L.tile(bytes([255]*8), bytes([255, 129, 189, 165, 165, 189, 129, 255]), 0x81, 0x85)
        if ch == '$': return L.tile(bytes([255, 129, 129, 129, 129, 129, 129, 255]), bytes([255]*8), 0x81, 0x85)
        if ch == '~': return L.tile(bytes([0xcc, 0xcc, 0x33, 0x33]*2), bytes(8), 0x81, 0x05)      # only light
        if ch == '^': return L.tile(bytes(8), bytes([0xcc, 0xcc, 0x33, 0x33]*2), 0x01, 0x85)      # only shadow
        return L.tile(g8(ch), g8(HEX[(ord(ch)*7) % 16]), 0x81, 0x85)
    def text(name, *lines):
        w = max(len(l) for l in lines); L.obj(name, [[T(ch) for ch in l.ljust(w)] for l in lines])
    BIG5 = {'R': ("###.", "#..#", "###.", "#.#.", "#..#"), 'E': ("####", "#...", "###.", "#...", "####"), 'A': (".##.", "#..#", "####", "#..#", "#..#"), 'D': ("###.", "#..#", "#..#", "#..#", "###."), 'Y': ("#..#", "#..#", ".##.", ".##.", ".##."),
            'L': ("#...", "#...", "#...", "#...", "####"), 'O': (".##.", "#..#", "#..#", "#..#", ".##."), '6': (".###", "#...", "###.", "#..#", ".##."), '4': ("#..#", "#..#", "####", "...#", "...#"), 'S': (".###", "#...", ".##.", "...#", "###."), 'N': ("#..#", "##.#", "#.##", "#..#", "#..#"), '.': ("....", "....", "....", ".##.", ".##.")}
    def big(name, word, ch='#'):
        text(name, *[' '.join(BIG5[c][r].replace('.', ' ').replace('#', ch) for c in word) for r in range(5)])
    text('head', '  **** LUMBRA 64 BASIC V2 ****  ', '                                ', ' 64K RAM SYSTEM  38911 BYTES FREE', '                                ', 'READY.')
    text('l10', '10 PRINT "HELLO SHADOW"', '20 GOTO 10'); text('l30', '30 FOR I=0 TO 255', '40 POKE 1024+I,I', '50 NEXT I')
    text('err', '?SYNTAX  ERROR', 'READY.'); text('load', 'LOAD "*",8,1', 'SEARCHING FOR *', 'LOADING'); text('irq', 'SEI: LDA #$7F', 'STA $DC0D', 'INC $D020', 'JMP $EA31'.replace('$', '$'))
    big('READY', 'READY.'); big('SOS', '64'); big('LOADN', 'LOAD', '$'); 
    text('gateA', *['~~']*8); text('gateB', *['^^']*8)
    # hires layers: PETSCII rain
    far = np.zeros((8, 64), bool); mid = np.zeros((24, 64), bool); mid2 = mid.copy()
    for c in range(8):
        b = g8('01'[c % 2]); 
        for y in range(8):
            for x in range(8): far[y, c*8+x] = b[y] >> (7-x) & 1
        for r in range(3):
            q = g8(rnd.choice('+-/<>*:.')) if rnd.random() < .7 else bytes(8); z = g8(HEX[rnd.randrange(16)])
            for y in range(8):
                for x in range(8): mid[r*8+y, c*8+x] = q[y] >> (7-x) & 1; mid2[r*8+y, c*8+x] = z[y] >> (7-x) & 1
    layers(L, (far, far), (mid, mid2))
    for r, k in ((9, 0), (10, 1), (11, 2), (12, 3)): L.bgb[r] = 0x80 | k*8
    L.rowc = ([1]*9+[4]+[3]*3+[1]*12, [5]*9+[3]+[6]*3+[5]*12)
    # strips: text ticker above and below (hires, 64 characters)
    def ticker(rows, spd, lines, cl, cs):
        g = np.array([[(L.tile(b'\0'+g8(ch)[:7], b'\0'+g8(ch)[:7], 0, 0) if ch != ' ' else 0) for ch in l.ljust(64)[:64]] for l in lines]); L.bands.append(dict(r=rows, spd=spd, g=g, d22=(14, 11), d23=(3, 13)))
        for i, r in enumerate(range(rows[0], rows[1]+1)): L.rowc[0][r] = cl[i]; L.rowc[1][r] = cs[i]
    ticker((0, 1), 1.0, ['PRESS PLAY ON TAPE ... OK ... SEARCHING ... FOUND LUMBRA ...    ', '0123456789 ABCDEF  0123456789 ABCDEF  01 10 11 00  01 10 11 00  '], (3, 6), (5, 11 & 7))
    ticker((22, 24), 1.5, ['A9 00 8D 20 D0 8D 21 D0 A2 00 BD 00 04 9D 00 D8 E8 D0 F7 4C 31  ', '   THE MACHINE DREAMS IN LIGHT AND SHADOW ... ZERO ... ONE ...   ', '20 E4 FF F0 FB C9 03 D0 F5 60 EA EA 78 A9 7F 8D 0D DC A9 1B 8D  '], (2, 7, 2), (5, 3, 5))
    L.typ('CURSOR', E.cursor(), (14, 13), 'VEL -1.8 0\nWAIT 40\nVEL 0 1.6\nWAIT 24\nVEL -1.8 0\nWAIT 40\nVEL 0 -1.6\nWAIT 24\nVEL -1.8 0\nWAIT 200\nEND', ticks=8, hp=1, score=2)
    L.typ('BUG', E.bug(), (13, 5), 'VEL -1.4 0\nSIN 4 1\nb:\nWAIT 50\nFIRE 4 1\nGOTO b', ticks=12, dim=1, hp=1, score=2)
    L.typ('QUEST', E.quest(), (7, 10), 'VEL -1 0\nSIN 2 3\nq:\nWAIT 60\nFIRE 0 1\nGOTO q', ticks=6, dim=0, hp=3, score=4)
    L.typ('FLOPPY', E.floppy(), (14, 12), 'VEL -2.6 0\nWAIT 50\nVEL 1 0.8\nWAIT 30\nFIRE 2 1\nVEL -2.6 -0.4\nWAIT 200\nEND', ticks=6, hp=3, score=5, fl=16)
    L.typ('STICK', E.stick(), (2, 8), 'VEL -1 0\ns:\nWAIT 50\nHOMEY 24\nFIRE 0 2\nWAIT 24\nVEL -1 0\nGOTO s', ticks=6, hp=4, score=5)
    L.typ('TAPE', E.tape(), (12, 15), 'VEL -1 0\nSIN 1 2\nt:\nWAIT 60\nFIRE 6 2\nGOTO t', siz=2, ticks=4, hp=10, score=12, die=1, fl=16)
    L.typ('MONIT', E.monitor(), (15, 12), 'VEL -0.8 0\nm:\nWAIT 40\nFIRE 7 1\nHOMEY 10\nWAIT 40\nVEL -0.8 0\nGOTO m', siz=1, ticks=8, hp=24, score=30, die=1, fl=16)
    L.typ('CHIP', [np.zeros((21, 12), int)], (1, 1), 'c:\nWAIT 40\nIFDIM 1 c2\nFIRE 7 1\nWAIT 30\nSFX LASER\nFIRE 1 3\nWAIT 8\nFIRE 1 3\nWAIT 8\nFIRE 1 3\nGOTO c\nc2:\nSPAWN BUG 246 0\nWAIT 40\nFIRE 3 1\nGOTO c', fl=8|3)
    L.put(44, 3, 'head'); c = 90; k = 0
    order = ['l10', 'READY', 'err', 'l30', 'gateA', 'SOS', 'load', 'gateB', 'LOADN', 'irq', 'gateA', 'READY', 'l10', 'gateB', 'SOS', 'err', 'l30', 'LOADN', 'load']
    for nm in order:
        h = L.objs[L.objn[nm]].shape; r = rnd.choice((3, 4, 14, 15, 16)) if h[0] < 8 else rnd.choice((3, 13))
        L.put(c, r, nm)
        if nm in ('l10', 'err', 'load', 'l30', 'irq'): L.put(c+6, 3 if r > 10 else 16, rnd.choice(('l10', 'err')))
        c += h[1]+rnd.choice((8, 12))
    end = c+4; q = 86; i = 0
    seq = [('CURSOR', [80]*5), ('BUG', [70, 90, 110, 130]), ('QUEST', [100, 140]), ('FLOPPY', [120]), ('CURSOR', [140]*5), ('STICK', [90]), ('TAPE', [120]), ('BUG', [160, 140, 120, 100]), ('QUEST', [130, 90, 110]), ('MONIT', [100]), ('FLOPPY', [80, 150]), ('STICK', [140, 80])]
    while q < end-20:
        nm, ys = seq[i % len(seq)]; L.wave(q, nm, ys, 3 if nm not in ('FLOPPY', 'STICK') else 9); q += len(ys)*3+(18 if nm in ('MONIT', 'TAPE') else 11); i += 1
    L.call(end+42, 0)
    boss(L, 5, ([6]*8+[14]+[6]*7+[14]+[6]*8, [0]*7+[11]+[0]*8+[11]+[0]*8), [(60, 0, 0.59375), (40, -0.96875, 0), (60, 0, -0.59375), (40, 0.96875, 0), (24, 0, 0)],
         [(0, 5, 11, 7)], [(0, 6, 11, 10)], 420, 28, 161, [('CHIP', 6, 70)])
    # glitches: now and then the picture jumps; the cursor speaks
    std(L, frame='''        jsr random
        cmp #1
        bne +
        lda bossact
        bne +
        lda genc
        and #3
        bne +
        lda #10
        sta shk
        lda #SFX_GLITCH
        jsr sfx_start
+''')
    from songs import SONGS
    L.songs = [SONGS['ready'](), SONGS['boss']()]
    return L
