"""Baut den Leuchtenkatalog: liest die Leuchtenordner, schreibt HTML, druckt es mit Chrome als PDF und setzt die Plaene als Vektorgrafik ein.
Aufruf: build.py [--nur key,key] [--aus datei.pdf]"""
import sys,os,re,json,html,subprocess,time,argparse,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from daten import *; from texte import LEUCHTEN,STROMLAUF
from PIL import Image; import numpy as np
HIER=os.path.dirname(os.path.abspath(__file__))+"/"; BI="/home/user/bilder/"; W="/home/user/web/"; os.makedirs(W+"img",exist_ok=True)
import hashlib
ap=argparse.ArgumentParser(); ap.add_argument("--nur",default=""); ap.add_argument("--aus",default="/home/user/web/katalog.pdf"); ap.add_argument("--ohnepdf",action="store_true"); A=ap.parse_args()
STAND="27.12.2026"; FUSS=f"Amberfackel Leuchtenkatalog. Entwurf, Stand {STAND}. Nichts davon ist gebaut oder gemessen."
esc=lambda s:html.escape(str(s),quote=True)
def bild(src,name,bpx,q=78,kasten=None,grund=(250,247,242),hoechst=None):
    """verkleinerte JPEG-Kopie, nur neu wenn die Quelle neuer ist"""
    if not os.path.exists(src): return None
    z=W+"img/"+name+"_"+hashlib.md5(f"{bpx}{q}{kasten}{hoechst}".encode()).hexdigest()[:5]+".jpg"
    if not os.path.exists(z) or os.path.getmtime(z)<os.path.getmtime(src) or Image.open(z).width not in(bpx,Image.open(src).width if not kasten else -1):
        im=Image.open(src)
        if im.mode in("RGBA","LA","P"): im=im.convert("RGBA"); g=Image.new("RGBA",im.size,grund+(255,)); g.alpha_composite(im); im=g
        im=im.convert("RGB")
        if kasten: im=im.crop(kasten)
        if im.width>bpx: im=im.resize((bpx,round(im.height*bpx/im.width)),Image.LANCZOS)
        im.save(z,quality=q,subsampling=0 if q>85 else 2)
    im=Image.open(z); return "img/"+os.path.basename(z)+"?"+str(int(os.path.getmtime(z))),im.width,im.height
def img(t,stil="",alt=""): return f'<img src="{t[0]}" style="{stil}" alt="{esc(alt)}">' if t else ""
def rand_weg(src,name,bpx,rand=18,q=88):
    """CAD-Bild auf den Inhalt beschneiden"""
    if not os.path.exists(src): return None
    im=Image.open(src).convert("RGB"); a=np.asarray(im).astype(int); m=(np.abs(a-a[2,2]).sum(-1)>24); y=np.where(m.any(1))[0]; x=np.where(m.any(0))[0]
    if len(y)==0: return bild(src,name,bpx,q)
    k=(max(0,x[0]-rand),max(0,y[0]-rand),min(im.width,x[-1]+rand),min(im.height,y[-1]+rand)); return bild(src,name,bpx,q,kasten=k)
def kopf(nr,name,titel): return f'<div class="kopf"><b>{nr}</b><span>{esc(name)}</span><span class="r">{esc(titel)}</span></div>'
def fuss(): return f'<div class="fuss"><span>{FUSS}</span><span class="pn"></span></div>'
def seite(inhalt,klasse="",sid="",kopfz="",fussz=None): return f'<section class="seite {klasse}" {f"id={sid}" if sid else ""}>{kopfz}{inhalt}{fuss() if fussz is None else fussz}</section>'
def fluss(bl,nr,name,titel,sid,spalten=3,klasse="",kopfzeile="",h2=None): return f'<div class="fluss {klasse}" id="{sid}" data-spalten="{spalten}" data-nr="{nr}" data-name="{esc(name)}" data-titel="{esc(titel)}" data-h2="{esc(titel if h2 is None else h2)}" data-klasse="{klasse}" data-fuss="{esc(FUSS)}">{kopfzeile}{"".join(bl)}</div>'
ENTW=re.compile(r"^\*\*Entwurf|^Entwurf vom|^\*\*Nichts davon")
PUTZ=[(r"ist (nur )?die mittlere Spalte",r"ist \1die Spalte „So ist es gezeichnet“"),(r", vom Nutzer am [\d.]+ gewählt",""),(r" \(vom Nutzer am [\d.]+ gewählt\)",""),(r"\(`04-materialliste/`\)",""),(r"\s+\(`[^`]*\.md`\)","")]
def putz(s):
    for a,b in PUTZ: s=re.sub(a,b,s)
    return s
