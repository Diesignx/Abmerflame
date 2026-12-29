import json,collections,sys
for n in sys.argv[1:]:
    t=json.load(open(f'/home/user/netze/{n}.json')); g=collections.defaultdict(list)
    for x in t: g[x['farbe']].append(x)
    print('#####',n,len(t))
    for f,l in sorted(g.items(),key=lambda a:-len(a[1])):
        print(f,len(l),sum(x['tri'] for x in l),[ '%gx%gx%g@%g'%(*[round(b-a,1) for a,b in zip(x['lo'],x['hi'])],x['lo'][2]) for x in sorted(l,key=lambda x:-max(b-a for a,b in zip(x['lo'],x['hi'])))[:5]])
