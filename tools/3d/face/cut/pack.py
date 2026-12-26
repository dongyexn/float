"""p_<얼굴>.npz(cut.py) → parts.json: 부위마다 1024×768 자리의 [x,y,w,h, webp]. 눈 윗선·눈썹 아랫선도 같이 재 둔다"""
from cut import *
from blush import *
import retouch as RT
import base64,json,sys
FIXPUT=put
OUT=sys.argv[1] if len(sys.argv)>1 else 'parts.json'
P={}
def half(p):
    f=p.astype(np.float32);a=f[...,3:]/255;q=np.concatenate([f[...,:3]*a,a],2);q=cv2.resize(q,(1024,768),interpolation=cv2.INTER_AREA);A=q[...,3:]
    # 투명한 곳에도 가까운 색을 채워 테두리가 어두워지지 않게
    b=cv2.GaussianBlur(q,(0,0),2.2);rgb=np.where(A>.02,q[...,:3]/np.maximum(A,1e-4),b[...,:3]/np.maximum(b[...,3:],1e-5));return np.concatenate([rgb,A*255],2).clip(0,255).round().astype(np.uint8)
def put(k,t,p,prof=None):
    h=half(p);ys,xs=np.nonzero(h[...,3]>3)
    if len(ys)<20:return
    x0,x1,y0,y1=max(0,xs.min()-2),min(1024,xs.max()+3),max(0,ys.min()-2),min(768,ys.max()+3);c=h[y0:y1,x0:x1]
    ok,b=cv2.imencode('.webp',cv2.cvtColor(c,cv2.COLOR_RGBA2BGRA),[cv2.IMWRITE_WEBP_QUALITY,86]);e=[int(x0),int(y0),int(x1-x0),int(y1-y0),base64.b64encode(b).decode()]
    if prof:
        m=h[...,3]>110;L=[]
        for x in range(0,1024,16):
            q=np.nonzero(m[:,x:x+16].any(1))[0];L.append(-1 if len(q)<2 else int(q.min() if prof=='top' else q.max()))
        e.append(L)
    P.setdefault(k,{})[t]=e
BKEEP={'U01'}                                          # 일부러 짝짝이인 눈썹
def brow(k,z):
    """눈썹도 한쪽을 다듬어 뒤집는다"""
    if 'bL' not in z:return {}
    a=z['bL'].copy()
    if k in('M38','M40'):   # 눈썹 끝에 붙은 자투리
        A=(a[...,3]>120)&((flat(a)@LU)<135);A=cv2.morphologyEx(A.astype(np.uint8),cv2.MORPH_OPEN,EL(11));n,l,st,_=cv2.connectedComponentsWithStats(A);A=l==1+np.argmax(st[1:,4]);a[...,:3]=flat(a).clip(0,255);a[...,3]=(RT.smooth(A,4)*255).astype(np.uint8)
    return {'bL':a,'bR':z['bR'] if k in BKEEP else RT.mirx_(a)}
def mouth(k,p):
    """끊긴 입선을 잇고(F42 F43), 이빨 입의 잔선을 지운다(M37 M38 M42)"""
    f=flat(p);A=p[...,3].astype(np.float32)/255;L=f@LU;o=p.copy()
    if k in('F42','F43'):
        C=(A>.5)&(L<150);b=RT.nblur(f,C&(A>.9),14);c=cv2.morphologyEx(C.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(121,15)))>0;a=np.where(L<150,A,0);add=c&~C;a=np.maximum(a,RT.smooth(add|C,1.6)*(cv2.dilate(add.astype(np.uint8),EL(5))>0));w=np.clip((L-95)/25,0,1)[...,None];o[...,:3]=np.where((A<.6)[...,None],b,f*(1-w)+b*w).clip(0,255);o[...,3]=(a*255).astype(np.uint8)
    if k in('M37','M38','M42'):
        d=cv2.distanceTransform(((A>.5)*1).astype(np.uint8),cv2.DIST_L2,5);w=np.clip((d-13)/5,0,1)*(np.abs(XX-1040)<400);g=(L>225);b=RT.nblur(f,g&(d>12),16);w=(w*np.clip((236-L)/16,0,1));w=cv2.GaussianBlur(cv2.dilate(w.astype(np.float32),EL(3)),(0,0),1.5)*np.clip((d-10)/5,0,1);o[...,:3]=(f*(1-w[...,None])+b*w[...,None]).clip(0,255)
    return o
SAVE={}
for k in KEEP:
    z=load(k)
    for n,d in RT.eyes(k).items():
        if n in('M44','F15'):SAVE[n]=d
        for t,p in d.items():put(n,t,p,'top' if t[0]=='e' else None)
    for t,p in brow(k,z).items():put(k,t,p,'bot')
    if 'mo' in z:put(k,'m',mouth(k,z['mo']))
    for t,p in soft(k,z).items():put(k,t,p)             # 홍조는 가장자리로 갈수록 옅어지게
# 속눈썹 없는 얼굴의 반짝 눈: M44 눈에 F15의 별 눈동자
e=E['M44L'];t=[2*RT.MID-e[2],e[1],2*RT.MID-e[0],e[3]];d=SAVE['F15']
for s,b in(('L',e),('R',t)):
    p,q=RT.plant(SAVE['M44']['e'+s],SAVE['M44']['i'+s],b,d['iL'],E['F15L'],'M44s');put('M44s','e'+s,p,'top')
# 안 쓰는 조각은 싣지 않는다(cut/use.json: 화면·표정·모음에서 쓰는 것)
import os
if os.path.exists('use.json'):
    U=json.load(open('use.json'));P={k:{t:v for t,v in p.items() if k+t in U or (t[0]=='i' and k+'e'+t[1] in U)} for k,p in P.items()};P={k:p for k,p in P.items() if p}
from place import place
place(P)                                                # 평균 자리·크기로
json.dump(P,open(OUT,'w'),separators=(',',':'));import os;print(len(P),sum(len(v) for v in P.values()),os.path.getsize(OUT)//1024,'KB')