def tab_html(kopfz,zeilen,weit=False):
    if not weit and max(len(kopfz),1)>=4 and any(kopfz) and sum(len(c) for r in zeilen for c in r)/max(1,len(zeilen))>70:   # breite Tabelle in schmaler Spalte: je Zeile ein kleiner Absatz
        o=[]
        for r in zeilen:
            o.append(f'<div class="b p karte"><b>{inline(putz(r[0]))}</b>'+"".join(f'<div><span>{inline(kopfz[i])}:</span> {inline(putz(c))}</div>' for i,c in enumerate(r) if i and c and i<len(kopfz))+"</div>")
        return o
    n=max(len(kopfz),max((len(r) for r in zeilen),default=0)); 
    if n==0: return []
    g=[max(4,min(60,max([len(r[i]) if i<len(r) else 0 for r in zeilen]+[len(kopfz[i]) if i<len(kopfz) else 0])))**.62 for i in range(n)]; gt=" ".join(f"{x:.2f}fr" for x in g); o=[]
    if any(kopfz): o.append(f'<div class="b tz k kn" style="grid-template-columns:{gt}">'+"".join(f"<div>{inline(c)}</div>" for c in kopfz)+"</div>")
    for r in zeilen: o.append(f'<div class="b tz" style="grid-template-columns:{gt}">'+"".join(f"<div>{inline(c)}</div>" for c in r+[""]*(n-len(r)))+"</div>")
    return o
def block_html(bl,oben=2,weit=False):
    """Bloecke eines Abschnitts als HTML-Bausteine; Ueberschriften ab Stufe `oben` gross"""
    o=[]
    for x in bl:
        if x[0]=="h": o.append(f'<div class="b {"h2" if x[1]<=oben else "h3"} kn">{inline(x[2])}</div>')
        elif x[0]=="p":
            if ENTW.match(x[1]): continue
            o.append(f'<div class="b p{" kn" if x[1].rstrip().endswith(":") else ""}">{inline(putz(x[1]))}</div>')
        elif x[0]=="li": o.append(f'<div class="b li{" n" if x[2] else ""}{" t1" if x[3] else ""}">{f"<span class=z>{x[2]}</span>" if x[2] else ""}{inline(x[1])}</div>')
        elif x[0]=="tab": o+=tab_html(x[1],x[2],weit)
        elif x[0]=="code": o.append(f'<div class="b p"><code>{esc(x[1])}</code></div>')
    return o
def abschn(A,oben=True): 
    o=[]
    for t,bl in A:
        r=block_html(bl)
        if not r: continue
        if t: o.append(f'<div class="b h2 kn">{inline(t)}</div>')
        o+=r
    return o
