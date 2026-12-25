# 입·특수 눈: 색을 몇 단계로 묶어 겹쳐 그리는 곡선으로
from ext import *
from scipy.cluster.vq import kmeans2
def flat(a,m,k,ox,oy,seed=3,ts=60):
    px=a[m][:,:3];np.random.seed(seed);C,l=kmeans2(px,k,minit='++',seed=seed);L=np.full(m.shape,-1);L[m]=l;n=np.bincount(l,minlength=k);C=np.array([np.median(px[l==i],0) if n[i] else C[i] for i in range(k)])
    order=sorted([i for i in range(k) if n[i]>60],key=lambda i:C[i]@[.3,.59,.11]);base=order[0]
    o=[[hx(C[base]),trace(m,ox,oy,ts=ts)]]
    for i in order[1:]:
        q=nd.binary_opening(nd.median_filter((L==i).astype(np.uint8),5)>0,iterations=1);q=nd.binary_dilation(q,iterations=1)&m;d=trace(q,ox,oy,ts=ts)
        if d:o.append([hx(C[i]),d])
    return o
M={};N={'M09':2,'M10':3,'M12':3,'M25':3,'M31':4,'M40':1,'M43':1,'M44':1,'M45':1,'M48':1,'F06':4,'F07':1,'F08':1,'F12':4,'F14':1,'F18':3,'F25':4,'F33':1,'F41':1,'F42':1,'F43':1,'U13':1,'M04':1,'F02':1,'F04':1,'F05':3,'F10':1,'F11':4,'F17':1,'F28':4,'F29':1,'F35':3,'F36':4,'U01':1,'U02':1,'U04':1,'U06':3,'U07':3,'U08':4,'U10':4,'U12':1,'U16':2,'U18':1,'U22':4,'U23':1,'U20':3}
for k,c in N.items():
    a=load(k)[930:1420,640:1410];A=a[...,3]>120;lab,n=nd.label(nd.binary_closing(A,iterations=4));m=np.zeros_like(A)
    for i in range(1,n+1):
        ys,xs=np.nonzero((lab==i)&A)
        if len(ys)<120:continue
        med=np.median(a[(lab==i)&A],0);cx=xs.mean()+640-1024;cy=ys.mean()+930
        if abs(cx)<170 and cy>945 and np.ptp(xs)<640 and not(k in('M40','M23') and abs(cx)>110) and not(k=='M43' and cy>1165):m|=(lab==i)&A
    if not m.any():print('빈 입',k);continue
    if c==1:
        px=a[m];M[k]=[[hx(np.percentile(px,35,0)),trace(m,640-1024,930-1131)]]
    else:M[k]=flat(a,m,c+1,640-1024,930-1131)
B={}
for name,k,c in(('활짝','F28',1),('감음','U23',1),('졸음','U08',1),('꺅','U02',1),('하트','U10',3),('뱅글','U04',1),('점눈','U13',1),('놀람','U06',2),('윙크','F02',1),('흰눈','U20',2)):
    left=k!='F02';ox,oy=548-370,742-330;a=load(k)
    if not left:a=a[:,::-1]
    a=a[oy:oy+560,ox:ox+720];A=a[...,3]>120;lab,n=nd.label(A);m=np.zeros_like(A)
    for i in range(1,n+1):
        ys,xs=np.nonzero(lab==i)
        if len(ys)<200:continue
        med=np.median(a[lab==i],0);cy=ys.mean()+oy-742;cx=xs.mean()+ox-548
        if cy<-178 or med[0]>205 and 95<med[1]<205 and name!='하트' or cy>150:continue
        if name=='하트' and not(med[0]>200 and cy<60 and len(ys)>8000):continue
        m|=lab==i
    if c==1:
        m&=lum(a)<150;m=nd.binary_opening(m,iterations=1);l_,n_=nd.label(m);z_=np.bincount(l_.ravel());m=np.isin(l_,[i for i in range(1,n_+1) if z_[i]>900 and not(name=='꺅' and nd.center_of_mass(l_==i)[0]+oy-742>45)])
        B[name]=[[hx(np.median(a[m],0)),trace(m,ox-548,oy-742),1]]
    else:B[name]=flat(a,m,c+1,ox-548,oy-742)
    print(name,m.sum(),[q[0] for q in B[name]])
F={k:dict(e=k,b=k,m=k) for k in G}
for k,c in dict(M45='동그랑',F06='점점',F07='동그랑',F12='빗금',F25='빗금',F34='빗금',F41='빗금',F43='빗금').items():F[k]['c']=c
F['M40']['x']='주름'
M['F34']=M['F25'];M['M23']=M['M44']
json.dump(dict(mouths=M,gag=B,faces=F),open('parts.json','w'),ensure_ascii=False)
print({k:len(json.dumps(v)) for k,v in M.items()})
