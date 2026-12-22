# LUMBRA level compiler
import subprocess, os, re
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = ROOT + '/build/'; SRC = ROOT + '/src/'
C_BG, C_FX, C_TER = 1, 33, 48
COMMON = {'EXS': 1, 'EXB': 2, 'PPOW': 3, 'PEN': 4, 'SPARK': 5, 'NOVA': 6, 'WARN': 7}

def spr_bytes(a):
    """21x12 array of 0..3 -> 63 bytes"""
    a = np.asarray(a); assert a.shape == (21, 12), a.shape
    out = []
    for r in a:
        for c in range(0, 12, 4): out.append(int(r[c])<<6 | int(r[c+1])<<4 | int(r[c+2])<<2 | int(r[c+3]))
    return bytes(out)
def split(a, siz):
    """frame array -> list of sprites (0: 21x12, 1: 42x24, 2: 21x24, order TL TR BL BR)"""
    a = np.asarray(a)
    if siz == 0: return [spr_bytes(a)]
    if siz == 2: return [spr_bytes(a[:, :12]), spr_bytes(a[:, 12:])]
    return [spr_bytes(a[:21, :12]), spr_bytes(a[:21, 12:]), spr_bytes(a[21:, :12]), spr_bytes(a[21:, 12:])]
def mc_char(a):
    """8x4 array of 0..3 -> 8 bytes"""
    return bytes(int(r[0])<<6 | int(r[1])<<4 | int(r[2])<<2 | int(r[3]) for r in np.asarray(a))
def hi_char(a):
    return bytes(sum((1 << (7-i)) for i in range(8) if r[i]) for r in np.asarray(a))

