"""휴양 차림(2027-01-02): 하와이안 셔츠와 반바지 / 프릴 원피스. 꽃목걸이·밀짚모자와 맞춘다.
 셔츠 = 오버핏 반팔 몸판에 오픈 깃. 속옷은 없고 주머니도 없다(큰 무늬 위에서 지저분해 보인다). 밑단은 곧다.
 원피스(3차, 사용자 사진) = 셔링 튜브 몸판 + 묶은 어깨끈 + 세 단 긴 '휴양 스커트'(skirt.py). 무늬(히비스커스·야자잎·열대잎)는 char.js 셰이더(uVs 15·16·17).
 python3 skirt.py && python3 aloha.py"""
import sys,os;sys.argv=sys.argv[:1]
import pajama as PJ
from pajama import *
from swim import strips,bind,lit
from lapel import roll,gf
VB=.5000;V=lambda y:max(.0008,.0420*max(0,(y-VB)/(.598-VB))**.92)   # 여민 자리 VB 위로 벌어진 앞. char.js aloV가 같은 식으로 몸판을 오려 낸다
def shirt():
    """오픈 깃(캠프 칼라): 속옷 없이 가슴이 드러나고, 윗깃과 젖혀진 라펠이 한 장으로 이어진다. 몸판과 같은 무늬"""
    T=exact(mk('오버긴'));TB,TA=armsplit(T);R={};wl=PI([VB-.002,.512,.527,.542,.557,.575,.62],[.0030,.0180,.0320,.0430,.0490,.0520,.0520]);wc=lambda t:float(PI([0,.55,1.1,2.2,np.pi],[.0480,.0480,.0410,.0370,.0370])(t))
    R['목깃']=out(join([roll(T,TB,V,VB,wl,wc,.5800,cut=.0130,gap=.0042,rise=(.0060,.0125),lift=.0062,front=.0040,th=.0032,ov=.0016,seam=.86)]),T)   # 윗깃과 라펠이 한 장(lapel.py)
    R['단추']=out(join(studs(TB,[(0.,y) for y in(.4800,.4300,.3800,.3300)],r=.0078,of=.0030)),T)
    R['앞선']=out(join([ribbon(TB,[TB.at(.0130,y)[0] for y in np.linspace(.4960,.3080,40)],.0010,.0004,.0011)]),T);return R
