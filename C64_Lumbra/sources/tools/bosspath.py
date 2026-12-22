#!/usr/bin/env python3
"""Simulates the movement of the bosses (arena.asm): finds paths on which the next
picture of the boss is always drawn in time, so that it never has to wait."""
import itertools
AROWS=7
def sim(path,y0,ex,h,loops=3,full=False):
    P=[(f,round(vx*32)*8,round(vy*32)*8) for f,vx,vy in path]
    x,y=330*256,y0*256; fc=(None,None); bc=(None,None); row=None; hold=0; vx,vy=-256,0; phase=2; pt=1; pi=0
    waits=0; seq=[]; loop=0; n=0; ws=[]
    cell=lambda x,y:(x>>11,y>>11)
    while True:
        n+=1
        if n>20000: return 999,ws
        # arena_work
        if hold: hold-=1
        elif row is not None:
            row+=AROWS
            if row>=h: row=None
        if phase==2:
            if (x>>8)<ex: phase=3; pt=1
        else:
            pt-=1
            if pt==0:
                if pi==len(P):
                    pi=0; loop+=1
                    if loop==loops: return waits,ws
                f,vx,vy=P[pi]; pi+=1; pt=f
        nx,ny=x+vx,y+vy; c=cell(nx,ny); ok=c==fc
        if not ok:
            if c==bc and row is None: fc,bc=c,fc; hold=1; ok=True; bc_shown=True
            else:
                if c!=bc: bc=c; row=0
                if phase==3: waits+=1; ws.append((loop,pi,pt)); pt+=1
        if ok:
            x,y=nx,ny
            if row is None:
                lx,ly=x,y
                for _ in range(7):
                    lx+=vx; ly+=vy; c=cell(lx,ly)
                    if c!=fc:
                        if c!=bc: bc=c; row=0
                        break
if __name__=='__main__':
    import re,sys
    sys.path[:0]=['tools','levels']
    import lvl
    got={}
    def boss(L,n,sky,path,wl,ws,hp,y0,ex,parts=(),data=None,**k):
        got[n]=(path,y0,ex); raise StopIteration
    lvl.boss=boss
    H={1:18,2:20,3:19,4:17,5:20,6:19}
    for n in range(1,7):
        src=open(f'levels/level{n}.py').read(); i=src.index('boss(L, ')
        m=re.search(r"\[(\(\d+, [-\d.]+, [-\d.]+\)(?:, )?)+\]",src[i:]); path=eval(m.group(0))
        t=re.search(r"\], (\d+), (\d+), (\d+), \[",src[i:]); hp,y0,ex=map(int,t.groups())
        w,ws=sim(path,y0,ex,H[n]); print(n,path,y0,ex,'waits',w,ws[:8])
