"""가르마 앞·윗머리를 댄디와 같은 다발(꽃잎) 방식으로: 다발 윤곽은 지금 가르마 그림(1536 화소)에서 그대로 땄다. 뒷머리는 원본 그대로.
python3 front.py 원본garma.json 결과.json"""
import sys,json,base64,io
from surf import *
import petal as PT
from PIL import Image
b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();dc=lambda s,t:np.frombuffer(base64.b64decode(s),t)
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
g=json.load(open(sys.argv[1]));m=g['mesh'];V=dc(m['p'],'<i2').reshape(-1,3)/20000+[0,.015,0];F=dc(m['i'],'<u2').reshape(-1,3).astype(int);K0=dc(m['k'],'u1').copy();N0=dc(m['no'],'i1').reshape(-1,3)/127.
keep=(K0[F]<2).all(1);F=F[keep]                     # 삐친 끝(따로 붙인 조각)은 새 다발이 대신한다
def px(p,s=1):
    p=np.array(p,float).reshape(-1,2)/1536;x=(p[:,0]-.5)*s;y=.5-p[:,1];r=np.hypot(x,y)*2*np.sin(np.radians(77));return dirv(np.degrees(np.arctan2(x,y)),90-2*np.degrees(np.arcsin(np.clip(r,0,1))))
#        이름: 앞쪽 가장자리, 뒤쪽 가장자리, 끝, 옵션 — 뒤로 갈수록 위에 얹힌다(가운데 앞머리만 맨 위)
LK=[('옆결',((754,650),(900,656),(1060,662),(1150,672),(1225,712),(1268,765),(1305,820)),((754,728),(900,742),(1060,768),(1150,802),(1215,852),(1268,884)),(1334,887),dict(off=.006,layer=1,root=-.002)),
('앞둘',((758,372),(800,392),(834,386),(860,362),(880,330),(900,298),(932,276),(985,274),(1035,284),(1078,292)),((758,436),(800,462),(850,462),(925,428),(958,388),(1000,356),(1050,346),(1095,346),(1128,336)),(1140,304),dict(off=.004,bulge=.022,layer=1,root=.006)),
('앞셋',((766,436),(800,455),(850,455),(925,421),(958,382),(1000,350),(1050,340),(1105,342),(1162,378),(1216,424),(1268,486)),((766,496),(800,520),(865,540),(930,528),(990,494),(1040,470),(1090,452),(1150,448),(1210,464),(1262,508)),(1318,556),dict(off=.011,bulge=.023,flare=.006,layer=2)),
('귀앞',((930,520),(985,490),(1040,461),(1090,440),(1150,434),(1210,452),(1265,503),(1322,580)),((930,540),(1000,508),(1060,488),(1115,490),(1182,520),(1238,583),(1288,615),(1335,660)),(1362,694),dict(off=.005,flare=.008,layer=1)),
('귀위',((766,490),(800,513),(865,531),(930,520),(1000,485),(1060,461),(1112,465),(1182,500),(1238,573),(1262,632)),((766,572),(800,596),(860,608),(940,600),(1010,582),(1070,565),(1130,586),(1190,612),(1240,655)),(1276,702),dict(off=.014,bulge=.022,flare=.018,layer=3)),
('귀뒤',((766,565),(800,588),(860,599),(940,590),(1010,571),(1050,551),(1087,551),(1142,580),(1192,628),(1228,700)),((766,665),(900,672),(1060,682),(1130,708),(1180,722),(1216,748)),(1238,798),dict(off=.018,flare=.022,layer=4)),
('앞하나',((756,346),(776,349),(797,341),(817,325),(836,305),(857,284),(882,267),(914,256)),((756,396),(798,420),(838,416),(872,390),(896,354),(914,318),(938,290),(968,270)),(996,248),dict(off=.015,bulge=.024,layer=5,root=.004))]
# 바탕은 다발이 덮는 만큼 안으로 들어가 부피를 그대로 지킨다
d=un(V-HO);l=np.linalg.norm(V-HO,axis=1);uv0=dc(m['uv'],'<u2').reshape(-1,2)/65535.;ix=np.abs(uv0[:,0]-.5)*1536+768;iy=(1-uv0[:,1])*1536
from matplotlib.path import Path
cv=np.zeros(len(V))
for n,L,Rr,t,o in LK:
    P=Path(np.array(list(L)+[t]+list(Rr)[::-1]));q=np.stack([ix,iy],1);cv=np.maximum(cv,P.contains_points(q,radius=6)|P.contains_points(q,radius=-6))
S0=Surf(V,F,2.);e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);cv=cv*(K0<2)
for _ in range(3):
    y=np.zeros(len(V));c=np.zeros(len(V));np.add.at(y,e[:,0],cv[e[:,1]]);np.add.at(y,e[:,1],cv[e[:,0]]);np.add.at(c,e[:,0],1);np.add.at(c,e[:,1],1);cv=.5*cv+.5*y/np.maximum(c,1)