def schnittseite(l,nr,sid):
    f=BI+l["key"]+"_schnitt"
    if not os.path.exists(f+".json"): return ""
    J=json.load(open(f+".json")); t=bild(f+".png",l["key"]+"_schnitt",1500,q=80,grund=(250,247,242)); FB,FH=265.,160.; e=np.radians(J["el"]); B=J["b1"]-J["b0"]; H=J["h1"]-J["h0"]; s=min(FH/H,138/B); bw,bh=B*s,H*s; x0=(FB-bw)/2; y0=(FH-bh)/2
    px=lambda x:x0+(x-J["b0"])*s; py=lambda y,z:y0+(J["h1"]-(y*np.sin(e)+z*np.cos(e)))*s
    from schnitt_regel import HUELLE
    P=[]
    for ti,n,d in l["labels"]:
        k=[q for q in J["pos"] if q==ti] or [q for q in J["pos"] if q.startswith(ti)]
        if not k: print("Teil fehlt im Schnitt:",l["key"],ti,"| vorhanden:",[q for q in J["pos"]][:60]); continue
        E=[(np.array(a),np.array(b)) for _,a,b in J["pos"][k[0]]]; huelle=bool(HUELLE.search(k[0])) and not re.search("LED|Netzteil|schraube",k[0])
        P.append([n,d,E,huelle,k[0]])
    def anker(p,seite):
        n,d,E,hu,ti=p; vor=-1 if seite=="l" else 1
        if ti in l.get("anker",{}): x,y,z_=l["anker"][ti]; return px(x),py(y,z_)
        if hu:
            E2=[q for q in E if q[1][1]>1] or E; mz=np.median([(a[2]+b[2])/2 for a,b in E2]); a,b=min(E2,key=lambda q:-vor*(q[0][0]+q[1][0])*.5*.2+abs((q[0][2]+q[1][2])/2-mz)); w=b[0]-a[0]; dick=min(2.,w/2)
            if len(E)>1 or w<110: x=(a[0]+b[0])/2+vor*w*.28
            else: x=(a[0]+dick) if seite=="l" else (b[0]-dick)
            y=max(0.,a[1]); return px(x),py(y,(a[2]+b[2])/2 if b[2]-a[2]>4 else b[2])
        a,b=min(E,key=lambda q:(round(q[0][1]/12),abs((q[0][2]+q[1][2])/2-np.mean([(c[2]+g[2])/2 for c,g in E])))); return px((a[0]+b[0])/2+(vor*(b[0]-a[0])*.18 if b[0]-a[0]>40 else 0)),py(a[1],(a[2]+b[2])/2)
    L=[];R=[]; frei=[]
    for p in P:
        m=l["anker"][p[4]][0] if p[4] in l.get("anker",{}) else np.mean([(a[0]+b[0])/2 for a,b in p[2]])
        if not p[3] and m<-9: L.append(p)
        elif not p[3] and m>9: R.append(p)
        else: frei.append(p)
    frei.sort(key=lambda p:-np.mean([(a[2]+b[2])/2 for a,b in p[2]]))
    for i,p in enumerate(frei):
        z=np.mean([(a[2]+b[2])/2 for a,b in p[2]]); nah=lambda S:min([abs(np.mean([(a[2]+b[2])/2 for a,b in q[2]])-z) for q in S] or [1e9])
        (L if (len(L)<len(R) or (len(L)==len(R) and i%2==0)) else R).append(p)
    out=[];sv=[]
    for S,seite_ in((L,"l"),(R,"r")):
        Q=sorted([(anker(p,seite_),p) for p in S],key=lambda q:q[0][1]); ab=15.0; y=[q[0][1]-4 for q in Q]
        for _ in range(300):
            for i in range(len(y)-1):
                d=ab-(y[i+1]-y[i])
                if d>0: y[i]-=d/2; y[i+1]+=d/2
            if y: y[0]=max(0,y[0]); y[-1]=min(FH-11,y[-1])
        kx=x0-13 if seite_=="l" else x0+bw+13
        for (a,p),yy in zip(Q,y):
            if seite_=="l": out.append(f'<div class="lab links" style="left:{kx-52:.1f}mm;top:{yy:.1f}mm"><div class="n">{esc(p[0])}</div><div class="d">{esc(p[1])}</div></div>'); xs=kx+1.6; xk=kx+7
            else: out.append(f'<div class="lab" style="left:{kx:.1f}mm;top:{yy:.1f}mm"><div class="n">{esc(p[0])}</div><div class="d">{esc(p[1])}</div></div>'); xs=kx-1.6; xk=kx-7
            sv.append(f'<polyline points="{xs:.2f},{yy+2.05:.2f} {xk:.2f},{yy+2.05:.2f} {a[0]:.2f},{a[1]:.2f}"/>'); sv.append(f'<circle cx="{a[0]:.2f}" cy="{a[1]:.2f}" r=".95"/>')
    ln="".join(x for x in sv if x.startswith("<poly")); ci="".join(x for x in sv if x.startswith("<circ"))
    svg=f'<svg viewBox="0 0 {FB} {FH}" style="width:{FB}mm;height:{FH}mm"><g fill="none" stroke="#faf7f2" stroke-width=".7" stroke-linejoin="round">{ln}</g><g fill="none" stroke="#211c18" stroke-width=".2" stroke-linejoin="round">{ln}</g><g fill="#211c18" stroke="#fff" stroke-width=".35">{ci}</g></svg>'
    return seite(f'<div class="inhalt"><h2>Aufbau</h2><div class="legende" style="top:2mm;bottom:auto;width:120mm">Aus dem CAD-Modell, vorn aufgeschnitten. Schnittflächen bernsteinfarben, Einbauten ganz.{"<br>Stand vor der Änderung an der Brücke: Lasche, Erdungsbolzen und Ader der Brücke fehlen im Bild." if l["key"] in ("klein_edelstahl","tischfeuer","jeffart") else ""}</div><div class="plan" style="top:15.5mm"><img src="{t[0]}" style="position:absolute;left:{x0:.2f}mm;top:{y0:.2f}mm;width:{bw:.2f}mm;height:{bh:.2f}mm" alt="Schnitt">{svg}{"".join(out)}</div></div>',"aufbau",sid,kopf(nr,l["name"],"Aufbau"))