class Level:
    def __init__(s, num, name):
        s.num, s.name = num, name
        s.chl = [bytes(8)]*256; s.chs = [bytes(8)]*256
        s.al = [0]*256; s.as_ = [0]*256; s.tiles = {}; s.ntile = C_TER
        s.sprites = {}; s.pool = [None]*256
        s.types = {}; s.scripts = {}; s.objs = []; s.objn = {}; s.map = []; s.ev = []
        s.bands = []; s.main = None
        s.sky = ([0]*25, [0]*25); s.rowc = ([0]*25, [0]*25); s.bgb = [0]*25; s.bgp = [0]*25
        s.mr = (0, 23); s.par = (0.75, 0.5); s.ymin, s.ymax = 52, 214
        s.mc1 = (11, 0); s.mc2 = (1, 1); s.shotc = (7, 3); s.shipc = (14, 10); s.ghost = (11, 11); s.bul = (10, 14)
        s.terc = (15, 11); s.both = 0; s.songs = []; s.code = ''; s.data = ''
        s.pos = 0
    # ---- characters
    def tile(s, light, shadow, al, as_):
        """light/shadow: 8 bytes; attributes: colour | 0x80 solid | 0x40 weak"""
        k = (bytes(light), bytes(shadow), al, as_)
        if k not in s.tiles:
            if not any(light) and not any(shadow) and not (al | as_) & 0xc0: return 0
            assert s.ntile < 256, 'too many tiles in ' + s.name
            s.tiles[k] = s.ntile; s.chl[s.ntile], s.chs[s.ntile] = k[0], k[1]
            s.al[s.ntile], s.as_[s.ntile] = al, as_; s.ntile += 1
        return s.tiles[k]
    def bgchars(s, light, shadow):
        """32 hires chars per world (lists of 8 byte strings): row 0 far layer, rows 1-3 middle layer"""
        for i in range(32): s.chl[C_BG+i] = bytes(light[i]); s.chs[C_BG+i] = bytes(shadow[i])
    def obj(s, name, grid):
        grid = np.asarray(grid); s.objn[name] = len(s.objs); s.objs.append(grid)
        assert len(s.objs) <= 64
    def put(s, col, row, name): s.map.append((col, row, name))
    # ---- sprites
    def alloc(s, frames, siz, at=None):
        """frames: list of arrays. returns first pointer"""
        data = [b for f in frames for b in split(f, siz)]
        key = b''.join(data)
        if key in s.sprites: return s.sprites[key]
        n = len(data)
        if at is None:
            for lo, hi in ((64, 128), (192, 255)):
                for p in range(lo, hi-n+1):
                    if all(x is None for x in s.pool[p:p+n]): at = p; break
                if at is not None: break
            assert at is not None, 'no sprite memory: %s needs %d' % (s.name, n)
        for i, d in enumerate(data):
            assert s.pool[at+i] is None; s.pool[at+i] = d
        s.sprites[key] = at
        return at
    def free_sprites(s): return sum(x is None for x in s.pool[64:128]) + sum(x is None for x in s.pool[192:255])
    def typ(s, name, frames, col, script, siz=0, ticks=4, dim=2, hp=1, score=5, die=0, fl=0, id=None):
        if id is None: id = max([7] + [t['id'] for t in s.types.values()]) + 1
        assert id < 32, 'types'
        p = s.alloc(frames, siz) if not isinstance(frames, tuple) else frames[0]
        n = len(frames) if not isinstance(frames, tuple) else frames[1]
        s.types[name] = dict(id=id, spr=p, n=n, col=col if isinstance(col, tuple) else (col, col), scr=script,
                             siz=siz, ticks=ticks, dim=dim, hp=hp, sc=score, die=die, fl=fl)
    # ---- events
    def at(s, col, name, y): s.ev.append((col, s.types[name]['id'], y))
    def wave(s, col, name, ys, gap=3):
        for i, y in enumerate(ys): s.at(col + i*gap, name, y)
    def speed(s, col, v): s.ev.append((col, 32, int(v*16)))
    def call(s, col, arg): s.ev.append((col, 33, arg))
    # ---- output
    def script_asm(s, txt, nm='x'):
        """readable byte code -> .byte lines"""
        OPS = dict(END=0, WAIT=1, VEL=2, ACC=3, SIN=4, GOTO=5, FIRE=6, LOOP=7, SPAWN=8, DIM=9, SFX=10, TYPE=11,
                   HOMEY=12, FLAGS=13, AIM=14, CALL=15, PHASE=16, IFDIM=17, IFRND=18, HP=19, POS=20)
        labs = {x.split(';')[0].strip()[:-1] for x in txt.split('\n') if x.split(';')[0].strip().endswith(':')}
        txt = re.sub(r'(?<![\w])(%s)(?![\w])' % '|'.join(sorted(labs, key=len, reverse=True)), 'z_%s_\\1' % nm, txt) if labs else txt
        out = []
        for ln in txt.split('\n'):
            ln = ln.split(';')[0].strip()
            if not ln: continue
            if ln.endswith(':'): out.append(ln[:-1]); continue
            w = ln.replace(',', ' ').split(); op = w[0]; a = w[1:]
            def v(x):
                if x in s.types: return str(s.types[x]['id'])
                return x
            def b(x):
                try: return str(int(float(x)) & 255)
                except ValueError: return v(x)
            if op in ('GOTO', 'CALL'): out.append('        .byte %d\n        .word %s' % (OPS[op], a[0]))
            elif op in ('LOOP', 'IFDIM', 'IFRND'): out.append('        .byte %d,%s\n        .word %s' % (OPS[op], b(a[0]), a[1]))
            elif op in ('VEL',): out.append('        .byte %d,%d,%d' % (OPS[op], round(float(a[0])*32) & 255, round(float(a[1])*32) & 255))
            elif op == 'WAIT': out.append('        .byte 1,%d' % max(1, round(int(a[0])/2)))
            elif op == 'ACC': out.append('        .byte 3,%d,%d' % (int(a[0])*2 & 255, int(a[1])*2 & 255))
            elif op == 'POS': x = int(a[0]) & 65535; out.append('        .byte %d,%d,%d,%s' % (OPS[op], x & 255, x >> 8, b(a[1])))
            elif op == 'SFX': out.append('        .byte 10,SFX_%s' % a[0])
            else: out.append('        .byte ' + ','.join([str(OPS[op])] + [b(x) for x in a]))
        return '\n'.join(out) + '\n'
    def emit(s, debug=False):
        T = sorted(s.types.values(), key=lambda t: t['id']); tn = {t['id']: k for k, t in s.types.items()}
        o = ['        .cpu "6502i"', '        .include "../build/main.lab"', '        * = LEVEL']
        by = lambda l: '        .byte ' + ','.join('$%02x' % (int(x) & 255) for x in l)
        o += ['        jmp l_init\n        jmp l_frame\n        jmp l_boss\n        jmp l_bossf\n        jmp l_shift',
              '        * = LEVEL+$20']
        nb = len(s.bands) + 1; mb = nb - 1; bands = s.bands + [None]
        o.append(by([s.mr[0], s.mr[1], nb, mb, s.par[0]*256, s.par[1]*256]))
        o.append('        .word l_map, l_ev, l_objl, l_song0')
        o.append(by([*s.mc1, *s.mc2, *s.shotc, *s.shipc, s.ymin, s.ymax, s.num, s.both, *s.ghost, *s.bul]))
        o.append('        .word l_song1')
        o.append('        * = LEVEL+$40')
        pad = lambda l: (l + [0]*5)[:5]
        o.append(by(pad([b['r'][0] if b else 0 for b in bands]))); o.append(by(pad([b['r'][1] if b else 0 for b in bands])))
        o.append(by(pad([(b['spd']*256) % 256 if b else 0 for b in bands]))); o.append(by(pad([int(b['spd']) if b else 0 for b in bands])))
        sl = ['l_strip%d' % i if b else '0' for i, b in enumerate(bands)] + ['0']*5
        o.append('        .byte ' + ','.join('<'+x for x in sl[:5])); o.append('        .byte ' + ','.join('>'+x for x in sl[:5]))
        o.append(by(pad([b['g'].shape[1]-1 if b else 0 for b in bands])))
        m = dict(d22=s.d22, d23=s.d23)
        for k in ('d22', 'd23'):
            for w in (0, 1): o.append(by(pad([(b[k][w] if b else m[k][w]) for b in bands])))
        o.append('        * = LEVEL+$7a\n        .byte %d,%d,%d,%d' % (*s.terc, 256-int(s.par[0]*256)*1 & 255, 256-int(s.par[1]*256)*2 & 255))
        o.append('        * = LEVEL+$80')
        for t in (*s.sky, *s.rowc, s.bgb, s.bgp): o.append(by(t))
        o.append('        * = LEVEL+$140')
        for k in ('spr', 'n', 'ticks', 'c0', 'c1', 'dim', 'hp', 'sc', 'lo', 'hi', 'siz', 'die', 'fl'):
            l = ['0']*32
            for t in T:
                i = t['id']; lab = 's_' + tn[i]
                l[i] = {'n': t['n']-1, 'ticks': max(1, round(t['ticks']/2)), 'c0': t['col'][0], 'c1': t['col'][1], 'lo': '<'+lab, 'hi': '>'+lab,
                        'sc': int(str(t['sc']), 16)}.get(k, t.get(k))
            o.append('        .byte ' + ','.join(str(x) for x in l))
        o.append('        * = LEVEL+$300'); o.append(by(s.al)); o.append(by(s.as_))
        o.append(getattr(s, 'bdef', '        .fill 31,0')); o.append('l_objl')
        n = len(s.objs)
        o.append('        .byte ' + ','.join(['<l_o%d' % i for i in range(n)] + ['0']*(64-n)))
        o.append('        .byte ' + ','.join(['>l_o%d' % i for i in range(n)] + ['0']*(64-n)))
        for i, g in enumerate(s.objs):
            o.append('l_o%d .byte %d,%d' % (i, g.shape[1], g.shape[0])); o.append(by(g.T.flatten()))
        o.append('l_map')
        for c, r, nm in sorted(s.map, key=lambda e: e[0]):
            assert c >= 0; o.append('        .byte %d,%d,%d,%d' % (c & 255, c >> 8, r, s.objn[nm]))
        o.append('        .byte 255,255,255,255\nl_ev')
        for c, t, a in sorted(s.ev, key=lambda e: e[0]): o.append('        .byte %d,%d,%d,%d' % (c & 255, c >> 8, t, a))
        o.append('        .byte 255,255,255,255')
        for i, b in enumerate(s.bands): o.append('l_strip%d' % i); o.append(by(b['g'].flatten()))
        for t in T: o.append('s_%s' % tn[t['id']]); o.append(s.script_asm(t['scr'], tn[t['id']]))
        for nm, t in s.scripts.items(): o.append(nm); o.append(s.script_asm(t, nm))
        for i, sg in enumerate(s.songs): o.append(sg.asm('l_song%d' % i))
        if len(s.songs) < 2: o.append('l_song1 = l_song0')
        o.append(s.data); o.append(s.code)
        o.append('l_end\n        .cerror * > $9e00, "level too big: ", *')
        f = B + 'level%d.asm' % s.num; open(f, 'w').write('\n'.join(o) + '\n')
        r = subprocess.run(['64tass', '-q', '-C', '-a', '--cbm-prg', '-I', SRC, '-I', ROOT+'/tools', '-o', B+'level%d.prg' % s.num, '-L', B+'level%d.lst' % s.num,
                            '-l', B+'level%d.lab' % s.num, f], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stderr[:3000])
        # VIC block $c800-$ffbf
        v = bytearray(0x10000)
        for p in range(256):
            if s.pool[p]:
                if p < 64: a = 0xc000 + p*64
                elif p < 128: a = 0xc000 + p*64
                else: a = 0xc000 + p*64
                v[a:a+63] = s.pool[p]
        for i in range(256): v[0xe000+i*8:0xe008+i*8] = s.chl[i]; v[0xe800+i*8:0xe808+i*8] = s.chs[i]
        open(B+'vic%d.prg' % s.num, 'wb').write(bytes([0, 0xc8]) + v[0xc800:0xffc0])
        sz = os.path.getsize(B+'level%d.prg' % s.num)
        print('%-18s tiles %3d  sprites free %3d  types %2d  objs %2d  map %3d  ev %3d  block %5d' % (
            s.name, s.ntile-C_TER, s.free_sprites(), len(T), n, len(s.map), len(s.ev), sz))
