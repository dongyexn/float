"""python3 apply.py garma|dandy : 뒷머리 가닥을 얹어 hairs/*.json 을 다시 쓴다"""
import sys,json,base64,io
from surf import *
BU=.020
from PIL import Image
D='/home/claude/float/tools/3d/char/n1/hairs/';w=sys.argv[1]
b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();dc=lambda s,t:np.frombuffer(base64.b64decode(s),t)
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
g=json.load(open('/home/claude/new/back/garma_base.json' if w=='garma' else D+'dandy.json'));m=g['mesh']
V=dc(m['p'],'<i2').reshape(-1,3)/20000+[0,.015,0];F=dc(m['i'],'<u2').reshape(-1,3).astype(int)
if w=='garma':      # 목덜미 톱니: 밑선보다 처진 점을 고른 밑선으로 올린다
    d=un(V-HO);l=np.linalg.norm(V-HO,axis=1);a,e=azel(d);h=hem(V);az=np.abs(a);lo=np.where(az>105,G(np.array([max(h(z),h(-z)) for z in np.arange(0,181.)]),7,mode='nearest')[np.clip(az.round().astype(int),0,180)]+3.2,-99);e2=np.where(e<lo,lo+(e-lo)*.10,e);V=HO+dirv(a,e2)*l[:,None]
S=Surf(V,F,2.);H=hem(V)
import petal as PT
# 그림에 이미 있는 뒷머리 다발의 윤곽(결 그림 1536 화소 좌표, 왼·오른 가장자리와 끝). 모양·개수·자리는 그대로, 두께만 준다
LK={'가운데':(((766,935),(735,1030),(716,1110),(700,1180),(684,1240),(686,1300),(694,1350),(722,1388)),((768,935),(800,1010),(835,1085),(855,1150),(880,1220),(890,1275),(866,1325),(832,1372)),(802,1412)),
'둘째':(((769,935),(801,1010),(838,1090),(866,1165),(888,1250),(892,1290),(918,1342),(958,1360)),((775,890),(880,1000),(950,1085),(1000,1160),(1036,1215),(1026,1270),(1019,1315)),(1008,1355)),
'셋째':(((776,895),(885,1005),(960,1085),(1010,1170),(1042,1225),(1070,1255)),((775,850),(960,1010),(1080,1080),(1143,1112),(1150,1150),(1148,1205)),(1130,1262)),
'넷째':(((770,850),(960,1000),(1080,1062),(1130,1096)),((770,782),(920,835),(1050,900),(1120,935),(1180,1000),(1212,1060)),(1185,1106)),
'다섯째':(((770,780),(930,835),(1050,895),(1130,940),(1180,1000),(1220,1062)),((772,765),(1080,775),(1160,810),(1230,870),(1280,915),(1300,980),(1314,1020)),(1292,1074))}
def px(p,m=1):
    p=np.array(p,float).reshape(-1,2)/1536;x=(p[:,0]-.5)*m;y=.5-p[:,1];r=np.hypot(x,y)*2*np.sin(np.radians(77));return dirv(np.degrees(np.arctan2(x,y)),90-2*np.degrees(np.arcsin(np.clip(r,0,1))))
M=PT.Mesh()
for n,(L,Rr,t) in LK.items():
    for m_ in((1,) if n=='가운데' else (1,-1)):
        l=px(L,m_);rr=px(Rr,m_);PT.petal(M,S,n+('L' if m_>0 else 'R'),l,rr,px(t,m_)[0],off=.003,bulge=BU,edge=.016,nr=30,nc=11,root=.016,grow=.004,wrap=.024,sw=.35)
# 목덜미: 뜯긴 밑선을 덮는 매끈한 띠
za=np.linspace(-180-86,-180+86,67);zz=(za+180)%360-180;hv=np.array([min(H(q+o) for o in(-8,-4,0,4,8)) for q in zz]);hv=G(np.minimum(hv,hv[::-1]),4,mode='nearest')-.8;en=ss(86,79,np.abs(za+180));RW=[]
for u_,o_ in((0,-.010),(.12,-.002),(.3,.003),(.5,.005),(.7,.006),(.85,.006),(.95,.0045),(1.,.001),(.985,-.006)):
    ee=-24+(hv+24)*u_;dd=dirv(zz,ee);RW.append(HO+dd*np.maximum(S(dd)+o_-.012*(1-en),R(dd)+.002)[:,None])
