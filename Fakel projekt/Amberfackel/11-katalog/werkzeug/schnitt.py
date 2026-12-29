"""Aufgeschnittene Ansicht je Leuchte: Huellteile in der Mitte geschnitten, Einbauten ganz. Freigestelltes PNG und Kameradaten fuer die Hinweislinien."""
import sys,json,re,time,numpy as np; sys.path.insert(0,"/home/user/kat")
import trimesh,namen,mitsuba as mi
mi.set_variant("llvm_ad_rgb")
from mitsuba import ScalarTransform4f as T
import os,atexit,shutil
PLY=f"/home/user/tmp/ply/s{os.getpid()}/"; os.makedirs(PLY,exist_ok=True); atexit.register(lambda:shutil.rmtree(PLY,ignore_errors=True))
HUELLE=re.compile(r"Säule|Sockel|Glas|Hülle|Haube|Deckel$|Deckel Granit|Kopfplatte|Fußplatte|Bodenscheibe|Bodenplatte|Bodenblech|ring$|Ring|band$|Matte|Lochblech|Kragen|Trennplatte|Technikring|Granit|Druckplatte|dichtung|Spitze$|Zentrierplatte|Deckplatte|Einsatzplatte|Säulenboden|Spannscheibe|Steinauflage|Dach|Messerblock|Kopfscheibe|Halteplatte|Beilage|Grundplatte|Tragplatte")
def art(ti,farbe):
    if farbe=="#ff9a2e": return "led"
    if re.search("Steuerung",ti): return "gruen"
    if re.search("Netzteil 5",ti): return "netzteil"
    if re.search("Sicherungen",ti): return "sicherung"
    if re.search("LED-Modul|Platine",ti): return "platine"
    if re.search("Netzschalter|Taster|USB",ti): return "bedien"
    if re.search("Netzklemme",ti): return "hell"
    if re.search("Erdungs",ti): return "messing"
    if re.search("Glas|Hülle|Haube",ti) and not re.search("sitz|schraube",ti): return "glas"
    if re.search("Granit|Stein(?!auf)",ti) and not re.search("ring|Glas",ti): return "granit"
    if re.search("Silikon|Zentrierring|dichtung|EPDM|Auflagering|band$|Gummi|Gleiter|Matte|Fugenring|klotz",ti): return "gummi" if not re.search("Zentrierring",ti) else "klar"
    if farbe in("#dcebf2","#dfe9ea"): return "klar"
    if farbe in("#141516","#17181a","#1c1d1f","#1b1d1c","#1b1b1c","#232426","#2a2b2d","#1f2021","#232323","#26262a","#2a2a2b","#1a1b1d"): return "schwarz"
    if farbe in("#25272a","#2b2c2e"): return "lack"
    if farbe=="#8f4b2a": return "rost"
    if farbe in("#c3c5c7","#b7b9bb","#cfd1d3","#d6d8da","#c9ccd0"): return "stahl"
    return "metall"
def rgb(*v): return {"type":"rgb","value":list(v)}
MAT={"stahl":{"type":"twosided","b":{"type":"principled","base_color":rgb(.60,.61,.62),"metallic":.75,"roughness":.42}},
 "metall":{"type":"twosided","b":{"type":"principled","base_color":rgb(.46,.47,.48),"metallic":.6,"roughness":.5}},
 "schwarz":{"type":"twosided","b":{"type":"principled","base_color":rgb(.045,.045,.048),"roughness":.45,"specular":.5}},
 "lack":{"type":"twosided","b":{"type":"principled","base_color":rgb(.060,.062,.066),"roughness":.38,"specular":.5}},
 "granit":{"type":"twosided","b":{"type":"principled","base_color":rgb(.085,.086,.09),"roughness":.25,"specular":.5}},
 "rost":{"type":"twosided","b":{"type":"principled","base_color":rgb(.33,.13,.06),"roughness":.7}},
 "gummi":{"type":"twosided","b":{"type":"principled","base_color":rgb(.09,.09,.095),"roughness":.8}},
 "platine":{"type":"twosided","b":{"type":"principled","base_color":rgb(.030,.034,.030),"roughness":.5,"specular":.4}},
 "gruen":{"type":"twosided","b":{"type":"principled","base_color":rgb(.045,.17,.09),"roughness":.45,"specular":.5}},
 "netzteil":{"type":"twosided","b":{"type":"principled","base_color":rgb(.075,.078,.085),"roughness":.5,"specular":.5}},
 "sicherung":{"type":"twosided","b":{"type":"principled","base_color":rgb(.16,.19,.27),"roughness":.5,"specular":.5}},
 "bedien":{"type":"twosided","b":{"type":"principled","base_color":rgb(.30,.31,.33),"metallic":.4,"roughness":.35}},
 "hell":{"type":"twosided","b":{"type":"principled","base_color":rgb(.78,.74,.62),"roughness":.5}},
 "messing":{"type":"twosided","b":{"type":"principled","base_color":rgb(.70,.52,.18),"metallic":.7,"roughness":.35}},
 "led":{"type":"twosided","b":{"type":"principled","base_color":rgb(1.0,.52,.10),"roughness":.5}},
 "klar":{"type":"thindielectric","int_ior":1.3,"specular_transmittance":rgb(.93,.95,.95)},
 "glas":{"type":"mask","opacity":.42,"b":{"type":"twosided","b":{"type":"principled","base_color":rgb(.30,.31,.32),"roughness":.18,"specular":.7}}},
 "schnitt":{"type":"twosided","b":{"type":"diffuse","reflectance":rgb(.93,.42,.07)}}}
