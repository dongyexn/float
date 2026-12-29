# 서체(OFL) 윤곽 → 거리장 → 둥근 모서리 3D 메시. 뒤판 없음
import json;import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
from skimage.measure import marching_cubes
from scipy.sparse import coo_matrix,diags
F='/tmp/w/f/';OUT={};PX=260  # 한 단위 = 260화소
def smooth(v,f,it):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);W=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2).tocsr();W.data[:]=1;W=diags(1/np.asarray(W.sum(1)).ravel())@W
    for _ in range(it):v=v+.5*(W@v-v);v=v-.52*(W@v-v)
    return v
def solid(name,mask,x0,y1,depth,R,puff=0,fat=0,it=14):
    """mask: 화소(행=위→아래). depth 두께, R 모서리 둥글기, puff 앞면 부풀기, fat 굵기"""
    m=mask>.5;d=(np.where(m,-edt(m),edt(~m))/PX);d=gaussian_filter(d,2.0)-fat;q=3;d=d[::q,::q].T[:,::-1];s=q/PX;nx,ny=d.shape;x=x0+np.arange(nx)*s;y=y1-(mask.shape[0]//q)*s+np.arange(ny)*s
    t=np.clip(-d,0,None);h=depth/2+puff*(1-np.exp(-t/.16));z=np.arange(-depth/2-puff-.06,depth/2+puff+.06,s);a=d[:,:,None]+R;b=np.abs(z)[None,None]-h[:,:,None]+R
    v=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-R;v=np.pad(v,1,constant_values=1.)
    p,f,_,_=marching_cubes(v.astype(np.float32),0,spacing=(s,s,s));p+=np.array([x[0]-s,y[0]-s,z[0]-s]);f=f[:,::-1];n=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
    if (p[f[:,0]]*n).sum()<0:f=f[:,::-1]
    p=smooth(p,f,it);OUT[name]=dict(p=np.round(p,4).ravel().tolist(),i=f.ravel().tolist())
def word(key,font,text,h,split,track=0,**k):
    f=ImageFont.truetype(F+font+'.ttf',1000);b=f.getbbox(text);sz=int(1000*h*PX/(b[3]-b[1]));f=ImageFont.truetype(F+font+'.ttf',sz);b=f.getbbox(text);pad=70;I={}
    if not split:
        im=Image.new('L',(b[2]-b[0]+2*pad,b[3]-b[1]+2*pad));ImageDraw.Draw(im).text((pad-b[0],pad-b[1]),text,font=f,fill=255);solid(key+'w',np.asarray(im)/255.,-pad/PX,(b[3]+pad)/PX*0+ (pad+b[3]-b[1])/PX,**k);I['w']=(b[2]-b[0])/PX;I['h']=(b[3]-b[1])/PX
    else:
        x=0;I['c']=[]
        for i,ch in enumerate(text):
            g=f.getbbox(ch);im=Image.new('L',(g[2]-g[0]+2*pad,b[3]-b[1]+2*pad));ImageDraw.Draw(im).text((pad-g[0],pad-b[1]),ch,font=f,fill=255);X=(x+g[0]-pad)/PX;solid(f'{key}{i}',np.asarray(im)/255.,X,(pad+b[3]-b[1])/PX,**k)
            I['c'].append([(x+(g[0]+g[2])/2)/PX,(g[2]-g[0])/PX,(b[3]-g[3])/PX,(b[3]-g[1])/PX]);kern=f.getlength(text[i:i+2])-f.getlength(text[i:i+1])-f.getlength(text[i+1:i+2]) if i+1<len(text) else 0;x+=f.getlength(ch)+kern+track*PX
        I['w']=I['c'][-1][0]+I['c'][-1][1]/2;I['h']=(b[3]-b[1])/PX
    OUT[key]={'info':I};print(key,I)
word('a','bagel-fat-one','float',1.7,1,track=-.035,depth=.62,R=.12,puff=.05)
word('b','leckerli-one','float',2.1,0,depth=.40,R=.105,puff=.03,fat=.012)
word('c','fredoka','float',1.7,1,track=-.01,depth=.46,R=.10,puff=.03,fat=.01)
word('d','unbounded','FLOAT',1.25,1,track=.0,depth=.95,R=.055,puff=0)
json.dump(OUT,open('font.json','w'))
