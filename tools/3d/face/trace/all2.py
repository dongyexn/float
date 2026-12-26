import sys;sys.path.insert(0,'/home/claude/fp/tr')
from tr import *
from zones import geo,rgba,right,RAW
from tr2 import *
FL,WH,IR,LID,BR,CK,EXT=1,2,3,4,5,6,7
NOFL=set('M09 M10 M12 M23 M25 M31 M40 M43 M44 M45 M48 F41'.split());MB={'M09','M10','M40'}
def poly(shape,p,off):
    m=np.zeros(shape,np.uint8);cv2.fillPoly(m,[np.round((np.asarray(p)-off)*16).astype(np.int32)],1,cv2.LINE_8,4);return m>0
FLIP=[0]
def spots(k,x0,y0,sh,C,Ar):
    o=[];yy,xx=np.mgrid[y0:y0+sh[0],x0:x0+sh[1]]
    for v in SPOT.get(k,[]):
        x,y,rx,ry=v[:4];m=(((xx if not FLIP[0] else 2047-xx)-x)/rx)**2+((yy-y)/ry)**2<1
        if m.sum()<.5*3.14*rx*ry:continue
        o.append((m,C*Ar[...,None]+SK*(1-Ar[...,None]),Ar,v[5] if len(v)>5 else 0) if len(v)>4 else (m,None,None,BR if k in MB and y<545 and abs(x-1024)<230 else 0))
    return o
