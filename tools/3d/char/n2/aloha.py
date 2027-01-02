"""휴양 차림(2027-01-02): 하와이안 셔츠와 반바지 / 프릴 원피스. 꽃목걸이·밀짚모자와 맞춘다.
 셔츠 = 오버핏 반팔 몸판에 파자마의 오픈 깃(캠프 칼라)·흰 티·단추를 그대로 쓰고, 주머니는 없다(큰 무늬 위에서 지저분해 보인다). 밑단은 곧다.
 원피스 = 반팔 몸판을 '하와이 스커트'(skirt.py)에 이어 입고 목둘레에 물결 프릴. 무늬(히비스커스·야자잎)는 char.js 셰이더(uVs 15·16).
 python3 skirt.py && python3 aloha.py"""
import sys;sys.argv=sys.argv[:1]
import pajama as PJ
from pajama import *
from swim import strips,bind,lit
def shirt():
    O=PJ.pajama('오버반');R={k:O[k] for k in('속','목깃','깃','단추')};T=exact(mk('오버긴'));TB,TA=armsplit(T)
    R['앞선']=out(join([ribbon(TB,[TB.at(.0130,y)[0] for y in np.linspace(.5060,.3080,40)],.0010,.0004,.0011)]),T);return R
def neckfrill(T,w0=.0460,K=17,m=170):
    """목둘레에서 어깨를 덮는 물결 프릴 한 단"""
    R4=T.P[T.f[T.NR[4]]];cn_=(0,.105);ne=lambda a:S['interp_ring'](R4,cn_,(a+np.pi)%(2*np.pi)-np.pi,0);th=np.linspace(0,2*np.pi,m);U_=np.r_[0,.08,.2,.36,.54,.72,.88,1.];G=[];N=[]
    for t in th:
        d=np.array([np.sin(t),0,np.cos(t)]);x,n=T.near(ne(t)+d*.002);X=[x];Y=[n];l=0;w=w0*(1-.30*abs(np.sin(t))**3)   # 어깨 위는 짧게: 팔 뿌리로 넘어가면 접힌다
        while l<w:
            g=un(d-n*(d@n)+[0,-.06,0]);y,n=T.near(x+g*.0014);l+=np.linalg.norm(y-x);x=y;X.append(x);Y.append(n)
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];X,Y=np.array(X),np.array(Y);G.append([[np.interp(u*w,l,X[:,c]) for c in range(3)] for u in U_]);N.append([[np.interp(u*w,l,Y[:,c]) for c in range(3)] for u in U_])
    G,N=np.array(G).transpose(1,0,2),np.array(N).transpose(1,0,2)
    for A_ in(G,N):
        for _ in range(4):A_[:,:-1]=(np.roll(A_[:,:-1],1,1)+2*A_[:,:-1]+np.roll(A_[:,:-1],-1,1))/4
        A_[:,-1]=A_[:,0]
    N=un(N);a=K*th+.7*np.sin(2*th+.4);wv=np.cos(a);f=lambda e:[G[i]+N[i]*(.0030+.0075*u**.85+.0042*u**.9*wv+e)[:,None]-np.outer(.0016*wv*u**2,[0,1.,0]) for i,u in enumerate(U_)];R=f(.0011)+f(-.0011)[::-1];P,Q=strips(R)
    q=np.array(Q)[:(len(U_)-1)*(m-1)];n=np.cross(P[q[:,2]]-P[q[:,0]],P[q[:,3]]-P[q[:,1]])
    if (n*N[2][q[:,0]%m]).sum()<0:Q=[z[::-1] for z in Q]
    K_=[(1-.26*np.clip(-wv,0,1)*u**.6)*(1-.24*np.exp(-u*7)) for u in U_];return P,Q,[T.wt(x) for x in P],list(np.concatenate(K_+K_[::-1]))
def dress():
    T=exact(mk('반팔티'));TB,TA=armsplit(T,'반팔티');R4=T.P[T.f[T.NR[4]]];cn_=(0,.105);X=np.array([S['interp_ring'](R4,cn_,a,0) for a in np.linspace(-np.pi,np.pi,81)[:-1]])
    for _ in range(4):X=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4
    return {'프릴치':out(lit(join([neckfrill(T)]),m=170),T),'목단치':out(join([bind(T,X+[0,.0010,0],.0050,np.array([0,1.,0]))]),T)}
if __name__=='__main__':
    O={**shirt(),**dress()};J=json.load(open(GJ));J['one']['하와이안']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
