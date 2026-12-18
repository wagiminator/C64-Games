# Build the distribution images from the assembled game (build/fleetfoot.prg):
#   build/fleetfoot_ip.prg  crunched in-place image (used by disk, cartridge and tape)
#   build/fleetfoot.d64     1541 disk with the 2-bit fastloader
#   build/fleetfoot.bin     64 KB Magic Desk ROM image (8 banks of 8 KB)
#   build/fleetfoot.crt     the same as VICE CRT file (hardware type 19)
import subprocess, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
B = os.path.join(ROOT, 'build')
TS = os.environ.get('TSCRUNCH', 'tscrunch')
POL = sys.argv[1] if len(sys.argv) > 1 else '0'
sys.path.insert(0, os.path.dirname(__file__))
import d64 as D64
import crt as CRT

def run(*a, **kw):
    r = subprocess.run(a, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(r.stdout, r.stderr); raise SystemExit(1)
    return r.stdout

# ---- crunch the game into an in-place decrunching image
game = os.path.join(B, 'fleetfoot.prg')
ip = os.path.join(B, 'fleetfoot_ip.prg')
run(TS, '-i', game, ip)
blob = open(ip, 'rb').read()
la = blob[0] | blob[1] << 8
print("game %d bytes -> crunched %d bytes, load $%04x..$%04x" % (os.path.getsize(game), len(blob), la, la + len(blob) - 2))
assert la + len(blob) - 2 < 0xd000

# ---- disk: tiny boot file + data file read by the fastloader
LD = os.path.join(ROOT, 'src', 'loader')
# data file (disk and tape): the loading picture first, streamed straight to its places
# (bitmap $e000-$ffff, screen $c000-$c3ff with the background colour at $c3e8, colours
# $d800-$dbff), then the crunched game; the loaders switch the pointer at the page ends
ART = os.path.join(ROOT, 'tools', 'art')
if os.path.exists(os.path.join(ART, 'loading_bmp.bin')):
    bmp = open(os.path.join(ART, 'loading_bmp.bin'), 'rb').read()      # 8000 bytes
    scr = open(os.path.join(ART, 'loading_scr.bin'), 'rb').read()      # screen, pad, colours, bg
    sc = bytearray(2048)
    sc[0:1000] = scr[:1000]; sc[0x3e8] = scr[2024]; sc[0x400:0x400 + 1000] = scr[1024:2024]
    data = bytes([0x00, 0xe0]) + bmp + bytes(8192 - len(bmp)) + bytes(sc) + blob[2:]
else:
    data = blob
boot = os.path.join(B, 'boot.prg')
run('64tass', '-q', '-C', '-a', '--cbm-prg', '-D', 'POLARITY=%s' % POL, '-D', 'NOREAD=0', '-D', 'GAMELA=%d' % la, '-o', boot,
    '-L', os.path.join(B, 'boot.lst'), 'boot.asm', cwd=LD)
img = D64.build([('fleetfoot', open(boot, 'rb').read(), 10), ('fleetfoot data', data, 14)], 'fleetfoot', 'ff')
open(os.path.join(B, 'fleetfoot.d64'), 'wb').write(img)
open(os.path.join(B, 'fleetfoot_stream.prg'), 'wb').write(data)        # the same stream for the tape
open(os.path.join(B, 'stream.inc'), 'w').write('GAMELA = %d\n' % la)
print("disk ok")

# ---- cartridge: boot code in bank 0, crunched game behind it
cb = os.path.join(B, 'cartboot.bin')
run('64tass', '-q', '-C', '-a', '-b', '-D', 'BLOBLEN=%d' % (len(blob) - 2), '-o', cb,
    '-L', os.path.join(B, 'cart.lst'), 'cart.asm', cwd=LD)
rom = bytearray(65536)
c = open(cb, 'rb').read()
assert len(c) <= 0x400
rom[0:len(c)] = c
assert 0x400 + len(blob) <= 65536
rom[0x400:0x400 + len(blob)] = blob
open(os.path.join(B, 'fleetfoot.bin'), 'wb').write(rom)
open(os.path.join(B, 'fleetfoot.crt'), 'wb').write(CRT.magic_desk_crt(bytes(rom), 'FLEETFOOT'))
print("cartridge ok")
