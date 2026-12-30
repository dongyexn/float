"""긴웨이브 낮추기(2026-12-30 사용자: 헤어라인과 머리가 너무 높다): python3 wavelow.py 손질한n1game.json 나갈.json
 가닥을 새로 만들지 않고 공간을 부드럽게 누른다. 윗머리는 살에서 뜬 높이를 방향마다 같은 비율로 줄이고(겹친 순서가 그대로다), 헤어라인·가르마 아치는 살을 따라 아래로 미끄러뜨린다.
 이미 한 자료에 두 번 돌리지 않는다. wave.py·run.py 다음에 한 번."""
import sys,copy
from util import *
def low(m,top=.30,dn=8.,el=(-4,62)):
    P=m['P'];d=un(P-C);r=np.linalg.norm(P-C,axis=1);a,e=azel(d);h=r-skin(d);a_=np.abs(a)
    dl=dn*ss(-58,14,e)*ss(86,30,e)*ss(96,24,a_);s=1-top*ss(el[0],el[1],e);h2=np.where(h>0,h*s,h);A,E=np.radians(a),np.radians(e-dl);D=np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1);P2=C+D*(skin(D)+h2)[:,None]
    I=m['I'];key=np.round(P*2e4).astype(int);_,g=np.unique(np.c_[key,m['K']],axis=0,return_inverse=True);g=g.ravel()
    def vn(P):
        N=np.zeros((g.max()+1,3));F=fn(P,I)
        for i in range(3):np.add.at(N,g[I[:,i]],F)
        return un(N)[g]
    w=np.linalg.norm(P2-P,axis=1)>1e-5;N=un(m['N']+(vn(P2)-vn(P))*w[:,None]);print('정수리 %.3f → %.3f'%(P[:,1].max(),P2[:,1].max()),'최대 이동 %.3f'%np.linalg.norm(P2-P,axis=1).max());return dict(m,P=P2,N=N)
