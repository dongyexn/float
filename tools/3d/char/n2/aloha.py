"""휴양 차림(2027-01-02): 하와이안 셔츠와 반바지 / 프릴 원피스. 꽃목걸이·밀짚모자와 맞춘다.
 셔츠 = 오버핏 반팔 몸판에 오픈 깃. 속옷은 없고 주머니도 없다(큰 무늬 위에서 지저분해 보인다). 밑단은 곧다.
 원피스 = 같은 오버핏 몸판을 넓게 퍼지는 '하와이 스커트'(skirt.py)에 이어 입고, 넓게 판 목둘레에 물결 프릴. 무늬(히비스커스·야자잎)는 char.js 셰이더(uVs 15·16).
 python3 skirt.py && python3 aloha.py"""
import sys;sys.argv=sys.argv[:1]
import pajama as PJ
from pajama import *
from swim import strips,bind,lit
VB=.5000;V=lambda y:max(.0008,.0420*max(0,(y-VB)/(.598-VB))**.92)   # 여민 자리 VB 위로 벌어진 앞. char.js aloV가 같은 식으로 몸판을 오려 낸다
def shirt():
    """오픈 깃(캠프 칼라): 속옷 없이 가슴이 드러나고, 목 뒤에서 접혀 눕는 윗깃의 앞끝과 젖혀진 라펠이 노치에서 만난다. 둘 다 몸판과 같은 무늬"""
    T=exact(mk('오버긴'));TB,TA=armsplit(T);R={};R4=T.P[T.f[T.NR[4]]];cn_=(0,.105);ne=lambda a:S['interp_ring'](R4,cn_,(a+np.pi)%(2*np.pi)-np.pi,0)
    TE=.62;th=np.r_[np.linspace(TE,1.05,13),np.linspace(1.15,np.pi,24)];th=np.r_[th,2*np.pi-th[-2::-1]];vs=np.r_[0,.05,.11,.18,.27,np.linspace(.38,.95,7),1.];G=[];N=[]
    for t in th:
        s_=min(t,2*np.pi-t);sg=np.sign(np.sin(t)) or 1.;f=sm(1.30,TE,s_);d=np.array([np.sin(t),0,np.cos(t)]);d=un(d*(1-.72*f)+np.array([sg,0,.10])*.72*f);w=.0385+.0125*f-.0030*np.exp(-((s_-1.15)/.3)**2);x0=ne(t);rise=.0060+.0070*sm(1.0,2.3,s_);x0=x0+[0,rise,0]-np.array([np.sin(t),0,np.cos(t)])*.0010
        x,n=T.near(ne(t)+d*.004);L_=0;PT=[x];NT=[n]
        for _ in range(80):
            g=un(d-n*(d@n)+[0,-.10-.34*f,0]);y,n=T.near(x+g*.0011);L_+=np.linalg.norm(y-x);x=y;PT.append(x);NT.append(n)
            if L_>w:break
        PT=np.array(PT);NT=np.array(NT);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PT,axis=0),axis=1))];g_=[];n_=[]
        for v in vs:   # 목에서 솟았다가 둥글게 접혀 눕는다
            q=np.array([np.interp(v*w,l,PT[:,k]) for k in range(3)]);m=un(np.array([np.interp(v*w,l,NT[:,k]) for k in range(3)]));k=sm(.34,0,v);h=.0078*(1-.45*v)+.0008+.0056*f;q=(q+m*h)*(1-k)+x0*k;q=q+m*.0036*np.sin(np.pi*min(1,v/.40))*(v<.40);g_.append(q);n_.append(un(m*(1-k)+np.array([0,1.,0])*k+d*.15*k))
        G.append(g_);N.append(n_)
    G,N=np.array(G),np.array(N)
    for _ in range(2):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
    N=un(N);CG,CN=G.copy(),N.copy();R['목깃']=out(join([sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0048)]),T)
    # 라펠: 안쪽은 접힌 선(V), 바깥은 노치 끝(.560)에서 여민 자리로 모인다. 위쪽은 윗깃 앞끝 선에 그대로 꿰맨다: 맨 윗줄 = 윗깃 앞끝 밑(두 깃이 떨어져 보이면 안 된다 — 사용자)
    yo,xo=[VB-.002,.5130,.5260,.5390,.5500,.5590,.5655,.5715,.5780,.5860,.6060],[.0050,.0270,.0470,.0650,.0765,.0830,.0785,.0750,.0745,.0735,.0680];L=[]
    for s,of in((-1,.0008),(1,.0020)):
        G=[];N=[]
        for y in np.r_[.5660,.5625,.5590,.5550,.5500,.5440,np.linspace(.5370,VB-.002,10)]:
            a,b=V(y)-.0030,max(V(y)+.0030,float(PI(yo,xo)(y)));r=[TB.at(s*(a+(b-a)*k),y) for k in(0,.05,.16,.3,.45,.6,.75,.88,.97,1)];G.append([q for q,_ in r]);N.append([n for _,n in r])
        G,N=np.array(G),np.array(N)
        for _ in range(3):N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
        N=un(N);k=np.array([1.,1.,.9,.7,.5,.34,.2,.1,.02,0])[None,:,None];G=G+N*(of+.0052*k)   # 접힌 선 쪽이 도톰하게 뜬다
        ei=0 if CG[0,-1,0]*s>0 else -1;vk=np.interp([0,.05,.16,.3,.45,.6,.75,.88,.97,1],[0,.12,1],[.16,.24,.74]);iv=lambda A_,i_:np.array([[np.interp(v,vs,A_[i_,:,c]) for c in range(3)] for v in vk])
        E,En=iv(CG,ei),un(iv(CN,ei));E2=iv(CG,ei+(4 if ei==0 else -4));En2=un(iv(CN,ei+(4 if ei==0 else -4)));lo=.0046;top=[(E2-En2*(lo+.001),En2),(E-En*lo,En)]   # 윗깃 밑으로 조금 들어간 줄, 앞끝 줄
        if s>0 and not hasattr(shirt,'q'):print('앞끝',E[[0,5,-1]].round(4).tolist(),'라펠',G[0][[0,5,-1]].round(4).tolist());shirt.q=1
        M_=[]
        for u in(.80,.60,.40,.20):
            p=G[0]*(1-u)+(E-En*lo)*u;n=un(N[0]*(1-u)+En*u)
            for c in range(len(p)):
                q,m_=T.near(p[c]);d_=(p[c]-q)@m_;p[c]=p[c]+m_*max(0,.0022-d_)
            M_.append((p,n))
        rows=top+M_;G=np.concatenate([np.array([x for x,_ in rows]),G]);N=un(np.concatenate([np.array([x for _,x in rows]),N]))
        for _ in range(2):G[2:8]=(G[1:7]+2*G[2:8]+G[3:9])/4
        L.append(sheet(G,N,[TB.wt(x) for x in G.reshape(-1,3)],.0050))
    R['깃']=out(join(L),T)
    R['단추']=out(join(studs(TB,[(0.,y) for y in(.4800,.4300,.3800,.3300)],r=.0078,of=.0030)),T)
    R['앞선']=out(join([ribbon(TB,[TB.at(.0130,y)[0] for y in np.linspace(.4960,.3080,40)],.0010,.0004,.0011)]),T);return R
