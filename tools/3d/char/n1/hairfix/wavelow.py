"""긴웨이브 낮추기(2026-12-30 사용자: 헤어라인과 머리가 너무 높다): python3 wavelow.py 손질한n1game.json 나갈.json
 가닥을 새로 만들지 않고 공간을 부드럽게 누른다. 윗머리는 살에서 뜬 높이를 방향마다 같은 비율로 줄이고(겹친 순서가 그대로다), 헤어라인·가르마 아치는 살을 따라 아래로 미끄러뜨린다.
 이미 한 자료에 두 번 돌리지 않는다. wave.py·run.py 다음에 한 번."""
import sys,copy
from util import *
UP=1.5      # 2026-12-30 사용자: 이마를 아주 살짝만 더 — 이마 선과 가르마 아치를 함께 올린다(정수리 높이는 그대로)
def slide(P,top=.30,dn=8.-UP,el=(-4,62)):      # 점만 옮긴다(arch.py도 쓴다)
    d=un(P-C);r=np.linalg.norm(P-C,axis=1);a,e=azel(d);h=r-skin(d);a_=np.abs(a)
    dl=dn*ss(-58,14,e)*ss(86,30,e)*ss(96,24,a_);s=1-top*ss(el[0],el[1],e);h2=np.where(h>0,h*s,h);A,E=np.radians(a),np.radians(e-dl);D=np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1);return C+D*(skin(D)+h2)[:,None]
def low(m,**k):
    P=m['P'];P2=slide(P,**k)
    I=m['I'];key=np.round(P*2e4).astype(int);_,g=np.unique(np.c_[key,m['K']],axis=0,return_inverse=True);g=g.ravel()
    def vn(P):
        N=np.zeros((g.max()+1,3));F=fn(P,I)
        for i in range(3):np.add.at(N,g[I[:,i]],F)
        return un(N)[g]
    w=np.linalg.norm(P2-P,axis=1)>1e-5;N=un(m['N']+(vn(P2)-vn(P))*w[:,None]);print('정수리 %.3f → %.3f'%(P[:,1].max(),P2[:,1].max()),'최대 이동 %.3f'%np.linalg.norm(P2-P,axis=1).max());return dict(m,P=P2,N=N)
