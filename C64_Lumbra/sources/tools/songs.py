# LUMBRA - all original tunes
import re
from music import Song, nn, nnum, NOTES
def ch(name):
    """Am, C, F#m, Bb, Gm7, Fmaj7, Bdim, Dsus -> root (0-11), arp instrument, stab instrument"""
    m = re.match(r'^([A-G])([#b]?)(.*)$', name); r = (NOTES[m.group(1).lower()]+{'#': 1, 'b': -1, '': 0}[m.group(2)]) % 12; q = m.group(3)
    return r, {'m': 'amin', '': 'amaj', 'm7': 'amin7', 'maj7': 'amaj7', 'dim': 'adim', 'sus': 'asus', '7': 'amaj7'}[q], {'m': 'smin', 'm7': 'smin', 'dim': 'sdim'}.get(q, 'smaj')
def at(r, lo):            # root placed at or above lo
    n = r
    while n < lo: n += 12
    return n
def seq(ins, notes):      # list of (note or None, len) -> tokens
    o = ['i'+ins]
    for n, l in notes: o.append(('r' if n is None else 't' if n == 't' else nn(n))+':%d' % l)
    return ' '.join(o)
def bass(c, pat, ins='bass', lo=24):
    """pat: string of steps: 0 root 8 octave 5 fifth 3 third 7 seventh . rest - hold"""
    r, a, s = ch(c); b = at(r, lo); third = 3 if a in ('amin', 'amin7', 'adim') else 4; ev = []
    M = {'0': 0, '8': 12, '5': 7 if a != 'adim' else 6, '3': third, '7': 10, '2': 2, '4': 5, '6': 9, '9': 14, '1': 11}
    for x in pat:
        if x == '-': ev[-1][1] += 1
        elif x == '.': ev.append([None, 1])
        else: ev.append([b+M[x], 1])
    return seq(ins, ev)
def arp(c, pat='x---------------', lo=48, ins=None):
    r, a, s = ch(c); n = at(r, lo); ev = []
    for x in pat:
        if x == '-': ev[-1][1] += 1
        elif x == '.': ev.append([None, 1])
        else: ev.append([n+(12 if x == 'X' else 0), 1])
    return seq(ins or a, ev)
def drum(pat, c=None, lo=48, stab=False):
    """k kick s snare h hat H open hat t tom i tick o tock c clang u thump z zap; a = chord arp / stab in the gaps, - hold"""
    I = dict(k='kick', s='snare', h='hat', H='ohat', t='tom', i='tick', o='tock', c='clang', u='thump', z='zap'); o = []; cur = None; ev = []
    if c: r, a, s = ch(c); n = nn(at(r, lo)); ai = s if stab else a
    for x in pat:
        if x == '-': ev[-1][2] += 1
        elif x == '.': ev.append(['r', None, 1])
        elif x == 'a': ev.append([n, ai, 1])
        elif x == 'A': ev.append([nn(at(r, lo)+12), ai, 1])
        else: ev.append(['c4', I[x], 1])
    for n_, i_, l in ev:
        if i_ and i_ != cur: o.append('i'+i_); cur = i_
        o.append('%s:%d' % (n_, l))
    return ' '.join(o)
