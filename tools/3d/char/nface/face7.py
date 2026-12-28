"""두상·귀·머리카락은 게임 원본 그대로. 얼굴 앞면의 깊이만 레퍼런스(정면+옆면)에 맞춘다"""
from hlib import *
from ear2 import *
from scipy.interpolate import RBFInterpolator as RB
from scipy.ndimage import gaussian_filter as GF
T=I0[(np.arange(len(P0))>=NB)[I0].all(1)&~EAR[I0].any(1)];h0=hmap(P0,T)
Zs=lambda px:ZC+(ZX-px)*S
# 같은 점을 정면(가운데에서 px)과 옆면(px)에서 짝지은 것: 정면 dx, 그림 y, 옆면 x
C=np.array([(26.1,214.4,621.5),(80.5,220.6,658.1),(25.9,234,626.9),(23.6,254,630.8),(29.6,262,636.),(46,284,643.1),(47,240,642.),(65,262,651.3),(75.5,264,660.6),(87.7,252.5,669.1),(69.9,282,654.6),(43,300,633.8),(72,300,654.4),(21.6,313.5,624.)])
SX=1.
RF_=rf;rf=lambda y:gf(RF_(np.asarray(y)-.024*ss(.70,.61,y)),1.)*ss(.86,.82,y)+gf(RF_(y),7)*(1-ss(.86,.82,y))
rfb0=rfb;rfb=lambda y:rfb0(np.asarray(y)-.024*ss(.70,.61,y))
def field(nose=True):
    X=[];d=[]
    for a,py,sx in C:
        x,y=a*S*SX,yh(py);d.append(Zs(sx)-h0(np.array([[x]]),np.array([[y]]))[0,0]);X.append((x,y))
    o0=lambda y:h0(np.full((1,len(y)),.045),np.array([y]))[0]
    yy=np.r_[np.linspace(.60,1.03,24)]
    for y,v in zip(yy,rfb(yy)-.004-o0(yy)):X+=[(0,y),(.02,y)];d+=[v,v]
    for y in np.linspace(.60,1.2,21):
        w=prof(P0,sk,[y])[0,0] if y<1.19 else .37
        for k in((1.0,1.06) if .62<y<1.0 else (.93,1.02)):X.append((k*w,y));d.append(0.)
    for x in np.linspace(0,.36,9):
        for y in(1.10,1.15,1.22):X.append((x,y));d.append(0.)
    X=np.array(X);d=np.array(d);s=X[:,0]>.001;R=RB(np.r_[X,X[s]*[-1,1]],np.r_[d,d[s]],kernel='thin_plate_spline',smoothing=2e-5);return R