# 이마 헤어라인: 가일컷 안쪽 머리(guile.py inner)와 같은 짜임 — 다발마다 가르마 쪽 모서리가 내려오고 바깥으로 비스듬히 올라가며, 결은 바깥 위로 빗어 넘기고 끝에 도톰한 두께가 있다. 좌우를 똑같이 두지 않는다.
#   (안쪽 방위, 바깥 방위, 안쪽 높이, 바깥 높이, 골 깊이)
#   높이는 스케치에서 읽은 올려본각(사용자 2026-12-30: 거의 평평한 선에 작은 홈만). 맨 바깥은 앞머리 밑이라 옛 높이를 따른다(None)
TL=[(0,8.6,.0,2.0,.0035),(8.6,16.,.5,1.6,.004),(16.,32,.3,1.2,.005),(32,54,None,None,.006)]
TR=[(0,9.7,.0,1.8,.0035),(9.7,20,-.2,.9,.004),(20,34,-.5,.3,.005),(34,54,None,None,.006)]
def line(m,Ks=(17,18),base=0.,nv=20,hi=.034):      # 2026-12-30 사용자: 사이드뱅이나 가일컷 헤어라인을 참고
    from scipy.ndimage import minimum_filter,gaussian_filter
    v=np.isin(m['K'],Ks);P=m['P'][v];a,e=azel(un(P-C));h=hgt(P);g=np.arange(0,58.5,1.);lo=np.array([e[(np.abs(np.abs(a)-x)<2.2)&(h<.004)].min() for x in g]);up=np.array([lo[np.abs(g-x)<6].max() for x in g]);L0=(lo+up)/2
    L0=np.array([(np.exp(-.5*((g-x)/7.)**2)*L0).sum()/np.exp(-.5*((g-x)/7.)**2).sum() for x in g]);at=lambda x:np.interp(np.abs(x),g,L0)+base      # 옛 톱니의 가운데 높이
    keep=~v[m['I'][:,0]];m=dict(m,I=m['I'][keep],P=m['P'].copy());sc=np.isin(m['K'],(16,19,20));a2,e2=azel(un(m['P']-C));w2=sc*ss(70,60,np.abs(a2))*ss(48,40,e2);h2=hgt(m['P']);m['P']-=un(m['P']-C)*(np.maximum(h2+.003,0)*w2)[:,None]      # 이 자리 두피는 살 밑으로
    aa=azel(un(m['P']-C))[0];bad=(m['K'][m['I']]==22).all(1)&(np.abs(aa[m['I']]).max(1)<48);m['I']=m['I'][~bad]      # 옛 톱니에 맞춰 들쭉날쭉 잘린 안감은 걷어낸다
    t_=world(dict(m,I=m['I'][~np.isin(m['K'][m['I'][:,0]],(16,19,20))]));new=[]
    for sg,TT in((-1,TL),(1,TR)):      # TL은 화면 왼쪽
        a0=[];e0=[];w_=[];g0=[]
        for x,y,l_,u_,gd in TT:
            l_,u_=(None,None) if l_ is None else (l_+UP,u_+UP)
            n=max(16,int((y-x)/.75));w=np.r_[0,.03,.08,np.linspace(.16,1,n)];a0+=list(x+(y-x)*w+(.10 if x else 0)*(w==0));xx=x+(y-x)*w;e0+=list(at(xx)-1.+1.6*w if l_ is None else l_-.35*np.sin(np.pi*np.clip(w/.7,0,1))+(u_-l_)*w**2.6+.5*(1-ss(0,.12,w))**2*(x>0));w_+=list(w);g0+=[gd]*len(w)
        a0,e0,w_,g0=map(np.array,(a0,e0,w_,g0));nc=len(a0);V=np.r_[0,.012,.03,np.linspace(.07,1,nv-3)][:,None];far=a0;bow=ss(0,1,V)
        a1=np.minimum(a0+.55*far*ss(0,12,far)+9*ss(0,12,far),66);e1=np.maximum(e0+38-.24*far,e0+18);A=np.radians(sg*(a0[None]*(1-bow)+a1[None]*bow));E=np.radians(e0[None]*(1-V)+e1[None]*V);d=np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1);dd=d.reshape(-1,3);z=skin(dd).reshape(nv,nc)
        H=hi*(.17+.83*np.sin(np.pi/2*np.clip(V/.8,0,1)))*np.ones((1,nc));H[0]=.0006;hump=((1-np.abs(2*w_-1)**2.4)*g0)[None]*ss(.01,.16,V)*(1-.35*ss(.5,1,V))-(.0019*sum(np.exp(-((w_-c_)/.055)**2) for c_ in(.28,.52,.76)))[None]*ss(.01,.15,V)      # 다발은 볼록하게, 가운데 얕은 결 하나
        o=C+dd*(z.ravel()+.0005)[:,None];loc,ir,_=t_.ray.intersects_location(o,dd,multiple_hits=False);cl=np.full(len(dd),.08);cl[ir]=np.minimum(np.linalg.norm(loc-o[ir],axis=1),.08);cl=gaussian_filter(minimum_filter(cl.reshape(nv,nc),(3,3)),(.8,1.2));H=np.maximum(np.minimum(H+hump,cl*.80-.002),.0006)      # 앞머리 안쪽 면 밑으로
        H[0]=.0006;W=C+dd*(z.ravel()+H.ravel())[:,None];I=np.arange(nv*nc).reshape(nv,nc);F=np.concatenate([np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3)])
        if (fn(W,F)*dd[F[:,0]]).sum()<0:F=F[:,::-1]
        N=np.zeros_like(W);f=fn(W,F)
        for i in range(3):np.add.at(N,F[:,i],f)
        new.append(dict(P=W,N=un(un(N)*.8+dd*.2),I=F,U=np.stack(np.broadcast_arrays(.5+(w_-.5)[None]*.7,.30+.60*V),-1).reshape(-1,2),S=np.zeros(len(W)),A=(250*(1-.12*ss(0,.08,V)-.36*ss(.03,.30,V))*np.ones((1,nc))).ravel()))
    for x in new:m=add(m,x,q=212,vis=False)
    print('톱니',int((~keep).sum()),'→',sum(len(x['I']) for x in new),'걷어낸 안감',int(bad.sum()));u=np.unique(m['I']);mp=np.full(len(m['P']),-1);mp[u]=np.arange(len(u));m['I']=mp[m['I']]
    for k in 'PNUSAKQ':
        if m.get(k) is not None:m[k]=m[k][u]
    return m
if __name__=='__main__':
    kw=eval('dict(%s)'%(sys.argv[3] if len(sys.argv)>3 else ''));m=line(low(load('wave'),**kw))
    b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G);h=next(h for h in D['hairs'] if h['id']=='wave')
    h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
    if m.get('Q') is not None:h['inn']=b(np.round(m['Q']).clip(0,255).astype('u1'))
    json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