def bs(d): 
    d=dict(d); b=d.pop("b",None)
    if b is not None: d["bsdf"]=bs(b)
    return d
def rendern(n,hoehe_px=1800,dreh=0,el=8.0,spp=64,netzname=None,y0=0.0,ohne="",lichtaus=False):
    t0=time.time(); nn=netzname or n; z=np.load(f"/home/user/netze/{nn}.npz"); t=json.load(open(f"/home/user/netze/{nn}.json")); N={i:(u,ti,b) for i,u,ti,b in(namen.koerper(n) or [])}
    if n=="falten":
        for x in t:
            if max(b-a for a,b in zip(x["lo"],x["hi"]))<2.6: x["farbe"]="#ff9a2e"
    R=np.array([[np.cos(np.radians(dreh)),-np.sin(np.radians(dreh)),0],[np.sin(np.radians(dreh)),np.cos(np.radians(dreh)),0],[0,0,1]])
    G={}; lo=np.full(3,1e9); hi=-lo; pos={}
    def dazu(k,v,f):
        G.setdefault(k,[[],[],0]); g=G[k]; g[0].append(v); g[1].append(f+g[2]); g[2]+=len(v)
    for x in t:
        i=x["i"]; u,ti,_=N.get(i,("led","LED","")) ; 
        if x["farbe"]!="#ff9a2e" and i not in N: ti=x["farbe"]
        v=(z[f"v{i}"].astype(np.float64)@R.T); f=z[f"f{i}"]; a=art(ti,x["farbe"]); 
        if ohne and re.search(ohne,ti): continue
        pos.setdefault(ti,[]).append([i,v.min(0).round(1).tolist(),v.max(0).round(1).tolist()])
        lo=np.minimum(lo,v.min(0)); hi=np.maximum(hi,v.max(0))
        c=(v.min(0)+v.max(0))/2
        if "wange" in ti.lower() and c[1]<y0: continue   # vordere Stuetzwange verdeckt sonst die Einbauten
        if "Gerätefuß" in ti:   # Fuesse in die Schnittebene gedreht, sonst verdeckt sie die Platte
            if c[1]>y0: continue
            v=v-np.array([0,c[1]-y0-12,0]); c=(v.min(0)+v.max(0))/2
        if HUELLE.search(ti) and x["farbe"]!="#ff9a2e" and "schraube" not in ti and "Glasstein mit" not in ti and not re.search("Netzteil|Klemm|klemm",ti):
            m=trimesh.Trimesh(v,f,process=False); m.merge_vertices(digits_vertex=4 if n!="falten" else 3); m.update_faces(m.nondegenerate_faces())
            if m.bounds[0][1]<y0-.01:
                if m.bounds[1][1]<=y0+.5: continue
                try: s=trimesh.intersections.slice_mesh_plane(m,[0,1,0],[0,y0+.013,0],cap=bool(m.is_watertight))
                except Exception as e: print("ohne Deckflaeche",ti,e); s=trimesh.intersections.slice_mesh_plane(m,[0,1,0],[0,y0+.013,0],cap=False)
                nr=s.face_normals; mitte=s.triangles_center; q=(nr[:,1]<-.999)&(np.abs(mitte[:,1]-y0-.013)<.02)
                for sel,k in((q,"schnitt"),(~q,a)):
                    if sel.any(): ff=s.faces[sel]; uu,inv=np.unique(ff,return_inverse=True); dazu(k,s.vertices[uu],inv.reshape(-1,3))
                continue
        elif re.search("schraube|Mutter|mutter|Gleiter|Gummifuß|Gerätefuß|Gewindestift|Gewindebolzen|Bolzen|bolzen",ti) and c[1]<-6 and np.hypot(c[0],c[1])>74: continue   # sitzt im weggeschnittenen Teil
        dazu(a,v,f)
    S=.01; sc={"type":"scene","integrator":{"type":"path","max_depth":10,"hide_emitters":True}}
    from render import normalen
    for k,(V,F,_) in G.items():
        v=np.concatenate(V); f=np.concatenate(F); 
        # Ecken nach Kantenwinkel trennen, damit Flaechen sauber schattiert werden
        fl=k in("schnitt",); me=mi.Mesh(k,mi.TensorXu(f.astype(np.uint32)),mi.TensorXf((v*S).astype(np.float32)),mi.TensorXf(np.zeros((0,3),np.float32)),mi.TensorXf(np.zeros((0,2),np.float32)),face_normals=True); fn=PLY+k+".ply"; me.write_ply(fn)
        sc["n_"+k]={"type":"ply","filename":fn,"face_normals":True,"bsdf":bs(MAT[k])}
    # Kamera: gerade Projektion, leicht von oben
    e=np.radians(el); blick=np.array([0,np.cos(e),-np.sin(e)]); oben=np.array([0,np.sin(e),np.cos(e)])
    ecken=np.array([[x,y,zz] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for zz in(lo[2],hi[2])]); h=ecken@oben; b=ecken[:,0]; h0,h1=h.min()-6,h.max()+6; b0,b1=b.min()-6,b.max()+6
    H=hoehe_px; W=int(round(H*(b1-b0)/(h1-h0)/4))*4; mb,mh=(b0+b1)/2,(h0+h1)/2; ziel=np.array([mb,0,0])+oben*(mh-0) ; ziel=ziel; o=ziel-blick*3000
    sx=(b1-b0)/2*S
    sc["cam"]={"type":"orthographic","near_clip":.1,"far_clip":100.,"to_world":T().look_at(origin=list(o*S),target=list(ziel*S),up=[0,0,1]).scale([sx,sx,1]),
      "film":{"type":"hdrfilm","width":W,"height":H,"pixel_format":"rgba","component_format":"float32","rfilter":{"type":"gaussian"}},"sampler":{"type":"independent","sample_count":spp}}
    g=(hi[2]-lo[2])*S; m=(ziel*S).tolist()
    sc["env"]={"type":"constant","radiance":rgb(.62,.63,.65)}
    def li(d,r,w): p=np.array(m)+np.array(d)*g; return {"type":"rectangle","to_world":T().look_at(origin=p.tolist(),target=m,up=[0,0,1]).scale([r*g,r*g,1]),"emitter":{"type":"area","radiance":rgb(w,w,w)}}
    sc["l1"]=li([-1.3,-1.6,1.1],.55,2.6); sc["l2"]=li([1.7,-1.1,.5],.40,1.1)
    s=mi.load_dict(sc); A=None; nn2=max(1,spp//16)
    for i in range(nn2): a=np.array(mi.render(s,spp=16,seed=i),dtype=np.float32); A=a if A is None else A+a
    A/=nn2; al=np.clip(A[...,3:4],0,1); c=A[...,:3]/np.maximum(al,1e-3); import pyoidn; c=pyoidn.denoise(np.ascontiguousarray(np.where(al>0,c,0).astype(np.float32)),hdr=True); c=np.clip(c*1.06,0,None); c=c*(1+c/9)/(1+c*.55)*1.12
    y=np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,1e-6)**(1/2.4)-.055); from PIL import Image
    im=np.concatenate([np.clip(y,0,1),al],-1); Image.fromarray((im*255+.5).astype(np.uint8),"RGBA").save(f"/home/user/bilder/{n}_schnitt.png")
    json.dump({"b0":b0,"b1":b1,"h0":h0,"h1":h1,"el":el,"dreh":dreh,"W":W,"H":H,"pos":pos},open(f"/home/user/bilder/{n}_schnitt.json","w"),ensure_ascii=False)
    print(n,W,H,round(time.time()-t0,1),"s",{k:len(v[0]) for k,v in G.items()})
if __name__=="__main__":
    import argparse; ap=argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--px",type=int,default=1800); ap.add_argument("--dreh",type=float,default=0); ap.add_argument("--el",type=float,default=8); ap.add_argument("--spp",type=int,default=64); ap.add_argument("--y0",type=float,default=0); ap.add_argument("--ohne",default=""); a=ap.parse_args()
    rendern(a.name,a.px,a.dreh,a.el,a.spp,y0=a.y0,ohne=a.ohne)
