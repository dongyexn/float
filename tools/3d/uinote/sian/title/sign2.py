# 새 팻말 세 방향. 겉그림은 OpenCV로 또렷하게 그려 입히고(정점 색이 아니라 텍스처), 살짝 아래에서 올려다봐 두께가 단추 턱처럼 보인다
import sys,json;sys.path.insert(0,'/tmp/w');from L import *
import L as _L
PX=520;hx=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)  # BGR
rs=np.random.default_rng
def noise(h,w,sx,sy,seed):  # 부드러운 잡음 0~1
    n=rs(seed).random((max(4,int(h/sy)+3),max(4,int(w/sx)+3))).astype(np.float32);n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);return np.clip(n,0,1)
def lerp(a,b,t):return a+(b-a)*t[...,None]
def rr(W,H,R,wob=0,sd=0):  # 둥근 네모 거리장 함수
    def f(X,Y):
        w=wob*(np.sin(X*2.1+sd)+.6*np.sin(X*4.7+sd*2));u=wob*.7*np.sin(Y*3.3+sd);a,b=np.abs(X)-W/2+R+u,np.abs(Y)-H/2+R+w
        return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-R
    return f
def plane(W,H,m=.12):
    w,h=int((W+2*m)*PX),int((H+2*m)*PX);x=(np.arange(w)+.5)/PX-W/2-m;y=H/2+m-(np.arange(h)+.5)/PX;X,Y=np.meshgrid(x,y);return X.astype(np.float32),Y.astype(np.float32)
def wood(X,Y,seed,base,light,line,knots=(),k=9.,rings=None):
    h,w=X.shape;g=rs(seed);q=Y+.05*np.sin(X*1.25+seed)+.025*np.sin(X*2.9+seed*2)
    for a,b,r in knots:
        d=np.hypot((X-a)*.5,Y-b);q+=np.sign(Y-b)*r*.9*np.exp(-(d/(r*1.5))**2)
    if rings is not None:q=rings
    f=q*k+noise(h,w,PX*1.6,PX*.5,seed)*.5;fr=f-np.floor(f);i=np.floor(f).astype(int);tone=rs(seed+1).random(4096)[(i*37+seed)%4096].astype(np.float32)
    c=lerp(hx(base)[None,None],hx(light)[None,None],cv2.GaussianBlur(tone,(0,0),3)*.75+.15*noise(h,w,PX*.9,PX*.02,seed+3))
    wd=.045+.05*noise(h,w,PX*.7,PX*.3,seed+5);ln=np.clip(1-np.abs(fr-.5)/wd,0,1);br=np.clip((noise(h,w,PX*.55,PX*.16,seed+7)-.40)*6,0,1) if rings is None else 1.;ln=cv2.GaussianBlur((ln*br).astype(np.float32),(0,0),1.1)
    c=lerp(c,hx(line)[None,None],ln*.72);ht=1-ln*.9
    for a,b,r in knots:
        d=np.hypot((X-a)*.62,Y-b)/r;m=np.clip((1-d)*7,0,1);c=lerp(c,hx(line)[None,None]*.86,m*.8);e=np.exp(-((d-1.25)/.13)**2);c=lerp(c,hx(line)[None,None],e*.6);ht-=e*.7+m*.3
    return c,ht
def save(n,c,ht):
    p=f'/tmp/w/s2/{n}_c.png';q=f'/tmp/w/s2/{n}_h.png';cv2.imwrite(p,np.clip(c,0,255).astype(np.uint8));cv2.imwrite(q,(np.clip(ht,0,1)*255).astype(np.uint8));return p,q
