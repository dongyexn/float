"""바람막이·트렌치코트에 얹는 조각(2027-01-02). 몸판은 jacket.py 바람막이·트렌치. 순서: jacket.py 바람막이 · jacket.py 트렌치 → coats.py
   바람막이: 목까지 올린 지퍼, 스탠드칼라, 등 뒤로 넘긴 얇은 후드와 조임끈, 비스듬한 주머니, 왼가슴 구름. 배색은 char.js jkSh(oW<0)가 칠한다.
   트렌치: 접은 깃(라펠까지 한 장)과 겹쳐 여민 앞판, 단추 여섯, 견장, 오른가슴과 등의 덧판, 허리띠와 네모 버클, 비스듬한 주머니, 소매 띠."""
import sys;sys.argv=sys.argv[:1]
from rain import *
from clergy import mid,tail,relax,even
from lapel import *
LOGO=(.0880,.5240)
def welt(TB,s,a,b,w,th=.0040,of=.0004,n=16):
    """비스듬한 입술 주머니: a(위) → b(아래)를 따라 곧은 띠"""
    a,b=np.array(a),np.array(b);d=un(b-a);e=np.array([-d[1],d[0]]);vs=np.r_[-1,-.9,-.4,.4,.9,1];G=[];N=[]
    for t in np.r_[0,.03,np.linspace(.1,.9,n-4),.97,1]:r=[TB.at(s*(a+(b-a)*t+e*w/2*v)[0],(a+(b-a)*t+e*w/2*v)[1]) for v in vs];G.append([q for q,_ in r]);N.append([m for _,m in r])
    G,N=np.array(G),np.array(N);return sheet(G+N*of,N,[TB.wt(x) for x in G.reshape(-1,3)],th)
def rod(T,X,r,w,k=8):X=np.array(X);e=ends(pipe(X,r,k),X,r*.6);return solid(T,e,[1]*len(e),w)
def wind():
    T,TB,TA=skin('바람막이');O={}
    O['지퍼']=out(join([strip(TB,.6060,.3275,.0072,.0024)]),T);q,n=mid(TB,.5760);w=TB.wt(TB.at(.008,.5760)[0])
    u=np.array([1.,0,0]);v=un(np.cross(n,u));R=[q+n*(.0034+d)+u*(.0042*k)*np.cos(a)[:,None]+v*(.0105*k*np.sin(a)[:,None]-.0060) for a in[np.arange(20)/20*2*np.pi] for k,d in((.9,-.001),(1.,.0006),(.9,.0022),(.5,.0026))];O['손잡이']=out(join([solid(T,R,[.8,1,1,1],w)]),T)
    O['깃']=out(join([stand(T,.0260)]),T);O['후드']=hood(T,e=.0005)
    O['주머니']=out(join([welt(TB,s,(.0800,.4420),(.1060,.3780),.0110) for s in(1,-1)]),T)
    L=[]
    for s in(1,-1):
        y=np.linspace(.5930,.5350,16);X=np.array([TB.at(s*(.0200+.0030*np.sin((.593-a)*60)),a) for a in y]);P=X[:,0]+X[:,1]*.0050;L.append(rod(T,P,.0021,TB.wt(P[6])));e=P[-1];L.append(rod(T,[e+[0,.002,0],e-[0,.004,0],e-[0,.010,0]],.0038,TB.wt(e)))
    O['끈']=out(join(L),T)
    O['구름']=out(join([emblem(TB,*LOGO,1.15,of=.0006,iso=1)]),T);return O
