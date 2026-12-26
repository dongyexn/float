import numpy as np,cv2,sys
from PIL import Image,ImageDraw
from scipy import ndimage as nd
O='/mnt/user-data/outputs/facepng/v2/';K='M09 M10 M12 M23 M25 M31 M40 M43 M44 M45 M48 F06 F07 F08 F12 F14 F18 F25 F33 F34 F41 F42 F43 U13'.split();R=[]
for k in K:
    q=np.asarray(Image.open(O+k+'.png').convert('RGBA')).astype(np.float32);A=q[...,3:]/255;o=q[...,:3]*A+np.float32([238,221,203])*(1-A);n=np.asarray(Image.open('/tmp/tr_%s.png'%k).convert('RGB')).astype(np.float32);h=lambda z:cv2.resize(z,(1024,768),interpolation=cv2.INTER_AREA);a,b=h(o),h(n);d=np.stack([cv2.GaussianBlur(a[...,c]-b[...,c],(0,0),1.) for c in range(3)],-1);e=np.sqrt((d**2).sum(-1))
    peach=(a[...,0]>200)&(a[...,0]-a[...,2]>42)&(np.sqrt(((b-np.float32([238,221,203]))**2).sum(-1))<12);e[nd.binary_dilation(peach,iterations=2)]=0
    l,m=nd.label(e>22)
    for i in range(1,m+1):
        w=np.maximum(0,e-15)*(l==i);s=w.sum();y,x=np.nonzero(l==i);R.append((s,k,int(x.mean()*2),int(y.mean()*2),len(x)))
    R_=[r for r in R if r[1]==k];print(k,len(R_),round(sum(r[0] for r in R_)),end=' | ')
R.sort(reverse=True);print();print([(int(r[0]),)+r[1:] for r in R[:40]])
S=140;o=Image.new('RGB',(6*S*2+60,8*S+8));d=ImageDraw.Draw(o)
for i,(s,k,x,y,n) in enumerate(R[:48]):
    q=Image.open(O+k+'.png').convert('RGBA');bg=Image.new('RGBA',q.size,(238,221,203,255));bg.alpha_composite(q);b=(x-45,y-45,x+45,y+45);X=(i%6)*(2*S+10);Y=i//6*S;o.paste(bg.convert('RGB').crop(b).resize((S-2,S-2),3),(X,Y));o.paste(Image.open('/tmp/tr_%s.png'%k).crop(b).resize((S-2,S-2),3),(X+S,Y));d.text((X+2,Y+1),'%s %d,%d'%(k,x,y),fill=(255,0,0))
o.save('/tmp/worst.png')
