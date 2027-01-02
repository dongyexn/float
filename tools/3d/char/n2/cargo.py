"""카고 바지의 옆 주머니(2027-01-02): 바지통 바깥 옆면에 붙는 도톰한 주머니·덮개·단추. pants.py 다음에 돌린다 → one['카고']
   주머니는 무릎이 굽는 자리(.208 아래)에 걸치지 않게 놓는다(걸을 때 아래가 바지에 묻혔다). 걸친 끝은 .198의 무게로 허벅지를 따른다.
   자리는 바지 겉면 식(pants.sec)에서 둘레를 따라 재므로 앞에서 봐도 반쯤 보이고 옆에서 네모나다. 무게는 바지에서 그대로 받는다."""
import sys;sys.argv=sys.argv[:1]
from onep import *
import pants as PT
class Leg:
    """x = 바깥 옆 가운데에서 앞(+)·뒤(-)로 겉면을 따라 잰 길이"""
    def __init__(s,k):
        s.T=PT.FIT[k];s.f=PT.mk(s.T);q=J['n2']['pants'][k];P=U(q['p'],'<u2').astype(int).reshape(-1,3);P=np.where(P>32767,P-65536,P)/65536.;fo=U(q['f'],'u1')>0;W=np.zeros((len(P),27));np.add.at(W,(np.arange(len(P))[:,None],U(q['j'],'u1').reshape(-1,4)),U(q['w'],'u1').reshape(-1,4)/255.);s.P,s.W=P[~fo],W[~fo];s.g=np.zeros(len(s.P));s.t=cKDTree(s.P);s.c={}
    def at(s,x,y,back=0):
        k=round(y,5)
        if k not in s.c:
            a,cx,b,cz,*_=PT.sec(s.T,y);th=np.radians(np.linspace(-20,200,881));S_,c=np.sin(th),np.cos(th);n=s.T['n'];r=(np.abs(S_/a)**n+np.abs(c/b)**n)**(-1/n);X=np.stack([cx+r*S_,0*th+y,cz+r*c],1);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))];s.c[k]=(d-np.interp(np.radians(90),th,d),X)
        d,X=s.c[k];q=np.array([np.interp(-x,d,X[:,i]) for i in range(3)]);q=PT.proj(s.f,q[None],3)[0];return q,un(PT.grad(s.f,q[None]))[0]
    def near(s,p):return s.at(0,p[1])
    def wt(s,p):d,i=s.t.query([p[0],max(p[1],.1980),p[2]],5);w=1/(d+.003)**2;return (s.W[i]*(w/w.sum())[:,None]).sum(0)
def both(L):
    R=[]
    for P,Q,W,K in L:
        P=np.array(P);W=np.array(W);R.append((P,Q,list(W),K));V=W.copy();V[:,[13,14,15,16,17,18]]=W[:,[16,17,18,13,14,15]];R.append((P*[-1,1,1],[f[::-1] for f in Q],list(V),K))
    return R
def main():
    T=Leg('cargo');O={};x0=.0170;y0=.2230;w,h=.0880,.0720;top=y0+h/2
    O['주머니']=out(join(both([patch(T,x0,y0,w,h,th=.0066,rd=.15)])),T)
    O['맞주름']=out(join(both([patch(T,x0,y0-.0040,.0170,h-.0095,th=.0084,rd=.0)])),T)
    O['덮개']=out(join(both([patch(T,x0,top-.0085,w+.0040,.0290,th=.0104,rd=.13)])),T)
    B=[]
    for d in(-.0270,.0270):q,n=T.at(x0+d,top-.0155);B.append(solid(T,disc(q+n*.0110,n,[(.0050,-.0016),(.0054,.0004),(.0047,.0016),(.0030,.0015),(.0012,.0010)],14),[.7,1,1,.9,.8],T.wt(q)))
    O['똑딱']=out(join(both(B)),T);return O
if __name__=='__main__':
    O=main();J=json.load(open(GJ));J['one']['카고']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['i'],'<u2'))//6 for k,b in O.items()})