def mel(ins, s): return 'i%s %s' % (ins, s)
def title():
    s = Song('title', 6); P = ['Dm', 'Bb', 'F', 'C', 'Gm', 'Dm', 'A', 'A']
    for c in P[:4]: s.bar(bass(c, '0---------------', 'swp', 26), arp(c, 'x---------------', 50), mel('tarp', '%s:2 %s %s %s %s %s %s %s' % tuple(nn(at(ch(c)[0], 60)+k) for k in (0, 7, 12, 7, 14, 7, 12, 7))))
    s.mark()
    L1 = ['a4:6 d5:2 f5:4 e5:4', '~d5:4 f5:4 bb4:8', 'c5:6 f5:2 a5:4 g5:4', '~e5:12 c5:4', 'd5:6 g5:2 bb5:4 a5:4', '~f5:8 d5:4 f5:4', 'e5:6 c#5:2 a4:4 c#5:4', 'e5:12 r:4']
    for c, l in zip(P, L1): s.bar(bass(c, '0-0-8-0-0-0-8-5-'), mel('lead', l), drum('k---a-a-s---a-h-', c, 50))
    L2 = ['f5:2 e5 d5:4 a5:6 g5:2', 'f5:4 d5:4 bb4:4 d5:4', 'a5:2 g5 f5:4 c6:6 bb5:2', 'g5:4 e5:4 c5:4 e5:4', 'bb5:2 a5 g5:4 d6:6 c6:2', 'a5:4 f5:4 d5:4 f5:4', 'c#6:4 a5:4 e5:4 a5:4', '~a5:14 r:2']
    for c, l in zip(P, L2): s.bar(bass(c, '00880088008800855'[:16]), mel('lead', l), drum('k-h-s-hak-k-s-ha', c, 50))
    for c in ['Bb', 'C', 'Dm', 'Dm', 'Bb', 'C', 'A', 'A']: s.bar(bass(c, '0--0--0-0--0--8-'), arp(c, 'x--x--x-X--X--x-', 55), drum('k-a-s-a-k-a-s-aa', c, 50))
    return s
def coral():
    s = Song('coral', 6); P = ['D', 'A', 'Bm', 'G']; B = '0.080.080.080858'
    for c in P: s.bar(bass(c, B), arp(c, 'x--x--x--x--x-x-', 50), drum('k---h---k---h-h-'))
    s.mark()
    A1 = ['a4:3 d5 f#5:2 a5:4 f#5', 'e5:3 c#5 a4:2 e5:4 ~f#5', 'd5:3 f#5 b5:2 a5:4 f#5', 'g5:3 f#5 e5:2 d5:4 e5']
    A1 = ['a4:3 d5:3 f#5:2 a5:6 f#5:2', 'e5:3 c#5:3 a4:2 e5:6 ~f#5:2', 'd5:3 f#5:3 b5:2 a5:6 f#5:2', 'g5:3 f#5:3 e5:2 d5:4 e5:4']
    A2 = ['a4:3 d5:3 f#5:2 a5:4 d6:4', 'c#6:6 b5:2 a5:4 e5:4', 'b5:3 a5:3 f#5:2 d5:4 f#5:4', 'e5:6 ~d5:10']
    for A in (A1, A2):
        for c, l in zip(P, A): s.bar(bass(c, B), mel('lead', l), drum('k-a-s-a-k-aks-a-', c, 50))
    Q = ['Em', 'G', 'D', 'A', 'Em', 'G', 'A', 'A']; BB = ['g5:4 f#5:2 e5:2 b5:8', 'a5:2 g5:2 f#5:2 g5:2 d5:8', 'f#5:4 e5:2 d5:2 a5:8', 'g5:2 f#5:2 e5:2 f#5:2 c#5:8', 'e5:2 g5:2 b5:2 e6:6 d6:4', '~b5:4 g5:4 d5:4 g5:4', 'a5:12 e5:4', 'c#6:8 ~a5:8']
    for c, l in zip(Q, BB): s.bar(bass(c, '0-000-8-0-000-85'), mel('lead2', l), drum('k-h-s-h-kkh-s-hH', c, 50))
    for c in P*2: s.bar(bass(c, B), arp(c, 'xXxxXxxXxxXxxXxX', 50, 'oct'), drum('k-a-s-a-k-a-saa-', c, 50))
    return s