KD=dict(dip=.009,ed=.55,sl=2.,mix=.30,nz=.0)
_h=np.linspace(.58,1.2,125);_o=h0(np.full((1,125),.045),_h[None])[0];_t=rfb(_h)-.004;_dc=gf((_t-_o)*ss(1.10,1.0,_h),3)*KD['mix'];_rf1=rf;rf=lambda y:_rf1(y)-np.interp(y,_h,gf((_t-_o)*ss(1.10,1.0,_h),3)*(1-KD['mix']))-KD.get('nz',.005)*np.exp(-((np.asarray(y)-.738)/.03)**2)
_w=np.array([prof(P0,sk,[y])[0,0] if y<1.17 else .38 for y in _h])
CH=.66        # 턱끝을 시안만큼(1) 내는 정도
NUP=.024      # 코를 이만큼 올린다(사용자가 그려 준 옆모습에서 잼). 코 모양은 그대로, 코끝에서 입까지는 곧게
_q=np.linspace(.56,1.25,400);_rf2=rf(_q);_ok=(_q>.812)|(_q<.640);_bs=gf(PC(_q[_ok],_rf2[_ok])(_q),4);_bp=np.maximum(_rf2-_bs,0)*ss(.815,.80,_q)
_new=_bs+np.interp(_q-NUP,_q,_bp);_t=_q[np.argmax(np.where((_q>.70)&(_q<.80),_new,0))];_zt=_new[np.argmin(abs(_q-_t))];_ym=.662;_zm=np.interp(_ym,_q,_rf2);_m=(_q<_t)&(_q>=_ym);_new[_m]=_zm+(_zt-_zm)*((_q[_m]-_ym)/(_t-_ym));_new[_q<_ym]=_rf2[_q<_ym]
# 사용자가 그려 준 옆모습의 윤곽선을 그대로 쓴다(그림 1px = 1/1085, 코끝 y 281)
_uy=np.array([222,232,240,250,258,265,272,281,290,300,310,320,330,340,350,360,370,380.]);_ux=np.array([146,141.5,137,130,123,115.5,109,105.3,107,111,115,119,123,127.5,134,142,152,162.])
_ty=.7560;_uh=_ty-(_uy-281)/1085;_uz=.5095-(_ux-105.3)/1085;_uz=PC(_uh[::-1],_uz[::-1])(np.clip(_q,_uh[-1],_uh[0]));_k=ss(_uh[-1]-.004,_uh[-1]+.034,_q)*ss(_uh[0]+.004,_uh[0]-.022,_q);_new=gf(_rf2_ if 0 else np.where(_q>_ty,_bs,_rf2)*(1-_k)+_uz*_k,6.5)
_new=_new-.0035*np.exp(-((_q-.690)/.034)**2);_mw=ss(.742,.715,_q);_new=_new*(1-_mw)+gf(_new,15.)*_mw;print('코끝',_new.max().round(4));rf=lambda y:np.interp(y,_q,_new)
def R(Q):
    """볼 단면은 원본 그대로. 가운데 옆선 차이를 볼까지 고르게 옮기고, 눈 자리만 얕게 누른다(위에서 본 레퍼런스 단면으로 확인)"""
    x=abs(Q[:,0]);y=Q[:,1];e=ss(1.0,KD['ed'],x/np.interp(y,_h,_w));k=ss(.82,.735,y);dz_=np.interp(y,_h,_dc)*(e*(1-k)+k*np.exp(-(x/.11)**2))-KD['dip']*(ss(.0,.10,x)+KD['sl']*np.maximum(x-.10,0))*e*ss(.68,.785,y)*ss(1.05,.90,y)
    # 볼때기: 비스듬히 뒤에서 볼 때 볼만 볼록하지 않게 볼은 누르고 눈 옆은 채운다
    return dz_-.014*np.exp(-((y-.722)/.052)**2)*ss(.11,.25,x)+.007*np.exp(-((y-.855)/.050)**2)*ss(.20,.28,x)*ss(.375,.33,x)
