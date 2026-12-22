# LUMBRA - music compiler: instruments, wave tables, filter programs, effects, songs
import re, math
NOTES = {'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}
def nnum(tok):
    m = re.match(r'^([a-g])([#b]?)(\d)$', tok)
    if not m: raise ValueError(tok)
    return int(m.group(3))*12 + NOTES[m.group(1)] + {'#':1,'b':-1,'':0}[m.group(2)]
NN = ['c','c#','d','d#','e','f','f#','g','g#','a','a#','b']
def nn(n): return NN[n % 12] + str(n // 12)

WT = []
def wt(steps, loop=None):
    st = len(WT)
    for s in steps:
        w, n = s[0], s[1]
        WT.append((w, (0x80 | n) if len(s) > 2 else (n & 0x7f)))
    WT.append((0xff, st + (len(steps)-1 if loop is None else loop)))
    return st
FT = [(0, 0)]
def flt(mode, res, cut, steps, loop=None):
    """mode $10 LP $20 BP $40 HP; steps (frames, delta)"""
    st = len(FT)
    FT.append((mode, res << 4)); FT.append((0xfe, cut))
    p0 = len(FT)
    for n, d in steps: FT.append((n, d & 255))
    FT.append((0xff, p0 + (len(steps)-1 if loop is None else loop)))
    return st

INS = []; IX = {}
def ins(name, ad, sr, w, pw=0x800, pws=0, vib=0, vd=0, f=0):
    IX[name] = len(INS); INS.append((ad, sr, w, pw, pws, vib, vd, f))

F_BASS  = flt(0x10, 0xa, 0x50, [(6, -6), (20, -1), (250, 0)])
F_ACID  = flt(0x10, 0xe, 0x90, [(8, -9), (8, -3), (250, 0)])
F_SWEEP = flt(0x10, 0xc, 0x10, [(80, 1), (80, -1)], 0)
F_PAD   = flt(0x10, 0x8, 0x28, [(100, 1), (100, -1)], 0)
F_WAH   = flt(0x20, 0xd, 0x30, [(10, 5), (10, -5)], 0)
F_PLUCK = flt(0x10, 0x9, 0xa0, [(10, -10), (20, -1), (250, 0)])
F_UNDER = flt(0x10, 0xd, 0x18, [(30, 1), (30, -1)], 0)

ins('bass',   0x08, 0x89, wt([(0x41,0)]), 0x500, 0x30, f=F_BASS)
ins('acid',   0x06, 0x78, wt([(0x21,0)]), 0x800, 0, f=F_ACID)
ins('bassn',  0x08, 0x88, wt([(0x41,0)]), 0x600, 0x28)
ins('tuba',   0x18, 0x67, wt([(0x81,0x50,1),(0x11,0)]), 0x800)
ins('walk',   0x08, 0x47, wt([(0x81,0x40,1),(0x41,0)]), 0x780, 0x10, f=F_PLUCK)
ins('lead',   0x09, 0xa9, wt([(0x41,12),(0x41,0)]), 0x380, 0x14, 3, 14)
ins('lead2',  0x18, 0xba, wt([(0x21,0)]), 0x800, 0, 3, 18)
ins('soft',   0x4a, 0xa9, wt([(0x11,0)]), 0x800, 0, 3, 16)
ins('flute',  0x36, 0x98, wt([(0x81,0x58,1),(0x11,0)]), 0x800, 0, 3, 10)
ins('bell',   0x0a, 0x0a, wt([(0x15,0),(0x15,0),(0x11,12),(0x11,0)]), 0x800, 0)
ins('pling',  0x09, 0x08, wt([(0x41,12),(0x41,0)]), 0x400, 0x20)
ins('piano',  0x09, 0x18, wt([(0x81,0x5a,1),(0x41,0)]), 0x600, 0x18)
ins('pad',    0xaa, 0xbb, wt([(0x41,0)]), 0x300, 0x10, 2, 30, f=F_PAD)
ins('padn',   0x99, 0xab, wt([(0x41,0)]), 0x200, 0x12, 2, 30)
ins('swp',    0x4a, 0xca, wt([(0x21,0)]), 0x800, 0, 2, 40, f=F_SWEEP)
ins('amin',   0x05, 0x86, wt([(0x41,0),(0x41,3),(0x41,7),(0x41,12)],0), 0x400, 0x30)
ins('amaj',   0x05, 0x86, wt([(0x41,0),(0x41,4),(0x41,7),(0x41,12)],0), 0x400, 0x30)
ins('asus',   0x05, 0x86, wt([(0x41,0),(0x41,5),(0x41,7),(0x41,12)],0), 0x400, 0x30)
ins('amin7',  0x05, 0x86, wt([(0x41,0),(0x41,3),(0x41,7),(0x41,10)],0), 0x300, 0x28)
ins('amaj7',  0x05, 0x86, wt([(0x41,0),(0x41,4),(0x41,7),(0x41,11)],0), 0x300, 0x28)
ins('adim',   0x05, 0x86, wt([(0x41,0),(0x41,3),(0x41,6),(0x41,9)],0), 0x300, 0x28)
ins('smin',   0x05, 0x40, wt([(0x41,0),(0x41,3),(0x41,7)],0), 0x500, 0x40)
ins('smaj',   0x05, 0x40, wt([(0x41,0),(0x41,4),(0x41,7)],0), 0x500, 0x40)
ins('sdim',   0x05, 0x40, wt([(0x41,0),(0x41,3),(0x41,6)],0), 0x500, 0x40)
ins('oct',    0x05, 0x86, wt([(0x41,0),(0x41,12)],0), 0x300, 0x20)
ins('tarp',   0x08, 0x88, wt([(0x11,0),(0x11,0),(0x11,12),(0x11,12)],0), 0x800, 0)
ins('kick',   0x08, 0x00, wt([(0x81,70,1),(0x11,38,1),(0x11,33,1),(0x11,28,1),(0x11,24,1),(0x11,20,1),(0x10,18,1)]))
ins('snare',  0x09, 0x00, wt([(0x81,74,1),(0x41,44,1),(0x81,70,1),(0x81,68,1),(0x81,66,1),(0x81,64,1),(0x80,64,1)]))
ins('hat',    0x02, 0x00, wt([(0x81,94,1),(0x80,94,1)]))
ins('ohat',   0x07, 0x00, wt([(0x81,93,1),(0x81,92,1),(0x81,93,1),(0x81,93,1),(0x80,93,1)]))
ins('tom',    0x08, 0x00, wt([(0x81,60,1),(0x11,40,1),(0x11,38,1),(0x11,36,1),(0x11,34,1),(0x11,32,1),(0x10,30,1)]))
ins('tick',   0x03, 0x00, wt([(0x81,85,1),(0x11,80,1),(0x10,80,1)]))
ins('tock',   0x03, 0x00, wt([(0x81,78,1),(0x11,70,1),(0x10,70,1)]))
ins('clang',  0x09, 0x00, wt([(0x81,80,1),(0x15,66,1),(0x15,73,1),(0x15,66,1),(0x14,73,1)]))
ins('thump',  0x0a, 0x00, wt([(0x81,50,1),(0x11,34,1),(0x11,28,1),(0x11,24,1),(0x11,20,1),(0x11,17,1),(0x11,14,1),(0x10,12,1)]))
ins('wave_',  0xcc, 0x0a, wt([(0x81,80,1),(0x81,79,1),(0x81,78,1),(0x81,79,1)],0))
ins('zap',    0x05, 0x40, wt([(0x41,24),(0x41,12),(0x41,7),(0x41,0)]), 0x200, 0x40)
ins('chip',   0x03, 0x65, wt([(0x41,0)]), 0x800, 0)
ins('chipv',  0x05, 0x88, wt([(0x41,0)]), 0x200, 0x08, 4, 8)

def cpat(src, tr=0):
    out = []; cur = None
    for tok in src.split():
        if tok[0] == 'i' : out.append(0xc0 + IX[tok[1:]]); continue
        l = None
        if ':' in tok: tok, l = tok.split(':'); l = int(l)
        if l is not None and l != cur:
            assert 1 <= l <= 64, src
            out.append(0x80 + l - 1); cur = l
        assert cur, src
        if tok == 'r': out.append(0x60)
        elif tok == 't': out.append(0x61)
        elif tok[0] == '~': out += [0x62, nnum(tok[1:]) + tr]
        else:
            v = nnum(tok) + tr; assert 0 <= v < 96, tok; out.append(v)
    out.append(0xff)
    return bytes(out)
def plen(src):
    tot = 0; cur = None
    for tok in src.split():
        if tok[0] == 'i': continue
        if ':' in tok: cur = int(tok.split(':')[1])
        tot += cur
    return tot

class Song:
    """bars: v1, v2, v3 strings of equal length (in steps)"""
    def __init__(s, name, speed, swing=0, loop=True, bar=16):
        s.name, s.speed, s.swing, s.loop, s.barlen = name, speed, swing, loop, bar
        s.v = [[], [], []]; s.lp = [0, 0, 0]
    def bar(s, a, b, c):
        for i, x in enumerate((a, b, c)):
            n = plen(x)
            assert n % s.barlen == 0 and n, (s.name, len(s.v[0]), i, x, n)
            s.v[i].append(x)
    def mark(s): s.lp = [len(x) for x in s.v]
    def asm(s, pfx):
        lens = [sum(plen(x) for x in v) for v in s.v]
        assert len(set(lens)) == 1, (s.name, lens)
        pats = {}; order = []
        def pid(x):
            # transpose sharing: normalise to lowest note
            b = cpat(x)
            if b not in pats: pats[b] = len(order); order.append(b)
            return pats[b]
        tr = [[pid(x) for x in v] for v in s.v]
        assert len(order) < 0xc0, (s.name, len(order))
        o = ['%s .byte %d,%d' % (pfx, s.speed, s.swing)]
        o.append('        .word %s_t0,%s_t1,%s_t2,%s_pl,%s_ph' % ((pfx,)*5))
        o.append('%s_pl .byte ' % pfx + ','.join('<%s_p%d' % (pfx, i) for i in range(len(order))))
        o.append('%s_ph .byte ' % pfx + ','.join('>%s_p%d' % (pfx, i) for i in range(len(order))))
        for v in range(3):
            o.append('%s_t%d' % (pfx, v))
            for k, i in enumerate(tr[v]):
                if s.loop and k == s.lp[v]: o.append('%s_l%d' % (pfx, v))
                o.append('        .byte %d' % i)
            o.append('        .byte $fe\n        .word %s_l%d' % (pfx, v) if s.loop else '        .byte $ff')
        for i, b in enumerate(order):
            o.append('%s_p%d .byte ' % (pfx, i) + ','.join('$%02x' % x for x in b))
        return '\n'.join(o) + '\n'

# ------------------------------------------------------------- effects
def sweep(w, a, b, n): return [(w, max(1, min(255, int(a + (b-a)*i/max(1,n-1))))) for i in range(n)]
def warble(w, seq, rep=1): return [(w, f) for _ in range(rep) for f in seq]
SFX = [
 ('HIT',   1, 0x00, 0x90, 8, [(0x81,40),(0x41,22),(0x40,10)]),
 ('EXPL',  3, 0x00, 0xd9, 8, sweep(0x81,34,2,18)+[(0x80,2)]),
 ('BIG',   5, 0x0a, 0xfb, 8, [(0x81,60),(0x41,8),(0x81,40)]+sweep(0x81,26,1,44)+[(0x80,1)]),
 ('SHIFT', 4, 0x00, 0xc9, 4, sweep(0x15,12,90,7)+sweep(0x41,120,40,7)+[(0x40,30)]),
 ('NOVA',  7, 0x0a, 0xfc, 8, sweep(0x21,4,120,16)+sweep(0x81,120,1,56)+[(0x80,1)]),
 ('HURT',  6, 0x00, 0xe9, 8, warble(0x21,(30,14),5)+sweep(0x81,30,5,8)+[(0x80,5)]),
 ('DEATH', 8, 0x0a, 0xfb, 8, [(0x81,50),(0x21,30)]+sweep(0x81,44,1,64)+[(0x80,1)]),
 ('POWER', 6, 0x00, 0xa0, 8, [(0x11,f) for f in (20,25,30,20,25,30,40,30,40,50,40,50,64,50,64,80)]+[(0x10,80)]),
 ('ESHOT', 1, 0x00, 0x80, 8, sweep(0x81,70,50,3)+[(0x80,30)]),
 ('CHEAT', 9, 0x00, 0xa0, 8, [(0x11,f) for f in (40,50,60,80,100,120,160,200) for _ in range(3)]+[(0x10,200)]),
 ('CHARGE',4, 0x00, 0xa9, 6, sweep(0x21,6,70,24)+[(0x20,70)]),
 ('LASER', 4, 0x00, 0xe8, 3, warble(0x41,(90,60,80,50),8)+[(0x40,20)]),
 ('THUNDER',5,0x0a, 0xfb, 8, [(0x81,90),(0x81,20),(0x81,70),(0x81,12)]+sweep(0x81,16,1,50)+[(0x80,1)]),
 ('CLANK', 2, 0x00, 0xc8, 8, [(0x81,60),(0x15,90),(0x15,60),(0x15,92),(0x14,58)]),
 ('SCRIB', 2, 0x00, 0xa8, 8, [(0x81,f) for f in (90,120,80,130,90,120)]+[(0x80,90)]),
 ('WARN',  7, 0x00, 0xf9, 6, (sweep(0x41,26,44,14)+[(0x40,44)]*4)*4+[(0x40,44)]),
 ('TYPE',  1, 0x00, 0x60, 8, [(0x81,150),(0x80,100)]),
 ('BLIP',  2, 0x00, 0x90, 8, [(0x41,60),(0x41,80),(0x40,80)]),
 ('GLITCH',5, 0x00, 0xe9, 2, [(0x81,200),(0x41,7),(0x21,99),(0x81,30),(0x41,180),(0x15,20),(0x41,3),(0x81,140),(0x21,50),(0x41,90)]*2+[(0x40,9)]),
]
def tables():
    o = []
    by = lambda n, l: o.append('%s .byte %s' % (n, ','.join('$%02x' % (x & 255) for x in l)))
    fr = [min(65535, int(round(440.0*2**((n-57)/12)*16777216/985248))) for n in range(96)]
    by('freq_lo', [f & 255 for f in fr]); by('freq_hi', [f >> 8 for f in fr])
    for k, nm in enumerate(('ins_ad','ins_sr','ins_wt')): by(nm, [i[k] for i in INS])
    by('ins_pwl', [i[3] & 255 for i in INS]); by('ins_pwh', [i[3] >> 8 for i in INS])
    for k, nm in ((4,'ins_pws'),(5,'ins_vib'),(6,'ins_vdel'),(7,'ins_flt')): by(nm, [i[k] for i in INS])
    assert len(WT) < 256, len(WT)
    by('wt_wave', [w for w, n in WT]); by('wt_note', [n for w, n in WT])
    by('ft_cnt', [a for a, b in FT]); by('ft_val', [b for a, b in FT])
    for i, s in enumerate(SFX): o.append('SFX_%s = %d' % (s[0], i))
    by('sfx_prio', [s[1] for s in SFX])
    o.append('sfx_lo .byte ' + ','.join('<sfx%d' % i for i in range(len(SFX))))
    o.append('sfx_hi .byte ' + ','.join('>sfx%d' % i for i in range(len(SFX))))
    for i, s in enumerate(SFX):
        b = [s[2], s[3], s[4]]
        for w, f in s[5]: b += [w, f]
        by('sfx%d' % i, b + [0])
    return '\n'.join(o) + '\n'