def planseiten(datei,nr,name,titel,sid,blatt=None):
    import pypdf; n=len(pypdf.PdfReader(datei).pages); o=""
    for i in range(n): o+=seite(f'<div class="inhalt" style="top:13mm;bottom:11.5mm"><div class="planf" data-plan="{esc(datei)}" data-blatt="{i}" style="width:262.2mm;left:1.4mm;right:auto"></div></div>',"plan",sid if i==0 else "",f'<div class="kopf" style="top:5.5mm"><b>{nr}</b><span>{esc(name)}</span><span class="r">{esc(titel)}{f", Blatt {i+1} von {n}" if n>1 else ""}</span></div>',f'<div class="fuss" style="bottom:4mm"><span>{FUSS}</span><span class="pn"></span></div>')
    return o
def bedienbar(D):
    return D["bedienung"]
def kapitel(l,nr):
    D=leuchte(l["ordner"]); k=l["key"]; P_=P+l["ordner"]+"/"; nn=f"{nr:02d}"; name=l["name"]; o=""; T=[("Auf einen Blick",k+"-blick")]
    # Richtpreis immer aus den Kennwerten des Ordners
    for r in D["kennwerte"]:
        m=re.search(r"(\d[\d.]*) bis (\d[\d.]*) €",r[1]) if re.match(r"\W*(Kosten|Richtpreis)",r[0]) else None
        if m:
            neu=f"{m[1]} bis {m[2]} €".replace(".",""); l["fakten"]=[(f[0],neu)+tuple(f[2:]) if f[0]=="Richtpreis" and not l.get("oberflaechen") else f for f in l["fakten"]]; break
    # Aufmacher
    a=bild(BI+k+".jpg",k+"_auf",2480,q=76) or bild(BI+k+"_v.jpg",k+"_aufv",1400)
    fk="".join(f'<div><div class="l">{esc(f[0] if f[0]!="Richtpreis" else "Richtpreis ohne LED-Module")}</div><div class="w">{esc(f[1])}</div>{f"<div class=x>{esc(f[2])}</div>" if len(f)>2 else ""}</div>' for f in l["fakten"])
    o+=f'<section class="seite dunkel auf" id="{k}">{img(a,"","").replace("<img","<img class=voll")}<div class="t"><div class="nr">{nn}</div><div class="art">{esc(l["art"])}</div><h1>{esc(name)}</h1><div class="satz">{esc(l["satz"])}</div></div><div class="fk">{fk}</div><div class="rn">Lichtrechnung aus dem 3D-Modell mit der Flamme der Firmware, kein Foto</div><span class="pn"></span></section>'
    # Auf einen Blick
    n=bild(BI+k+"_nah.jpg",k+"_nah",900,q=78); kw=D["kennwerte"]; lang=sum(len(r[1]) for r in kw)
    kwh="".join(f'<div class="z"><div>{inline(putz(r[0]))}</div><div>{inline(putz(r[1]))}</div></div>' for r in kw)
    mod=f'<div class="z"><div>3D-Modell</div><div><a href="{D["modell"]}" style="color:var(--amber);font-weight:600">{D["modell"]}</a></div></div>' if D["modell"] else ""
    o+=seite(f'{img(n,"").replace("<img","<img class=nah")}<div class="nahbu">Lichtrechnung, kein Foto</div><div class="inhalt pruef"><h2>Auf einen Blick</h2><div class="lead">{esc(l["text"])}</div><div class="pu">{"".join(f"<div>{esc(p)}</div>" for p in l["punkte"])}</div><div class="kw{" eng" if lang>1250 or len(kw)>14 else ""}">{kwh}{mod}</div></div>',"blick",k+"-blick",kopf(nn,name,"Kennwerte"))
    if l.get("oberflaechen"):
        c=""
        for kk,n_,w_,g_,p_ in l["oberflaechen"]:
            q=BI+kk+".jpg"; q=q if os.path.exists(q) else BI+kk+"_v.jpg"; w,h=Image.open(q).size; hh=.655*h; ww=hh*61.7/86; mx=.7043*w; y0=.30*h; t=bild(q,kk+"_ofl",760,q=84,kasten=(int(mx-ww/2),int(y0),int(mx+ww/2),int(y0+hh)))
            c+=f'<div>{img(t,"width:100%;display:block")}<div class="b h3" style="font-size:12pt;padding-top:3mm">{esc(n_)}</div><p style="font-size:8pt;line-height:1.5">{esc(w_)}</p><div class="kw" style="margin-top:2.5mm"><div class="z"><div>Gewicht</div><div>{esc(g_)}</div></div><div class="z"><div>Richtpreis</div><div>{esc(p_)}</div></div></div></div>'
        o+=seite(f'<div class="inhalt pruef"><h2>Vier Oberflächen</h2><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6mm">{c}</div></div>',"",k+"-oberflaechen",kopf(nn,name,"Vier Oberflächen")); T.append(("Vier Oberflächen",k+"-oberflaechen"))
    s=schnittseite(l,nn,k+"-aufbau")
    if s: o+=s; T.append(("Aufbau",k+"-aufbau"))
    # Offene Punkte und nicht bestaetigte Wahl
    from offen import OFFEN; of=OFFEN[k]; z_=lambda X:"".join(f'<div class="ofp"><div class="t">{esc(a)}</div><div>{esc(b)}</div></div>' for a,b in X)
    o+=seite(f'<div class="inhalt pruef"><h2>Offene Punkte</h2><div class="offen{" eng" if len(of["punkte"])>6 else ""}"><div><div class="b h2 kn">Vor dem Bau lösen</div><p class="b p qu">{esc(of["durch"])}. Gemeldet heißt nicht behoben.</p>{z_(of["punkte"])}</div><div><div class="b h2 kn">Noch nicht bestätigt</div><p class="b p qu">{"Im Entwurf so gewählt. Wer es anders will, findet den Weg zurück unter Alternativen oder im Ordner der Leuchte." if of["wahl"] else "Hier ist nichts mehr offen."}</p>{z_(of["wahl"])}{f'<div class="b h2 kn" style="margin-top:5mm">Entschieden am 27.12.2026</div>{z_(of["fest"])}' if of["fest"] else ""}</div></div></div>',"",k+"-offen",kopf(nn,name,"Offene Punkte")); T.append(("Offene Punkte",k+"-offen"))
    # Flamme und Licht
    bb=[]
    for i,e_ in enumerate(l["bilder"]):
        q,cap=e_[:2]; t=bild(q if q.startswith("/") else P_+q,f"{k}_licht{i}",1560,q=76,kasten=e_[2] if len(e_)>2 else None)
        if t: bb.append((t,cap))
    FW,FHm=195.,166.
    def anordnen(X):
        """beste Anordnung der Bilder auf einer Seite: (Flaeche, HTML)"""
        v=[t[2]/t[1] for t,_ in X]
        if len(X)==1: w=min(FW,(FHm-9)/v[0]); return w*w*v[0],f'<figure style="width:{w:.1f}mm">{img(X[0][0])}<div class="bu">{esc(X[0][1])}</div></figure>',""
        h=min(FHm-8,(FW-6*(len(v)-1))/sum(1/x for x in v)); w=min(FW,(FHm-11*len(v)-5*(len(v)-1))/sum(v)); fn=sum(h*h/x for x in v); fu=sum(w*w*x for x in v)
        if fn>=fu: return fn,"".join(f'<figure style="width:{h/x:.1f}mm;flex:none">{img(t)}<div class="bu">{esc(c)}</div></figure>' for (t,c),x in zip(X,v)),""
        return fu,"".join(f'<figure style="width:{w:.1f}mm">{img(t)}<div class="bu">{esc(c)}</div></figure>' for t,c in X),"ueber"
    if bb:
        fl,fig,kl=anordnen(bb); S_=[bb] if len(bb)==1 or fl>.62*FW*FHm else [[x] for x in bb]
        for j,X in enumerate(S_):
            _,fig,kl=anordnen(X); tx=f'<p>{esc(l["licht"])}</p>' if j==0 else f'<p>{esc(X[0][1])}.</p>'
            o+=seite(f'<div class="inhalt"><div class="gr"><div class="tx"><h2>Flamme und Licht</h2>{tx}<p style="margin-top:4mm;font-size:7.2pt;color:#a89b8d">Alle Bilder sind Rechnungen aus dem 3D-Modell, keine Fotos. Glaswerte, Raumlicht und Helligkeit sind angenommen. Wie das Glas wirklich wirkt, zeigt nur ein Muster vor einem LED-Modul.</p></div><div class="bi {kl}">{fig}</div></div></div>',"dunkel licht",k+"-licht" if j==0 else "",kopf(nn,name,"Flamme und Licht"))
        T.append(("Flamme und Licht",k+"-licht"))
    if D["zeichnung"]: o+=planseiten(D["zeichnung"],nn,name,"Zeichnung",k+"-zeichnung"); T.append(("Zeichnung",k+"-zeichnung"))
    for i,(q,cap) in enumerate(l.get("extra",[])):
        if os.path.exists(P_+q+".pdf"): o+=planseiten(P_+q+".pdf",nn,name,cap,f"{k}-extra{i}"); T.append((cap,f"{k}-extra{i}"))
    if D["verdrahtung"]:
        o+=planseiten(D["verdrahtung"],nn,name,"Verdrahtungsplan",k+"-verdrahtung"); T.append(("Verdrahtungsplan",k+"-verdrahtung"))
    # Materialliste
    if D["teile"]:
        bl=[];g=None
        for r in D["teile"]:
            r=(r+[""]*7)[:7]
            if r[0]!=g: g=r[0]; bl.append(f'<div class="b mg kn">{esc(g)}</div>')
            bl.append('<div class="b mz">'+"".join(f"<div>{inline(c)}</div>" for c in r[1:])+"</div>")
        kz='<div class="b mz k kopfzeile"><div>Menge</div><div>Teil</div><div>Maße oder Typ</div><div>Bezug</div><div>Richtpreis</div><div>Hinweis</div></div>'
        o+=fluss(bl,nn,name,"Materialliste",k+"-material",1,"ml",kz); T.append(("Materialliste",k+"-material"))
    # Montage
    cad=[]
    for c in l.get("cad",[]):
        t=rand_weg(P_+("03-aufbau/bilder/"+c if "/" not in c else c)+".png",f"{k}_cad_{c.replace('/','_')}",1000)
        if t: cad.append(f'<div class="b bild"><img src="{t[0]}" alt=""><div class="bu">{esc(CADT.get(c.split("/")[-1],c.replace("-"," ").capitalize()))}</div></div>')
    m=abschn(D["montage"])
    if m: o+=fluss(cad[:-1]+m,nn,name,"Montage",k+"-montage"); T.append(("Montage",k+"-montage"))
    b=abschn(bedienbar(D))
    if b: o+=fluss(cad[-1:]+b,nn,name,"Aufstellen, Bedienen, Prüfen, Pflegen",k+"-bedienung"); T.append(("Aufstellen und Bedienen",k+"-bedienung"))
    # Hinweise und Abweichungen in einem Lauf
    h=abschn(D["hinweise"])
    ab=abschn(D["abweichungen"])
    if ab and D["verlauf"]: ab.append('<div class="b p" style="color:var(--grau);padding-top:2mm">Den Verlauf der Änderungen und Notizen zum 3D-Modell führt die Datei <code>ABWEICHUNGEN.md</code> im Ordner der Leuchte.</div>')
    if ab: h+=['<div class="b h2 kn gross">Abweichungen vom Standard der Amberfackel</div>']+ab
    if h: o+=fluss(h,nn,name,"Hinweise und Abweichungen",k+"-hinweise"); T.append(("Hinweise und Abweichungen",k+"-hinweise"))
    # Alternativen und Abweichungen
    al=[]
    for t,bl in D["alternativen"]: 
        r=block_html(bl,weit=True)
        if r: al+=([f'<div class="b h2 kn">{inline(t)}</div>'] if t else [])+r
    if al: o+=fluss(al,nn,name,"Alternativen",k+"-alternativen",1,"weit"); T.append(("Alternativen",k+"-alternativen"))
    # Eckdaten gegen die Kennwerte pruefen
    alles=" ".join(r[0]+" "+r[1] for r in kw).replace("1.080","1080")+" "+lies(P_+"04-materialliste/materialliste.md").replace("1.080","1080")
    for f in l["fakten"]:
        for z in re.findall(r"\d[\d,.]*",f[1]):
            if z not in alles: print("PRUEFEN",k,f,"Zahl",z,"steht nicht in den Kennwerten")
    return o,T,D