RW=np.stack(RW,1);M.grid(RW,np.zeros(RW.shape[:2]+(2,)),np.ones(RW.shape[:2]),'목덜미',np.zeros(RW.shape[:2]),0)
f=PT.finish(M,S,soft=.35);z=dict(V=f['V'],Q=f['Q'],N=f['N'],SW=f['SW'])
_d=un(z['V']-HO);_a,_e=azel(_d);rh=np.sin(np.radians((90-_e)/2))/np.sin(np.radians(77));z['UV']=np.stack([.5+.5*rh*np.sin(np.radians(_a)),.5+.5*rh*np.cos(np.radians(_a))],1)
n0=len(V);F1=np.concatenate([z['Q'][:,[0,1,2]],z['Q'][:,[0,2,3]]]);AV=np.concatenate([V,z['V']]);AF=np.concatenate([F,F1+n0]);AN=np.concatenate([dc(m['no'],'i1').reshape(-1,3)/127.,z['N']])
nb=np.concatenate([np.zeros(n0,bool),np.array([n.startswith('목덜미') for n in f['names']])[f['K']]])
from scipy.spatial import cKDTree
_,ii=cKDTree(V).query(AV[nb],16);AN[nb]=un(un(AN[:n0][ii].sum(1))*.75+un(AV[nb]-HO)*.25)      # 띠는 원래 겉면의 면 방향을 빌려 이음선이 안 보이게
ao=shade(AV,AF,AV,AN);E=np.concatenate([AF[:,[0,1]],AF[:,[1,2]],AF[:,[2,0]]])
for _ in range(1):
    y=np.zeros(len(AV));c=np.zeros(len(AV));np.add.at(y,E[:,0],ao[E[:,1]]);np.add.at(y,E[:,1],ao[E[:,0]]);np.add.at(c,E[:,0],1);np.add.at(c,E[:,1],1);ao=.7*ao+.3*y/np.maximum(c,1)
A1=1-.62*np.clip((ao-.28)/.62,0,1)
A0=dc(m['ao'],'u1')/255 if 'ao' in m else np.clip(dc(m['c'],'<u2').reshape(-1,3)[:,0]/65535,0,1)**.6
A=np.r_[np.minimum(A0,1-.5*np.clip((ao[:n0]-.5)/.5,0,1)),A1[n0:]]
A[nb]=A0[ii].mean(1)
uv0=dc(m['uv'],'<u2').reshape(-1,2)/65535.;uv1=z['UV'].copy();im=Image.open(io.BytesIO(base64.b64decode(g['texture'].split(',')[1]))).convert('L');tex=g['texture']
if w=='garma':
    T=lin(np.asarray(im,float)/255);n=len(T);yy,xx=np.mgrid[:n,:n];M=((xx-n/2)**2+(yy-n/2)**2<(n/2-6)**2)*1.;L=G(T*M,55)/np.maximum(G(M,55),1e-3);md=np.median(L[M>0]);T=np.where(M>0,T*(md/np.maximum(L,.05))**.75,T);T=np.where(M>0,md+(T-md)*np.where(T>md,.55,1.),T)     # 그려 넣은 광택(밝은 얼룩)만 누른다
    q=io.BytesIO();Image.fromarray(np.uint8(np.clip(srgb(T),0,1)*255+.5)).convert('RGB').save(q,'JPEG',quality=92);tex='data:image/jpeg;base64,'+base64.b64encode(q.getvalue()).decode()
SW=np.r_[dc(m['sw'],'u1')/255,z['SW']];K=np.r_[dc(m['k'],'u1'),np.full(len(z['V']),1 if w=='garma' else 0)]
if w=='garma':ro=1.
m2=dict(n=len(AV),p=b(np.round((AV-[0,.015,0])*20000).astype('<i2')),i=b(AF.astype('<u2')),no=b(np.round(AN*127).astype('i1')),uv=b(np.round(np.clip(np.concatenate([uv0,uv1]),0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(SW,0,1)*255)),k=b(K.astype('u1')),ao=b(np.uint8(np.clip(A,0,1)*255)),lk=m['lk'],col=m['col'],nf=len(AF),nq=len(AF)//2)
g.update(mesh=m2,texture=tex,ro=1.);json.dump(g,open(D+w+'.json','w'),ensure_ascii=False);print(w,'점',len(AV),'삼각형',len(AF),'가닥',len(z['V']))
