"""Texturen fuer den Raum: Dielenboden, Tischplatte, Wandputz, Granit, Rost. Als lineare float-Bilder (npy)."""
import numpy as np
from scipy.ndimage import gaussian_filter, zoom
def rausch(rng,h,w,sy,sx):
    a=gaussian_filter(rng.standard_normal((h,w)).astype(np.float32),(sy,sx),mode="wrap"); return a/a.std()
def holz(h,w,dielen,seed,basis,streu=.16):
    rng=np.random.default_rng(seed); out=np.zeros((h,w,3),np.float32); bh=h//dielen
    fein=rausch(rng,h,w,.7,38); mittel=rausch(rng,h,w,2.2,130); grob=rausch(rng,h,w,9,300)
    for i in range(dielen):
        y0,y1=i*bh,(i+1)*bh if i<dielen-1 else h
        s=rng.integers(0,w); t=1+streu*rng.uniform(-1,1); f=np.roll(fein[y0:y1],s,1)*.055+np.roll(mittel[y0:y1],s*2,1)*.085+np.roll(grob[y0:y1],s*3,1)*.07
        c=np.array(basis,np.float32)*(1+streu*.25*np.array([rng.uniform(-1,1),rng.uniform(-.4,.4),rng.uniform(-1,1)]))
        out[y0:y1]=(c*t)[None,None]*np.exp(f)[...,None]
        if dielen>1: out[y0:y0+2]*=.28; out[y1-1:y1]*=.45; x=rng.integers(0,w); out[y0:y1,x:x+3]*=.3
    return np.clip(out,0,1)
np.save("/home/user/tex/boden.npy",holz(2048,2048,14,3,(.20,.118,.066)))
np.save("/home/user/tex/tisch.npy",holz(1024,2048,3,5,(.17,.095,.052),.08))
rng=np.random.default_rng(1)
w=np.exp(.045*rausch(rng,1024,1024,3,3)+.030*rausch(rng,1024,1024,22,22)+.022*rausch(rng,1024,1024,90,90))
np.save("/home/user/tex/wand.npy",np.clip(w[...,None]*np.array([.215,.185,.160],np.float32),0,1).astype(np.float32))
g=rausch(rng,1024,1024,1.1,1.1); g2=rausch(rng,1024,1024,2.4,2.4); base=.028+.012*np.clip(g,0,3)+.05*(g2>2.0)+.02*np.clip(g2,0,2)
np.save("/home/user/tex/granit.npy",np.clip(base[...,None]*np.array([1,1,1.04],np.float32),0,1).astype(np.float32))
r1=rausch(rng,1024,1024,40,40);r2=rausch(rng,1024,1024,9,9);r3=rausch(rng,1024,1024,1.5,1.5); m=np.clip(.5+.28*r1+.2*r2+.1*r3,0,1)[...,None]
np.save("/home/user/tex/rost.npy",(m*np.array([.30,.105,.035],np.float32)+(1-m)*np.array([.105,.035,.016],np.float32)).astype(np.float32))
