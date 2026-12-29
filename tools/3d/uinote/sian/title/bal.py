# 풍선 글자 로고: 획을 아주 굵게 부풀린 2D 꼴 → 얇은 막이 부푼 모양(포아송 방정식) → 서로 겹쳐 뭉친다. 구름판 없음
import sys;sys.path.insert(0,'/tmp/w');from L import *
import L as _L
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter
from mathutils import Vector
H=1.10
B={'F':([[(.0,0),(0,H),(.50,H)],[(0,.45),(.36,.45)]],.292,[]),'L':([[(0,H),(0,0),(.46,0)]],.312,[]),'O':([arc(.35,H/2,.33,H/2-.04,0,2*P,60)],.325,[(.35,H/2,.062,.165)]),
 'A':([[(0,0),(.36,H-.10),(.40,H-.10),(.76,0)],[(.18,.25),(.58,.25)]],.288,[(.38,.50,.062,.085)]),'T':([[(0,H),(.80,H)],[(.40,H),(.40,0)]],.302,[])}
S=.0085
def letter(ch,foil=0,fat=1.0,seed=0):
    st,R,ho=B[ch];w=max(p[0] for l in st for p in l);m=R+.12;x=np.arange(-m,w+m,S);y=np.arange(-m,H+m,S);X,Y=np.meshgrid(x,y,indexing='ij');d=None
    for pl in st:q=seg(X,Y,pl)-R;d=q if d is None else smin(d,q,.05 if ch=='F' else .13)
    for a,b,rx,ry in ho:d=np.maximum(d,(1-np.hypot((X-a)/rx,(Y-b)/ry))*min(rx,ry))
    M=d<0;I=-np.ones(M.shape,int);n=M.sum();I[M]=np.arange(n);r,c=[np.arange(n)],[np.arange(n)];v=[np.full(n,4.)]
    for ax,s in((0,1),(0,-1),(1,1),(1,-1)):
        J=np.roll(I,s,ax);k=M&(J>=0);r.append(I[k]);c.append(J[k]);v.append(np.full(k.sum(),-1.))
    u=np.zeros(M.shape);u[M]=spsolve(coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c)))).tocsc(),np.full(n,S*S))
    u=gaussian_filter(u,1.6);sl=.10;u=np.where(d<-.004,u,np.minimum(u,-d*sl))
    if foil:  # 이음매 둘레의 잔주름
        _,ix=edt(M,return_indices=True);g=np.arctan2(Y-Y.mean(),X-X.mean());bx,by=x[ix[0]],y[ix[1]];rg=np.random.default_rng(seed);t=np.arctan2(by-H/2,bx-w/2)
        s_=bx*1.0+by*1.13;f=np.sin(s_*46+2*np.sin(s_*9+seed))*.6+np.sin((bx-by)*39+seed)*.4;u=u*(1+gaussian_filter(f,2)*.20*np.exp(d/.10)*foil*(d<0))
    mx=u.max();hz=.40*fat*(mx/.0305)**.25;hh=u/mx*hz*hz;Z=np.arange(-hz-.04,hz+.04,S*1.6);F=(Z[None,None]**2-hh[:,:,None])/(2*np.sqrt(np.maximum(hh,1e-3)))[:,:,None]
    if foil:F=np.minimum(F,np.maximum(np.abs(Z)[None,None]-.011,(d-.030-.004*np.sin(X*60+Y*47))[:,:,None]))
    v,f=mc(F,x,y,Z);v=v-np.array([w/2,H/2,0]);return v,f,w+2*R
def bmat(n,col,foil):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;b=N.nodes['Principled BSDF'];c=lin(col);b.inputs['Base Color'].default_value=(*c,1)
    if foil:b.inputs['Roughness'].default_value=.24;b.inputs['Metallic'].default_value=.38;b.inputs['Coat Weight'].default_value=.7;b.inputs['Coat Roughness'].default_value=.06
    else:
        b.inputs['Roughness'].default_value=.30;b.inputs['Coat Weight'].default_value=.55;b.inputs['Coat Roughness'].default_value=.05;b.inputs['Subsurface Weight'].default_value=.45;b.inputs['Subsurface Radius'].default_value=tuple(.25+.75*c);b.inputs['Subsurface Scale'].default_value=.22
    # 테두리로 갈수록 진하게(고무가 겹쳐 보이는 자리)
    lw=N.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.32;mx=N.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*c,1);mx.inputs[7].default_value=(*(c**1.45*.86),1);N.links.new(lw.outputs['Facing'],mx.inputs[0]);N.links.new(mx.outputs[2],b.inputs['Base Color']);return m
def soft(x,y,z,w,h,e):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);p=Vector((x,-z,y));o.location=p;o.rotation_euler=p.to_track_quat('Z','Y').to_euler()
COL=dict(F='#ff6b3a',L='#5cc02c',O='#ffc42e',A='#ff74ae',T='#9a7bff')
# x, y, 기울기, 앞뒤, 크기
LAY=dict(F=(-1.70,.10,.13,.00,1.0),L=(-.98,-.14,-.12,.27,.96),O=(-.14,.10,.08,-.05,1.06),A=(.74,-.10,-.07,.29,1.03),T=(1.55,.11,-.15,.03,1.0))
def run(name,foil,px=1500,spp=90,lay=LAY,sprout=1,span=4.84,hh=2.4):
    bpy.ops.wm.read_factory_settings(use_empty=True);_L._m.clear()
    for i,ch in enumerate('FLOAT'):
        v,f,w=letter(ch,foil,seed=i);x,y,r,z,s=lay[ch];v=rot(v*s,-.02,(.06,.03,0,-.03,-.06)[i],r)+np.array([x,y,z]);M=bmat(ch,COL[ch],foil);add(v,f,(1,1,1),M)
        if not foil:
            kx,ky={'F':(-.25,-H/2-.29),'L':(.06,-H/2-.31),'O':(0,-H/2-.285),'A':(-.38,-H/2-.285),'T':(0,-H/2-.30)}[ch];q=np.linspace(0,1,14);pr=np.interp(q,[0,.25,.45,.55,.8,1],[.075,.045,.04,.055,.075,.082]);a=np.linspace(0,2*P,28,endpoint=False)
            V=np.stack([np.outer(pr*(1+0*q),np.cos(a))*(1+.10*np.outer(q,np.cos(a*6))),-np.outer(q,np.ones(28))*.12,np.outer(pr,np.sin(a))],-1).reshape(-1,3)+np.array([kx,ky+.02,0]);i=(np.arange(13)[:,None]*28+np.arange(28)).ravel();j=(np.arange(13)[:,None]*28+(np.arange(28)+1)%28).ravel()
            add(rot(V*s,-.02,0,r)+np.array([x,y,z]),np.stack([i,j,j+28,i+28],1),(1,1,1),M)
    if sprout:x,y,r,z,s=lay['O'];t=y+(H/2+.325)*s-.06;card('leaf',x-.15,t+.07,z+.1,.34,-.36,flip=True);card('leaf',x+.17,t+.07,z+.1,.34,.36)
    soft(-2.6,4.2,4.2,1.8,1.0,150);soft(3.6,1.5,5,.5,2.2,40)
    render(name,px,int(px*hh/span),-.02,.03,span,el=4,sun=1.75,fill=.62,sd=(-.4,.8,.75),spp=spp)
if __name__=='__main__':
    for a in sys.argv[1:]:run('bal_'+a,dict(a=0,b=1)[a],px=1500,spp=72);print('OK',a,flush=True)
