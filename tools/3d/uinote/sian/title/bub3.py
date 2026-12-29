# 버블 글자를 3D로: bub.py의 글자 꼴 → 얇은 막이 부푼 모양(포아송) → 앞으로 빵빵하게. 새싹·구름 없음
import sys;sys.path.insert(0,'/tmp/w');AV=sys.argv[1:];sys.argv=sys.argv[:1]
import L as _L;from bal import *;import bub,cv2
from scipy.ndimage import gaussian_filter
COL=dict(F='#ff6a2b',L='#5cc42c',O='#ffbe1c',A='#ff72ae',T='#2f9dff')
LY=dict(F=(-.03,.08,8,1.0,1),L=(.96,-.10,-6,.97,3.2),O=(1.90,.05,4,1.03,0),A=(2.89,-.10,-3,1.0,3),T=(3.82,.09,-8,1.0,1))
S=.0085;DZ=.40
def shape(ch,X,Y):
    g=bub.G[ch];d=None
    for p in g['s']:q=bub.stroke(X,Y,p);d=q if d is None else bub.smin(d,q,g['k'])
    for h in g['h']:d=np.maximum(d,-bub.el(X,Y,*h))
    return d.astype(float)
def letter3(ch,hz=.50,lw=0):
    x=np.arange(-.62,1.62,S);y=np.arange(-.62,1.68,S);X,Y=np.meshgrid(x,y,indexing='ij');d=shape(ch,X,Y);M=d<0;I=-np.ones(M.shape,int);n=M.sum();I[M]=np.arange(n);r,c,v=[np.arange(n)],[np.arange(n)],[np.full(n,4.)]
    for ax,s in((0,1),(0,-1),(1,1),(1,-1)):J=np.roll(I,s,ax);k=M&(J>=0);r.append(I[k]);c.append(J[k]);v.append(np.full(k.sum(),-1.))
    u=np.zeros(M.shape);u[M]=spsolve(coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c)))).tocsc(),np.full(n,S*S));u=gaussian_filter(u,1.6);u=np.where(d<-.004,u,np.minimum(u,-d*.10));hh=u/u.max()*hz*hz
    Z=np.arange(-.16,hz+.05,S*1.5);zz=np.where(Z<0,Z*4.2,Z);F=(zz[None,None]**2-hh[:,:,None])/(2*np.sqrt(np.maximum(hh,2e-3)))[:,:,None];v,f=mc(F,x,y,Z);P_=None
    if lw:
        x=np.arange(-.74,1.74,S);y=np.arange(-.80,1.74,S);X,Y=np.meshgrid(x,y,indexing='ij');e=np.min([shape(ch,X,Y+q) for q in np.linspace(0,.095,7)],0)-lw;zp=np.arange(-.32,-.06,.02);P_=mc(pillow(e,zp+.21,.09,.025),x,y,zp)
    return v,f,P_
def go(name,line=None,lw=.050,px=1600,spp=56):
    bpy.ops.wm.read_factory_settings(use_empty=True);_L._m.clear()
    for ch in'FLOAT':
        x,y,r,s,z=LY[ch];cx,cy=bub.G[ch]['c'];v,f,p=letter3(ch,lw=lw if line else 0);t=lambda v:rot((v-np.array([cx,cy,0]))*s,0,0,math.radians(r))+np.array([x+cx-2.45,y+cy-.52,z*DZ]);M=bmat(ch,COL[ch],0);b=M.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.26;b.inputs['Coat Weight'].default_value=.65;b.inputs['Coat Roughness'].default_value=.035;b.inputs['Subsurface Weight'].default_value=.3
        add(t(v),f,(1,1,1),M)
        if p:
            m=mat('ln',.7,0,.1);add(t(p[0]),p[1],lin(line),m)
    soft(-3.0,4.6,5.0,1.5,.8,330);soft(-4.6,1.2,4.2,.5,1.6,70);soft(3.8,3.2,5.2,.7,.5,90);soft(0,-4.5,3.0,5,.6,45)
    render(name,px,int(px*2.62/5.95),-.03,-.01,5.95,el=3,sun=1.55,fill=.60,sd=(-.45,.85,.70),spp=spp);from PIL import Image
    i=Image.open(f'/tmp/w/out/{name}.png').convert('RGBA');q=i.getchannel('A').point(lambda v:255*(v>8)).getbbox();print(name,i.size,q,flush=True);i.crop(q).save(f'/tmp/w/out/{name}.png')
V=dict(a={},b=dict(line='#3f2368'),c=dict(line='#fffdf8',lw=.075))
for a in AV:go('b3'+a,**V[a])
