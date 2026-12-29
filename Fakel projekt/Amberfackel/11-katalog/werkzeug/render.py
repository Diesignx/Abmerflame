"""Katalogbild einer Leuchte: STEP-Netze + Flamme aus der Firmware, gerechnet mit Mitsuba 3, entrauscht mit OIDN.
Zwei Laeufe: A Leuchte mit echtem Strahlengang durch das Glas, B Raum mit einem Ersatzstrahler gleicher Leuchtdichte. Danach zusammengesetzt."""
import sys,json,time,os,argparse,numpy as np
sys.path.insert(0,"/home/user/kat")
import mitsuba as mi; mi.set_variant("llvm_ad_rgb")
from mitsuba import ScalarTransform4f as T
import drjit as dr
N="/home/user/netze/"; TX="/home/user/tex/"
AMBER=np.array([1.,.37,.05]); GRAU=(.62,.60,.57)
SCHWARZ="#141516 #17181a #1c1d1f #1b1d1c #1b1b1c #232426 #2a2b2d #1f2021 #232323 #26262a #1f2a24 #2a2a2b".split()
STAHL="#c3c5c7 #b7b9bb".split()
METALL="#b4b6b8 #8b8d8f #b9bbbd #a9abad #9a9c9e #8d8f92".split()
# glas: Farben des Glaskoerpers; rau: Regel fuer die matte Seite; a: Rauheit; t: Durchlass je Flaeche; art: Lage der Module; proxy: Ersatzstrahler (Radius oder Kasten)
def L(**k): return k
LEUCHTEN={
 "glassaeule":L(dreh=0,bild=170,steh=1,glas=["#8c8782"],a=.24,rau="innen",t=GRAU,tseite="innen",ior=1.47,art="rund",proxy=("z",99.8),mat={"#b4b6b8":"stahl"}),
 "lochblech":L(dreh=0,bild=150,steh=1,glas=["#d6dad9"],a=.12,rau="aussen",t=(1,1,1),ior=1.47,art="rund",proxy=("z",99.8),mat={"#b4b6b8":"stahl"},loch="#1a1b1d"),
 "produkt":L(dreh=24,bild=160,steh=1,glas=["#5a5754"],a=.30,rau="vorn",t=(1,1,1),ior=1.52,art="tief",proxy=("vorn",),mat={"#25272a":"lack"}),
 "glaszylinder":L(dreh=0,bild=150,steh=1,glas=["#45474a"],a=.24,rau="aussen",t=GRAU,tseite="innen",ior=1.47,art="tief",proxy=("z",94.8),mat={}),
 "glassteine":L(dreh=24,bild=170,steh=1,glas=["#55504b"],a=.24,rau="innen",t=(.80,.785,.765),ior=1.52,art="tief",proxy=("k",98),mat={},klar=["#dfe9ea"],silikon=["#8f8b86"]),
 "falten":L(dreh=0,bild=160,steh=1,glas=["GLAS"],a=.15,rau="aussen",t=GRAU,tseite="innen",ior=1.47,art="tief",proxy=("z",88),mat={}),
 "ecksteine":L(dreh=27,led=1.6,bild=150,steh=1,glas=["#e6ece8"],a=.30,rau="aussen",t=(1,1,1),ior=1.52,art="diag",proxy=("k",130),mat={"#b4b6b8":"stahl"},klar=["#dcebf2"],silikon=["#dfe3de"]),
 "jeffart":L(dreh=18,bild=None,steh=0,glas=["#d5e3e4"],a=.30,rau="aussen",t=(1,1,1),ior=1.52,art="rund",proxy=("z",119),mat={"#2b2c2e":"lack","#b4b6b8":"metall"},klar=["#dfe9ea"],silikon=["#e9ecea"]),
 "tischfeuer":L(dreh=0,bild=None,steh=0,glas=["#8c8782"],a=.24,rau="innen",t=GRAU,tseite="innen",ior=1.47,art="rund",proxy=("z",99.8),mat={}),
 "klein_edelstahl":L(dreh=0,bild=None,steh=0,glas=["#8c8782"],a=.24,rau="innen",t=GRAU,tseite="innen",ior=1.47,art="rund",proxy=("z",99.8),mat={}),
 "klein_rost":L(dreh=0,bild=None,steh=0,glas=["#8c8782"],a=.24,rau="innen",t=GRAU,tseite="innen",ior=1.47,art="rund",proxy=("z",99.8),mat={"#8f4b2a":"rost"}),
 "klein_alu":L(dreh=0,bild=None,steh=0,glas=["#8c8782"],a=.24,rau="innen",t=GRAU,tseite="innen",ior=1.47,art="rund",proxy=("z",99.8),mat={"#d6d8da":"alu"}),
 "klein_chrom":L(dreh=0,bild=None,netz="klein_edelstahl",steh=0,glas=["#8c8782"],a=.24,rau="innen",t=GRAU,tseite="innen",ior=1.47,art="rund",proxy=("z",99.8),mat={"#c3c5c7":"chrom"}),
 "messerblock":L(dreh=120,bild=None,steh=0,glas=["#8c8782"],a=.24,rau="innen",t=GRAU,tseite="innen",ior=1.47,art="rund",proxy=("z",99.8),mat={"#cfd1d3":"stahl","#b9bdbf":"metall"}),
 "messerstein":L(dreh=-36,led=2.0,bild=None,steh=0,glas=["#e6ece8"],a=.30,rau="huelle",huelle=138,t=(1,1,1),ior=1.52,art="diag",proxy=("k",130),mat={"#cfd1d3":"stahl","#b9bdbf":"metall","#c3c6c8":"stahl"},silikon=["#dfe3de"]),
 "obelisk":L(dreh=27,bild=None,steh=0,glas=["#efe9df"],a=.26,rau="beide",t=(1,1,1),ior=1.49,art="diag",proxy=("k",50),mat={"#c9ccd0":"alu"}),
}
def normalen(v,f):
    """gewichtete Mittelnormalen (Ecken sind je CAD-Flaeche getrennt)"""
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; n=np.cross(b-a,c-a); o=np.zeros_like(v,dtype=np.float64)
    for i in range(3):
        p,q,r=v[f[:,i]],v[f[:,(i+1)%3]],v[f[:,(i+2)%3]]; e=q-p;g=r-p
        w=np.arccos(np.clip((e*g).sum(1)/(np.linalg.norm(e,axis=1)*np.linalg.norm(g,axis=1)+1e-12),-1,1))
        nn=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)*w[:,None]; np.add.at(o,f[:,i],nn)
    return (o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)).astype(np.float32)
