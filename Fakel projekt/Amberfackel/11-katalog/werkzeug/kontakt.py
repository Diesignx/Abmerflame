import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
out=sys.argv[1]; cols=int(sys.argv[2]); cw=int(sys.argv[3]); ch=int(sys.argv[4]); fs=sys.argv[5:]
rows=(len(fs)+cols-1)//cols
S=Image.new("RGB",(cols*cw,rows*(ch+18)),"white"); d=ImageDraw.Draw(S)
f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",11)
for i,p in enumerate(fs):
    im=Image.open(p).convert("RGB"); im.thumbnail((cw-6,ch-4))
    x=(i%cols)*cw; y=(i//cols)*(ch+18)
    S.paste(im,(x+3,y+2)); d.text((x+4,y+ch),"/".join(p.split("/")[0:1]+p.split("/")[-1:])[-60:],fill="black",font=f)
S.save(out,quality=88)