LN=lambda t:.0330+.0060*np.cos(t)-.0040*np.cos(2*t)   # 목둘레에서 파 내려간 길이
def march(T,ne,t,L,st=.0012):
    d=np.array([np.sin(t),0,np.cos(t)]);x,n=T.near(ne(t)+d*.002);X=[x];Y=[n];l=0
    while l<L:g=un(d-n*(d@n)+[0,-.06,0]);y,n=T.near(x+g*st);l+=np.linalg.norm(y-x);x=y;X.append(x);Y.append(n)
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];return l,np.array(X),np.array(Y)
def neckfrill(T,w0=.0560,K=15,m=180):
    """넓게 판 목둘레에서 떨어지는 물결 프릴 한 단. 목둘레의 평면 반지름 식을 함께 돌려준다(char.js aloV가 몸판을 그 안쪽만큼 오려 낸다)"""
    R4=T.P[T.f[T.NR[4]]];cn_=(0,.105);ne=lambda a:S['interp_ring'](R4,cn_,(a+np.pi)%(2*np.pi)-np.pi,0);th=np.linspace(0,2*np.pi,m);U_=np.r_[0,.08,.2,.36,.54,.72,.88,1.];G=[];N=[]
    for t in th:
        L0=LN(t);w=w0*(1-.16*abs(np.sin(t))**3);l,X,Y=march(T,ne,t,L0+w+.002);G.append([[np.interp(L0+u*w,l,X[:,c]) for c in range(3)] for u in U_]);N.append([[np.interp(L0+u*w,l,Y[:,c]) for c in range(3)] for u in U_])
    G,N=np.array(G).transpose(1,0,2),np.array(N).transpose(1,0,2)
    for A_ in(G,N):
        for _ in range(4):A_[:,:-1]=(np.roll(A_[:,:-1],1,1)+2*A_[:,:-1]+np.roll(A_[:,:-1],-1,1))/4
        A_[:,-1]=A_[:,0]
    C=G[0,:-1].copy();a_=np.arctan2(C[:,0],C[:,2]-.098);r_=np.hypot(C[:,0],C[:,2]-.098);co=np.linalg.lstsq(np.stack([np.cos(k*a_) for k in range(5)],1),r_,rcond=None)[0];print('목둘레 반지름 cos 계수',co.round(5).tolist(),'높이',C[:,1].min().round(4),C[:,1].max().round(4))
    N=un(N);a=K*th+.7*np.sin(2*th+.4);wv=np.cos(a);f=lambda e:[G[i]+N[i]*(.0030+.0105*u**.85+.0056*u**.9*wv+e)[:,None]-np.outer(.0022*wv*u**2,[0,1.,0]) for i,u in enumerate(U_)];R=f(.0011)+f(-.0011)[::-1];P,Q=strips(R)
    q=np.array(Q)[:(len(U_)-1)*(m-1)];n=np.cross(P[q[:,2]]-P[q[:,0]],P[q[:,3]]-P[q[:,1]])
    if (n*N[2][q[:,0]%m]).sum()<0:Q=[z[::-1] for z in Q]
    K_=[(1-.26*np.clip(-wv,0,1)*u**.6)*(1-.24*np.exp(-u*7)) for u in U_];return (P,Q,[T.wt(x) for x in P],list(np.concatenate(K_+K_[::-1]))),C
def dress():
    T=exact(mk('오버긴'));F,C=neckfrill(T)
    return {'프릴치':out(lit(join([F]),m=180),T),'목단치':out(join([bind(T,C+[0,.0016,0],.0052,np.array([0,1.,0]))]),T)}
if __name__=='__main__':
    O={**shirt(),**dress()};J=json.load(open(GJ));J['one']['하와이안']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