PLY=f"/home/user/tmp/ply/{os.getpid()}/"; os.makedirs(PLY,exist_ok=True)
import atexit,shutil; atexit.register(lambda:shutil.rmtree(PLY,ignore_errors=True))
def netz(name,v,f,bsdf=None,uv=None,emitter=None,attr=None,glatt=True,nrm=None):
    """Netz als PLY ablegen und als Szeneneintrag zurueckgeben"""
    v=np.ascontiguousarray(v,np.float32); f=np.ascontiguousarray(f,np.uint32)
    n=(normalen(v,f) if nrm is None else np.ascontiguousarray(nrm,np.float32)) if glatt else np.zeros((0,3),np.float32)
    u=np.zeros((0,2),np.float32) if uv is None else np.ascontiguousarray(uv,np.float32)
    m=mi.Mesh(name,mi.TensorXu(f),mi.TensorXf(v),mi.TensorXf(n),mi.TensorXf(u),face_normals=not glatt)
    if attr is not None: m.add_attribute("vertex_color",mi.TensorXf(np.ascontiguousarray(attr,np.float32)))
    fn=PLY+name+".ply"; m.write_ply(fn); d={"type":"ply","filename":fn,"face_normals":not glatt}
    if bsdf is not None: d["bsdf"]=bsdf
    if emitter is not None: d["emitter"]=emitter
    return d
def bild(npy,skala=1.0): 
    a=np.load(TX+npy) if isinstance(npy,str) else npy
    return {"type":"bitmap","bitmap":mi.Bitmap(np.ascontiguousarray(a*skala,np.float32)),"raw":True,"wrap_mode":"repeat"}