def face():
    x,y,z=P0.T;m=SK&(z>.05)&(y>.565);w=ss(.05,.16,z)*ss(.560,.60,y);P=P0.copy();dz=np.zeros(len(P0));dz[m]=R(P0[m][:,:2]);dz*=w
    # 옛 코를 지우고(가운데를 매끈한 높이로) 새 코를 레퍼런스 옆선대로 세운다
    q=np.linspace(.60,1.05,160);old=prof(P0,sk,q)[:,1];base=h0(np.full((1,160),.045),q[None])[0]+.003;bump=gf(np.maximum(old-base,0),1);on=np.interp(y,q,bump*ss(.88,.84,q)*ss(.66,.69,q),0,0);P[:,2]+=dz-on*np.exp(-(x/.026)**2)*ss(.2,.3,z)*w
    Pf=P.copy()
    for it in range(6):
        A=prof(P,sk,q)[:,1];dl=gf(rf(q)-A,1.);dd=np.interp(y,q,dl*ss(1.05,1.0,q),0,0);nz=ss(.700,.748,y)*ss(.840,.800,y);wd=.041+(1-nz)*.09;P[:,2]+=dd*np.exp(-(x/wd)**2)*ss(.15,.3,z)*w*SK
    a=ss(.05,.2,z)*ss(.57,.62,y)*ss(1.2,1.1,y)*(1-.9*np.exp(-(x/.05)**2-((y-.768)/.04)**2));P=taubin(P,a*.8,10)
    # 입 둘레를 둥글게 감는다: 옆에서도 웃는 입의 아랫선이 보이게(음영은 매끈한 Pf에서 빌리므로 정면에 골이 안 진다)
    ax_=abs(x);by=np.exp(-((y-.655)/.045)**2);P[:,2]+=(-.0165*ss(.0,.070,ax_)*ss(.24,.10,ax_))*by*ss(.15,.3,z)*SK
    jb=ss(.558,.575,y)*ss(.665,.625,y)*ss(.12,.17,np.hypot(x,z-ZC))*ss(.05,.2,z);P=taubin(P,jb*.7,30);P[:,:2]=P0[:,:2]
    # 옆에서 볼 때 바깥 살이 눈·홍조를 가리지 않게: 가운데서 바깥으로 갈수록 반드시 뒤로 물러난다
    from scipy.interpolate import RegularGridInterpolator as RG
    gx=np.linspace(.08,.37,59);gy=np.arange(.63,1.10,.01);X,Y=np.meshgrid(gx,gy);sl=.03*(gx[1]-gx[0]);mx=0
    for it in range(6):
        Z=h=hmap(P,T)(X,Y);M=Z.copy()
        for j in range(1,59):M[:,j]=np.minimum(M[:,j],M[:,j-1]-sl)
        dl_=GF(np.where(Z>0,M-Z,0),(1.2,.8),mode='nearest');mx=np.maximum(-(M-Z)[Z>0],0).max()
        f_=RG((gy,gx),dl_,bounds_error=False,fill_value=0);v=f_(np.c_[P[:,1],abs(P[:,0])]);P[:,2]+=v*w*SK;Pf[:,2]+=v*w*SK
    # 옮긴 양을 고르게 편다(볼 모서리의 각을 없앤다). 코 둘레는 뺀다
    W,iv,fi,ok=lap();ks=ss(.10,.17,abs(x))[fi]*ok
    for Q_ in(P,Pf):
        d_=(Q_-P0)[:,2][fi].copy()
        for _ in range(14):d_+=ks*.7*(W@d_-d_)
        Q_[MAIN,2]=(P0[:,2]+d_[iv])[MAIN]
    # 턱끝: 시안처럼 입 밑에서 턱끝까지 앞으로 나왔다가 턱 밑은 평평하게 꺾인다(앞뒤만 옮긴다)
    cq=np.linspace(.572,.74,85);cA=gf(prof(P,sk,cq)[:,1],1.5);cy=np.array([.569,.576,.587,.597,.608,.618,.629,.639,.650,.660,.671,.681,.692,.702]);cz=np.array([.325,.366,.398,.422,.433,.440,.447,.454,.461,.467,.473,.4775,.4815,.4855])
    ct=PC(cy,cz)(np.clip(cq,.569,.702));cd=np.maximum(ct-cA,0)*CH*ss(.705,.655,cq);cd=gf(cd,2.);fr_=np.interp(y,cq,cd,right=0);un=ss(.150,.300,z)*ss(.545,.566,y);fr_=np.where(y<.572,cd[0],fr_)*np.where(y<.60,un*(1-ss(.572,.60,y))+ss(.572,.60,y),1)
    # 가운데만 당기지 않고 턱 단면을 통째로 키운다: 옆으로 갈수록 원래 단면의 둥근 모양대로 줄어든다
    zc_=np.interp(y,cq,cA);zc_=np.where(y<.572,cA[0],zc_);sh=np.clip((P[:,2]-.10)/np.maximum(zc_-.10,.05),0,1.05);sh=np.where(y<.60,sh*ss(.572,.60,y)+(1-ss(.572,.60,y))*np.sqrt(np.clip(1-(abs(x)/.20)**2,0,1)),sh);cm=fr_*sh**1.05*(z>.12)*MAIN;cm=cm+.0135*np.exp(-((y-.611)/.024)**2)*ss(.02,.10,abs(x))*ss(.225,.140,abs(x))*(z>.12)*MAIN;   # 볼 아래와 턱끝 사이 꺼진 데 채움
    print('턱끝 앞으로 최대',cm.max().round(3))
    for Q_ in(P,Pf):Q_[:,2]+=cm
    tw=ss(.56,.575,y)*ss(.72,.65,y)*ss(.12,.22,z)*MAIN;P=taubin(P,tw*.8,70);Pf=relax(taubin(Pf,tw*.8,70),tw*.6,25);P[:,:2]=P0[:,:2];Pf[:,:2]=P0[:,:2]
    # 좌우를 똑같이: 옮긴 양을 반대쪽 같은 자리와 평균낸다
    from scipy.interpolate import LinearNDInterpolator as LN
    fm=np.where(MAIN&(P0[:,2]>0))[0];_,ui=np.unique(np.round(P0[fm][:,:2]*4e4).astype(int),axis=0,return_index=True);fu=fm[ui]
    for Q_ in(P,Pf):
        dd_=(Q_-P0)[:,2];L_=LN(P0[fu][:,:2],dd_[fu]);o_=L_(P0[fm][:,:2]*[-1,1]);o_=np.where(np.isnan(o_),dd_[fm],o_);Q_[fm,2]=P0[fm,2]+(dd_[fm]+o_)/2
    P[:,:2]=P0[:,:2]                                   # 정면 윤곽은 원본과 완전히 같다
    print('가림 여유(남은 되튐 px)',round(mx/S,2))
    return P,Pf