VB=.4960;V=lambda y:max(.0008,.0385*max(0,(y-VB)/(.598-VB))**.92)
def trench():
    T,TB,TA=skin('트렌치');O={};at0=TB.at
    def at(x,y,back=0):   # 앞 가운데 틈(겹이 갈라진 자리)은 양옆에서 받아 잇는다: 그대로 재면 앞판에 울퉁불퉁한 줄이 선다
        if abs(x)>.0100 or back:return at0(x,y,back)
        (a,n),(b,m)=at0(.0100,y),at0(-.0100,y);k=(x+.0100)/.0200;q=b*(1-k)+a*k;return np.array([x,y,q[2]]),un(m*(1-k)+n*k)
    TB.at=at
    wl=PI([VB-.002,.510,.525,.540,.556,.575,.62],[.0030,.0190,.0340,.0450,.0520,.0560,.0560]);wk=lambda t:float(PI([0,.55,1.1,2.2,np.pi],[.0500,.0500,.0430,.0400,.0400])(t))
    O['깃']=out(join([roll(T,TB,V,VB,wl,wk,.5740,rise=(.0060,.0110),lift=.0078,front=.0050,start=.0030,top=-1,ov=.0066,th=.0034,cut=.0170,gap=.0040)]),T)
    e=PI([.1800,.3140,.4000,.4460,.4700,.4870,VB],[.0520,.0500,.0490,.0480,.0400,.0195,.0010]);O['앞판']=out(wrap(TB,V,VB,.1870,e),T)
    O['큰단추']=out(join(studs(TB,[(s*.0290,y) for y in(.4520,.3480,.2880) for s in(1,-1)],r=.0090,of=.0084)),T)
    y0,y1=.3840,.4100;g=list(belt(TB,y0,y1,th=.0036));P=np.array(g[0],float);f=P[:,2]>.13
    P[f]+=np.array([0,0,1.])*(.0066*sm(-.105,-.070,P[f,0])*sm(.062,.050,P[f,0]))[:,None];g[0]=P;O['띠']=out(join([tuple(g)]),T)
    q,n=mid(TB,(y0+y1)/2);n=un(n);u=np.array([1.,0,0]);v=np.cross(n,u);w=TB.wt(TB.at(.008,.397)[0]);a=np.arange(32)/32*2*np.pi;r=(np.abs(np.cos(a))**5+np.abs(np.sin(a))**5)**(-.2)
    fr=lambda hw,hh,d:q+n*d+u*(hw*r*np.cos(a))[:,None]+v*(hh*r*np.sin(a))[:,None];h=(y1-y0)/2
    R=[fr(.0190,h+.0046,.0098),fr(.0198,h+.0054,.0120),fr(.0190,h+.0046,.0142),fr(.0150,h+.0006,.0142),fr(.0142,h-.0002,.0120),fr(.0150,h+.0006,.0098)];m=32;Pz=np.vstack(R);k=6;Q=[[i*m+b,i*m+(b+1)%m,((i+1)%k)*m+(b+1)%m,((i+1)%k)*m+b] for i in range(k) for b in range(m)];z=Q[1*m];nn=np.cross(Pz[z[2]]-Pz[z[0]],Pz[z[3]]-Pz[z[1]])
    if nn@n<0:Q=[z[::-1] for z in Q]
    O['버클']=out(join([(Pz,Q,[w]*len(Pz),[1]*len(Pz)),rod(T,[q+n*.0136+u*x for x in(-.0005,.0070,.0150)],.0014,w)]),T)
    O['띠끝']=out(join([tail(TB,.0560,.3930,.3080,.0112,.0118,lambda v:.0098-.0030*v,.0030)]),T)
    O['고리']=out(join([tail(TB,s*.0980,y1+.0050,y0-.0050,.0042,.0042,lambda v:.0040+.0016*np.sin(np.pi*v),.0026) for s in(1,-1)]),T)
    O['견장']=out(join([strap(T,s,x0=.0900,x1=.1400,w=.0190,th=.0052) for s in(1,-1)]),T)
    L=[]
    for s in(1,-1):q,n=topAt(T,s*.1000,.0960);L.append(solid(T,disc(q+n*.0054,n,[(.0056,-.0016),(.0060,.0004),(.0050,.0018),(.0020,.0024)],14),[.7,1,1,1],T.wt(q)))
    for s in(1,-1):
        from body import AX
        c=AX.at(.1665);x=cast(TA,[c*[s,1,1]],[un(np.array([s*.55,.1,.83]))])[0];nn=TA.near(x)[1];L.append(solid(T,disc(x+nn*.0036,nn,[(.0050,-.0016),(.0054,.0004),(.0045,.0016),(.0018,.0021)],14),[.7,1,1,1],TA.wt(x)))
    O['잔단추']=out(join(L),T);O['소매띠']=out(join(sleeve(TA,.1610,.1720,.0034)),T)
    O['덧판']=out(join([tail(TB,-.0860,.6020,.4960,.0330,.0390,lambda v:.0006+.0034*v**2,.0040)]),T)
    O['등판']=out(join([tail(TB,0,.6000,.4700,.0760,.1220,lambda v:.0010+.0060*v**2,.0040,1)]),T)
    O['주머니']=out(join([welt(TB,s,(.0860,.3520),(.1090,.2830),.0135,.0046) for s in(1,-1)]),T);return O
if __name__=='__main__':
    K=os.environ.get('ONLY','바람막이,트렌치').split(',');R={k:dict(바람막이=wind,트렌치=trench)[k]() for k in K};J=json.load(open(GJ))
    for k,o in R.items():J['one'][k]=o
    json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:{a:len(U(b['i'],'<u2'))//6 for a,b in o.items()} for k,o in R.items()})
