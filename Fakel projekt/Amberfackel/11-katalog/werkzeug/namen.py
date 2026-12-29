"""Teilenamen aus dem Quelltext der Baugruppe den Koerpern der STEP-Datei zuordnen (gleiche Reihenfolge)."""
import re,json,glob,sys,os
P="/mnt/project-files/"
QUELLE={"glassaeule":"stehlampe-glassaeule","lochblech":"stehlampe-lochblech","produkt":"stehlampe-produkt","glaszylinder":"stehlampe-glaszylinder","glassteine":"stehlampe-glassteine","falten":"stehlampe-faltenhuelle","ecksteine":"stehlampe-ecksteine","jeffart":"tischleuchte-jeffart-glasstein","tischfeuer":"stehlampe-tischfeuer","klein_edelstahl":"tischleuchte-glassaeule","obelisk":"obelisk-leuchte-klein","messerblock":"tischleuchte-messerblock","messerstein":"tischleuchte-messerblock-glassteine"}
def lesen(n):
    fs=[f for f in glob.glob(P+QUELLE[n]+"/03-aufbau/3d-modell/**/main.asm.txt",recursive=True)+glob.glob(P+QUELLE[n]+"/03-aufbau/3d-modell/main.asm*")]
    if not fs: return None
    f=min(fs,key=len); d=os.path.dirname(f)+"/"; a=open(f).read(); U=[]
    for m in re.finditer(r'^\s*use (\w+) = part\("([^"]+)"([^\n]*)\)',a,re.M):
        c=re.search(r'copies:\s*(\d+)',m[3]); U.append((m[1],m[2],int(c[1]) if c else 1,re.sub(r',?\s*copies:\s*\d+','',m[3]).strip(' ,')))
    T={}
    for _,t,_,_ in U:
        if t in T: continue
        g=[x for x in(d+t+".txt",d+t) if os.path.exists(x)]; s=open(g[0]).read() if g else ""
        k=re.search(r'part "([^"]+)"',s); b=re.search(r'designation "([^"]*)"',s); T[t]=(k[1] if k else t,b[1] if b else "")
    return U,T,f
if __name__=="__main__":
    for n in sys.argv[1:] or QUELLE:
        r=lesen(n)
        if not r: print(n,"kein Quelltext"); continue
        U,T,f=r; t=json.load(open(f"/home/user/netze/{n}.json")); led=sum(x["farbe"]=="#ff9a2e" for x in t); ul=[u for u in U if "led" in u[1].lower()]
        print(n,"Verwendungen ohne LED",sum(u[2] for u in U if u not in ul),"Koerper ohne LED",len(t)-led,"LED-Teile",len(ul),"LED",led)
def koerper(n):
    """Liste je Koerper: (i, verwendung, titel, bezeichnung); LED-Koerper ausgelassen. Stimmt die Zahl nicht, wird None geliefert."""
    r=lesen(n)
    if not r: return None
    U,T,_=r; t=json.load(open(f"/home/user/netze/{n}.json")); 
    if n=="falten": L=[x for x in t if max(b-a for a,b in zip(x["lo"],x["hi"]))>=2.6]
    else: L=[x for x in t if x["farbe"]!="#ff9a2e"]
    X=[]; G={}; MEHR={"ecksteine":{"auflage.part":2,"klebefuge.part":2},"messerstein":{"auflage.part":2,"stossfuge_ganz.part":2,"stossfuge_halb.part":2,"lagerfuge.part":2}}.get(n,{})   # Teile aus mehreren Koerpern
    for u in U:
        if "led" in u[1].lower(): continue
        G.setdefault((u[1],u[3]),[]).extend([(u[0],*T[u[1]])]*u[2]*MEHR.get(u[1],1))   # die STEP-Datei fasst gleiche Teile zusammen
    for g in G.values(): X+=g
    if n=="falten":   # die Huelle steht in der STEP-Datei am Ende
        h=[j for j,x in enumerate(X) if "Hülle" in x[1]][0]; X=X[:h]+X[h+1:]+[X[h]]
    return [(x["i"],*a) for x,a in zip(L,X)] if len(L)==len(X) else None