def make3():
    P,Pf=face();N0=f32(D['body']['normal'][1]).reshape(-1,3);f=(ss(.05,.2,P0[:,2])*ss(.562,.590,P0[:,1])*ss(1.22,1.1,P0[:,1])*SK)[:,None]
    sg=np.sign((normals(P0,T,2)[SK]*N0[SK]).sum());A=normals(relax(Pf,.7*f[:,0],40),T,18)*sg;B=normals(P,T,2)*sg
    k=np.exp(-(P[:,0]/.035)**2-((P[:,1]-.768)/.035)**2)[:,None]*.12;Nn=A*(1-k)+B*k;N=N0*(1-f)+Nn*f;N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;N=np.where(f>0,N,N0)
    setHead(P,I0[(np.arange(len(P))>=NB)[I0].all(1)&~EAR[I0].any(1)]);EV,EF,EN,EU,nf=ear2();m2=np.array([-1,1,1]);n0=len(P);ne=len(EV);e0=np.where(EAR)[0][0];si=f32(D['body']['skinIndex'][1]).reshape(-1,4);sw=f32(D['body']['skinWeight'][1]).reshape(-1,4)
    from scipy.spatial import cKDTree
    hm=np.where(SK&(abs(P[:,0])>.2)&(P[:,0]>0))[0];dd,jj=cKDTree(P[hm]).query(EV,k=8);wq=1/(dd+2e-3);HN=(N[hm][jj]*wq[...,None]).sum(1);HN/=np.linalg.norm(HN,axis=1)[:,None];tt=ET(EU[:,0],EU[:,1]);kb=(1-ss(.04,.40,tt))[:,None];kb[nf:]=0;EN=EN*(1-kb)+HN*kb;EN/=np.linalg.norm(EN,axis=1)[:,None];kh=1-ss(.0,HB+.018*ss(420,520,EU[:,1])*ss(300,380,EU[:,0]),EV[:,0]-HR(EV[:,1],EV[:,2]));kh[nf:]=1-ss(.004,.045,(EV[:,0]-HR(EV[:,1],EV[:,2]))[nf:])*HK;kh[:nf]=np.maximum(kh[:nf],((1-ss(.004,.045,EV[:,0]-HR(EV[:,1],EV[:,2]))*.5)*ss(440,540,EU[:,1])*ss(330,400,EU[:,0]))[:nf]);kh=np.maximum(kh,RK*ss(.15,.75,HN[:,2]-EN[:,2]));kh=kh[:,None];EN=EN*(1-kh)+HN*kh;EN/=np.linalg.norm(EN,axis=1)[:,None]  # 살에 닿는 자리는 귀 앞뒤 모두 머리와 같은 음영으로
    keep=I0[~EAR[I0].any(1)];I=np.r_[keep,EF+n0,EF[:,::-1]+n0+ne];o={'body':dict(position=np.r_[P,EV,EV*m2],normal=np.r_[N,EN,EN*m2],skinIndex=np.r_[si,np.tile(si[e0],(2*ne,1))],skinWeight=np.r_[sw,np.tile(sw[e0],(2*ne,1))],i=I)}
    Q,NQ,uv,F=plate(P,T);ff=EF[(EF<nf).all(1)];q0=len(Q);EQ=EV[:nf]+EN[:nf]*.0012;u_=euv(EU[:nf])
    o['face']=dict(position=np.r_[Q,EQ,EQ*m2],normal=np.r_[NQ,EN[:nf],EN[:nf]*m2],uv=np.r_[uv,u_,u_],i=np.r_[F,ff+q0,ff[:,::-1]+q0+nf])
    for h in('h2','h3','h4','h5','h6','h7'):o[h]=tuck2(f32(D[h]['p']).reshape(-1,3))
    return o,P