def eyemask(k,a,T,G):return eyecrop(k,a,T,G,1)
def eyecrop(k,a,T,G,mask=0):
    """a: 왼눈 틀(오른눈은 뒤집은 그림), T 좌표 옮김"""
    o,i,l=[T(G[q]) for q in 'oil'];e=G['e'];t=np.linspace(0,6.283,90);E=T(np.c_[e[0]+e[2]*1.045*np.cos(t),e[1]+e[3]*1.045*np.sin(t)]);cen=T(e[None,:2])[0]
    A0=a[...,3]/255;n,lb,st,_=cv2.connectedComponentsWithStats((A0>.16).astype(np.uint8));hit=np.zeros(A0.shape,np.uint8);cv2.polylines(hit,[np.round(np.r_[o,i,l]).astype(np.int32)],False,1,5);use=set(np.unique(lb[hit>0]))-{0}
    for j in range(1,n): # 쌍꺼풀 선·속눈썹 조각
        x,y,w,h,s=st[j];cx,cy=x+w/2,y+h/2;oy=o[np.abs(o[:,0]-cx).argmin(),1]
        if j in use or s<30 or cx>980 or x<150:continue
        if h<75 and s<5200 and w<270 and o[:,1].min()-215<cy<oy+30:use.add(j)
        elif h<125 and s<7500 and o[:,1].min()-190<cy<oy+30 and w<345 and s/(w*h)<.42:
            # 눈썹은 넓고 더 위
            if cy>o[:,1].min()-150:use.add(j)
        elif s<900 and np.hypot(*(np.r_[o,l]-[cx,cy]).T).min()<45:use.add(j)
    if mask:return np.isin(lb,list(use))
    M=np.isin(lb,list(use));ys,xs=np.nonzero(M);x0,x1,y0,y1=xs.min()-6,xs.max()+7,ys.min()-6,ys.max()+7;s=(slice(y0,y1),slice(x0,x1));off=np.array([x0,y0]);sh=(y1-y0,x1-x0);C=a[s][...,:3].copy();A=(A0*M)[s].astype(np.float32)
    op=poly(sh,np.r_[i,l[::-1]],off);ell=poly(sh,E,off);lid=nd.binary_dilation(poly(sh,np.r_[o,i[::-1]],off),iterations=5);op2=nd.binary_dilation(op,iterations=3)
    yy,xx=np.mgrid[y0:y1,x0:x1];oy=np.interp(np.arange(x0,x1),*[v[np.argsort(o[:,0])] for v in(o[:,0],o[:,1])]) ;ly=np.interp(np.arange(x0,x1),*[v[np.argsort(l[:,0])] for v in(l[:,0],l[:,1])])
    lowd=cv2.distanceTransform((~poly(sh,np.r_[l,(l+[0,3])[::-1]],off)).astype(np.uint8),cv2.DIST_L2,5)
    Z=np.full(sh,FL);Z[lid]=LID;Z[(lowd<10)&~op]=LID;Z[op2&~lid]=WH;Z[op]=WH;Z[op2&ell&(op|~lid)]=IR
    dark=C@np.array([.3,.59,.11],np.float32);pink=(C[...,0]-C[...,1]>45)&(dark>120)
    if k in NOFL:Z[Z==FL]=LID
    if k in('F34','F43'):A[(yy>ly[None]+8)&(dark>105)&~nd.binary_dilation((dark<105)&(A>.25),iterations=3)&~op2]=0;A[(yy>ly[None]+1)&(dark>92)&(C[...,0]-C[...,2]>36)&~((C[...,0]-C[...,1]>62)&(dark<135))&~op2]=0 # 눈 밑 홍조는 따로 그린다
    if k=='F18': # 아이섀도의 반투명 끝은 살 위 색 그대로 불투명하게
        dk=(dark<128)&(A>.5);top=np.where(dk.any(0),dk.argmax(0),0);top=np.where((top+y0<oy)&~dk[np.minimum(top+17,sh[0]-1),np.arange(sh[1])],top,0);up=np.arange(sh[0])[:,None]<top[None];up&=(C[...,0]-C[...,2]>48)&(dark>110)|(A<.3);A[up]=0
        m_=(A>.06)&(yy<oy[None]+70)&~lid&~op2&~up&(dark>110);m_=nd.binary_closing(np.pad(m_,4),iterations=3)[4:-4,4:-4]&(A>.03)&~up;U_=C*A[...,None]+SK*(1-A[...,None]);C[m_]=U_[m_];A=np.where(m_,1,A).astype(np.float32)
    Ak=A.copy()
    if k!='F18': # 누끼 찌꺼기(살구·주황)는 화소째 먼저 지운다
        pe=(C[...,0]>200)&(C[...,1]>158)&(C[...,0]-C[...,2]>58)&(C[...,1]-C[...,2]>24)&(C[...,1]<232)&(dark>135)&~op2&(A>.2);wk=(C[...,0]-C[...,2]>44)&(C[...,1]-C[...,2]>13)&(dark>78)&~op2;wk=(C[...,0]-C[...,2]>22)&(dark>98)&~op2&(A>.2) if k=='M40' else wk;pe=nd.binary_dilation(pe,iterations=0 if k=='M40' else 24 if k=='M10' else 2,mask=(wk if k!='F12' else wk&(dark>112)&(yy<oy[None]+10))|pe)
        lc,nc=nd.label(A>.5)
        if nc>1:
            sz=np.bincount(lc.ravel());sz[0]=0
            for j in range(1,nc+1):# 따로 떨어진 쌍꺼풀 선은 건드리지 않는다
                if j!=sz.argmax() and (pe&(lc==j)).sum()<.55*sz[j]:pe&=~nd.binary_dilation(lc==j,iterations=3)
        if k=='M40':pe&=(np.arange(x0,x1)[None]>430)
        pe=nd.binary_dilation(pe)&((dark>118)&(C[...,0]-C[...,2]>45)|(A<.6)&pe)&~op2;A[pe]=0
        if pe.any(): # 찌꺼기에 붙어 있던 작은 혹
            near=nd.binary_dilation(pe,iterations=5);Mb=A>.5;op_=cv2.morphologyEx(Mb.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))>0;ln,nn=nd.label(Mb&~op_&near)
            for j in range(1,nn+1):
                if (ln==j).sum()<45:A[ln==j]=0
    lk,nk=nd.label(Ak>.16);zk=np.bincount(lk.ravel());zk[0]=0
    for j in range(1,nk+1): # 떨어진 쌍꺼풀 선은 끝까지 살린다
        q=lk==j
        if j!=zk.argmax() and 120<zk[j]<6500 and not (op2&q).any() and (A[q]>.16).mean()>.6:q=nd.binary_dilation(q,iterations=2)&(q|(lk==0));A[q]=Ak[q]
    if k in MB:
        up=(yy<oy[None,:]-7)&~lid|(xx>o[:,0].max()+4)&(yy<np.interp(o[:,0].max(),*[o[:,0][np.argsort(o[:,0])],o[:,1][np.argsort(o[:,0])]])+60);Z[up&(Z!=WH)&(Z!=IR)]=BR
    def zone(L,C_,A_):
        L=L.copy();z=Z.copy()
        for j in range(1,L.max()+1):
            q=L==j;n=q.sum()
            if not n:continue
            c=C[q].mean(0);yb,xb=np.nonzero(q);w,h=np.ptp(xb)+1,np.ptp(yb)+1;out=(~op2[q]).mean();above=(yy[q]<oy[xb]-4).mean();below=(yy[q]>ly[xb]+9).mean();Y=c@[.3,.59,.11]
            if Y>160 and ((z[q]==WH)|(z[q]==IR)).mean()>.25:v=z[q];v[(v==LID)|(v==FL)]=WH;z[q]=v
            if k in('F34','F43') and below>.7 and Y>110: # 홍조는 따로, 붙은 짙은 속눈썹은 남긴다
                L[q]=0;d=q&((dark<112)|(C_[...,0]-C_[...,1]>62)&(dark<135));ld_,nd_=nd.label(d);sz_=np.bincount(ld_.ravel());d=d&(sz_[ld_]>18);
                if d.sum()>25:L[d]=L.max()+1
                continue
            if k=='F18' and above>.5 and xb.mean()+x0>o[:,0].min()+70:z[q]=LID;continue
            if k!='F18' and not(k=='M40' and xb.mean()+x0<430) and out>.7 and c[0]>205 and c[0]-c[2]>60 and 125<c[1]<226 and Y>140:L[q]=0;continue # 누끼 찌꺼기
            if k not in NOFL and above>.8 and w>110 and h<90:z[q]=LID
        gone=(L==0)&(A_>.4)
        if gone.any(): # 버린 찌꺼기에 붙은 주황 부스러기도 함께
            gd=nd.binary_dilation(gone,iterations=3);ld=nd.binary_dilation(lid|op,iterations=4)
            for j in range(1,L.max()+1):
                q=L==j;n=q.sum()
                if not n or n>420 or k=='F18' or not (ld&q).any():continue
                c=np.median(C_[q],0)
                if (gd&q).sum()>.12*n and (~op2[q]).mean()>.6 and c[0]-c[2]>38 and c@[.3,.59,.11]>88:L[q]=0
        N,tag=split(L,z);return N,tag,z
    A=A.astype(np.float32);DL=[];A8=A.copy();lc,nc=nd.label(A>.16);sz=np.bincount(lc.ravel());sz[0]=0
    for j in range(1,nc+1): # 떨어진 가는 조각(쌍꺼풀·속눈썹)은 윤곽 하나로
        if j==sz.argmax() or not 40<sz[j]<6500 or (op2&(lc==j)).any():continue
        q=nd.binary_dilation(lc==j,iterations=2)&((lc==j)|(lc==0));yb,xb=np.nonzero(lc==j);cr=(yb<oy[xb]).mean()>.6 and np.ptp(xb)>52 and xb.mean()+x0>o[:,0].min()+.3*np.ptp(o[:,0]);tg_=LID if cr or k in NOFL else int(np.bincount(Z[lc==j]).argmax());tg_=FL if tg_ in(WH,IR) and k not in NOFL else LID if tg_ in(WH,IR) else tg_
        if not(k=='F42' and sz[j]<260 and np.ptp(xb)<26 and (yb>ly[xb]-8).mean()>.5):DL+=dense(C,(A*q).astype(np.float32),2.2,tg_,80000+j);A[q]=0
    FORCE[0]=spots(k,x0,y0,sh,C,Ak)
    lay,pr,L=trace(C,A,zone=zone);FORCE[0]=None;lay+=DL;lay.sort(key=lambda q:q['tag']);A=A8;print(' 눈',trace.err,len(lay),flush=True);return dict(lay=lay,x0=x0,y0=y0,cen=cen,op=op,ell=ell,C=C,A=A,L=L,M=M,o=o,i=i,l=l,use=use)