def material(k):
    d={"stahl":{"type":"roughconductor","material":"Cr","distribution":"ggx","alpha_u":.11,"alpha_v":.30,"specular_reflectance":{"type":"rgb","value":[1.0,1.0,1.0]}},
       "alu":{"type":"roughconductor","material":"Al","distribution":"ggx","alpha_u":.20,"alpha_v":.34,"specular_reflectance":{"type":"rgb","value":[.80,.80,.80]}},
       "metall":{"type":"roughconductor","material":"Cr","distribution":"ggx","alpha":.24},
       "chrom":{"type":"roughconductor","material":"Cr","distribution":"ggx","alpha":.012,"specular_reflectance":{"type":"rgb","value":[1,1,1]}},
       "schwarz":{"type":"roughplastic","distribution":"ggx","alpha":.35,"int_ior":1.45,"diffuse_reflectance":{"type":"rgb","value":[.018,.018,.019]}},
       "lack":{"type":"roughplastic","distribution":"ggx","alpha":.27,"int_ior":1.5,"diffuse_reflectance":{"type":"rgb","value":[.022,.023,.025]}},
       "granit":{"type":"roughplastic","distribution":"ggx","alpha":.06,"int_ior":1.55,"diffuse_reflectance":bild("granit.npy")},
       "rost":{"type":"roughplastic","distribution":"ggx","alpha":.45,"int_ior":1.45,"diffuse_reflectance":bild("rost.npy")},
       "platine":{"type":"roughplastic","distribution":"ggx","alpha":.30,"int_ior":1.5,"diffuse_reflectance":{"type":"rgb","value":[.012,.014,.012]}},
       "hell":{"type":"roughplastic","distribution":"ggx","alpha":.3,"diffuse_reflectance":{"type":"rgb","value":[.55,.53,.48]}},
       "messing":{"type":"roughconductor","material":"Au","distribution":"ggx","alpha":.2},
       "silikon":{"type":"twosided","bsdf":{"type":"diffuse","reflectance":{"type":"rgb","value":[.30,.30,.29]}}}}[k]
    if k in("stahl","alu","metall","chrom","messing"): d={"type":"twosided","bsdf":d}
    return d
def laden(n):
    z=np.load(N+n+".npz"); t=json.load(open(N+n+".json"))
    if n=="falten":
        for x in t:
            d=[b-a for a,b in zip(x["lo"],x["hi"])]; i=x["i"]
            x["farbe"]="#ff9a2e" if max(d)<2.6 else "GLAS" if i==1371 else "#c3c5c7" if i in(0,19,20) else "#b4b6b8" if i in(1351,1354,1355,1356,1362,1363,1364) or 9<=i<=17 else "#e9e6dc" if i==1358 else "#c9a24a" if i==1359 else "#1f2a24" if i==1360 else "#1b1d1c"
    return z,t
def seiten(c,art):
    """Seite, Koordinate quer (mm), Ebene d und Normale je LED"""
    if art=="tief":
        y=c[:,1]; e=np.sort(np.unique(np.round(y,0))); d=np.argmin(np.abs(y[:,None]-e[None]),1)-1
        return np.zeros(len(c),int),c[:,0],d.astype(float),np.repeat([[0,-1.,0]],len(c),0)
    if art=="rund": w=[270,30,150]
    else:
        # zwei Ebenen Ruecken an Ruecken: Richtung mit zwei schmalen Haufen suchen
        b=(1e9,0)
        for g in range(180):
            q=c[:,0]*np.cos(np.radians(g))+c[:,1]*np.sin(np.radians(g)); m=q>q.mean(); s=q[m].std()+q[~m].std()
            if s<b[0]: b=(s,g)
        w=[b[1],b[1]+180]
    nn=np.array([[np.cos(np.radians(g)),np.sin(np.radians(g)),0] for g in w])
    if art=="rund": k=np.argmin(np.abs(c@nn.T-45.5),1)
    else: q=c@nn[0]; k=np.where(q>(q.min()+q.max())/2,0,1)
    n=nn[k]; t=np.stack([-n[:,1],n[:,0]],1); x=(c[:,:2]*t).sum(1)
    if art!="rund":
        for i in range(2): x[k==i]-=(x[k==i].min()+x[k==i].max())/2
    return k,x,np.zeros(len(c)),n
