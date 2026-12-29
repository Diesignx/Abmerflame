import base64,gzip,json,sys
def roh(p):
    s=open(p,encoding='utf-8').read().strip()
    kopf,b=s.split(",",1)
    d=base64.b64decode(b)
    return d if d[:2]!=b'\x1f\x8b' else gzip.decompress(d)
if __name__=="__main__":
    r=roh(sys.argv[1])
    i=r.index(b'\n') if b'\n' in r[:200000] else -1
    print(len(r),'newline at',i); 
    dec=json.JSONDecoder(); t=r.decode('latin1'); o,e=dec.raw_decode(t); print('json end',e, list(o.keys()))
    print({k:(v if not isinstance(v,list) else v[:3]) for k,v in o.items()})
    print(len(o.get('parts',[])), 'next bytes', r[e:e+20])
