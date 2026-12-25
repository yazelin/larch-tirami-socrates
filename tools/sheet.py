import sys;from PIL import Image,ImageDraw
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);fs=sys.argv[4:]
ims=[Image.open(f).convert('RGB') for f in fs];ims=[i.resize((w,int(i.height*w/i.width))) for i in ims];h=max(i.height for i in ims)+18
s=Image.new('RGB',(cols*w,h*((len(ims)+cols-1)//cols)),'white');d=ImageDraw.Draw(s)
for k,i in enumerate(ims):
    x,y=k%cols*w,k//cols*h;s.paste(i,(x,y+18));d.text((x+4,y+3),fs[k].split('/')[-1],fill='red')
s.save(out,quality=88)