def dress():
    """원피스(사용자 사진): 어깨끈을 묶은 셔링 튜브 몸판. 입은 뒤의 맨살(skin_worn.npz: 게임에서 이 옷을 입힌 몸을 그대로 떠 온 것)에 붙여 가슴에서 허리까지 한 바퀴, 잔주름을 촘촘히 잡는다. 치마 허리(.366)를 덮고 아래는 치마와 같은 무게"""
    import apron as A
    Z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'skin_worn.npz'));T=Tee({k:Z[k].ravel().astype(float if k in 'pnw' else int) for k in 'pnijw'});T.g=np.zeros(len(T.P));T=full(T);TB=exact(A.body(T));m=193;th=np.linspace(-np.pi,np.pi,m);a=np.abs(th)
    top=np.interp(a,[0,.55,1.0,1.42,1.75,2.2,2.6,np.pi],[.5440,.5440,.5200,.4720,.4700,.5000,.5200,.5230]);top=gf(top,5,mode='wrap');bot=.3655
    d=np.stack([np.sin(th),0*th,np.cos(th)],1);vs=np.r_[0,.012,.04,np.linspace(.07,.96,30),1.];G=[]
    for v in vs:
        y=bot+(top-bot)*v;g=cast(TB,np.stack([0*th,np.maximum(y,.3690),0*th+ZC],1),d);r=np.hypot(g[:,0],g[:,2]-ZC);ok=~np.isnan(r);r=np.interp(th,th[ok],r[ok],period=2*np.pi);G.append(np.stack([np.sin(th)*r,y,ZC+np.cos(th)*r],1))
    G=np.array(G)
    for _ in range(5):
        r=np.hypot(G[...,0],G[...,2]-ZC);r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4;r[:,:-1]=(np.roll(r[:,:-1],1,1)+2*r[:,:-1]+np.roll(r[:,:-1],-1,1))/4;r[:,-1]=r[:,0];G[...,0]=np.sin(th)*r;G[...,2]=ZC+np.cos(th)*r
    N=un(np.stack([G[...,0],0*G[...,0],G[...,2]-ZC],-1));R=[];K=[]
    for v,g,n in zip(vs,G,N):   # 고무줄 줄(가로 골) 사이마다 세로 잔주름이 도톰하게 부푼다
        y=g[:,1];c=np.sin(np.pi*(y-bot)/.0122)**2;rp=np.cos(48*th+1.0*np.sin(5*th)+.9*np.sin(2*np.pi*np.floor((y-bot)/.0122)*.37));o=.0034+(.0013*c+.0010*rp*(.35+.65*c))*sm(.370,.380,y)-.0016*sm(.380,.366,y);R.append(g+n*o[:,None]);K.append((1-.22*(1-c))*(1-.16*np.clip(-rp,0,1)))
    u_=[(.0060,.0008),(.0125,.0016),(.0150,.0018)];w0=np.cos(26*th+.9*np.sin(3*th))   # 윗단: 셔링 위로 남은 천이 작은 물결로 선다
    for h,o in u_:R.append(G[-1]+np.outer(h+.0008*w0,[0,1.,0])+N[-1]*(.0034+o+.0022*w0*h/.015)[:,None]);K.append(.94-.14*np.clip(-w0,0,1))
    n_=len(R);R.append(G[-1]+np.outer(u_[-1][0]+.0006*w0,[0,1.,0])+N[-1]*(.0030+.0016+.0022*w0)[:,None]);K.append(.85+0*th);R.append(G[-1]+np.outer(0*th+.004,[0,1.,0])+N[-1]*.0004);K.append(.6+0*th)
    P=np.array(R).reshape(-1,3);Q=[[p*m+q,p*m+q+1,(p+1)*m+q+1,(p+1)*m+q] for p in range(len(R)-1) for q in range(m-1)];q=Q[10*(m-1)+m//2];n=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]])
    if n[2]<0:Q=[z[::-1] for z in Q]
    pel=np.zeros(27);pel[0]=.72;pel[1]=.28
    def wt(x):k=sm(.3900,.4250,x[1]);return pel*(1-k)+TB.wt(x)*k
    base=np.concatenate([G.reshape(-1,3),np.tile(G[-1],(len(R)-len(G),1))]);O={'몸판':out(join([(P,Q,[wt(x) for x in base],list(np.concatenate(K)))]),T)}
    # 어깨끈: 앞 윗단에서 어깨를 넘어 뒤 윗단까지, 어깨 위에서 나비로 묶는다
    L=[];B=[]
    for s in(1,-1):
        ph=np.radians(np.linspace(20,165,60));k=np.linspace(0,1,60);xx=gf(np.interp(k,[0,.25,.5,.75,1],[.0500,.0570,.0620,.0580,.0480]),3,mode='nearest');X=cast(T,np.stack([s*xx,np.full(60,.4550),np.full(60,ZC)],1),np.stack([0*ph,np.sin(ph),np.cos(ph)],1));g=~np.isnan(X[:,0]);X=np.stack([np.interp(k,k[g],X[g,j]) for j in range(3)],1)
        X=np.stack([gf(X[:,j],2,mode='nearest') for j in range(3)],1);X=X[X[:,1]>np.where(X[:,2]>ZC,.5400,.5150)];L.append(ribbon(T,X,.0046,.0002,.0022))
        i=int(np.argmax(X[:,1]-.25*np.abs(X[:,2]-ZC-.012)));c,n=T.near(X[i]);n=un(n*[.5,1,1]+[0,0,.25]);t=un(np.array([s,0,0])-n*(n[0]*s));e=np.cross(n,t);w=T.wt(c);c=c+n*.0032
        def leaf(f,l,hw,th_,dr,ang):
            d_=un(t*f*np.cos(ang)+e*np.sin(ang));b=np.cross(n,d_);R_=[]
            for u in np.r_[0,.07,np.linspace(.16,.90,9),.96,1.]:h=hw(u);R_.append(np.array([c+d_*l*u+b*h*np.cos(q_)+n*(np.sin(q_)*th_*min(1,h/.003)+dr(u)) for q_ in np.arange(16)/16*2*np.pi]))
            P_,Q_,W_,K_=PJ.shell(R_,w);return P_,Q_,W_,K_
        for f in(1,-1):
            B.append(leaf(f,.0200,lambda u:.0018+.0062*np.sin(np.pi*.5*min(1,u*1.2))**1.2*(1 if u<.84 else max(.35,1-((u-.84)/.16)**2*.65)),.0030,lambda u:.0010+.0030*np.sin(np.pi*u),.35*f))
            B.append(leaf(f,.0260,lambda u:.0016+.0024*u,.0010,lambda u:-.0006-.0060*u*u,(-.95 if f>0 else .95+0)))
        B.append(PJ.ball(T,c+n*.0016,.0040,w,sc=(1,1,.85)))
    O['끈']=out(join(L),T);O['끈매듭']=out(join(B),T);return O
if __name__=='__main__':
    O={**shirt(),**dress()};J=json.load(open(GJ));J['one']['하와이안']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