def line(m,Ks=(17,18),drop=.45,sg=9.,na=57,nv=13):      # 이마 헤어라인(2026-12-30 사용자: 톱니를 다른 머리처럼): 주름 잡힌 톱니 두 장을 가르마·쉐도우 가르마펌처럼 매끈한 속머리 한 장으로 바꾼다
    v=np.isin(m['K'],Ks);P=m['P'][v];a,e=azel(un(P-C));h=hgt(P);A0=m['A'][v];az=np.linspace(-64,64,na);g=np.arange(-66,66.5,1.);lo=[];hi=[]
    for x in g:q=np.abs(a-x)<2.2;b=e[q&(h<.004)];lo.append(b.min());hi.append(np.percentile(b,75) if len(b) else b.min())
    lo=np.array(lo);w=lambda y,s_:np.array([(np.exp(-.5*((g-x)/s_)**2)*y).sum()/np.exp(-.5*((g-x)/s_)**2).sum() for x in g])      # 톱니 끝과 골 사이 높이로 고르게
    up=np.array([lo[np.abs(g-x)<6].max() for x in g]);L=w(lo*drop+up*(1-drop),sg);L=(L+L[::-1])/2;L=np.interp(az,g,L)+1.0-2.6*np.exp(-(np.abs(az)/7.5)**1.6)      # 가운데는 가르마 끝에 맞춰 부드럽게 내려온다
    t=np.linspace(0,1,nv)**1.35;top=np.array([np.percentile(e[np.abs(a-x)<4],97) for x in az]);top=np.minimum(top,L+36);AZ=np.repeat(az[None],nv,0);EL=L[None]+(top-L)[None]*t[:,None]
    T=cKDTree(np.c_[a,e*1.4]);ds,ix=T.query(np.c_[AZ.ravel(),EL.ravel()*1.4],k=60);wt=np.exp(-(ds/7.)**2)+1e-9;H=((np.minimum(h,.05)[ix]*wt).sum(1)/wt.sum(1)).reshape(nv,na)
    up_=(EL-L[None]);H=np.minimum(H,.0016+.0075*np.sqrt(np.clip(up_/2.5,0,1))+.0016*up_)      # 선에서는 살에 붙고 바로 둥글게 살아난다
    r=np.radians(AZ);q=np.radians(EL);d=np.stack([np.sin(r)*np.cos(q),np.sin(q),np.cos(r)*np.cos(q)],-1).reshape(-1,3);sk=skin(d);keep=~v[m['I'][:,0]];m=dict(m,I=m['I'][keep],P=m['P'].copy())
    sc=np.isin(m['K'],(16,19,20));a2,e2=azel(un(m['P']-C));w2=sc*ss(70,60,np.abs(a2))*ss(48,40,e2);h2=hgt(m['P']);m['P']-=un(m['P']-C)*(np.maximum(h2+.003,0)*w2)[:,None]      # 이 자리 두피는 살 밑으로: 비치면 띠가 생긴다
    t_=world(dict(m,I=m['I'][~sc[m['I'][:,0]]]));o=C+d*(sk+.0005)[:,None];loc,ir,_=t_.ray.intersects_location(o,d,multiple_hits=False);cl=np.full(len(d),9.);cl[ir]=np.linalg.norm(loc-o[ir],axis=1);from scipy.ndimage import minimum_filter,gaussian_filter;cl=gaussian_filter(minimum_filter(np.minimum(cl,.08).reshape(nv,na),(3,5)),(.8,1.6));H=np.minimum(H,np.maximum(cl*.72-.002,.0012))      # 앞머리 안쪽 면 밑으로 넉넉히: 딱 붙이면 서로 뚫고 나와 가장자리가 찢긴다
    P2=C+d*(sk+H.ravel())[:,None];I=np.arange(nv*na).reshape(nv,na);F=np.concatenate([np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3)])
    if (fn(P2,F)*d[F[:,0]]).sum()<0:F=F[:,::-1]
    N=np.zeros_like(P2);f=fn(P2,F)
    for i in range(3):np.add.at(N,F[:,i],f)
    N=un(un(N)*.55+d*.45);sh=(1-.14*ss(4,24,up_))*250      # 다른 머리의 속머리와 같은 고른 밝기, 앞머리 밑으로 갈수록 조금 그늘
    new=dict(P=P2,N=N,I=F,U=np.stack([np.full(len(P2),.5),.32+.4*np.repeat(t,na)],-1),S=np.zeros(len(P2)),A=sh.ravel());print('톱니',int((~keep).sum()),'→ 한 장',len(F),'헤어라인 올려본각 가운데 %.1f'%L[na//2]);m=add(m,new,q=212,vis=False)
    aa,ee=azel(un(m['P']-C));bad=(m['K'][m['I']]==22).all(1)&(np.abs(aa[m['I']]).max(1)<48)      # 앞머리 밑 안감은 톱니에 맞춰 잘려 있어 끝이 들쭉날쭉하다: 아치 자리만 걷어낸다
    print('걷어낸 안감',int(bad.sum()));m['I']=m['I'][~bad]
    u=np.unique(m['I']);mp=np.full(len(m['P']),-1);mp[u]=np.arange(len(u));m['I']=mp[m['I']]
    for k in 'PNUSAKQ':
        if m.get(k) is not None:m[k]=m[k][u]
    return m
if __name__=='__main__':
    kw=eval('dict(%s)'%(sys.argv[3] if len(sys.argv)>3 else ''));m=line(low(load('wave'),**kw))
    b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G);h=next(h for h in D['hairs'] if h['id']=='wave')
    h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')),i=b(m['I'].astype('<u2')),uv=b(np.round(m['U'].clip(0,1)*65535).astype('<u2')),sw=b(np.round(m['S']).astype('u1')),k=b(m['K'].astype('u1')),ao=b(np.round(m['A']).clip(0,255).astype('u1')))
    if m.get('Q') is not None:h['inn']=b(np.round(m['Q']).clip(0,255).astype('u1'))
    json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