def leds(t,art,bild_nr=None,seed=11):
    import flamme
    c=np.array([[(a+b)/2 for a,b in zip(x["lo"],x["hi"])] for x in t if x["farbe"]=="#ff9a2e"]); k,x,d,n=seiten(c,art)
    zu=c[:,2].min()-8; seg=round((c[:,2].max()-c[:,2].min()+16)/256); y=(c[:,2]-zu)/(seg*256)
    V=flamme.bilder(np.clip(x/45,-1.05,1.05),np.clip(y,0,1),d,1/(16*seg),k,5 if art=="rund" else 0,n=240,seed=seed)
    # Bild waehlen: hohe, gut ausgebildete Flamme auf der Seite, die zur Kamera zeigt
    vorn=(n[:,1]<-.2); s=(V[:,vorn]*(.35+y[vorn])[None]).sum(1); 
    if bild_nr is None: bild_nr=int(np.argsort(s)[int(len(s)*.86)])
    return c,n,V[bild_nr],V,bild_nr
def led_netz(c,n,w,bx,bz,vor=1.2):
    t=np.stack([-n[:,1],n[:,0],np.zeros(len(n))],1); u=np.array([0,0,1.]); p=c+n*vor
    v=np.stack([p-t*bx/2-u*bz/2,p+t*bx/2-u*bz/2,p+t*bx/2+u*bz/2,p-t*bx/2+u*bz/2],1).reshape(-1,3)
    f=(np.arange(len(c))[:,None,None]*4+np.array([[0,1,2],[0,2,3]])[None]).reshape(-1,3); return v,f,np.repeat(w,4,0)
S=.01   # 1 Einheit = 100 mm
def rohr(v,n=400):
    """Glasrohr fein und mit genauen Normalen neu aufbauen (das CAD-Netz ist fuer die Lichtbrechung zu grob)"""
    r=np.hypot(v[:,0],v[:,1]); ra,ri=r.max(),r.min(); z0,z1=v[:,2].min(),v[:,2].max(); a=np.arange(n)*2*np.pi/n; c,q=np.cos(a),np.sin(a); V=[];F=[];NN=[];o=0
    def ring(r0,h0,r1,h1,nr,nz):
        nonlocal o
        v=np.concatenate([np.stack([r0*c,r0*q,np.full(n,h0)],1),np.stack([r1*c,r1*q,np.full(n,h1)],1)]); nn=np.stack([nr*np.tile(c,2),nr*np.tile(q,2),np.full(2*n,nz)],1); i=np.arange(n);j=(i+1)%n
        V.append(v);NN.append(nn);F.append(np.concatenate([np.stack([i,j,j+n],1),np.stack([i,j+n,i+n],1)])+o);o+=2*n
    ring(ra,z0,ra,z1,1,0); ring(ri,z1,ri,z0,-1,0); ring(ra,z1,ri,z1,0,1); ring(ri,z0,ra,z0,0,-1)
    return np.concatenate(V),np.concatenate(F),np.concatenate(NN).astype(np.float32)
