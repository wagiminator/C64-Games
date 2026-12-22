# D64 builder: any number of files, returns the start track/sector of each file
SPT = [0] + [21]*17 + [19]*7 + [18]*6 + [17]*5
def offs(t, s): return (sum(SPT[1:t]) + s) * 256
def pet(name): return bytes(ord(c.upper()) for c in name)
def build(files, diskname, diskid, il=10):
    """files: (name, bytes, hidden type). returns image, [(t,s)], free blocks"""
    img = bytearray(174848); used = {t: set() for t in range(1, 36)}
    order = list(range(17, 0, -1)) + list(range(19, 36)); starts = []; ents = []
    ti = 0; s = 0
    for name, data, typ in files:
        blocks = [data[i:i+254] for i in range(0, len(data), 254)]; secs = []
        for _ in blocks:
            while True:
                t = order[ti]
                f = [(s+k) % SPT[t] for k in range(SPT[t]) if (s+k) % SPT[t] not in used[t]]
                if f: break
                ti += 1; s = 0
                if ti >= len(order): raise SystemExit('disk full')
            used[t].add(f[0]); secs.append((t, f[0])); s = (f[0] + il) % SPT[t]
        for i, (b, (t, ss)) in enumerate(zip(blocks, secs)):
            o = offs(t, ss)
            img[o:o+2] = bytes(secs[i+1]) if i+1 < len(secs) else bytes([0, len(b)+1])
            img[o+2:o+2+len(b)] = b
        starts.append(secs[0]); ents.append((name, secs[0], len(secs), typ))
    dsec = [1, 4, 7, 10, 13, 16]; nd = (len(ents) + 7) // 8
    for d in range(nd):
        b = bytearray(256)
        b[0:2] = bytes([18, dsec[d+1]]) if d+1 < nd else bytes([0, 255])
        for i, (nm, (t, ss), n, typ) in enumerate(ents[d*8:d*8+8]):
            e = i*32; b[e+2] = typ; b[e+3] = t; b[e+4] = ss
            b[e+5:e+21] = pet(nm)[:16].ljust(16, b'\xa0'); b[e+30] = n & 255; b[e+31] = n >> 8
        img[offs(18, dsec[d]):offs(18, dsec[d])+256] = b; used[18].add(dsec[d])
    used[18].add(0)
    b = bytearray(256); b[0:4] = bytes([18, 1, 0x41, 0]); free = 0
    for t in range(1, 36):
        fr = [x for x in range(SPT[t]) if x not in used[t]]
        if t != 18: free += len(fr)
        bits = sum(1 << x for x in fr)
        b[4*t:4*t+4] = bytes([len(fr), bits & 255, bits >> 8 & 255, bits >> 16])
    b[0x90:0xa2] = pet(diskname)[:16].ljust(18, b'\xa0'); b[0xa2:0xa4] = pet(diskid)[:2]
    b[0xa4] = 0xa0; b[0xa5:0xa7] = b'2A'; b[0xa7:0xab] = b'\xa0'*4
    img[offs(18, 0):offs(18, 0)+256] = b
    return img, starts, free
