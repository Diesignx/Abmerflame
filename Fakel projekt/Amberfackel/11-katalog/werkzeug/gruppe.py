"""Gruppenbild aller Leuchten im gleichen Massstab. Aufruf: gruppe.py --b BREITE --h HOEHE --A spp --B spp --aus NAME"""
import sys; sys.path.insert(0,"/home/user/kat")
import argparse,time; import render; from render import *; import lauf; from lauf import rechne,ent,licht,szene_proxy,speichern,RP
ap=argparse.ArgumentParser(); ap.add_argument("--b",type=int,default=700); ap.add_argument("--h",type=int,default=495); ap.add_argument("--A",type=int,default=48); ap.add_argument("--B",type=int,default=12); ap.add_argument("--aus",default="gruppe_v"); ap.add_argument("--ev",type=float,default=15); ap.add_argument("--hell",type=float,default=.45); ap.add_argument("--led",type=float,default=2); ap.add_argument("--breite",type=float,default=5300); ap.add_argument("--unten",type=float,default=-420); a=ap.parse_args()
t0=time.time(); D=640.; steh="glassaeule lochblech glaszylinder falten produkt glassteine ecksteine".split(); klein="klein_edelstahl tischfeuer messerblock messerstein jeffart obelisk".split()
ORT={n:((i-3)*D,0.) for i,n in enumerate(steh)}; ORT.update({n:((i-2.5)*D,-560.) for i,n in enumerate(klein)})
BASIS=render.PLY; REAL={"type":"scene","integrator":{"type":"path","max_depth":16,"rr_depth":8}}; PROX={"type":"scene","integrator":{"type":"path","max_depth":10,"rr_depth":6}}; M={"type":"scene","integrator":{"type":"path","max_depth":1}}
def zu(Z,O,n,x,y):
    for k,v in O.items():
        if isinstance(v,dict) and v.get("type")=="ply": v=dict(v); v["to_world"]=T().translate([x*S,y*S,0]); Z[n+"_"+k]=v
for j,(n,(x,y)) in enumerate(ORT.items()):
    render.PLY=BASIS+n+"/"; os.makedirs(render.PLY,exist_ok=True); K=LEUCHTEN[n]; dreh=K["dreh"]; O,info,K,V=szene(n,dreh=dreh,ledfaktor=a.led,bild_nr=K["bild"]); zu(REAL,O,n,x,y)
    P,zz=licht(O,info,K,naz=8,H=64,spp=48); render.PLY=BASIS+n+"_p/"; os.makedirs(render.PLY,exist_ok=True); O2=szene_proxy(n,K,dreh,info,P[:,::-1][:, ::2],zz[::-1][::2]); zu(PROX,O2,n,x,y)
    z,t=laden(K.get("netz",n)); R=np.array([[np.cos(np.radians(dreh)),-np.sin(np.radians(dreh)),0],[np.sin(np.radians(dreh)),np.cos(np.radians(dreh)),0],[0,0,1]])
    ids=[q["i"] for q in t if q["farbe"]!="#ff9a2e" and q["lo"][2]>=info["zlo"]-2.2 and q["hi"][2]<=info["zhi"]+2.2]; rest=[q["i"] for q in t if q["farbe"]!="#ff9a2e" and q["i"] not in set(ids)]
    render.PLY=BASIS+n+"_m/"; os.makedirs(render.PLY,exist_ok=True)
    for nm,li,e in(("m1",ids,1.),("m0",rest,0.)):
        vv=[];ff=[];o=0
        for i in li: v,g=z[f"v{i}"],z[f"f{i}"]; vv.append(v);ff.append(g+o);o+=len(v)
        if vv: zu(M,{nm:netz(nm,(np.concatenate(vv)@R.T)*S,np.concatenate(ff),{"type":"diffuse","reflectance":{"type":"rgb","value":[0,0,0]}},emitter={"type":"area","radiance":{"type":"rgb","value":[e]*3}} if e else None,glatt=False)},n,x,y)
    print(n,round(time.time()-t0,1),flush=True)