CADT={"ecken-wie-die-steine-abschliessen":"So schließen die Glasbausteine an den Ecken ab","reflektor-vergleich":"Drei Formen des Reflektors im Vergleich, gewählt ist das Pavillondach","vergleich-spitzen":"Drei Spitzen: Aluminium, Edelstahl, Naturstein","einbauten-von-hinten":"Einbauten von hinten, Säule ausgeblendet","einbauten-von-vorn":"Einbauten von vorn, Säule ausgeblendet","saeule-von-oben":"Blick von oben in die Säule","schnitt-von-der-seite":"Schnitt von der Seite","kragen-netzseite":"Kragen, Netzseite","kragen-5-volt-seite":"Kragen, 5-Volt-Seite","unten":"Ansicht von unten","von-hinten":"Ansicht von hinten mit Schalter, Taster und USB-C","ansichten":"Ansichten","kopf-mit-elektronik":"Kopf mit Elektronik","technikring-von-hinten":"Technikring von hinten mit Schalter, Taster und USB-C","druckplatte-schnitt":"Schnitt durch die Druckplatte","glasschacht-von-oben":"Blick von oben in den Glasschacht","sockel-von-oben":"Blick von oben in den Sockel","schnitt":"Schnitt","hinten":"Ansicht von hinten mit Schalter, Taster und USB-C","schnitt-durch-den-schacht-von-oben":"Schnitt durch den Glasschacht, von oben","schnitt-von-links":"Schnitt von links","ohne-block-von-hinten":"Einschub von hinten, Block ausgeblendet","draufsicht-ohne-deckel":"Draufsicht ohne Deckel","sockel-5-volt-seite-von-oben":"Sockel, 5-Volt-Seite von oben","schnitt-durch-den-schaft":"Schnitt durch den Schaft"}
if __name__=="__main__":
    t0=time.time(); nur=[x for x in A.nur.split(",") if x]; K=[l for l in LEUCHTEN if not nur or l["key"] in nur]; teile=[]; TT=[]
    for i,l in enumerate(LEUCHTEN,1):
        if l not in K: continue
        h,T,D=kapitel(l,i); teile.append(h); TT.append((i,l,T,D))
    vor=nach=""
    if not nur: import vorspann; vor,nach=vorspann.bauen(TT,globals())
    open(W+"katalog.css","w").write(open(HIER+"katalog.css").read()); open(W+"katalog.js","w").write(open(HIER+"katalog.js").read())
    open(W+"katalog.html","w").write(f'<!doctype html><html lang="de"><head><meta charset="utf-8"><title>Amberfackel Leuchtenkatalog</title><link rel="stylesheet" href="katalog.css"></head><body>{vor}{"".join(teile)}{nach}<script src="katalog.js"></script></body></html>'); print("HTML",round(time.time()-t0,1),"s")
    if A.ohnepdf: sys.exit()
    r=subprocess.run(["node",HIER+"pdf.cjs",W+"katalog.html",W+"roh.pdf",W+"lage.json"],capture_output=True,text=True,timeout=560); print(r.stdout.strip(),r.stderr.strip()[-600:]); print("Druck",round(time.time()-t0,1),"s")
    import pikepdf; J=json.load(open(W+"lage.json")); pdf=pikepdf.open(W+"roh.pdf"); Q={}; mm=72/25.4
    assert len(pdf.pages)==J["seiten"],(len(pdf.pages),J["seiten"])
    for p in J["plaene"]:
        q=Q.setdefault(p["datei"],pikepdf.open(p["datei"])); s=pdf.pages[p["seite"]]; h=float(s.mediabox[3]); s.add_overlay(q.pages[p["blatt"]],pikepdf.Rectangle(p["x"]*mm,h-(p["y"]+p["h"])*mm,(p["x"]+p["w"])*mm,h-p["y"]*mm))
    nr=J["nr"]
    with pdf.open_outline() as ol:
        def e(t,z): return pikepdf.OutlineItem(t,nr[z]-1)
        for t,z in [("Inhalt","inhalt"),("Übersicht","uebersicht"),("Kosten","kosten"),("Bauaufwand","bauaufwand"),("Offene Punkte","offen"),("Gemeinsame Technik","technik"),("Trägerplatine","traeger"),("Sicherheit","sicherheit")]:
            if z in nr: ol.root.append(e(t,z))
        for i,l,T,D in TT:
            x=e(f'{i:02d} {l["name"]}',l["key"]); x.is_closed=True; ol.root.append(x)
            for t,z in T: x.children.append(e(t,z))
        if "stromlaufplaene" in nr:
            x=e("Stromlaufpläne","stromlaufplaene"); x.is_closed=True; ol.root.append(x)
            for z in sorted((z for z in nr if z.startswith("sl-")),key=lambda z:nr[z]): x.children.append(e(STROMLAUF[int(z[3:])][1]+": "+STROMLAUF[int(z[3:])][2],z))
    with pdf.open_metadata() as m: m["dc:title"]="Amberfackel Leuchtenkatalog"; m["dc:description"]=f"Entwurf, Stand {STAND}"
    pdf.Root.PageMode=pikepdf.Name.UseOutlines; pdf.Root.Lang=pikepdf.String("de-DE")
    pdf.save(A.aus,compress_streams=True,object_stream_mode=pikepdf.ObjectStreamMode.generate,recompress_flate=False); print("PDF",A.aus,len(pdf.pages),"Seiten",round(os.path.getsize(A.aus)/1e6,1),"MB",round(time.time()-t0,1),"s")
