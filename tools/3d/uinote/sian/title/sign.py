# 로고 시안 3-A 간판(float-logo/src.b64 의 c.py)의 판자·결·못·빛을 그대로 쓴 단추 팻말
import sys,json;sys.path.insert(0,'/tmp/w');from L import *
import L as _L
def grain(v,sd,a='#b27a48',b='#d9a468',kn=((-1.35,.06),(1.1,-.05))):  # c.py 그대로, 옹이 자리만 판 폭에 맞춘다
    x,y=v[:,0],v[:,1];q=y*26+1.6*np.sin(x*1.3+sd)+.9*np.sin(x*3.1+sd*2)+.5*np.sin(x*7+y*9+sd);t=.5+.5*np.sin(q);t=t**1.5
    for kx,ky in kn:
        r=np.hypot((x-kx)/1.6,(y-ky));k=ss(.17,.04,r);t=t*(1-k)+k*(.5+.5*np.sin(r*150))*.8
    return mix(lin(a),lin(b),.35+.65*t)
def go(name,W,boards,grass=0,sprout=None,flw=(),nail=1,px=330):
    bpy.ops.wm.read_factory_settings(use_empty=True);_L._m.clear();rg=np.random.default_rng(5);top=max(y+h/2 for y,h,*_ in boards);bot=min(y-h/2 for y,h,*_ in boards)
    for y0,h,dw,sd,tl,kn in boards:
        w=W-dw;v,F=rbox(w,h,.20,.13,.013,.012,sd*3+1);c=grain(v,sd*1.7+.4,kn=kn);e=np.minimum(h/2-np.abs(v[:,1]),w/2-np.abs(v[:,0]));c=mix(c*1.0,c*.72,ss(.05,.0,e));add(rot(v,0,0,tl)+np.array([0,y0,-.20]),F,c,mat('wd',.62,0,.35))
        if nail:
            for sx in(-1,1):
                S=np.linspace(0,P/2,8);U=np.linspace(0,2*P,20);A,B_=np.meshgrid(S,U,indexing='ij');V=np.stack([np.sin(A)*np.cos(B_)*.045,np.sin(A)*np.sin(B_)*.045,np.cos(A)*.03],-1).reshape(-1,3)+np.array([sx*(W/2-.13),y0,-.10]);I=(np.arange(7)[:,None]*20+np.arange(19)).ravel();add(V,np.stack([I,I+20,I+21,I+1],1),lin('#8b6a48'),mat('nl',.4))
    if grass:  # 윗변에 덮인 풀(3-A): 판 위를 감싸고 앞으로 둥글게 처진다. 잎은 L.leaves 그대로
        s=.016;x=np.arange(-W/2-.2,W/2+.2,s);y=np.arange(top-.36,top+.2,s);z=np.arange(-.46,.14,s);X,Y,Z=np.meshgrid(x,y,z,indexing='ij')
        dp=.075+.035*np.sin(X*4.1+.6)+.035*np.sin(X*7.3+2)+.03*np.sin(X*12.7+1);a=np.abs(X)-W/2-.06+.10;b=np.maximum(Y-top-.075,top-dp-Y)+.07;c=np.abs(Z+.20)-.165+.07
        d=np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2+np.maximum(c,0)**2)+np.minimum(np.maximum(np.maximum(a,b),c),0)-.08
        v,F=mc(d,x,y,z);add(v,F,lin('#6aa52c'),mat('gb',.95,0,.05));p,n=sample(v,F,int(5200*W),rg);add(*leaves(p,n,rg,.036),mat('lf',.9,.12,.05),False)
    if sprout is not None:
        card('leaf',sprout-.17,top+.155,.0,.36,-.42+.12,flip=True,g=1.0);card('leaf',sprout+.17,top+.155,.0,.36,.42-.12,g=1.0)
    for fx,fy,fs,fr in flw:card('flower',fx,fy,.12,fs,fr,g=1.05)
    pt=.40 if sprout is not None else .22 if grass else .10;pb=.10;ps=.16;H=top-bot;e=math.radians(9);sp=W+2*ps;hh=H+pt+pb;cy=(top+pt+bot-pb)/2+(-.10)*math.tan(e)*-1*0
    render(name,int(sp*px),int(hh*px),0,cy,max(sp,hh),el=9,sun=2.0,fill=.74,spp=64)
    v0=lambda y:(cy+hh/2-((y-cy)*math.cos(e)+.10*math.sin(e)+cy))/hh  # 화면에서 위로부터의 비율(앞면 z=-.10)
    print('OK',name,json.dumps([round(ps/sp,4),round(v0(top),4),round(W/sp,4),round(v0(bot)-v0(top),4),round(sp/hh,4)]),flush=True)
J={'main':lambda:go('main',4.7,((.30,.56,0,0,.006,((-1.0,.02),)),(-.29,.56,.09,1,-.007,((1.0,-.05),))),1,-1.25,((2.12,.60,.20,.4),(2.30,.48,.26,0))),
'b1':lambda:go('b1',3.8,((0,.79,0,0,.004,((1.15,.05),)),)),'b2':lambda:go('b2',3.8,((0,.79,0,1,-.004,((-.2,-.10),)),)),'b3':lambda:go('b3',3.8,((0,.79,0,3,.003,((.75,.10),)),)),
'n1':lambda:go('n1',2.7,((0,.66,0,2,0,((.55,.06),)),)),'s1':lambda:go('s1',.98,((0,.96,0,4,0,()),),nail=0)}
for a in sys.argv[1:]:J[a]()