def clock():
    s = Song('clock', 6, bar=12); T = 'i-o-i-o-i-o-'; P = ['Em', 'C', 'Am', 'B', 'Em', 'G', 'Am', 'B']
    O = lambda c: seq('pling', [(at(ch(c)[0], 48)+k, 1) for k in ((0, 7, 12, 3 if 'm' in c else 4, 7, 12)*2)])
    for c in P[:4]: s.bar(bass(c, '0-----5-----', 'bassn'), O(c), drum(T))
    s.mark()
    M = ['e5:3 g5:3 b5:3 g5:3', 'c6:4 b5:2 g5:6', 'a5:3 c6:3 e6:3 c6:3', 'd#6:4 b5:2 f#5:6', 'e6:3 d6:3 b5:3 g5:3', 'd6:4 b5:2 g5:6', 'c6:3 a5:3 e5:3 a5:3', 'b5:9 r:3']
    for c, l in zip(P, M): s.bar(bass(c, '0--5--8--5--', 'bassn'), mel('bell', l), drum('u-iao-c-iao-', c, 52, True))
    for c in P: s.bar(bass(c, '0-80-50-80-5', 'bass'), O(c), drum('k-is-ik-ks-c', c, 52))
    Q = ['Am', 'Em', 'F', 'B', 'Am', 'Em', 'C', 'B']; N = ['c6:6 b5:3 a5:3', 'b5:6 g5:3 e5:3', 'a5:6 c6:3 f6:3', '~e6:3 d#6:3 b5:6', 'e6:6 d6:3 c6:3', 'b5:3 e6:3 g6:6', 'e6:6 ~c6:6', 'b5:6 ~d#6:6']
    for c, l in zip(Q, N): s.bar(bass(c, '0-0-5-0-0-3-', 'bass'), mel('lead', l), drum('k-aas-k-aas-', c, 52, True))
    return s
def storm():
    s = Song('storm', 5); P = ['Cm', 'Cm', 'Ab', 'Bb', 'Cm', 'Cm', 'Fm', 'G']
    s.bar(bass('Cm', '0000000000000000', 'acid'), mel('wave_', 'c4:16'), drum('k---k---k---k-k-')); s.bar(bass('Cm', '0080003000800050', 'acid'), mel('wave_', 'c4:16'), drum('k---k---k-k-kkkk'))
    s.mark()
    M = ['c5:4 d#5:2 g5:6 f5:4', 'd#5:2 f5 d#5 d5 c5:8', 'g#5:6 g5:2 d#5:4 c5:4', 'd5:4 f5:4 a#5:8', 'c6:4 a#5:2 g5:6 f5:4', 'd#5:2 f5 g5 a#5 c6:8', 'g#5:4 g5:2 f5:2 c6:8', '~b5:12 g5:4']
    for r in (0, 1):
        for i, (c, l) in enumerate(zip(P, M)): s.bar(bass(c, '0080003000800857', 'acid'), mel('lead2' if r else 'lead', l), drum('k-h-s-h-k-k-s-hH' if i % 4 != 3 else 'k-h-s-ssk-s-ssss', c))
    for i, c in enumerate(['Ab', 'Bb', 'Cm', 'Cm', 'Ab', 'Bb', 'G', 'G']): s.bar(bass(c, '00.00.00.00.0080', 'acid'), arp(c, 'x-x-X-x-x-X-x-X-', 48), drum('k-a-s-a-kka-s-aa', c, 48, True))
    for i, (c, l) in enumerate(zip(['Fm', 'Fm', 'Cm', 'Cm', 'Ab', 'Fm', 'G', 'G'], ['c6:8 g#5:8', 'f5:4 g5:4 g#5:4 c6:4', 'd#6:8 ~d6:4 c6:4', 'g5:16', 'c6:4 d#6:4 g#6:8', '~g6:4 f6:4 c6:8', 'd6:8 b5:8', 'g5:4 b5:4 d6:4 g6:4'])): s.bar(bass(c, '0-0-0-0-0-0-0-85', 'bass'), mel('swp', l), drum('u-------s-----t-' if i < 6 else 'k-k-k-k-kkkkssss'))
    return s
