import sys,json;import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
from skimage.measure import marching_cubes
F='/tmp/w/f/';PX=300
def glyphs(font,text,h,track=0,over=None):
    f=ImageFont.truetype(F+font+'.ttf',1000);b=f.getbbox(text);sz=int(1000*h*PX/(b[3]-b[1]));f=ImageFont.truetype(F+font+'.ttf',sz);b=f.getbbox(text);pad=int(.55*PX);W=b[2]-b[0]+int(abs(track)*PX*len(text))+2*pad;H=b[3]-b[1]+2*pad;x=pad-b[0];L=[]
    for i,c in enumerate(text):
        im=Image.new('L',(W,H));dy=int((over or [0]*9)[i]*PX);ImageDraw.Draw(im).text((x,pad-b[1]-dy),c,font=f,fill=255);L.append(np.asarray(im)>127)
        k=f.getlength(text[i:i+2])-f.getlength(c)-f.getlength(text[i+1:i+2]) if i+1<len(text) else 0;x+=f.getlength(c)+k+track*PX
    return L
sdf=lambda m:np.where(m,-edt(m),edt(~m))/PX
def poisson(M,s):
    I=-np.ones(M.shape,int);n=M.sum();I[M]=np.arange(n);r,c,v=[np.arange(n)],[np.arange(n)],[np.full(n,4.)]
    for ax,k in((0,1),(0,-1),(1,1),(1,-1)):J=np.roll(I,k,ax);q=M&(J>=0);r.append(I[q]);c.append(J[q]);v.append(np.full(q.sum(),-1.))
    u=np.zeros(M.shape);u[M]=spsolve(coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c)))).tocsc(),np.full(n,s*s));return u
def smooth(v,f,it):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);W=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2).tocsr();W.data[:]=1;W=diags(1/np.asarray(W.sum(1)).ravel())@W
    for _ in range(it):v=v+.5*(W@v-v);v=v-.52*(W@v-v)
    return v
def inflate(d,hz,q=4,crease=None,pw=1.):
    s=q/PX;d=gaussian_filter(d,2)[::q,::q].T[:,::-1];M=d<0;u=gaussian_filter(poisson(M,s),1.0);u=np.where(d<-.004,u,np.minimum(u,-d*.10));h=(np.maximum(u,0)/u.max())**pw
    if crease is not None:h=h*(1+crease[::q,::q].T[:,::-1])
    hh=np.where(u>0,h*hz*hz,u);Z=np.arange(-hz*1.12-.06,hz*1.12+.06,s);G=(Z[None,None]**2-hh[:,:,None])/(2*np.sqrt(np.maximum(hh,3e-3)))[:,:,None];G=np.pad(G,1,constant_values=1.);v,f,_,_=marching_cubes(G.astype(np.float32),0,spacing=(s,)*3);v+=np.array([-s,-s,Z[0]-s]);f=f[:,::-1]
    t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=f[:,::-1] if (v[f[:,0]]*t).sum()<0 else f;return smooth(v,f,24),f
def squeeze(font,text,h,grow,track,over,wt=None):
    """글자를 부풀리되 서로 만나는 곳에서 멈춘다 → 맞눌린 자국. 가는 틈만 남긴다"""
    D=[sdf(m) for m in glyphs(font,text,h,track,over)];D=[gaussian_filter(a,3) for a in D];O=[]
    for i,a in enumerate(D):
        o=np.min([b-(0) for j,b in enumerate(D) if j!=i],0);O.append(np.maximum(a-grow,(a-o)*.5+.004))
    return O
if __name__=='__main__':
    R={}
    # 맞눌린 풍선: 대문자
    for i,d in enumerate(squeeze('bagel-fat-one','FLOAT',1.6,.105,-.02,[0,.0,.03,-.01,.02])):
        yy,xx=np.mgrid[0:d.shape[0],0:d.shape[1]]/PX;n=gaussian_filter(np.sin((xx*1.1+yy*.7)*33+2*np.sin(xx*7+yy*5)+i)+.6*np.sin((xx*.8-yy*1.2)*41+i*2),2)
        v,f=inflate(d,.47,crease=n*.055*np.exp(np.minimum(d,0)/.07));R[f'p{i}v']=v;R[f'p{i}f']=f
    # 젤리: 소문자
    for i,m in enumerate(glyphs('fredoka','float',1.7,-.035)):
        v,f=inflate(gaussian_filter(sdf(m),4)-.035,.33);R[f'j{i}v']=v;R[f'j{i}f']=f
    np.savez('/tmp/w/n8/m.npz',**R);print({k:len(v) for k,v in R.items() if k.endswith('v')})
