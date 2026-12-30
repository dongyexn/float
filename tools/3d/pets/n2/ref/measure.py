"""실제 두상 재기: 레퍼런스 사진(저장소에는 넣지 않는다) → GrabCut 윤곽 → 콧등·이마 선을 직선으로 맞춰 스톱 각, 주둥이/두개 길이, 굵기.
   python3 measure.py <사진폴더> <나올그림>  · 기준점은 눈으로 찍고(아래 표), 선은 윤곽에서 다시 맞춘다"""
import cv2,numpy as np,sys,json
A=np.array
# N 코끝 S 스톱(콧등이 꺾이는 자리) C 정수리 O 뒤통수(귀 뒤뿌리) E 눈 F 귀 앞뿌리 M 입꼬리 K 턱끝 T 턱 밑(목이 시작)
T={
 'shiba':dict(H=(760,195),N=(1168,515),S=(850,335),C=(520,25),O=(170,170),E=(745,325),F=(450,110),M=(725,655),K=(1010,722),T=(330,738)),
 'jindo':dict(H=(700,283),N=(509,306),S=(648,306),C=(745,275),O=(868,335),E=(677,332),F=(795,285),M=(625,455),K=(548,408),T=(640,520)),
 'husky':dict(H=(665,335),N=(403,635),S=(632,440),C=(830,218),O=(1175,310),E=(728,412),F=(990,225),M=(745,652),K=(565,742),T=(768,702)),
 'golden':dict(H=(548,265),N=(399,615),S=(538,392),C=(860,68),O=(1055,190),E=(655,370),F=(800,180),M=(710,640),K=(560,700),T=(738,668)),
 'corgi':dict(H=(1000,272),N=(1074,325),S=(1012,297),C=(966,259),O=(893,285),E=(998,290),F=(957,265),M=(1012,358),K=(1052,356),T=(990,364)),
 'dachs':dict(H=(388,268),N=(268,298),S=(362,284),C=(430,263),O=(512,318),E=(375,300),F=(450,342),M=(348,360),K=(300,342),T=(388,392)),
 'siam':dict(H=(770,315),N=(870,488),S=(797,360),C=(640,220),O=(335,345),E=(687,390),F=(547,215),M=(690,575),K=(795,612),T=(662,628)),
 'tabby':dict(H=(527,330),N=(482,523),S=(526,425),C=(640,175),O=(885,170),E=(628,413),F=(705,185),M=(650,575),K=(590,650),T=(690,665)),
 'persian':dict(H=(820,380),N=(841,555),S=(799,475),C=(615,185),O=(430,400),E=(717,487),F=(580,250),M=(765,650),K=(740,735),T=(690,745)),
 'sk_shep':dict(N=(412,350),S=(700,289),C=(790,271),O=(1019,420),E=(740,335),F=None,M=(700,455),K=(440,400),T=(820,560)),
 'sk_poodle':dict(H=(700,278),N=(334,405),S=(630,330),C=(765,259),O=(1032,440),E=(700,395),F=None,M=(700,545),K=(365,490),T=(812,645)),
 'sk_bull':dict(H=(800,265),N=(1015,520),S=(826,348),C=(500,141),O=(341,185),E=(790,340),F=None,M=(680,520),K=(1062,565),T=(460,570)),
 'sk_chin':dict(N=(925,272),S=(828,190),C=(650,22),O=(484,135),E=(810,215),F=None,M=(745,290),K=(935,310),T=(650,340)),
 'sk_cat':dict(N=(150,465),S=(440,190),C=(720,130),O=(1238,455),E=(580,290),F=None,M=(545,505),K=None,T=None),
}
def cut(I,t):
    P=A([v for v in t.values() if v]);x0,y0=np.maximum(P.min(0)-60,0);x1,y1=np.minimum(P.max(0)+60,[I.shape[1]-1,I.shape[0]-1])
    m=np.full(I.shape[:2],2,np.uint8);h=cv2.convexHull(P.astype(np.int32));z=np.zeros_like(m);cv2.fillConvexPoly(z,h,1);d=cv2.distanceTransform(z,cv2.DIST_L2,5);s=np.linalg.norm(A(t['N'])-A(t['O']));m[z>0]=3;m[d>s*.035]=1
    b=cv2.distanceTransform(1-z,cv2.DIST_L2,5);m[b>s*.17]=0;g=np.zeros((1,65));f=np.zeros((1,65));cv2.grabCut(I,m,None,g,f,6,cv2.GC_INIT_WITH_MASK);r=((m==1)|(m==3)).astype(np.uint8);r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(r);return (l==1+st[1:,4].argmax()).astype(np.uint8)