def ink():
    s = Song('ink', 7, swing=1); P = ['Gm7', 'C7', 'F', 'Dm7', 'Gm7', 'C7', 'F', 'F']; W = ['0-3-5-6-7-6-5-3-', '0-3-5-7-8-7-5-3-', '0-3-5-6-8-6-5-3-', '0-3-5-3-7-5-3-2-']
    cb = lambda i: 'h---h-h-h---h-h-' if i % 2 == 0 else 'h---s-h-h-h-s-h-'
    for i in range(4): s.bar(bass(P[i], W[i], 'walk', 28), 'r:16', drum(cb(1)))
    s.mark()
    M = ['r:2 d5:1 f5:1 g5:2 a#5:2 r:2 a5:2 g5:2 f5:2', 'e5:2 g5:1 e5:1 c5:4 r:2 a#4:2 c5:2 e5:2', 'f5:2 a5:1 f5:1 c5:2 a4:2 r:2 c5:2 f5:2 g5:2', '~a5:4 g#5:2 g5:2 f5:4 d5:4',
         'r:2 g5:1 a#5:1 d6:2 c6:2 r:2 a#5:2 a5:2 g5:2', 'e5:1 f5:1 g5:2 a#5:2 g5:2 e5:4 c5:4', 'f5:2 r:2 f5:2 r:2 a5:2 g5:2 f5:4', 'r:4 c5:2 d5:2 d#5:2 e5:2 ~f5:4']
    for i, (c, l) in enumerate(zip(P, M)): s.bar(bass(c, W[i % 4], 'walk', 28), mel('piano', l), drum(cb(i)))
    comp = lambda c: arp(c, '..x-..x-.x-..x--', 50, ch(c)[2])
    for i, (c, l) in enumerate(zip(P, M)): s.bar(bass(c, W[(i+1) % 4], 'walk', 28), mel('flute', l), drum('h-a-s-ahh-a-s-a-', c, 50, True))
    for i, c in enumerate(['Bb', 'Bdim', 'F', 'D7', 'Gm7', 'C7', 'F', 'C7']): s.bar(bass(c, '0---5---0---5-6-', 'tuba', 28), comp(c), drum('k---s---k-k-s-tt' if i % 4 == 3 else 'k---s---k---s---'))
    return s
def ready():
    s = Song('ready', 5); P = ['Am', 'F', 'C', 'G']
    run = lambda c, o=0: seq('chip', [(at(ch(c)[0], 57)+o+k, 1) for k in ((0, 7, 12, 3 if 'm' in c else 4, 7, 12, 16 if 'm' not in c else 15, 12)*2)])
    for c in P: s.bar(bass(c, '0.8.0.8.0.8.0.8.', 'bassn', 28), run(c), drum('z---z---z---z-z-'))
    s.mark()
    M = ['a5:2 a5:1 e5:1 a5:2 c6:2 b5:2 a5:2 g5:2 e5:2', 'f5:2 f5:1 c5:1 f5:2 a5:2 g5:2 f5:2 e5:2 c5:2', 'g5:2 g5:1 e5:1 g5:2 c6:2 e6:4 d6:2 c6:2', 'b5:2 b5:1 g5:1 d6:2 b5:2 g5:2 a5:2 b5:4']
    M2 = ['e6:2 d6:1 c6:1 a5:4 e6:2 d6:1 c6:1 a5:4', 'c6:2 a#5:1 a5:1 f5:4 a5:2 c6:2 f6:4', 'e6:3 d6:3 c6:2 g5:4 c6:4', 'd6:3 c6:3 b5:2 g5:4 ~a5:4']
    for m in (M, M2):
        for c, l in zip(P, m): s.bar(bass(c, '00880088008808 5'.replace(' ', '8'), 'bassn', 28), mel('chipv', l), drum('k-h-s-h-k-h-s-hh', c))
    for k in range(2):
        for c in ['F', 'G', 'Em', 'Am']: s.bar(bass(c, '0-0-8-0-0-0-8-5-', 'bass', 28), run(c, 12 if k else 0), drum('k-a-s-a-kka-s-aa', c, 52))
    for i, c in enumerate(['Am', 'Am', 'E', 'E']): s.bar(bass(c, '0...0...0...0.0.', 'zap', 36), mel('chip', 'a5:1 r r a5 r r a5 r r a5 r r a5 r c6 r' if i < 2 else 'g#5:1 r r g#5 r r b5 r r b5 r r e6 r d6 r'), drum('z.z.zzz.z.z.z.zz'))
    return s
