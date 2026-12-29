import sys,time,argparse,os; sys.path.insert(0,"/home/user/kat")
from render import *
import pyoidn
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
RP="/home/user/bilder/"
def rechne(O,cam,spp,pass_spp=32,seed=0,aov=False,tiefe=None):
    O=dict(O); O["cam"]=cam; ig=dict(O["integrator"])
    if tiefe: ig["max_depth"]=tiefe
    if aov: ig={"type":"aov","aovs":"alb:albedo,nn:sh_normal","img":ig}
    O["integrator"]=ig; s=mi.load_dict(O); n=max(1,int(np.ceil(spp/pass_spp))); A=None
    for i in range(n):
        a=np.array(mi.render(s,spp=min(spp,pass_spp),seed=seed+i),dtype=np.float32); A=a if A is None else A+a
    return A/n
def ent(a):
    if a.shape[2]>=9: return pyoidn.denoise(np.ascontiguousarray(a[...,:3]),np.ascontiguousarray(np.clip(a[...,3:6],0,1)),np.ascontiguousarray(a[...,6:9]),hdr=True)
    return pyoidn.denoise(np.ascontiguousarray(a[...,:3]),hdr=True)
def licht(O,info,K,naz=12,H=96,spp=96):
    """Leuchtdichte des Glaskoerpers je Hoehe und Blickrichtung (Mittel ueber die Breite), ohne Raum"""
    zl,zh=info["zlo"],info["zhi"]; h=(zh-zl); r=info["rmax"]+2; W=max(8,int(H*2*r/h)); out=[]
    O2={k:v for k,v in O.items() if k=="integrator" or isinstance(v,dict) and v.get("type")=="ply"}
    for i in range(naz):
        g=2*np.pi*i/naz; d=np.array([np.cos(g),np.sin(g),0]); m=(zl+zh)/2*S
        cam={"type":"orthographic","near_clip":.1,"far_clip":60.,"to_world":T().look_at(origin=list(d*12+np.array([0,0,m])),target=[0,0,m],up=[0,0,1]).scale([r*S,r*S,1]),
             "film":{"type":"hdrfilm","width":W,"height":H,"rfilter":{"type":"box"},"pixel_format":"rgb","component_format":"float32"},"sampler":{"type":"independent","sample_count":spp}}
        a=rechne(O2,cam,spp,spp,seed=100+i); out.append(a[...,:3].mean(1)*(W*1.0)/(W*(info["rmax"]/r)))
    return np.array(out),np.linspace(zh-h/H/2,zl+h/H/2,H)   # [az, zeile, rgb], z je Zeile von oben
def ton(x,ev,weiss=6.0):
    """Belichtung, dann Kurve mit weicher Schulter; helle Farben laufen wie auf Film ins Helle"""
    x=np.clip(x*ev,0,None); m=np.array([[.86,.10,.04],[.07,.88,.05],[.02,.10,.88]],np.float32); x=x@m.T
    a,b,c,d,e=2.51,.03,2.43,.59,.14; y=np.clip((x*.72*(a*x*.72+b))/(x*.72*(c*x*.72+d)+e),0,1)
    return np.where(y<=.0031308,12.92*y,1.055*np.maximum(y,1e-6)**(1/2.4)-.055)