def zimmer(O,h):
    raum(O,1,h)
    def fl(o,ziel,gr,rgb): return {"type":"rectangle","to_world":T().look_at(origin=o,target=ziel,up=[0,0,1]).scale([gr[0],gr[1],1]),"bsdf":{"type":"diffuse","reflectance":{"type":"rgb","value":[0,0,0]}},"emitter":{"type":"area","radiance":{"type":"rgb","value":[q*h for q in rgb]}}}
    O["licht1"]=fl([-44,-40,38],[0,0,6],[12,20],[.60,.64,.72]); O["licht2"]=fl([42,5,30],[4,0,6],[2.6,14],[1.6,1.34,1.05]); w=13.
    O.pop("wandlicht")
    for i,x in enumerate((-20,0,20)): O[f"wandlicht{i}"]={"type":"spot","to_world":T().look_at(origin=[x+1.5,w-9.5,34],target=[x*.9,w,9],up=[0,0,1]),"intensity":{"type":"rgb","value":[q*h*.62 for q in (30.,19.,10.5)]},"cutoff_angle":50.,"beam_width":3.}
    G=90; O["boden"]["to_world"]=T().scale([G,G,1]); O["boden"]["bsdf"]["diffuse_reflectance"]["to_uv"]=T().scale([9,9,1]); O["leiste"]["to_world"]=T().translate([0,w-.09,.4]).scale([G,.09,.4]); O["wand"]["to_world"]=T().translate([0,w,20]).rotate([1,0,0],90).scale([G,40,1]); O["wand"]["bsdf"]["reflectance"]["to_uv"]=T().scale([13.5,6,1])
abst,auge=9000.,1000.; W_,H_=a.b,a.h; br=a.breite; ho=br*H_/W_; cz=a.unten+ho/2
def kam(fenster,spp):
    f={"type":"hdrfilm","width":W_,"height":H_,"pixel_format":"rgb","component_format":"float32","rfilter":{"type":"box"}}
    if fenster: f.update({"crop_offset_x":fenster[0],"crop_offset_y":fenster[1],"crop_width":fenster[2],"crop_height":fenster[3]})
    return {"type":"perspective","fov":float(2*np.degrees(np.arctan(br/2/abst))),"fov_axis":"x","near_clip":.5,"far_clip":400.,"principal_point_offset_x":0.,"principal_point_offset_y":float(-(cz-auge)/ho),"to_world":T().look_at(origin=[0,-abst*S,auge*S],target=[0,0,auge*S],up=[0,0,1]),"film":f,"sampler":{"type":"independent","sample_count":spp}}
kam0=lauf.kamera if hasattr(lauf,"kamera") else None; _,g0=kamera(1,W_,H_,None,8,aus=(0,-190,1790)); c0,_=kamera(1,W_,H_,None,8,aus=(0,-190,1790)); vz=np.sign(c0["principal_point_offset_y"])*np.sign((-190+1790/2)-1080) # Vorzeichen wie in render.kamera
def kam_v(f,spp): c=kam(f,spp); c["principal_point_offset_y"]=float(vz*(cz-auge)/ho); return c
px=W_/br; y0=int(max(0,H_/2-(1560-cz)*px)); y1=int(min(H_,H_/2-(60-cz)*px)); x0=int(max(0,W_/2-(3*D+190)*px*1.02)); x1=int(min(W_,W_/2+(3*D+190)*px*1.02)); f=(x0,y0,x1-x0,y1-y0); print("Ausschnitt",f)
zimmer(REAL,a.hell); zimmer(PROX,a.hell); M["boden"]=REAL["boden"]
A=rechne(REAL,kam_v(f,a.A),a.A,8,aov=True); print("A",A.shape,round(time.time()-t0,1),flush=True); Ad=ent(A)
m=np.clip(rechne(M,kam_v(f,48),48,48)[...,:3].mean(-1,keepdims=True),0,1); B=rechne(PROX,kam_v(None,a.B),a.B,8,aov=True); print("B",B.shape,round(time.time()-t0,1),flush=True); X=ent(B); X[y0:y1,x0:x1]=m*Ad+(1-m)*X[y0:y1,x0:x1]
np.save(RP+a.aus+".npy",X.astype(np.float16)); speichern(X,RP+a.aus+".jpg",a.ev); print("fertig",round(time.time()-t0,1))
