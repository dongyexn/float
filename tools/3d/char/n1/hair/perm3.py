from sheet import *
from trace2 import K
HL=np.array([[0,30.5],[5,31.5],[12,31],[24,29],[38,23],[52,15],[59,8],[64,1.5],[67.8,-5],[69.8,-12],[71,-19],[73,-23.5],[75.4,-22],[77,-19.5],[80,-13.6],[83,-10],[86,-8.9],[89,-10.2],[91,-13.5],[92.6,-20],[93.8,-29],[95.2,-38],[98,-44.5],[106,-48.5],[118,-51.5],[137,-55],[156,-57.5],[180,-59]],float)
_p=PC(HL[:,0],HL[:,1])
def hl(a):
    A=a;a=np.abs(a);k=((a-104)/9.5)%1;t=np.where(k<.72,k/.72,(1-k)/.28);return _p(a)-3.0*np.exp(-((A+5.4)/4.0)**2)-1.2*np.exp(-((a-7.5)/2.)**2)*0-4.2*(t-.35)*ss(100,108,a)
def bl(az,up):
    e=up+hl(az);d=dirv(az,e);l=.0045+(.018-.012*ss(-34,-18,e)*ss(60,100,np.abs(az)))*(1-np.exp(-up/3.0))
    for m,c in((0,proj(('F',392,232))),(1,mir_(proj(('F',392,232))[None])[0])):     # 아치 속: 가르마에서 이마로 넘어가는 뿌리결
        ro=np.linalg.norm(d-c,axis=1);k=ss(.32,.22,ro)*(d[:,0]*(1-2*m)>PARTX*2.2*(1-2*m));l=l+k*(.010*ss(.02,.16,ro)+.0095*np.sin(ro*2*np.pi/.046))
    return l
base(hl,bl,na=420,ne=40);LK[-1]['name']='바탕(짧게 친 옆·뒤)'
az_=lambda d:np.degrees(np.arctan2(np.abs(d[...,0]),d[...,2]));el_=lambda d:np.degrees(np.arcsin(np.clip(d[...,1],-1,1)))
lowr=lambda d:-.022*ss(2,16,el_(d))*np.maximum(ss(35,60,az_(d)),ss(34,50,el_(d)))
LR=lambda m:'왼쪽 ' if m else '오른쪽 '
def S(n,m=False,nm=None,**k):sheet(*K[n],m,name=(nm or LR(m)+n),**k)
B=dict(off=lowr,dep=.046,grp=3)
for n,e in(('뒤 가운데',(.10,.10)),('뒤 3',(.14,0)),('뒤 5',(0,.14)),('뒤 2',(.14,0)),('뒤 6',(0,.14))):S(n,nm=n,ext=e,**B)
for m in(False,True):
    S('뒤 1',m,ext=(.14,0),**B);S('뒤 옆',m,ext=(.12,0),**B)
    for n in('옆 3','옆 2','옆 1'):S(n,m,**{**B,'grp':4},ext=(.12,0))
    F_=dict(off=lambda d:lowr(d)*.9,grp=5,hang=.014)
    S('앞머리 3',m,ext=(.12,.5),dep=.046,**F_);S('앞머리 2',m,ext=(.26,.35),soft=(.8,1),ridge=((.05,.16,.22),),dep=.046,**F_);S('앞머리 1',m,soft=(1,.8),dep=.055,flat=(-1,.42,.62),nu=23,**F_);S('앞가닥',m,dep=.050,flat=(1,.42,.62),nu=23,**F_)
C=dict(dep=.056,grp=6,off=0,ws=.13)
for n in('컬 뒤가운데','컬 뒤왼','컬 뒤오'):S(n,nm=n,root=.026,**{**C,'tip':.012})
for m in(False,True):
    S('컬 뒤옆',m,ext=(.3,0),root=.014,rl=.5,**C,tip=.018);S('컬 큰것',m,ext=(.25,0),root=.012,rl=.45,**C,tip=.078,tpw=3.4);S('컬 앞',m,tpw=2.6,root=.014,rl=.5,**C,tip=.040)
from clay import clay
clay(os.environ.get('OUT','/home/claude/new/hair/h.npz'),hl,bl)
