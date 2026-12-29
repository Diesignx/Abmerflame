import sys; from PIL import Image
aus,sp=sys.argv[1],int(sys.argv[2]); L=[Image.open(f"/home/user/bilder/{x}_v.jpg").crop((330,0,744,526)) for x in sys.argv[3:]]
im=Image.new("RGB",(414*sp,526*((len(L)+sp-1)//sp)))
for i,x in enumerate(L): im.paste(x,((i%sp)*414,(i//sp)*526))
im.save(aus,quality=90)