def imat(n,files,W,H,side,rough=.5,bump=.25,m=.12,edge=(.30,.72)):
    M=bpy.data.materials.new(n);M.use_nodes=True;N=M.node_tree;k=N.nodes;b=k['Principled BSDF'];g=k.new('ShaderNodeNewGeometry');s=k.new('ShaderNodeSeparateXYZ');N.links.new(g.outputs['Position'],s.inputs[0])
    def im(p,nc):t=k.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);t.extension='EXTEND';t.interpolation='Cubic';t.image.colorspace_settings.name='Non-Color' if nc else 'sRGB';N.links.new(cm.outputs[0],t.inputs[0]);return t
    def math_(op,a,v1,v2=None):
        q=k.new('ShaderNodeMath');q.operation=op;N.links.new(a,q.inputs[0]);q.inputs[1].default_value=v1
        if v2 is not None:q.inputs[2].default_value=v2
        return q.outputs[0]
    cm=k.new('ShaderNodeCombineXYZ');N.links.new(math_('MULTIPLY_ADD',s.outputs[0],1/(W+2*m),.5),cm.inputs[0]);N.links.new(math_('MULTIPLY_ADD',s.outputs[2],1/(H+2*m),.5),cm.inputs[1])
    c=im(files[0],0);h=im(files[1],1);nn=k.new('ShaderNodeSeparateXYZ');N.links.new(g.outputs['Normal'],nn.inputs[0]);mr=k.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';N.links.new(math_('MULTIPLY',nn.outputs[1],-1),mr.inputs[0]);mr.inputs[1].default_value=edge[0];mr.inputs[2].default_value=edge[1]
    mx=k.new('ShaderNodeMix');mx.data_type='RGBA';N.links.new(mr.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=(*lin(side),1);N.links.new(c.outputs[0],mx.inputs[7]);N.links.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.4;b.inputs['Coat Weight'].default_value=.12;b.inputs['Coat Roughness'].default_value=.35
    bp=k.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02;N.links.new(h.outputs[0],bp.inputs['Height']);N.links.new(bp.outputs[0],b.inputs['Normal']);return M
def body(f,W,H,hz,r,z0,M,s=.013,ext=.1):
    x=np.arange(-W/2-ext,W/2+ext,s);y=np.arange(-H/2-ext,H/2+ext,s);z=np.arange(-hz-.05,hz+.05,s);X,Y=np.meshgrid(x,y,indexing='ij');v,F=mc(pillow(f(X,Y),z,hz,r),x,y,z);add(v+np.array([0,0,z0]),F,(1,1,1),M)
def shot(n,W,H,pt=.12,pb=.14,ps=.14,px=300):
    e=math.radians(-15);sp=W+2*ps;hh=H*math.cos(e)+pt+pb;render('../s2/'+n,int(sp*px),int(hh*px),0,(pt-pb)/2,max(sp,hh),el=-15,sun=2.7,fill=.78,sd=(-.35,.95,.75),spp=72)
    print('OK',n,json.dumps([round(ps/sp,4),round(pt/hh,4),round(W/sp,4),round(H*math.cos(e)/hh,4),round(sp/hh,4)]),flush=True)
def reset():bpy.ops.wm.read_factory_settings(use_empty=True);_L._m.clear()
def sprout(x,y,z,s=.34):card('leaf',x-s*.46,y,z,s,-.34,flip=True);card('leaf',x+s*.46,y,z,s,.34)
# ---- 1 도톰한 원목: 꿀빛 판 + 새긴 결 몇 줄 + 짙은 턱
def st1(n,W,H,seed,knots=(),R=None,main=0,pt=.12):
    reset();X,Y=plane(W,H);c,h=wood(X,Y,seed,'#e2a45f','#f3c488','#b8733a',knots,k=7.5);f=rr(W,H,R or min(W,H)*.30,.010,seed);d=f(X,Y);c=lerp(c,hx('#fbdca8')[None,None],np.exp(-((d+.085)/.016)**2)*.55)
    body(f,W,H,.21,.13,0,imat('a',save(n,c,h),W,H,'#c9793a',.46,.35))
    if main:sprout(-W/2+.55,H/2+.10,.05);card('flower',W/2-.20,H/2-.02,.30,.30,.3,g=1.05);card('flower',W/2-.44,H/2+.05,.28,.20,-.5,g=1.05)
    shot(n,W,H,pt=.40 if main else pt)
# ---- 2 통나무 조각: 껍질 테 + 뽀얀 단면
def st2(n,W,H,seed,R=None,main=0,round_=0):
    reset();R=R or min(W,H)*.40;f=rr(W,H,R,.022,seed);X,Y=plane(W,H);g=lambda X,Y:f(X,Y)+.009*np.sin(X*8+seed+2*np.sin(Y*5))+.007*np.sin(Y*11+X*6)
    b=lerp(hx('#7a4a28')[None,None],hx('#9c6438')[None,None],noise(*X.shape,PX*.05,PX*.11,seed));body(g,W,H,.17,.12,-.02,imat('b',save(n+'k',b,noise(*X.shape,PX*.04,PX*.09,seed+2)),W,H,'#6b3f21',.85,.9,edge=(.1,.5)),s=.012)
    q=-f(X,Y)+.012*np.sin(X*3+seed)+.010*np.sin(Y*5+X);c,h=wood(X,Y,seed,'#f1cf9b','#fbe3bb','#d09a5c',(),k=15.,rings=q);inn=lambda X,Y:f(X,Y)+.085
    m=np.clip((-f(X,Y)-.24)*12,0,1);flat=np.broadcast_to(hx('#f7dcb0')[None,None],c.shape);c=lerp(c,flat,m*.82);h=h*(1-m)+m
    body(inn,W,H,.215,.05,-.01,imat('c',save(n+'f',c,h),W,H,'#d9a566',.5,.3),s=.012)
    if main:sprout(-W/2+.55,H/2+.08,.05);card('flower',W/2-.22,H/2-.04,.30,.30,.3,g=1.05);card('flower',W/2-.46,H/2+.03,.28,.20,-.5,g=1.05)
    shot(n,W,H,pt=.38 if main else .12)
# ---- 3 색칠한 팻말: 로고 글자의 색 + 닳아서 나무가 드러난 모서리
def st3(n,W,H,seed,col,dark,lite,main=0):
    reset();R=min(W,H)*.30;f=rr(W,H,R,.010,seed);X,Y=plane(W,H);w,hw=wood(X,Y,seed,'#d79a5b','#efc08a','#b8763f',(),k=8.);d=f(X,Y);s=X.shape
    st=noise(*s,PX*1.1,PX*.018,seed+1);p=lerp(hx(col)[None,None],hx(lite)[None,None],.10+.30*st);lip=np.exp(-((d+.095)/.013)**2);p=lerp(p,hx(lite)[None,None],lip*.75)
    nz=.6*noise(*s,PX*.16,PX*.05,seed+2)+.4*noise(*s,PX*.05,PX*.018,seed+3);wear=np.clip((nz-.74+np.exp(-((d+.02)/.03)**2)*.34)*16,0,1);sc=np.clip((noise(*s,PX*.42,PX*.013,seed+6)*noise(*s,PX*.5,PX*.4,seed+8)-.76)*16,0,1)*(d<-.16);wear=np.maximum(wear*(d>-.13),sc*.8);wear=cv2.GaussianBlur(wear.astype(np.float32),(0,0),.9)
    c=lerp(p,w,wear);body(f,W,H,.21,.12,0,imat('p',save(n,c,1-wear*.8),W,H,dark,.42,.30))
    if main:sprout(-W/2+.55,H/2+.10,.05);card('flower',W/2-.20,H/2-.02,.30,.30,.3,g=1.05);card('flower',W/2-.44,H/2+.05,.28,.20,-.5,g=1.05)
    shot(n,W,H,pt=.40 if main else .12)
M,T,N_,S=(4.3,1.12),(1.36,1.24),(2.7,.66),(.92,.92)
C=dict(y=('#f7bf3f','#c98720','#ffdc7c'),r=('#ea7f55','#b4502c','#ffab86'),g=('#7cc04a','#4d8a26','#abdf78'),b=('#4fa9e6','#2873ad','#8fd0fb'),w=('#fbf3df','#cda66e','#ffffff'))
J={'1m':lambda:st1('1m',*M,3,((1.80,-.26,.05),),main=1),'1a':lambda:st1('1a',*T,8),'1b':lambda:st1('1b',*T,15),'1c':lambda:st1('1c',*T,29),'1n':lambda:st1('1n',*N_,21),'1s':lambda:st1('1s',*S,33),
'2m':lambda:st2('2m',*M,3,main=1),'2a':lambda:st2('2a',*T,8),'2b':lambda:st2('2b',*T,15),'2c':lambda:st2('2c',*T,29),'2n':lambda:st2('2n',*N_,21),'2s':lambda:st2('2s',*S,33),
'3m':lambda:st3('3m',*M,3,*C['y'],main=1),'3a':lambda:st3('3a',*T,8,*C['r']),'3b':lambda:st3('3b',*T,15,*C['g']),'3c':lambda:st3('3c',*T,29,*C['b']),'3n':lambda:st3('3n',*N_,21,*C['w']),'3s':lambda:st3('3s',*S,33,*C['w'])}
for a in sys.argv[1:]:J[a]()
