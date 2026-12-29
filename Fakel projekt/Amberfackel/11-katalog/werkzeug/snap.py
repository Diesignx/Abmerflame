"""Arbeitsstand der Leuchtenordner lokal spiegeln (nur Text, Bilder, PDF, CSV). Meldet, was sich geaendert hat."""
import os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor
Q="/mnt/project-files/"; Z="/home/user/snap/"
D=["stehlampe-glassaeule","stehlampe-lochblech","stehlampe-produkt","stehlampe-glaszylinder","tischleuchte-jeffart-glasstein",
"stehlampe-ecksteine","stehlampe-faltenhuelle","stehlampe-glassteine","stehlampe-tischfeuer","tischleuchte-glassaeule",
"obelisk-leuchte-klein","tischleuchte-messerblock","tischleuchte-messerblock-glassteine","stehlampe-jeffart-glasstein","vergleich","stromlaufplan"]
E=(".md",".csv",".png",".jpg",".pdf",".json",".mp4",".txt")
AUS=("/project/","/generator/","/werkzeug/","/kicad/","__pycache__","/quellen/")
def liste(d):
    r=[]
    for w,_,fs in os.walk(Q+d+"/"):
        for f in fs:
            p=os.path.join(w,f)
            if not f.lower().endswith(E): continue
            if f.endswith(".md")==False and any(a in p for a in AUS): continue
            r.append(p)
    return r
def kop(p):
    z=Z+p[len(Q):]
    s=os.stat(p)
    if os.path.exists(z):
        t=os.stat(z)
        if t.st_size==s.st_size and abs(t.st_mtime-s.st_mtime)<2: return None
        a="geaendert"
    else: a="neu"
    os.makedirs(os.path.dirname(z),exist_ok=True); shutil.copy2(p,z); return (a,p[len(Q):])
ds=sys.argv[1:] or D
for d in ds:
    if not os.path.isdir(Q+d): print("fehlt",d); continue
    l=liste(d)
    with ThreadPoolExecutor(16) as ex: r=[x for x in ex.map(kop,l) if x]
    ist={p[len(Q):] for p in l}
    weg=[]
    for w,_,fs in os.walk(Z+d):
        for f in fs:
            p=os.path.join(w,f)[len(Z):]
            if p not in ist: weg.append(p); os.remove(Z+p)
    print(f"{d}: {len(l)} Dateien, neu {sum(a=='neu' for a,_ in r)}, geaendert {sum(a=='geaendert' for a,_ in r)}, weg {len(weg)}")
    if sum(a=='geaendert' for a,_ in r) and len(r)<40:
        for a,p in r: print("   ",a,p)
