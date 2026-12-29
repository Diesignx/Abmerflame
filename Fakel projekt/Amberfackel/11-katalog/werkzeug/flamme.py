"""Helligkeit der LEDs (0..1) an beliebigen Punkten, gerechnet mit dem Code der Firmware (flame.c). Konstanten wie main.c 0.6."""
import ctypes as C, numpy as np, subprocess, os
M="/home/user/fw"; SO=M+"/fl.so"
if not os.path.exists(SO): subprocess.check_call(["gcc","-O2","-shared","-fPIC","-I"+M,M+"/flame.c",M+"/layout.c",M+"/zuenden.c","-lm","-o",SO])
F=C.c_float; fp=C.POINTER(F); L=C.CDLL(SO); L.flame_init.restype=C.c_bool
class Fl(C.Structure): _fields_=[("n",C.c_int),("tab",C.c_void_p),("s",C.c_void_p),("c",C.c_void_p)]
arr=lambda a:np.ascontiguousarray(a,np.float32).ctypes.data_as(fp)
def bilder(x,y,d,dy,kette,versatz,n=240,seed=11,vor=48):
    """x -1..1, y 0..1 (unten..oben), d -1/0/1, kette je Punkt, versatz in Bildern je Kette -> V[n, Punkte]"""
    o=np.argsort(kette,kind="stable"); X=np.ascontiguousarray(x[o],np.float32);Y=np.ascontiguousarray(y[o],np.float32);D=np.ascontiguousarray(d[o],np.float32);K=kette[o]
    f=Fl(); N=len(X); assert L.flame_init(C.byref(f),N,arr(X),arr(Y),arr(D),F(dy),C.c_uint32(seed))
    for _ in range(vor): L.flame_step()
    gr=[(int(np.where(K==k)[0][0]),int(np.where(K==k)[0][-1])+1,int(k)) for k in np.unique(K)]
    V=np.zeros((n,N),np.float32)
    for i in range(n):
        L.flame_step(); a=np.zeros(N,np.float32)
        for v,b,k in gr: L.flame_render_alt(C.byref(f),a.ctypes.data_as(fp),v,b,k*versatz)
        w=np.zeros(N,np.float32); w[o]=np.clip(a*1.15,0,1)**2; V[i]=w
    return V