import art3
BRN=(.80,.86,.68)
def TX(cal=None,**k):return paint(art3.tex(cal=cal,**k))
DN=(.016,.025);HB=.016;HK=.36;RK=.62
def oldface(o):
    """얼굴 판의 그림 좌표를 게임 원본 얼굴 그림 것으로(위치를 그대로 옮긴다). 귀 덧그림은 뺀다"""
    from scipy.interpolate import griddata
    p=f32(D['face']['position'][1]).reshape(-1,3);u=f32(D['face']['uv'][1]).reshape(-1,2);q=o['face'];n=131*97;P_=q['position'][:n].copy();s0=P_[:,:2]
    A=np.c_[p[:,:2],np.ones(len(p))];c=np.linalg.lstsq(A,u,rcond=None)[0];r=u-A@c;g=griddata(p[:,:2],r,s0,'linear');nn_=griddata(p[:,:2],r,s0,'nearest');g=np.where(np.isnan(g),nn_,g);g=GF(g.reshape(97,131,2),(2,2,0)).reshape(-1,2);uv=np.c_[s0,np.ones(n)]@c+g;U_=uv.reshape(97,131,2);U_[...,0]=.5+(U_[...,0]-U_[:,::-1,0])/2+.0064;U_[...,1]=(U_[...,1]+U_[:,::-1,1])/2;gy_=np.linspace(.59,1.07,97);sy_=DN[0]+(DN[1]-DN[0])*ss(.765,.705,gy_);yy_=gy_+sy_
    for j in range(131):
        for c_ in(0,1):
            q_=U_[:,j,c_].copy();U_[:,j,c_]=np.interp(yy_,gy_,q_)+np.maximum(yy_-1.07,0)*(q_[-1]-q_[-9])/(gy_[-1]-gy_[-9])
    uv=U_.reshape(-1,2)   # 눈은 DN[0], 입은 DN[1]만큼 아래로 # 게임 얼굴 그림이 오른쪽으로 .0064 치우쳐 있어 가운데로
    F=q['i'][(q['i']<n).all(1)];N_=f32(D['face']['normal'][1]).reshape(-1,3);M_=griddata(p[:,:2],N_,s0,'nearest');M_=GF(M_.reshape(97,131,3),(2,2,0)).reshape(-1,3);gy_=np.linspace(.59,1.07,97);sy_=DN[0]+(DN[1]-DN[0])*ss(.765,.705,gy_);M_=M_.reshape(97,131,3);M_=np.stack([np.stack([np.interp(gy_+sy_,gy_,M_[:,j,c_]) for j in range(131)],1) for c_ in range(3)],-1).reshape(-1,3);M_/=np.linalg.norm(M_,axis=1)[:,None]
    o['face']=dict(position=P_,normal=M_,uv=np.clip(uv,.001,.999),i=F);return o
if __name__=='__main__':
    for n,k in(('texF',{}),('texF0',dict(mo=0)),('texB',dict(brow=BRN)),('texB0',dict(brow=BRN,mo=0))):cv2.imwrite(n+'.png',TX(**k))
    o,P=make3();json.dump(pack(o),open('f6.json','w'));json.dump(pack(oldface(o)),open('f7.json','w'));print('삼각형',len(o['body']['i']),len(o['face']['i']))