def szene(name,pruefung=None,dreh=0,raum=True,proxyprofil=None,nur=None,bild_nr=None,ledfaktor=1.0,glasart=None):
    K=dict(LEUCHTEN[name]); 
    if glasart: K.update(glasart)
    z,t=laden(K.get("netz",name)); R=np.array([[np.cos(np.radians(dreh)),-np.sin(np.radians(dreh)),0],[np.sin(np.radians(dreh)),np.cos(np.radians(dreh)),0],[0,0,1]])
    gr={}
    for x in t:
        if x["farbe"]!="#ff9a2e": gr.setdefault(x["farbe"],[]).append(x["i"])
    O={"type":"scene","integrator":{"type":"path","max_depth":18,"rr_depth":8}}
    def koerper(ids):
        V=[];F=[];o=0
        for i in ids: v,f=z[f"v{i}"],z[f"f{i}"]; V.append(v);F.append(f+o);o+=len(v)
        return np.concatenate(V).astype(np.float64),np.concatenate(F).astype(np.int64)
    glasid=[]
    for farbe,ids in gr.items():
        v,f=koerper(ids); uv=np.stack([np.arctan2(v[:,1],v[:,0])/6.2832*3,(v[:,2]+np.hypot(v[:,0],v[:,1]))/400],1)
        nm="k_"+farbe.strip("#")
        if farbe in K["glas"]:
            if proxyprofil is not None: continue
            vn=None
            if K["proxy"][0]=="z" and name not in("falten","jeffart"): v,f,vn=rohr(v)
            # Dreiecke der matten Seite und der klaren Seite trennen
            m=v[f].mean(1); nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
            r=(m[:,:2]*nn[:,:2]).sum(1); aussen=r>0
            if K["rau"]=="vorn": matt=nn[:,1]<-.7; matt&=m[:,1]<v[:,1].min()+6
            elif K["rau"]=="keine": matt=np.zeros(len(f),bool)
            elif K["rau"]=="aussen": matt=aussen
            elif K["rau"]=="huelle": matt=aussen&(np.abs(m[:,:2]).max(1)>K["huelle"])   # nur die Aussenflaeche der Steine
            elif K["rau"]=="innen": matt=~aussen
            else: matt=np.ones(len(f),bool)
            if vn is None: vn=normalen(v,f)
            for teil,sel in(("rau",matt),("glatt",~matt)):
                if not sel.any(): continue
                ff=f[sel]; u,inv=np.unique(ff,return_inverse=True); ton=K["t"] if (K.get("tseite") is None or (K["tseite"]=="innen")==(bool((~aussen[sel]).mean()>.5))) else (1,1,1)
                b={"type":"roughdielectric","distribution":"ggx","alpha":K["a"],"int_ior":K["ior"],"ext_ior":1.0} if teil=="rau" else {"type":"dielectric","int_ior":K["ior"],"ext_ior":1.0}
                b["specular_transmittance"]={"type":"rgb","value":list(ton)}
                O["glas_"+farbe.strip("#")+teil]=netz("glas_"+farbe.strip("#")+teil,(v[u]@R.T)*S,inv.reshape(-1,3),b,nrm=vn[u]@R.T)
            continue
        if farbe in K.get("klar",[]): 
            if proxyprofil is not None: continue
            O[nm]=netz(nm,(v@R.T)*S,f,{"type":"dielectric","int_ior":1.49}); continue
        if farbe==K.get("loch"):
            # Lochblech Rv 3-5: Loecher 3 mm, Versatz 60 Grad, Abstand 5 mm, als Maske
            n=256; px,py=5.0,5.0*np.sqrt(3); yy,xx=np.mgrid[0:n,0:n]; X=(xx+.5)/n*px; Y=(yy+.5)/n*py
            fr=np.zeros((n,n))
            for cx,cy in((0,0),(px,0),(0,py),(px,py),(px/2,py/2)): fr=np.maximum(fr,(np.hypot(X-cx,Y-cy)<1.5))
            um=np.pi*181; nu=round(um/px); r=np.hypot(v[:,0],v[:,1]); uv=np.stack([np.arctan2(v[:,1],v[:,0])/(2*np.pi)*nu,v[:,2]/py],1)
            # Naht: Dreiecke ueber +-pi glattziehen
            vv=v[f].reshape(-1,3); uu=uv[f].copy(); d=uu[...,0].max(1)-uu[...,0].min(1); q=d>nu/2; uu[q,:,0]=np.where(uu[q,:,0]<0,uu[q,:,0]+nu,uu[q,:,0]); 
            b={"type":"mask","opacity":{"type":"bitmap","bitmap":mi.Bitmap((1-fr)[...,None].astype(np.float32)),"raw":True,"filter_type":"nearest"},"bsdf":{"type":"twosided","bsdf":{"type":"roughplastic","alpha":.3,"diffuse_reflectance":{"type":"rgb","value":[.02,.02,.021]}}}}
            O[nm]=netz(nm,(vv@R.T)*S,np.arange(len(vv)).reshape(-1,3),b,uu.reshape(-1,2),glatt=False); continue
        art=K["mat"].get(farbe) or("stahl" if farbe in STAHL else "metall" if farbe in METALL else "granit" if farbe=="#2e2f31" else "silikon" if farbe in K.get("silikon",[]) else "messing" if farbe in("#c9a24a","#c9b96a") else "hell" if farbe=="#e9e6dc" else "platine" if farbe=="#1b1d1c" else "schwarz")
        if art in("granit","rost"): uv=np.stack([(v[:,0]+.31*v[:,2])/180,(v[:,1]+.95*v[:,2])/180],1)
        O[nm]=netz(nm,(v@R.T)*S,f,material(art),uv)
    c,n,w,V,nr=leds(t,K["art"],bild_nr); info={"bild":nr,"glas":None}
    gl=np.concatenate([koerper(gr[g])[0] for g in K["glas"]]); info["zlo"],info["zhi"]=gl[:,2].min(),gl[:,2].max(); info["rmax"]=np.hypot(gl[:,0],gl[:,1]).max()
    if proxyprofil is None:
        bx,bz=(5.0,6.0) if K["a"]>.05 else (1.6,2.0)
        if K.get("loch"): bx,bz=3.2,4.0
        v,f,ww=led_netz(c,n,w,bx,bz); rad=ww[:,None]*AMBER[None]*ledfaktor*K.get('led',1)*30/(bx*bz)
        O["led"]=netz("led",(v@R.T)*S,f,{"type":"diffuse","reflectance":{"type":"rgb","value":[.0,.0,.0]}},emitter={"type":"area","radiance":{"type":"mesh_attribute","name":"vertex_color"}},attr=rad,glatt=False)
    else:
        P=proxyprofil; zz,pp=P  # Hoehe, RGB
        k=K["proxy"]; H=len(zz); 
        def saeule(poly):
            m=len(poly); vv=np.concatenate([np.stack([poly[:,0],poly[:,1],np.full(m,h)],1) for h in zz]); ff=[]
            for i in range(H-1):
                for j in range(m if k[0]!="vorn" else m-1): a=i*m+j;b=i*m+(j+1)%m; ff+=[[a,b,b+m],[a,b+m,a+m]]
            return vv,np.array(ff),np.repeat(pp,m,0)
        if k[0]=="z": a=np.linspace(0,2*np.pi,48,endpoint=False); poly=np.stack([np.cos(a),np.sin(a)],1)*k[1]
        elif k[0]=="k": q=k[1]; poly=np.array([[-q,-q],[q,-q],[q,q],[-q,q]],float)
        else: poly=np.array([[-88,-94.0],[88,-94.0]],float)
        v,f,col=saeule(poly); O["proxy"]=netz("proxy",(v@R.T)*S,f,{"type":"diffuse","reflectance":{"type":"rgb","value":[.03,.03,.03]}},emitter={"type":"area","radiance":{"type":"mesh_attribute","name":"vertex_color"}},attr=col,glatt=False)
    return O,info,K,V
