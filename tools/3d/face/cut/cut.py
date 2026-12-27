"""원본 얼굴 → 부위별 RGBA(2048×1536 자리 그대로). lab: eL eR bL bR mo kL kR kW(가로지르는 볼) ex"""
from seg import *
K3=np.ones((3,3),np.uint8);EL=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
WIDE='M13 M37 F26 F27 F31 F35 F37 U10 U12 U14 U19'.split()
def fill(m):
    f=np.pad(m.astype(np.uint8),1);h=f.copy();cv2.floodFill(h,None,(0,0),1);return (m|(h[1:-1,1:-1]==0))
def seg(k):
    M=load(k);A=M[...,3];a=A>24;B=blushmask(M)&a
    if k=='F36':B[:470]=False
    if k=='F18':B[:]=False
    if k=='F40':B[1000:,900:1150]=False
    hard=a&~B;core=cv2.morphologyEx((hard&(A>90)).astype(np.uint8),cv2.MORPH_OPEN,EL({'M38':5}.get(k,1)))>0
    if k=='M18':core[555:615,755:905]=False
    if k=='M40':
        z=core.astype(np.uint8);cv2.polylines(z,[np.array([[640,520],[760,582],[850,640]])],False,0,12);cv2.polylines(z,[np.array([[1420,515],[1290,585],[1205,640]])],False,0,12);core=z>0
    n,l,s,c=comps(core);T=[None]*n;yy,xx=np.mgrid[:1536,:2048]
    big=[q for q in range(1,n) if s[q,4]>=120]
    P={}
    for sd,(x0,x1) in dict(L=(150,1024),R=(1024,1900)).items():
        Q=[q for q in big if x0<c[q][0]<x1 and abs(c[q][0]-1024)>150]
        E=[q for q in Q if 480<c[q][1]<860 and s[q,4]>5000 and s[q,2]>120]
        if E:
            e=max(E,key=lambda q:s[q,4]*(1 if s[q,1]+s[q,3]>560 else .1));P['e'+sd]=[e];T[e]='e'+sd
            W=[q for q in Q if q!=e and c[q][1]<c[e][1]-40 and s[q,1]<s[e,1]+60 and s[q,4]>(700 if k in('F36','U03') else 1800) and s[q,2]>90 and s[q,0]+s[q,2]>s[e,0]]
            if W:
                w=max(W,key=lambda q:s[q,4]);T[w]='b'+sd;P['b'+sd]=[w]
            ex0,ey0,ew,eh=s[e,:4]
            for q in Q:# 눈에 딸린 작은 것: 쌍꺼풀·아랫속눈썹·눈 안쪽 조각
                if T[q]:continue
                x,y,w,h=s[q,:4];cx,cy=c[q]
                if ex0-30<cx<ex0+ew+30 and ey0-(200 if k in('M12','M23','F41') else 95)<cy<ey0+eh+(-6 if k in('M04','M40') else 34) and not(cy>ey0+eh-8 and np.median(M[l==q][:,:3])>205) and (cy>(s[P['b'+sd][0],1] if 'b'+sd in P else 0)) and not(k in('U03','U18')):
                    if 'b'+sd in P:
                        bx=P['b'+sd][0];
                        if cy<c[bx][1]:continue
                    T[q]='e'+sd
    mo=[q for q in big if not T[q] and abs(c[q][0]-1024)<330 and c[q][1]>930]
    if mo:
        m0=max(mo,key=lambda q:s[q,4]);T[m0]='mo';x,y,w,h=s[m0,:4];
        if k in('M45','F43'):
            for q in mo:
                if s[q,2]>90:T[q]='mo'

        for q in mo:
            if T[q]:continue
            X,Y=c[q]
            if (x-70<X<x+w+260 if k in('M45','F07','F43') else x-10<X<x+w+30) and y-40<Y<y+h+70:T[q]='mo'
    seeds=np.zeros(A.shape,np.int32);names=['','eL','eR','bL','bR','mo','ex'];
    for q in range(1,n):
        t=T[q] or ('ex' if s[q,4]>=120 else None)
        if t:seeds[l==q]=names.index(t)
    # 부위 안쪽(붉은 홍채·혀)은 윤곽으로 채운다
    for t in('eL','eR','mo'):
        i=names.index(t);m=seeds==i
        if m.any():
            f=fill(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,EL(9 if t=='mo' else 3))>0)&a&(seeds==0);seeds[f]=i
    # 옅은 가장자리는 가장 가까운 부위로
    rest=hard&(seeds==0);d=np.full(A.shape,9e9,np.float32);o=np.zeros(A.shape,np.int32)
    for i in range(1,7):
        m=seeds==i
        if m.any():
            q=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5);z=q<d;d[z]=q[z];o[z]=i
    ok=(A>4)&(seeds==0)&~B&(d<7);seeds[ok]=o[ok]
    if k=='F36':z=np.zeros_like(B);z[960:1240,830:1220]=True;seeds[z&(A>4)&(seeds==0)]=5
    left=B&(seeds==0)
    R={}
    for i,t in enumerate(names):
        if i and (seeds==i).any():
            m=(seeds==i).astype(np.float32)*255;m=cv2.GaussianBlur(m,(0,0),.9);p=M.copy();p[...,3]=np.minimum(A,np.where(seeds==i,np.maximum(m*1.15,0),0).clip(0,255)).astype(np.uint8);R[t]=p
    if 'ex' in R:
        e=(seeds==6);n3,l3,s3,c3=comps(e);hx=[]
        for q in range(1,n3):
            cx,cy=c3[q]
            if 800<cy<1080 and abs(cx-1024)>230 and np.median(M[l3==q][:,:3].mean(1))<185 and k not in('M24','M47','U09','U14','F29'):hx.append(q)
        H=np.isin(l3,hx) if hx else None
    else:H=None
    y=yy>760 if k not in WIDE else yy>560
    b=(left|((A>4)&(A<=24)&(seeds==0)))&y&(abs(xx-1024)<860)
    n2,l2,s2,c2=comps(cv2.morphologyEx(b.astype(np.uint8),cv2.MORPH_OPEN,EL(4)))
    bb=np.isin(l2,[q for q in range(1,n2) if s2[q,4]>2500])
    bb=cv2.dilate(bb.astype(np.uint8),EL(5))>0;bb&=b
    if k in WIDE:sp={'kW':bb}
    else:sp={'kL':bb&(xx<1024),'kR':bb&(xx>=1024)}
    if H is not None:
        for t in list(sp):sp[t]=sp[t]|(H&(True if t=='kW' else (xx<1024) if t=='kL' else (xx>=1024)))
        p=R['ex'];p[...,3][H]=0
    if k=='M24':R['ex']=M.copy();R['ex'][...,3]=np.where((yy>860)&(xx>1350)&(yy<1200),A,0);sp={}
    if k in('M38','M18'):sp={}
    for t,m in sp.items():
        if m.sum()>(700 if k in('U03','U18') else 2500):p=M.copy();p[...,3]=np.where(m,A,0);R[t]=p
    mir=lambda p:cv2.warpAffine(p[:,::-1].copy(),np.float32([[1,0,33],[0,1,0]]),(2048,1536))   # 두 눈의 가운데는 x=1040
    if k=='M18':R['bL']=mir(R['bR'])
    if k=='M38':R['eR']=mir(R['eL']);R['bR']=mir(R['bL']);R.pop('ex',0)
    if k=='M37':R={t:R[t] for t in R if t=='mo'}
    if k in('U10','F27'):
        for t in('eL','eR'):
            q=cv2.dilate(cv2.morphologyEx((R[t][...,3]>40).astype(np.uint8),cv2.MORPH_OPEN,EL(6)),EL(3))>0
            if k=='F27':q|=yy<760
            R[t][...,3][~q]=0
    return M,R
if __name__=='__main__':
    import sys
    def over(L,bg=(238,222,203)):
        o=np.full((1536,2048,3),bg,np.float32)
        for p in L:al=p[...,3:].astype(np.float32)/255;o=o*(1-al)+p[...,:3]*al
        return o
    C=8;W,H=512,384;G=[['eL','eR'],['bL','bR'],['mo'],['kL','kR','kW'],['ex']];K=sys.argv[2].split() if len(sys.argv)>2 else KEEP
    SS=[np.full((-(-len(K)//C)*H,C*W,3),255,np.uint8) for _ in range(5)]
    for i,k in enumerate(K):
        M,R=seg(k)
        np.savez_compressed(f'p_{k}.npz',**{t:R[t] for t in R})
        for j,g in enumerate(G):
            t=cv2.resize(over([R[q] for q in g if q in R]).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA).copy();cv2.putText(t,k,(8,28),0,.9,(90,90,90),2,16);SS[j][i//C*H:i//C*H+H,i%C*W:i%C*W+W]=t[...,::-1]
    for j,n in enumerate(['e','b','m','k','x']):cv2.imwrite(f'{sys.argv[1]}_{n}.png',cv2.resize(SS[j],None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA))
