"""STEP der ganzen Leuchte einlesen. Je Koerper: Farbe, Huellquader, Netz. Ablage als NPZ, dazu eine Tabelle."""
import sys,json,numpy as np,time
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.Quantity import Quantity_Color
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_ShapeEnum, TopAbs_Orientation
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.collections import Sequence_TDF_Label
from OCP.XCAFDoc import XCAFDoc_ShapeTool
def netz(solid,tol,ang):
    BRepMesh_IncrementalMesh(solid,tol,False,ang,True)
    V=[];F=[];n=0
    ex=TopExp_Explorer(solid,TopAbs_ShapeEnum.TopAbs_FACE)
    while ex.More():
        f=TopoDS.Face(ex.Current()); loc=TopLoc_Location()
        t=BRep_Tool.Triangulation_s(f,loc)
        if t is not None:
            tr=loc.Transformation(); k=t.NbNodes()
            p=np.empty((k,3))
            for i in range(1,k+1):
                q=t.Node(i).Transformed(tr); p[i-1]=(q.X(),q.Y(),q.Z())
            m=t.NbTriangles(); g=np.empty((m,3),np.int32)
            for i in range(1,m+1):
                a,b,c=t.Triangle(i).Get(); g[i-1]=(a-1,b-1,c-1)
            if f.Orientation()==TopAbs_Orientation.TopAbs_REVERSED: g=g[:,[0,2,1]]
            V.append(p);F.append(g+n);n+=k
        ex.Next()
    return (np.vstack(V),np.vstack(F)) if V else (np.zeros((0,3)),np.zeros((0,3),np.int32))
def main(p,ziel,tol=0.15,ang=0.18):
    t0=time.time()
    doc=TDocStd_Document(TCollection_ExtendedString("x"))
    r=STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True)
    r.ReadFile(p); r.Transfer(doc)
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    ls=Sequence_TDF_Label(); st.GetFreeShapes(ls)
    out={};tab=[]
    from OCP.TDF import TDF_Label
    T=(XCAFDoc_ColorType.XCAFDoc_ColorSurf,XCAFDoc_ColorType.XCAFDoc_ColorGen)
    def farbe(l):
        c=Quantity_Color()
        for t in T:
            if ct.GetColor_s(l,t,c): return (c.Red(),c.Green(),c.Blue())
        return None
    def hexfarbe(rgb):
        if rgb is None: return "-"
        x=np.array(rgb); x=np.where(x<=0.0031308,x*12.92,1.055*np.power(np.clip(x,1e-9,1),1/2.4)-0.055)
        return "#%02x%02x%02x"%tuple(int(round(q*255)) for q in np.clip(x,0,1))
    cache={}
    def geh(lab,ort,rgb):
        ref=TDF_Label(); l=lab
        if XCAFDoc_ShapeTool.IsReference_s(lab):
            XCAFDoc_ShapeTool.GetReferredShape_s(lab,ref); l=ref
            ort=ort.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(lab)) if ort is not None else XCAFDoc_ShapeTool.GetLocation_s(lab)
        rgb=farbe(lab) or farbe(l) or rgb
        if XCAFDoc_ShapeTool.IsAssembly_s(l):
            comp=Sequence_TDF_Label(); XCAFDoc_ShapeTool.GetComponents_s(l,comp,False)
            for j in range(1,comp.Length()+1): geh(comp.Value(j),ort,rgb)
            return
        s=XCAFDoc_ShapeTool.GetShape_s(l)
        ex=TopExp_Explorer(s,TopAbs_ShapeEnum.TopAbs_SOLID); n=0
        while ex.More():
            so=ex.Current(); key=(l.Tag(),l.Father().Tag(),n)
            if key not in cache:
                c=Quantity_Color(); f2=None
                for t in T:
                    if ct.GetColor(so,t,c): f2=(c.Red(),c.Green(),c.Blue());break
                cache[key]=(netz(so,tol,ang),f2)
            (V,F),f2=cache[key]; n+=1
            if len(V):
                if ort is not None:
                    tr=ort.Transformation(); M=np.array([[tr.Value(a,b) for b in range(1,5)] for a in range(1,4)])
                    W=V@M[:,:3].T+M[:,3]
                else: W=V
                i=len(tab); lo=W.min(0);hi=W.max(0)
                out[f"v{i}"]=W.astype(np.float32);out[f"f{i}"]=F.astype(np.int32)
                tab.append(dict(i=i,farbe=hexfarbe(f2 or rgb),lo=[round(float(x),2) for x in lo],hi=[round(float(x),2) for x in hi],tri=len(F)))
            ex.Next()
    for k in range(1,ls.Length()+1): geh(ls.Value(k),None,None)
    np.savez(ziel+".npz",**out); json.dump(tab,open(ziel+".json","w"))
    print(ziel.split("/")[-1],len(tab),"Koerper",sum(t["tri"] for t in tab),"Dreiecke",round(time.time()-t0,1),"s")
if __name__=="__main__": main(*sys.argv[1:3])
