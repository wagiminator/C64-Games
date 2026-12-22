# resident tables: font, sine, directions, music tables
import math
import music
from font import FONT
def make(path):
    o = []
    by = lambda n, l: o.append('%s .byte %s' % (n, ','.join('$%02x' % (int(x) & 255) for x in l)))
    st = []
    for amp in (8, 16, 32, 56):      # 64 steps, amplitude in pixels
        st += [round(amp*math.sin(2*math.pi*i/64)) for i in range(64)]
    o.append('        .align 256'); by('sintab', st)
    dx = []; dy = []
    for sp in (0.95, 1.4, 2.0, 2.9):
        for d in range(32):
            a = 2*math.pi*d/32
            dx.append(round(32*sp*math.cos(a))); dy.append(round(32*sp*math.sin(a)))
    by('dirx', dx); by('diry', dy)
    o.append('font'); by('', FONT)
    o.append('G_EN0 = 60\nG_EN1 = 61\nG_WEAP = 62\nG_BAR = 64')
    o.append(music.tables())
    from songs import SONGS
    o.append(SONGS['story']().asm('story_song')); o.append(SONGS['over']().asm('over_song'))
    open(path, 'w').write('\n'.join(o) + '\n')