def seam():
    s = Song('seam', 6); P = ['Cm', 'Ab', 'Eb', 'Bb', 'Cm', 'Ab', 'Fm', 'G']
    fa = lambda c: seq('tarp', [(at(ch(c)[0], 60)+k, 1) for k in ((0, 7, 12, 3 if 'm' in c else 4)*4)])
    for c in P[:4]: s.bar(bass(c, '0-------0-------', 'swp'), fa(c), 'r:16')
    s.mark()
    M = ['g5:8 ~g#5:4 g5:4', '~d#5:8 c5:8', 'a#5:8 ~c6:4 a#5:4', '~f5:12 d5:4', 'd#5:4 g5:4 c6:8', '~d#6:6 d6:2 c6:8', 'g#5:4 c6:4 f6:8', '~d6:8 b5:8']
    for c, l in zip(P, M): s.bar(bass(c, '0-0---8-0-0---5-'), mel('lead2', l), drum('u---h-h-s---h-hh', c))
    for c, l in zip(P, M): s.bar(bass(c, '0-008-0-0-008-58'), mel('lead', l), drum('k-a-s-a-k-aks-aa', c, 48))
    for c in ['Ab', 'Bb', 'Cm', 'Cm', 'Ab', 'Bb', 'G', 'G']: s.bar(bass(c, '0-0-0-0-0-0-8-8-'), arp(c, 'x-xx-xx-X-XX-XX-', 48), drum('k-h-s-h-k-k-s-tt', c, 48))
    for c in P: s.bar(bass(c, '0080008000800085'), fa(c), drum('k-a-s-a-kka-saaa', c, 48))
    return s
def bossm():
    s = Song('boss', 5); s.mark(); R = ['Em', 'Em', 'F', 'Em', 'Em', 'Em', 'G', 'F']; B = '0003008000050030'
    for i, c in enumerate(R): s.bar(bass(c, B, 'acid'), arp(c, 'x..x..x...x.x...', 52, ch(c)[2]), drum('k-h-k-h-k-h-k-hh'))
    M = ['e5:2 e5:1 g5:1 b5:4 ~a#5:4 b5:4', 'e6:4 ~d#6:2 e6:2 b5:8', 'f5:2 a5:2 c6:4 ~e6:4 f6:4', 'e6:12 ~b5:4', 'g5:2 g5:1 b5:1 e6:4 ~d6:4 b5:4', 'a#5:4 b5:4 e6:8', 'd6:4 b5:4 g5:8', 'f6:4 ~e6:4 c6:4 a5:4']
    for r in (0, 1):
        for i, (c, l) in enumerate(zip(R, M)): s.bar(bass(c, B, 'acid'), mel('lead2' if r else 'lead', l), drum('k-h-s-h-k-k-s-hH' if i % 4 != 3 else 'k-s-k-s-kkssssss'))
    for c in ['Am', 'Am', 'Em', 'Em', 'C', 'D', 'B', 'B']: s.bar(bass(c, '0-00-00-0-00-080', 'bass'), arp(c, 'xxXxxXxxXxxXxXxX', 50, 'oct'), drum('k-a-s-a-k-a-s-ss', c, 50, True))
    return s