def gbz(z):
    s=z['G'].s;x0,x1,y0,y1=s[1].start,s[1].stop,s[0].start,s[0].stop;return np.array([[x0,y0],[x1,y0],[x1,y1],[x0,y1]],float)
ONLY=None
# 판정에서 짚인 자리: 눈 안쪽은 촘촘한 손질을 꼭 얹고(가운데 x,y, 반폭, 반높이), 떨어진 티끌은 지운다
SPOT={'M40': [(345,330,75,62,1,5),(1703,330,75,62,1,5)], 'F34': [(1612, 555, 50, 75)], 'M31': [(468, 752, 36, 48)], 'M43': [(595, 772, 95, 26), (1256, 592, 26, 24), (1475, 775, 95, 26)], 'M12': [(1480, 622, 110, 18), (1569, 802, 62, 24), (667, 762, 28, 22)], 'F41': [(1450, 795, 110, 28), (600, 795, 110, 28)], 'M25': [(1552, 836, 72, 24, 1), (1282, 530, 24, 34, 1)], 'M48': [(1362, 774, 34, 30), (510, 768, 34, 30), (682, 780, 34, 30), (1580, 720, 30, 34), (1302, 600, 34, 22), (622, 798, 40, 18)], 'F14': [(1407, 828, 60, 22), (532, 475, 20, 18), (1752, 675, 26, 32), (748, 572, 30, 44)], 'M10': [(1582, 605, 28, 60)], 'M45': [(1594, 670, 24, 34), (1300, 590, 34, 34)], 'F08': [(1410, 636, 34, 26)], 'F43': [(730, 770, 40, 40), (794, 560, 24, 24), (1256, 572, 24, 24), (1574, 845, 26, 20, 1)], 'F25': [(540, 455, 24, 20), (1104, 972, 40, 18, 1)], 'M09': [(1229, 522, 28, 28), (1304, 592, 32, 36), (748, 582, 42, 46)], 'F12': [(1434, 496, 34, 20)], 'F06': [(1327, 789, 26, 32)], 'M44': [(1190, 1078, 24, 22, 1)]}
WIPE={'F42':[(388,747,14,14,0)],'M31':[(1281,672,10,70,2)],'M43':[(1467,520,8,10,2)],'F14':[(750,490,5,6,2)]} # 끝 숫자: 0 어두운 것만 · 1 살구색만 · 2 전부
def face(k):
    BL[0]=.62;import strokes;strokes.HL[:]=[11,5] if k=='F08' else [7,3];a=rgba(k);W=right(a) if k!='U13' else None;
    for x,y,rx,ry,w_ in WIPE.get(k,[]):
        a=a.copy();yy_,xx_=np.mgrid[:a.shape[0],:a.shape[1]];q=((xx_-x)/rx)**2+((yy_-y)/ry)**2<1
        if w_==0:q&=(a[...,:3].mean(-1)<222)|(a[...,3]<200)
        if w_==1:q&=nd.binary_dilation((a[...,0]>185)&(a[...,0]-a[...,2]>55)&(a[...,3]>40),iterations=2)&(a[...,:3].mean(-1)>95)
        if w_==3:q&=(a[...,0]-a[...,2]>18)&(a[...,:3].mean(-1)>98)
        a[q,3]=0
    out={'k':k};P={};cov=np.zeros(a.shape[:2],bool);G=geo(k) if k!='U13' else None;D={}
    for s in(0,1):
        f=a if not s else a[:,::-1].copy();T=(lambda p:p) if not s else (lambda p:p@W[:,:2].T+W[:,2])
        if G and ONLY:
            r=eyemask(k,f,T,G);cov|=(r if not s else r[:,::-1])
        elif G:
            FLIP[0]=s;r=eyecrop(k,f,T,G);cl=G['e'][:2];ox,oy=r['x0']-cl[0],r['y0']-cl[1]
            for tg,nm in((FL,'fl'),(WH,'wh'),(IR,'ir'),(LID,'lid'),(EXT,'ext'),(BR,'br')):
                q=[z for z in r['lay'] if np.ceil(z['tag'])==tg]
                if nm=='br':
                    if q:D['br%d'%s]=[(q,r['x0'],r['y0'])]
                elif q:P[nm+str(s)]=data(q,ox,oy)
            # 흰자 바탕·눈동자 바탕 색
            w=r['op']&~r['ell']&(r['A']>.9)&(r['C'].mean(-1)>120);ys,xs=np.nonzero(w);st=[]
            if len(ys)>50:
                y0,y1=np.percentile(ys,[3,97]);b=np.linspace(y0,y1,6);v=[np.median(r['C'][ys[(ys>=b[t])&(ys<=b[t+1])],xs[(ys>=b[t])&(ys<=b[t+1])]],axis=0) if ((ys>=b[t])&(ys<=b[t+1])).any() else None for t in range(5)];v=[z if z is not None else next(q for q in v if q is not None) for z in v];P['wb'+str(s)]=[''.join(hx(z)[1:] for z in v),int(y0+oy),int(y1+oy)]
            ring=r['ell']&~cv2.erode(r['ell'].astype(np.uint8),np.ones((3,3)),iterations=14).astype(bool)&r['op'];q=r['C'][ring];Y=q@[.3,.59,.11];inn=r['ell']&~ring&r['op'];ys,xs=np.nonzero(inn);t=ys<np.percentile(ys,22);tc=np.median(r['C'][ys[t],xs[t]],0);P['ib'+str(s)]=hx(np.median(q[Y<=np.percentile(Y,25)],0))+hx(tc)[1:]
            m=r['M'] if not s else r['M'][:,::-1];cov|=m
    A0=a[...,3]/255;rest=A0*(~nd.binary_dilation(cov,iterations=2));n,lb,st,cc=cv2.connectedComponentsWithStats((rest>.1).astype(np.uint8));gr={}
    ac=a.copy()
    if k in('F34','F43'):
        mo_=np.zeros(lb.shape,bool)
        for j in range(1,n):
            x,y,w,h,q_=st[j]
            if abs(x+w/2-1024)<330 and y+h/2>930 and x+w>1024>x:mo_|=lb==j
        mo_=nd.binary_dilation(mo_,iterations=8)
        for s in(0,1):
            f=ac if not s else ac[:,::-1];T=(lambda p:p) if not s else (lambda p:p@W[:,:2].T+W[:,2]);l=T(G['l']);ly=np.interp(np.arange(2048),*[v[np.argsort(l[:,0])] for v in(l[:,0],l[:,1])]);yy=np.mgrid[:1536,:2048][0];Yk=f[...,:3]@np.array([.3,.59,.11]);m=(yy>ly[None]+9)&(f[...,3]>8)&(Yk>105);m&=~(mo_ if not s else mo_[:,::-1]);m[:,1000:]=0;m&=~nd.binary_dilation((Yk<105)&(f[...,3]>60),iterations=4);m=nd.binary_fill_holes(nd.binary_closing(nd.binary_opening(m,iterations=2),iterations=4)&(f[...,3]>8)&(yy>ly[None]+9))
            # 눈 밑까지 이어진 홍조: 가려진 띠는 가까운 홍조 색으로 잇는다
            lm,nm_=nd.label(m);sz=np.bincount(lm.ravel());sz[0]=0;big=sz.argmax();ty=np.nonzero(lm==big)[0].min()
            for j in range(1,nm_+1): # 눈가에서 딸려 온 조각은 버린다
                if j!=big and (sz[j]<60 or np.nonzero(lm==j)[0].mean()<ty+4):m&=lm!=j
            core=nd.binary_erosion(m,iterations=4)&(lm==big);dc,(iy,ix)=nd.distance_transform_edt(~core,return_indices=True);d=nd.distance_transform_edt(~m);xc=T(G['e'][None,:2])[0,0];ok=np.zeros(m.shape,bool);ok[:,max(0,int(xc-G['e'][2]*1.02)):int(xc+G['e'][2]*1.02)]=1
            ok&=((core&(yy<ly[None]+26)&(f[...,3]>90)).any(0))[None]
            e_=(d<48)&(yy<ly[None]+16)&(yy>ly[None]-34)&(dc>0)&ok&(yy<np.nonzero(core.any(1))[0].min()+60)&((f[iy,ix,0]-f[iy,ix,2])>32);fa=np.clip((yy-(ly[None]-32))/34,0,1);fa=fa*fa*(3-2*fa)
            f[e_]=f[iy[e_],ix[e_]];f[...,3]=np.where(e_,f[...,3]*fa,f[...,3]);m=m|e_;out_=nd.binary_dilation(m,iterations=4)&~m&(yy<ly[None]+20);f[...,3]=np.where(out_,0,f[...,3]);gr['ck%d'%s]=m if not s else m[:,::-1]
    for j in range(1,n):
        x,y,w,h,s=st[j];cx,cy=x+w/2,y+h/2;sd=int(cx>1024)
        if s<60 or(k=='M23' and x<150):continue
        if k=='U13' and cy<900:nm='ey%d'%sd
        elif y<480 and w>200 and cy<520:nm='br%d'%sd
        elif abs(cx-1024)<330 and cy>930 and not(k in('M23','M40') and h>65):nm='mo'
        elif k not in('M23','M40') and cy>780 and A0[lb==j].mean()<.93 and s>300 or(cy>860 and k in('F06','F12','F34','F43','M45','F25')):nm='ck%d'%sd
        elif s>120:nm='xt'
        else:continue
        gr[nm]=gr.get(nm,False)|(lb==j)
    for nm,m in gr.items():
        if ONLY and nm[:2] not in ONLY:continue
        s=nm[-1]=='1' and nm[:2] in('br','ck','ey');f=a if nm[:2]!='ck' else ac;f=f if not s else f[:,::-1];mm=m if not s else m[:,::-1]
        if nm[:2]!='ck':mm=nd.binary_dilation(mm,iterations=2)
        else:mm=nd.binary_dilation(mm,iterations=14 if k not in('F34','F43') else 2)
        ys,xs=np.nonzero(mm);x0,x1,y0,y1=max(0,xs.min()-30),xs.max()+31,ys.min()-30,ys.max()+31;c=f[y0:y1,x0:x1,:3].copy();A=(f[...,3]/255*mm)[y0:y1,x0:x1].astype(np.float32)
        if nm[:2]=='ck':
            lay=cheek2(c,A);cheek.err=0;print('',nm,cheek.err,len(lay),flush=True)
        else:
            if nm!='xt' and k not in('U13','M12') or nm[:2]=='ey': # 바깥에 붙은 살구색 찌꺼기
                Yc=c@np.array([.3,.59,.11],np.float32);pe=(c[...,0]>200)&(c[...,1]>158)&(c[...,0]-c[...,2]>58)&(c[...,1]-c[...,2]>24)&(Yc>135)&(A>.2);lp,_=nd.label(pe,np.ones((3,3)));hit=np.unique(lp[pe&nd.binary_dilation(A<.3,iterations=2)]);pe=np.isin(lp,hit[hit>0]);wk=(c[...,0]-c[...,2]>44)&(c[...,1]-c[...,2]>13)&(Yc>85);pe=nd.binary_dilation(pe,iterations=2,mask=wk|pe);A=np.where(pe,0,A).astype(np.float32)
            if nm[:2] in('br','xt'):
                lay=[];lb_,nb_=nd.label(A>.16);z_=np.bincount(lb_.ravel())
                for j in range(1,nb_+1):
                    if z_[j]>30:lay+=dense(c,(A*(nd.binary_dilation(lb_==j,iterations=2)&((lb_==j)|(lb_==0)))).astype(np.float32),2.2,0,j)
                trace.err=0
            else:FLIP[0]=0;FORCE[0]=spots(k,x0,y0,A.shape,c,A) if nm=='mo' else None;lay,_,_=trace(c,A,rim=nm[:2]=='br',maxw=2.7 if nm=='mo' else 3.7,passes=(18,12) if nm in('mo','xt') and mm.sum()<9000 else (12,8));FORCE[0]=None;print('',nm,trace.err,len(lay),flush=True)
        D.setdefault(nm,[]).append((lay,x0,y0))
    # 눈썹·홍조·입·덧그림의 가운데
    pos={}
    for nm in('br','ck','ey'):
        if nm+'0' not in D:continue
        b=np.concatenate([np.concatenate([np.array(q).reshape(-1,2) for bz in (z['bz'] or [gbz(z)]) for q in [bz]])+[x0,y0] for lay,x0,y0 in D[nm+'0'] for z in lay]);c=np.round((b.min(0)+b.max(0))/2);pos[nm]=c
        for s in '01':
            if nm+s in D:P[nm+s]=sum([data(lay,x0-c[0],y0-c[1]) for lay,x0,y0 in D[nm+s]],[])
    for nm in('mo','xt'):
        if nm not in D:continue
        b=np.concatenate([np.array(q).reshape(-1,2)+[x0,y0] for lay,x0,y0 in D[nm] for z in lay for q in (z['bz'] or [])]);c=np.round((b.min(0)+b.max(0))/2);c=np.array([1024,c[1]]);pos[nm]=c;P[nm]=sum([data(lay,x0-c[0],y0-c[1]) for lay,x0,y0 in D[nm]],[])
    if G is not None:pos['ey']=np.round(G['e'][:2]);P['e']=[round(float(v),1) for v in G['e'][2:]]
    out.update(s=BL[0],P=P,pos={q:[int(v) for v in c] for q,c in pos.items()});return out
if __name__=='__main__':
    import time
    ks=sys.argv[1:]
    if ks[0].startswith('only='):ONLY=ks[0][5:].split(',');ks=ks[1:]
    for k in ks:
        t=time.time();r=face(k);
        if ONLY:
            z=json.load(open('/home/claude/fp/tr/out2/%s.json'%k));z['P'].update({q:v for q,v in r['P'].items() if q[:2] in ONLY});z['pos'].update({q:v for q,v in r['pos'].items() if q in ONLY});r=z
        json.dump(r,open('/home/claude/fp/tr/out2/%s.json'%k,'w'),separators=(',',':'),ensure_ascii=False,default=float);print(k,os.path.getsize('/home/claude/fp/tr/out2/%s.json'%k),{q:len(v) for q,v in r['P'].items()},r['pos'],round(time.time()-t),flush=True)
