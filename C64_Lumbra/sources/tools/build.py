#!/usr/bin/env python3
# LUMBRA build: engine, levels, pictures -> lumbra.d64
#   build.py            the game          build.py -d      with test hooks
#   build.py -d -t N    test disk that starts in level N at once
import sys, os, subprocess, importlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../levels']
import tables, d64, lum, pics
from lum import B, SRC
from songs import SONGS
def sh(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode: raise SystemExit(' '.join(a) + '\n' + r.stdout[-3000:] + r.stderr[-3000:])
def asm(src, out, *ex):
    for e in ('.prg', '.lab'):
        if os.path.exists(B+out+e): os.remove(B+out+e)
    sh('64tass', '-q', '-C', '-a', '--cbm-prg', '-I', SRC, '-o', B+out+'.prg', '-L', B+out+'.lst', '-l', B+out+'.lab', *ex, src)
def crunch(n):
    sh(os.environ.get('TSCRUNCH', 'tscrunch'), '-i', B+n+'.prg', B+n+'.lz'); return open(B+n+'.lz', 'rb').read()
def scr(t): return bytes((ord(c)-32) & 63 for c in t)
def page(lines): return b''.join(scr(l.center(40)[:40]) for l in (lines + ['']*5)[:5])
STORY = {
 1: (['THE STAR LUMBRA GAVE TWO WORLDS THEIR', 'DAY: ONE OF LIGHT, ONE OF SHADOW.', 'THEN A DARK HEART TORE THE STAR IN TWO.', '', 'WORLD 1 - CORAL SKY'],
     ['YOUR SHIP CAN CROSS THE TEAR. PRESS FIRE', 'AND THE WORLD BECOMES ITS OWN SHADOW.', 'WALLS, FOES AND SHOTS OF ONE WORLD', 'ARE ONLY GHOSTS IN THE OTHER.', 'FLY, PILOT!']),
 2: (['ABOVE THE CLOUDS A FACTORY COUNTS THE', 'HOURS THAT ARE LEFT. ITS GEARS ARE', 'DRIVEN BY STOLEN SUNLIGHT.', '', 'WORLD 2 - CLOCKWORK FOUNDRY'],
     ['IN THE SHADOW THE METAL BURNS.', 'SOME PISTONS EXIST IN ONE WORLD ONLY.', '', 'STOP THE CLOCK.', '']),
 3: (['WITHOUT ITS STAR THE OCEAN HAS GONE MAD.', 'LIGHT: THE STORM ABOVE THE WAVES.', 'SHADOW: THE DEEP BELOW THEM.', '', 'WORLD 3 - TEMPEST SEA'],
     ['SOMETHING CARRIES A LANTERN DOWN THERE.', '', 'IT IS NOT LOOKING FOR THE WAY.', 'IT IS LOOKING FOR YOU.', '']),
 4: (['THE TEAR LEADS INTO A SKETCH BOOK.', 'SOMEBODY IS DRAWING THIS WORLD WHILE YOU', 'FLY THROUGH IT - AND RUBS IT OUT AGAIN.', '', 'WORLD 4 - INK WORLD'],
     ['WATCH THE SCRIBBLED WALLS.', 'WHEN THEY ARE DRAWN IN THE LIGHT', 'THEY ARE ERASED IN THE SHADOW.', '', 'MEET THE AUTHOR.']),
 5: (['THE PICTURE FLICKERS. THE SKY TURNS BLUE.', 'A SMALL SQUARE BLINKS AND WAITS.', 'YOU ARE INSIDE THE MACHINE', 'THAT DREAMS ALL THIS.', 'WORLD 5 - READY.'],
     ['LIGHT IS BASIC. SHADOW IS MACHINE CODE.', '', '10 FLY', '20 SHOOT', '30 GOTO 10']),
 6: (['HERE BOTH HALVES OF THE STAR TOUCH.', 'LIGHT AND SHADOW AT THE SAME TIME,', 'DIVIDED BY A MOVING LINE.', '', 'WORLD 6 - THE SEAM'],
     ['SOMEONE IS COMING TOWARDS YOU.', 'SAME SHIP. SAME PILOT. NO LIGHT.', '', 'BEHIND IT BEATS THE DARK HEART.', 'END THIS TOGETHER.'])}
FINAL = (['THE STAR IS WHOLE AGAIN.', 'EVERY MORNING NOW HAS A SHADOW,', 'AND EVERY SHADOW A MORNING.', '', 'LUMBRA'], ['TWO SHIPS FLY ON, SIDE BY SIDE.', '', 'NOBODY CAN SAY WHICH ONE', 'IS THE REFLECTION.', 'THE END'])
def picfile(name, img, rows, text=None, song=None, **k):
    d = bytes([0, 0x58]) + pics.koala(img, rows, **k)
    if text: d += page(text[0]) + page(text[1])
    if song:
        open(B+'song.asm', 'w').write('        * = $8100\n' + SONGS[song]().asm('s')); asm(B+'song.asm', 'song'); s = open(B+'song.prg', 'rb').read()[2:]
        d = d.ljust(2+0x8100-0x5800, b'\0') + s
    open(B+name+'.prg', 'wb').write(d); return crunch(name)
def main(debug, test, only=None):
    os.makedirs(B, exist_ok=True); tables.make(B+'tables.inc'); os.chdir(SRC)
    asm('main.asm', 'main', *(['-D', 'DEBUG=1'] if debug else []), *(['-D', 'TESTLEV=%d' % only] if test else [])); asm('boot.asm', 'boot')
    print('engine ends at $%04x' % (os.path.getsize(B+'main.prg') - 2 + 0x800))
    F = [('LUMBRA', bytearray(open(B+'boot.prg', 'rb').read()), 0x82)]; no = b'\0\0\0'
    F += [('TWO WORLDS', picfile('pic0', 'title', 25, song='title') if not test else (open(B+'pic0.prg', 'wb').write(bytes([0, 0x58])+bytes(10001)), crunch('pic0'))[1], 0x82), ('ONE HEARTBEAT', crunch('main'), 0x82)]
    vic, mn = [], []
    for n in range(1, 8):
        if test and n != only: vic.append(no); mn.append(no); continue
        L = importlib.import_module('level%d' % n).build(); L.emit(debug); v, m = crunch('vic%d' % n), crunch('level%d' % n)
        assert len(v) < 0xbf00-0x9e00, 'VIC block'; vic.append(v); mn.append(m)
    N = ['CORAL SKY', 'CLOCKWORK', 'TEMPEST SEA', 'INK WORLD', 'READY.', 'THE SEAM', 'DAWN']
    F += [(N[i][:12]+' /1', vic[i], 0x82) for i in range(7)] + [(N[i][:12]+' /2', mn[i], 0x82) for i in range(7)]
    for n in range(1, 7): F.append(('STORY %d' % n, no if test else picfile('spic%d' % n, 'st%d' % n, 20, STORY[n]), 0x82))
    F.append(('LIGHT + SHADOW', no if test else picfile('spic7', 'end', 20, FINAL, 'title'), 0x82))
    img, st, free = d64.build(F, 'LUMBRA', '26')
    boot = F[0][1]; off = [int(l.split('$')[1], 16) for l in open(B+'boot.lab') if l.startswith('lblock')][0] - 0x801 + 2
    assert not any(boot[off:off+64])
    for n, (t, s) in enumerate(st[1:]): boot[off+n] = t; boot[off+32+n] = s
    img, st2, free = d64.build(F, 'LUMBRA', '26'); assert st2 == st
    out = B + ('test.d64' if test else 'lumbra.d64'); open(out, 'wb').write(img)
    if not test: print('  '.join('%s %d' % (f[0], len(f[1])) for f in F))
    print('free blocks:', free, out)
if __name__ == '__main__': main('-d' in sys.argv, '-t' in sys.argv, next((int(a) for a in sys.argv[1:] if a.isdigit()), None))