def umgebung(hell):
    """Raum hinter der Kamera als Umgebungsbild: dunkle Decke, Waende mit Verlauf, ein Fenster, ein Durchgang. Gibt ebenen Metallflaechen etwas zu spiegeln."""
    h,w=256,512; el=(.5-(np.arange(h)+.5)/h)*180; az=(90-(np.arange(w)+.5)/w*360)%360; A,E=np.meshgrid(az,el)   # az: 0 = +x, 90 = +y (Wand), 270 = zur Kamera
    base=np.where(E<0,.004,.010+.006*np.clip(E/60,0,1)); im=base[...,None]*np.array([1,.96,.90])
    def feld(a0,a1,e0,e1,rgb,weich):
        d=lambda x,l,r:1/(1+np.exp(-(x-l)/weich))*1/(1+np.exp((x-r)/weich)); return (d(A,a0,a1)*d(E,e0,e1))[...,None]*np.array(rgb)
    im=im+feld(196,222,-6,44,[.16,.18,.22],1.6)*(1-feld(207.5,210.5,-90,90,[1,1,1],.4)); im=im+feld(300,322,-14,34,[.085,.065,.045],3); im=im+feld(236,290,2,16,[.03,.027,.024],6)
    return {"type":"envmap","bitmap":mi.Bitmap((im*hell*.8).astype(np.float32)),"to_world":T().rotate([1,0,0],90)}
