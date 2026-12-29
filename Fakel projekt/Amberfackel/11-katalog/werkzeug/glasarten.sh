#!/bin/bash
# drei Glasoberflaechen der Glassteine-Leuchte nebeneinander
cd /home/user; venv/bin/python - <<'PY'
import sys; sys.path.insert(0,"/home/user/kat"); sys.argv=["x"]
from lauf import *; import numpy as np
from PIL import Image,ImageDraw,ImageFont
A=[("klar","außen und innen poliert",dict(rau="keine",a=.02)),("innen satiniert","vorgeschlagen",dict()),("beidseitig satiniert","weich und dunkler",dict(rau="beide",a=.30))]; W_,H_=560,1240; ims=[]
for n,u,g in A:
    X,_=rechnen("glassteine",W_,H_,64,16,None,aus=(0,470,1060),hell=.35,ledfaktor=2,glasart=g); y=ton(schein(X,W_*2),15); ims.append(Image.fromarray((np.clip(y,0,1)*255+.5).astype(np.uint8)))
b=Image.new("RGB",(3*W_+24,H_+92),"#14100d"); d=ImageDraw.Draw(b); f=lambda g,s:ImageFont.truetype([l.split(":")[0] for l in __import__("subprocess").run(["fc-match","-f","%{file}:\n",g],capture_output=True,text=True).stdout.splitlines()][0],s)
for i,(im,(n,u,_)) in enumerate(zip(ims,A)): x=i*(W_+12); b.paste(im,(x,0)); d.text((x+W_/2,H_+30),n,fill="#f4ede4",font=f("Inter:semibold",27),anchor="mm"); d.text((x+W_/2,H_+64),u,fill="#a89b8d",font=f("Inter",21),anchor="mm")
b.save(RP+"glassteine_glasarten.jpg",quality=92,subsampling=0)
PY
