import sys
from v1 import *
import cloth2 as c2
def cloth(nm,legd=.018,col=(.35,.52,.82)):
    C=pickle.load(open('C.pkl','rb'))[nm];X,Q,A,_=b2.mirror(C['P'],C['Q'],C['A'],C['S']);X=shift(X,A,legd);J,W=b2.pack4(A);return M(X,Q,J,W,col,True)
def bmask(C,legd=.018):
    """옷에 덮인 몸 칸 숨김"""
    B=pickle.load(open('B.pkl','rb'));k=[]
    for t in B['QT']:
        h=False
        if t[0]=='t':h=3<=t[1]<C['JN']-1 and not(C['K']==0 and c2.I0-1<=t[2]<=c2.I1 and c2.J0-1<=t[1]<=c2.J0+6)
        if t[0]=='t' and t[1]<3:h=True
        if t[0]=='a':h=t[1]<C['K']-1
        if t[0] in'ls':h=True
        k.append(not h)
    k=np.array(k);X,Q,A,_=b2.mirror(B['X'],B['Q'][k],B['A'],B['S']);X=shift(X,A,legd);J,W=b2.pack4(A);return M(X,Q,J,W,(1,.86,.72))
import old
def parts(legd=.018):
    C=pickle.load(open('C.pkl','rb'))['셔츠파츠'];o=[]
    for k,x in C.items():J,W=b2.pack4(x['A']);o.append(M(shift(x['P'],x['A'],legd),x['Q'],J,W,(.9,.9,.86) if k=='단추' else (.38,.56,.86),True))
    return o
def warp(P):
    """머리 위·뒤 줄이기: 한쪽을 누르지 않고 머리 가운데에서 비율로 — 얼굴 앞은 그대로, 정수리·뒤통수로 갈수록 천천히 6.5%까지. 원본의 둥근 모양이 남는다"""
    P=np.asarray(P,float);c=np.array([0,.80,.10]);f=np.array([0,-.45,.893]);d=P-c;l=np.linalg.norm(d,axis=1)+1e-9;w=(1-(d@f)/l)/2;return c+d*(1-.065*w*np.minimum(1,l/.25))[:,None]
def hair():
    h=json.load(open('/tmp/dt.json'))['hair'][0];P=np.array(h['P']).reshape(-1,3);F=np.arange(len(P)).reshape(-1,3);J=np.zeros((len(P),4),int);J[:,0]=4;W=np.zeros((len(P),4));W[:,0]=1;P=warp(P);C=np.array(h['C']).reshape(-1,3)**.6*1.6+.05;m=M(P,F,J,W,(1,1,1),True,np.array(h['N']).reshape(-1,3));m.col=np.clip(C,0,1);return m
def pants(nm='반팔티',legd=.018):
    m=[x for x in old.ms(nm,lambda x:x['cn']=='반바지')][0];A=np.zeros((len(m.P),27));
    for k in range(4):np.add.at(A,(np.arange(len(m.P)),m.J[:,k]),m.W[:,k])
    m.P=shift(m.P,A,legd);m.N=vn(m.P,m.F);return m
def shoes():return [x for x in old.ms('반팔티',lambda x:x['n']=='chrShoe')][0]
if __name__=='__main__':
    bones();C=pickle.load(open('C.pkl','rb'));ims=[];lab=[]
    nm=sys.argv[1] if len(sys.argv)>1 else '반팔티';wf=float(sys.argv[2]) if len(sys.argv)>2 else 0
    hd=head();hd.P=warp(hd.P);hd.N=vn(hd.P,hd.F);pn=sys.argv[3] if len(sys.argv)>3 else None
    m=[bmask(C[nm]),hd,cloth(nm),pants(pn) if pn else pants(),shoes()]+(parts() if nm=='셔츠' else [])
    for ry,c,h,w in((0,(0,.38,.09),.24,.8),(-45,(.05,.4,.09),.2,.8),(-90,(0,.3,.09),.33,.8),(180,(0,.38,.09),.24,.8),(0,(0,.3,.09),.33,0),(-35,(0,.3,.09),.33,0),(-90,(0,.3,.09),.33,0),(180,(0,.3,.09),.33,0)):ims.append(draw(m,ry,c=c,half=h,wire=w,legd=.018))
    for n,p in POSES[1:]:ims.append(draw(m,-35,c=(0,.3,.09),half=.33,pose=p,legd=.018,wire=wf));lab.append(n)
    sheet(ims,6,'v2_%s.png'%({'반팔티':'t','긴팔티':'l','민소매':'n','셔츠':'s'}[nm]),['']*8+lab)