l2=np.maximum(l-.014*cv,np.minimum(l,R(d)+.006));V=HO+d*l2[:,None]
def H(q):                                           # 가르마 앞 끝 아래는 머리가 없어 높이가 꺼진다 — 완만한 비탈로 메워 앞머리가 매끈하게 내려오게
    h=S0(q)-.010;w=un(np.asarray(q).reshape(-1,3));a,e=azel(w);r=np.sin(np.radians(90-e)/2)/(2*np.sin(np.radians(77)));Y=768+1536*-r*np.cos(np.radians(a));X=1536*r*np.abs(np.sin(np.radians(a)))
    t=np.clip(.466-.00052*(420-Y),.426,.466)+np.clip((X-6)*.0004,0,.028)-.10*np.clip((285-Y)/40,0,1)-.10*np.clip((Y-420)/60,0,1)-.10*np.clip((X-110)/50,0,1);t=t.reshape(h.shape);k=.008;return np.maximum(h,t)+np.maximum(k-np.abs(h-t),0)**2/(4*k)
H0=H
def sm(deg):                                        # 옛 머리의 요철을 타지 않게 둘레 평균으로 편 받침 면
    def f(q):
        w=un(np.asarray(q,float).reshape(-1,3));t=np.cross(w,[0,0,1.]);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-6);u=np.cross(w,t);o=H0(w)*2.;n=2.
        for r_,wt in((.5,1.),(1.,.6)):
            for i in range(8):
                g=i*np.pi/4+r_;k=np.tan(np.radians(deg))*r_;o=o+wt*H0(un(w+k*(np.cos(g)*t+np.sin(g)*u)));n+=wt
        return (o/n).reshape(np.shape(H0(q)))
    return f
H4=sm(5.);H8=sm(9.);HF=lambda n:H8 if n in('앞하나','앞둘') else H4
M=PT.Mesh()
for n,L,Rr,t,o in LK:
    for s in(1,-1):PT.petal(M,HF(n),n+('L' if s>0 else 'R'),px(L,s),px(Rr,s),px(t,s)[0],**{**dict(bulge=.019,edge=.021,nr=34,nc=9,root=.012,grow=.010,wrap=.030,sw=1.),**o})
f=PT.finish(M,H,soft=.55)
n0=len(V);F1=f['F'];AV=np.concatenate([V,f['V']]);AF=np.concatenate([F,F1+n0]);AN=np.concatenate([N0,f['N']]);ao=shade(AV,AF,AV,AN);E=np.concatenate([AF[:,[0,1]],AF[:,[1,2]],AF[:,[2,0]]])
for _ in range(2):
    y=np.zeros(len(AV));c=np.zeros(len(AV));np.add.at(y,E[:,0],ao[E[:,1]]);np.add.at(y,E[:,1],ao[E[:,0]]);np.add.at(c,E[:,0],1);np.add.at(c,E[:,1],1);ao=.6*ao+.4*y/np.maximum(c,1)
A0=np.clip(dc(m['c'],'<u2').reshape(-1,3)[:,0]/65535,0,1)**.6;a1=1-.40*np.clip((ao[n0:]-.35)/.6,0,1);a1=np.where(np.array([n.endswith('_턱') for n in f['names']])[f['K']],np.maximum(a1,.86),a1);nm=np.array([n.startswith('앞하나') for n in f['names']])[f['K']];yk=1-np.clip((np.abs(f['V'][:,0])-.03)/.09,0,1);a1=np.where(nm,a1+(np.maximum(a1,.90)-a1)*yk,a1)  # 가르마 옆이 검게 뭉치지 않게
A=np.r_[A0*(1-.35*cv),a1]
T=lin(np.asarray(Image.open(io.BytesIO(base64.b64decode(g['texture'].split(',')[1]))).convert('L'),float)/255);n=len(T);yy,xx=np.mgrid[:n,:n];Mk=((xx-n/2)**2+(yy-n/2)**2<(n/2-6)**2)*1.;Lw=G(T*Mk,55)/np.maximum(G(Mk,55),1e-3);md=np.median(Lw[Mk>0]);T=np.where(Mk>0,T*(md/np.maximum(Lw,.05))**.75,T);T=np.where(Mk>0,md+(T-md)*np.where(T>md,.55,1.),T)
k=212;Q=np.asarray(Image.fromarray(np.float32(np.load('/tmp/dpaint.npy'))).resize((k,k),Image.LANCZOS))[::-1];T[n-k-4:,:k+4]=np.pad(Q,((4,0),(0,4)),mode='edge')*md*.98;uv1=f['UV']*(k/n)
q=io.BytesIO();Image.fromarray(np.uint8(np.clip(srgb(T),0,1)*255+.5)).convert('RGB').save(q,'JPEG',quality=93)
sw=np.r_[dc(m['sw'],'u1')/255,f['SW']]
m2=dict(n=len(AV),p=b(np.round((AV-[0,.015,0])*20000).astype('<i2')),i=b(AF.astype('<u2')),no=b(np.round(AN*127).astype('i1')),uv=b(np.round(np.clip(np.concatenate([uv0,uv1]),0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(sw,0,1)*255)),k=b(np.r_[np.minimum(K0,1),np.full(len(f['V']),1,'u1')].astype('u1')),ao=b(np.uint8(np.clip(A,0,1)*255)),lk=m['lk'][:2],col=m['col'],nf=len(AF),nq=len(AF)//2)
g.update(mesh=m2,ro=1.,texture='data:image/jpeg;base64,'+base64.b64encode(q.getvalue()).decode());json.dump(g,open(sys.argv[2],'w'),ensure_ascii=False);print('점',len(AV),'삼각형',len(AF))
