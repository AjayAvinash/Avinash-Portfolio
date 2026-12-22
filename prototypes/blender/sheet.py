import sys; from PIL import Image
# sheet.py out.png width  name[:x0,y0,x1,y1 in 0..1] ...
W=int(sys.argv[2]); ims=[]
for a in sys.argv[3:]:
    n,_,c=a.partition(':'); i=Image.open('out/'+n+'.png').convert('RGBA')
    if c: b=[float(v) for v in c.split(',')]; i=i.crop((int(b[0]*i.width),int(b[1]*i.height),int(b[2]*i.width),int(b[3]*i.height)))
    ims.append(i.resize((W,max(1,int(i.height*W/i.width)))))
s=Image.new('RGBA',(W,sum(i.height+6 for i in ims)),(110,90,210,255)); y=0
for i in ims: s.alpha_composite(i,(0,y)); y+=i.height+6
s.convert('RGB').save(sys.argv[1])