def story():
    s = Song('story', 8); P = ['Am', 'F', 'C', 'G', 'Dm', 'Am', 'E', 'E']; s.mark()
    M = ['r:8 e5:4 a5:4', '~g5:8 f5:4 c5:4', 'e5:12 g5:4', '~d5:12 r:4', 'f5:4 a5:4 d6:8', '~c6:6 b5:2 a5:8', 'g#5:8 b5:4 e5:4', '~e5:16']
    for c, l in zip(P, M): s.bar(bass(c, '0---------------', 'swp', 28), mel('soft', l), mel('tarp', '%s:2 %s %s %s %s %s %s %s' % tuple(nn(at(ch(c)[0], 57)+k) for k in (0, 7, 12, 3 if 'm' in c else 4, 7, 12, 7, 3 if 'm' in c else 4))))
    for c, l in zip(P, M): s.bar(bass(c, '0-----5-----8---', 'swp', 28), mel('flute', l), arp(c, 'x-------x-------', 45, 'padn'))
    return s
def end():
    s = Song('end', 6); P = ['F', 'C', 'Dm', 'Bb', 'F', 'C', 'Bb', 'C']
    I = lambda c: mel('tarp', '%s:2 %s %s %s %s %s %s %s' % tuple(nn(at(ch(c)[0], 60)+k) for k in (0, 7, 12, 3 if 'm' in c else 4, 7, 12, 7, 12)))
    for c in P[:4]: s.bar(bass(c, '0---------------', 'swp', 28), 'r:16', I(c))
    M = ['c5:6 f5:2 a5:8', '~g5:6 e5:2 c5:8', 'f5:6 a5:2 d6:8', '~c6:4 a#5:4 f5:8', 'a5:6 c6:2 f6:8', '~e6:6 d6:2 c6:8', 'd6:4 c6:4 a#5:4 a5:4', '~g5:12 r:4']
    for c, l in zip(P, M): s.bar(bass(c, '0-------8-------', 'swp', 28), mel('soft', l), I(c))
    s.mark()
    for c, l in zip(P, M): s.bar(bass(c, '0---0-0-8---0-5-'), mel('lead', l), drum('k---a-a-s---a-aa', c, 50))
    N = ['f6:4 e6:2 f6:2 c6:8', 'g5:4 c6:4 e6:8', 'f6:4 e6:2 d6:2 a5:8', '~a#5:4 d6:4 f6:8', 'a6:4 g6:2 f6:2 c6:8', 'e6:4 f6:2 g6:2 c6:8', 'd6:4 f6:4 a#6:4 a6:4', '~g6:16']
    for c, l in zip(P, N): s.bar(bass(c, '0-0-8-0-0-0-8-85'), mel('lead2', l), drum('k-a-s-a-k-aas-a-', c, 50))
    for c in ['Bb', 'C', 'Dm', 'Dm', 'Bb', 'C', 'F', 'F']: s.bar(bass(c, '0-0-8-0-0-0-8-5-'), arp(c, 'x-x-X-x-x-X-x-X-', 48), drum('k-h-s-h-k-k-s-hH', c, 50))
    return s
def over():
    s = Song('over', 7, loop=False)
    s.bar(bass('Am', '0-------0-------', 'swp', 28), mel('lead', 'e5:4 ~d5:4 c5:4 ~a4:4'), arp('Am', 'x-------x-------', 45)); s.bar(bass('E', '0-------5-------', 'swp', 28), mel('lead', 'g#4:8 b4:8'), arp('E', 'x-------x-------', 45)); s.bar(bass('Am', '0---------------', 'swp', 28), mel('lead', 'a4:16'), arp('Am', 'x---------------', 45)); s.bar('r:16', 'r:16', 'r:16')
    return s
SONGS = dict(title=title, coral=coral, clock=clock, storm=storm, ink=ink, ready=ready, seam=seam, boss=bossm, story=story, end=end, over=over)
if __name__ == '__main__':
    for k, f in SONGS.items():
        a = f().asm('x'); n = sum(len(l.split('.byte')[1].split(',')) for l in a.split('\n') if '.byte' in l); print(k, n)