def raum(O,steh,hell=1.0):
    """Boden oder Tisch, Wand und Raumlicht: Fuehrungslicht von links, schmale Kante von rechts hinten, warmer Schein auf der Wand. Einheiten 100 mm."""
    q=1.0 if steh else .46
    if steh:
        G=60; w=13.0; m=8.0; O["boden"]={"type":"rectangle","to_world":T().scale([G,G,1]),"bsdf":{"type":"roughplastic","distribution":"ggx","alpha":.17,"int_ior":1.45,"nonlinear":True,"diffuse_reflectance":{**bild("boden.npy"),"to_uv":T().scale([6,6,1])}}}
        O["leiste"]={"type":"cube","to_world":T().translate([0,w-.09,.4]).scale([G,.09,.4]),"bsdf":{"type":"roughplastic","alpha":.2,"diffuse_reflectance":{"type":"rgb","value":[.17,.15,.13]}}}
    else:
        G=30; w=6.2; m=3.0; O["tisch"]={"type":"rectangle","to_world":T().scale([G,G,1]),"bsdf":{"type":"roughplastic","distribution":"ggx","alpha":.14,"int_ior":1.48,"nonlinear":True,"diffuse_reflectance":{**bild("tisch.npy"),"to_uv":T().scale([3,7,1])}}}
    O["wand"]={"type":"rectangle","to_world":T().translate([0,w,20*q]).rotate([1,0,0],90).scale([G,40*q,1]),"bsdf":{"type":"diffuse","reflectance":{**bild("wand.npy"),"to_uv":T().scale([9,6,1])}}}
    def fl(o,ziel,gr,rgb): return {"type":"rectangle","to_world":T().look_at(origin=o,target=ziel,up=[0,0,1]).scale([gr[0],gr[1],1]),"bsdf":{"type":"diffuse","reflectance":{"type":"rgb","value":[0,0,0]}},"emitter":{"type":"area","radiance":{"type":"rgb","value":[x*hell for x in rgb]}}}
    O["licht1"]=fl([-15*q,-15*q,15*q+m*.2],[0,0,m*.75],[4.2*q,7.5*q],[.60,.64,.72])
    O["licht2"]=fl([13.5*q,4.5*q,11*q+m*.2],[0,0,m*.75],[1.3*q,8*q],[1.25,1.05,.82])
    O["wandlicht"]={"type":"spot","to_world":T().look_at(origin=[1.5*q,w-9.5*q,31*q],target=[.6*q,w,10.5*q],up=[0,1,0]),"intensity":{"type":"rgb","value":[x*hell*q*q for x in (30.,19.,10.5)]},"cutoff_angle":46.,"beam_width":3.}
    O["himmel"]=umgebung(hell)
def kamera(steh,W,H,fenster=None,spp=16,aus=None):
    """fenster: Ausschnitt in Pixeln (x0,y0,b,h). aus: eigener Bildausschnitt in mm auf Hoehe der Leuchte (mitte_x, unten, hoehe)"""
    abst,auge,hoch,unten,mx=(4300,1080,1790,-190,-.205) if steh else (2300,330,905,-118,-.205)
    if aus: mx0,unten,hoch=aus
    br=hoch*W/H; cx=(-br*mx*-1) if not aus else mx0
    # Bildmitte liegt links der Leuchte, damit die Leuchte rechts steht
    if not aus: cx=br*mx
    cz=unten+hoch/2; fov=2*np.degrees(np.arctan(br/2/abst))
    f={"type":"hdrfilm","width":W,"height":H,"pixel_format":"rgb","component_format":"float32","rfilter":{"type":"box"}}
    if fenster: f.update({"crop_offset_x":int(fenster[0]),"crop_offset_y":int(fenster[1]),"crop_width":int(fenster[2]),"crop_height":int(fenster[3])})
    # Kamera steht vor der Leuchte (y negativ), schaut waagerecht, Verschiebung ueber den Hauptpunkt
    return {"type":"perspective","fov":float(fov),"fov_axis":"x","near_clip":.5,"far_clip":400.,"principal_point_offset_x":float((cx-0)/br*-1*-1),"principal_point_offset_y":float(-(cz-auge)/hoch*-1*-1),
            "to_world":T().look_at(origin=[0,-abst*S,auge*S],target=[0,0,auge*S],up=[0,0,1]),"film":f,"sampler":{"type":"independent","sample_count":spp}},(cx,br,cz,hoch)