def line(C,a,b,w):
    a,b=A(a,float),A(b,float);d=b-a;L=np.linalg.norm(d);d/=L;q=C-a;u=q@d;v=q@A([-d[1],d[0]]);k=(u>L*.15)&(u<L*.92)&(abs(v)<w)
    p=C[k] if k.sum()>8 else np.stack([a,b]);vx,vy,x,y=cv2.fitLine(p.astype(np.float32),cv2.DIST_HUBER,0,.01,.01).ravel();e=A([vx,vy]);return (e if e@d>0 else -e),A([x,y])
if __name__=='__main__':
    R,o=sys.argv[1:3];S=[];J={}
    for n,t in T.items():
        I=cv2.imread(f'{R}/{n}.jpg');m=cut(I,t);c=max(cv2.findContours(m,0,1)[0],key=len)[:,0].astype(float);p={k:A(v,float) for k,v in t.items() if v}
        cr=np.linalg.norm(p['S']-p['O']);mu=np.linalg.norm(p['N']-p['S']);mirror=1 if p['N'][0]<p['S'][0] else -1
        br,_b=line(c,p['N'],p['S'],cr*.05);fh=p.get('H',p['S']+(p['C']-p['S'])*.62);fo,_f=line(c,p['S'],fh,cr*.12);stop=np.degrees(np.arccos(np.clip(br@fo,-1,1)))
        nn=A([-br[1],br[0]]);nn=nn if nn@(p['T' if 'T' in p else 'M']-p['S'])>0 else -nn          # 콧등에 직각, 아래쪽
        def dep(f):# 콧등 길이 f 자리의 굵기
            a=p['N']+(p['S']-p['N'])*f;q=c-a;u=abs(q@br);v=q@nn;k=u<cr*.02;return (v[k].max()-v[k].min())/cr if k.any() else float('nan')
        e=(p['E']-p['S']);hd=abs((p['C']-p.get('T',p['M']))@nn)
        J[n]=dict(주둥이=round(mu/cr,2),스톱각=round(float(stop),0),굵기앞=round(float(dep(.3)),2),굵기뿌리=round(float(dep(.95)),2),눈뒤=round(float(e@br/cr),2),눈아래=round(float(e@nn/cr),2),머리높이=round(float(hd/cr),2),입=round(float(1-abs((p['M']-p['S'])@br)/mu*np.sign((p['S']-p['M'])@br)) if mu else 0,2))
        V=I.copy();cv2.drawContours(V,[c.astype(np.int32)[:,None]],-1,(60,230,255),3)
        for a,d,L in((p['S'],-br,mu),(p['S'],fo,cr*.5)):cv2.line(V,tuple(np.int32(a)),tuple(np.int32(a+d*L)),(80,80,255),3)
        for k,v in p.items():cv2.circle(V,tuple(np.int32(v)),6,(255,120,40),-1)
        Pm=A(list(p.values()));x0,y0=np.maximum(Pm.min(0)-cr*.15,0).astype(int);x1,y1=(Pm.max(0)+cr*.15).astype(int);v=V[y0:y1,x0:x1];s=min(380/v.shape[1],280/v.shape[0]);v=cv2.resize(v,None,fx=s,fy=s);z=np.full((310,390,3),245,np.uint8);z[:v.shape[0],:v.shape[1]]=v;cv2.putText(z,f"{n} m/c {J[n]['주둥이']} stop {J[n]['스톱각']:.0f}",(4,303),0,.55,(30,30,30),1,16);S.append(z);print(n,J[n])
    while len(S)%5:S.append(S[0]*0+245)
    cv2.imwrite(o,np.vstack([np.hstack(S[i:i+5]) for i in range(0,len(S),5)]))