def schein(x,W):
    """Streulicht im Auge/Objektiv: zwei breite, schwache Unschaerfen, auf einem Viertel der Groesse gerechnet"""
    h,w=x.shape[:2]; q=x[:h//4*4,:w//4*4].reshape(h//4,4,w//4,4,3).mean((1,3)); g=np.zeros_like(q)
    for s,k in((W*.0035,.050),(W*.012,.030),(W*.045,.018)): g+=k*np.stack([gaussian_filter(q[...,c],s/4) for c in range(3)],-1)
    g=np.stack([zoom(g[...,c],(h/g.shape[0],w/g.shape[1]),order=1) for c in range(3)],-1); return x*.93+g
def rechnen(name,W,H,sppA,sppB,dreh=None,aus=None,hell=1.0,ledfaktor=1.0,glasart=None,bild_nr=None,zusatz="",nurA=False,log=print):
    t0=time.time(); dreh=LEUCHTEN[name]["dreh"] if dreh is None else dreh; bild_nr=LEUCHTEN[name]["bild"] if bild_nr is None else bild_nr
    O,info,K,V=szene(name,dreh=dreh,ledfaktor=ledfaktor,glasart=glasart,bild_nr=bild_nr); steh=K["steh"]
    P,zz=licht(O,info,K); log(name,"Lichtverteilung",round(time.time()-t0,1),"max je Richtung",P[...,0].max(1).round(3).tolist())
    raum(O,steh,hell); cam,geo=kamera(steh,W,H,spp=sppA,aus=aus); cx,br,cz,ho=geo; px=W/br
    # Ausschnitt um den leuchtenden Teil
    abst=4300 if steh else 2300; auge=1080 if steh else 330; r=info["rmax"]*1.08+6
    def yy(z): return H/2-((auge+(z-auge)*abst/(abst-r))-cz)*px
    x0=max(0,int(W/2+(-r*1.04-cx)*px)); x1=min(W,int(W/2+(r*1.04-cx)*px)+1); y0=max(0,int(min(yy(info["zhi"]+4),H/2-((auge+(info["zhi"]+4-auge)*abst/(abst+r))-cz)*px))); y1=min(H,int(max(yy(info["zlo"]-4),H/2-((auge+(info["zlo"]-4-auge)*abst/(abst+r))-cz)*px))+1)
    f=(x0,y0,x1-x0,y1-y0); camA,_=kamera(steh,W,H,f,sppA,aus); log("Ausschnitt",f)
    A=rechne(O,camA,sppA,16,aov=True); log("A",A.shape,round(time.time()-t0,1)); Ad=ent(A)
    # Maske: Glas, Fugen und Ringe im leuchtenden Teil
    M={"type":"scene","integrator":{"type":"path","max_depth":1}}; z,t=laden(K.get("netz",name)); hoehe={}
    for x in t: hoehe.setdefault("k_"+x["farbe"].strip("#"),[]).append((x["lo"][2],x["hi"][2]))
    # Koerper im Leuchtteil einzeln waehlen
    ids=[x["i"] for x in t if x["farbe"]!="#ff9a2e" and x["lo"][2]>=info["zlo"]-2.2 and x["hi"][2]<=info["zhi"]+2.2]; rest=[x["i"] for x in t if x["farbe"]!="#ff9a2e" and x["i"] not in set(ids)]
    R=np.array([[np.cos(np.radians(dreh)),-np.sin(np.radians(dreh)),0],[np.sin(np.radians(dreh)),np.cos(np.radians(dreh)),0],[0,0,1]])
    for nm,li,e in(("m1",ids,1.0),("m0",rest,0.0)):
        vv=[];ff=[];o=0
        for i in li: v,g=z[f"v{i}"],z[f"f{i}"]; vv.append(v);ff.append(g+o);o+=len(v)
        if not vv: continue
        M[nm]=netz(nm,(np.concatenate(vv)@R.T)*S,np.concatenate(ff),{"type":"diffuse","reflectance":{"type":"rgb","value":[0,0,0]}},emitter={"type":"area","radiance":{"type":"rgb","value":[e]*3}} if e else None,glatt=False)
    for k in("boden","tisch"):
        if k in O: M[k]=O[k]
    m=np.clip(rechne(M,camA,48,48)[...,:3].mean(-1,keepdims=True),0,1)
    # Raum mit Ersatzstrahler
    naz=len(P); az=np.arange(naz)*2*np.pi/naz
    O2,_,_,_=szene(name,dreh=0,proxyprofil=(zz[::-1][::2],np.zeros((len(zz[::2]),3))),bild_nr=info["bild"]) if False else (None,)*4
    from render import szene as sz
    prof=P[:,::-1][:, ::2]; zp=zz[::-1][::2]
    O2=szene_proxy(name,K,dreh,info,prof,zp,glasart); raum(O2,steh,hell); camB,_=kamera(steh,W,H,None,sppB,aus)
    B=rechne(O2,camB,sppB,16,aov=True); log("B",B.shape,round(time.time()-t0,1)); Bd=ent(B); X=Bd.copy()
    X[y0:y1,x0:x1]=m*Ad+(1-m)*X[y0:y1,x0:x1]; log("fertig",round(time.time()-t0,1))
    return X,info
def szene_proxy(name,K,dreh,info,prof,zp,glasart=None):
    """Szene ohne Glas und LEDs, dafuer mit einem Koerper, der wie das Glas leuchtet"""
    n=np.zeros((len(zp),3)); O,_,_,_=szene(name,dreh=dreh,proxyprofil=(zp,n),bild_nr=info["bild"],glasart=glasart)
    k=K["proxy"]; a=np.linspace(0,2*np.pi,48,endpoint=False)
    if k[0]=="z": poly=np.stack([np.cos(a),np.sin(a)],1)*k[1]; zu=True
    elif k[0]=="k":
        q=k[1]; e=[np.array(p,float)*q for p in((-1,-1),(1,-1),(1,1),(-1,1))]; poly=np.concatenate([np.linspace(e[i],e[(i+1)%4],8,endpoint=False) for i in range(4)]); rp=np.hypot(poly[:,0],poly[:,1]); poly=poly*np.minimum(1,info['rmax']*.92/rp)[:,None]; zu=True
    else: poly=np.stack([np.linspace(-88,88,9),np.full(9,-94.6)],1); zu=False
    m=len(poly); naz=len(prof); an=np.arctan2(poly[:,1],poly[:,0]) if k[0]!="k" else None
    if k[0]=="k":  # Normale der Kastenseite
        an=np.repeat([-np.pi/2,0,np.pi/2,np.pi],8)+np.tile(np.linspace(-.5,.4,8),4)*0
    if k[0]=="vorn": an=np.full(m,-np.pi/2)
    u=(an/(2*np.pi)*naz)%naz; i0=np.floor(u).astype(int)%naz; w=(u-np.floor(u))[:,None,None]; col=(prof[i0]*(1-w)+prof[(i0+1)%naz]*w)   # [m, hoehe, rgb]
    H=len(zp); vv=np.concatenate([np.stack([poly[:,0],poly[:,1],np.full(m,h)],1) for h in zp]); cc=np.concatenate([col[:,i] for i in range(H)]); ff=[]
    for i in range(H-1):
        for j in range(m if zu else m-1): p=i*m+j; q=i*m+(j+1)%m; ff+=[[p,q,q+m],[p,q+m,p+m]]
    R=np.array([[np.cos(np.radians(dreh)),-np.sin(np.radians(dreh)),0],[np.sin(np.radians(dreh)),np.cos(np.radians(dreh)),0],[0,0,1]])
    # das Profil ist schon in Raumrichtungen gemessen: runde Koerper nicht drehen, eckige mitdrehen
    if k[0]=="z": R=np.eye(3)
    elif dreh:
        an2=an+np.radians(dreh); u=(an2/(2*np.pi)*naz)%naz; i0=np.floor(u).astype(int)%naz; w=(u-np.floor(u))[:,None,None]; col=(prof[i0]*(1-w)+prof[(i0+1)%naz]*w); cc=np.concatenate([col[:,i] for i in range(H)])
    O["proxy"]=netz("proxy",(vv@R.T)*S,np.array(ff),{"type":"diffuse","reflectance":{"type":"rgb","value":[.03,.03,.03]}},emitter={"type":"area","radiance":{"type":"mesh_attribute","name":"vertex_color"}},attr=np.clip(cc,0,None),glatt=False)
    return O
def speichern(X,fn,ev,q=93):
    y=ton(schein(X,X.shape[1]),ev); rng=np.random.default_rng(0); y=y*255+rng.uniform(-.5,.5,y.shape); Image.fromarray(np.clip(y+.5,0,255).astype(np.uint8)).save(fn,quality=q,subsampling=0)
if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--b",type=int,default=620); ap.add_argument("--A",type=int,default=64); ap.add_argument("--B",type=int,default=16); ap.add_argument("--dreh",type=float,default=None); ap.add_argument("--ev",type=float,default=9); ap.add_argument("--hell",type=float,default=1); ap.add_argument("--aus",default=""); ap.add_argument("--bild",type=int,default=None); ap.add_argument("--led",type=float,default=1); ap.add_argument("--nah",default="",help="Mitte x, unten, Hoehe in mm"); ap.add_argument("--h",type=int,default=0); a=ap.parse_args(); nah=tuple(float(x) for x in a.nah.split(",")) if a.nah else None
    X,info=rechnen(a.name,a.b,a.h or round(a.b/1.41429),a.A,a.B,a.dreh,aus=nah,hell=a.hell,bild_nr=a.bild,ledfaktor=a.led); np.save(RP+a.name+a.aus+".npy",X.astype(np.float16)); speichern(X,RP+a.name+a.aus+".jpg",a.ev)
