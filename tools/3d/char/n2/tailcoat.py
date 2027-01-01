"""연미복(2027-01-01 사용자: 턱시도는 뒤가 갈라지는 것으로, 뒷자락은 덧대지 않고 윗옷과 한 장으로). 블레이저 몸판의 밑단을 앞은 허리까지 올리고 뒤는 무릎 뒤까지 내린 뒤, 등 가운데를 허리부터 가른다. 안감·밑단 접음까지 그대로 이어진다. 흰 조끼를 받친다.
   결과: n1game.json outer['연미복'], one['연미복']. 실행: python3 tailcoat.py (jacket.py 블레이저 뒤)"""
import sys;sys.argv=sys.argv[:1]
import cape as CP
from onep import *
from cape import star
from scipy.ndimage import gaussian_filter as GF,gaussian_filter1d as G1
from beads import cov,outer
ARM=CP.ARM;J=json.load(open(GJ));PT=lambda s,t='<i2':U(s,t)
YB,YS=.1500,.3600   # 자락 끝, 트임이 시작하는 높이
def HEM(a):
    """방향(앞 0 → 등 π)마다 밑단 높이: 앞은 허리, 옆구리를 지나 둥글게 깎여 내려가 등에서 자락 끝"""
    a=np.abs(a);return np.interp(a,[0,.25,.55,1.0,1.45],[.3700,.3725,.3740,.3680,.3640])*(1-sm(1.50,2.52,a))+YB*sm(1.50,2.52,a)+.0060*sm(2.98,3.14,a)
def body():
    q=json.loads(json.dumps(J['outer']['블레이저']));P=PT(q['p']).reshape(-1,3)/16384.;I=PT(q['i'],'<u2').reshape(-1,3);W=PT(q['w'],'<u2').reshape(-1,4)/65535.;Jn=PT(q['j'],'u1').reshape(-1,4);aw=(W*np.isin(Jn,ARM)).sum(1)
    arm=(aw>.40)&(np.abs(P[:,0])>.10);a=np.arctan2(P[:,0],P[:,2]-ZC);r=np.hypot(P[:,0],P[:,2]-ZC);tb=~arm&(P[:,1]<.47)
    # 겉면 반지름표: 방향 × 높이
    ab=np.linspace(-np.pi,np.pi,73);yb=np.linspace(.30,.48,37);ja=PT(q['ja']).reshape(-1,4)/16384.;jb=PT(q['jb']).reshape(-1,4)/16384.;ou=~arm&(jb[:,3]<.5);tr=cKDTree(np.c_[a[ou]*.10,P[ou,1]]);R=np.zeros((73,37))
    for i,x in enumerate(ab):
        for k,y in enumerate(yb):d,j=tr.query([x*.10,y],6);w=1/(d+.003)**2;R[i,k]=(r[ou][j]*w).sum()/w.sum()
    R=np.minimum(R,R[::-1]);R=GF(R,(1.2,1.5),mode=('wrap','nearest'));from scipy.interpolate import RegularGridInterpolator as RG;f=RG((ab,yb),R,bounds_error=False,fill_value=None)
    # 자락의 겉면: 허리(.40)에서 바지를 스치지 않는 곧은 선
    SL=PT(J['n2']['pants']['slacks']['p']).reshape(-1,3)/16384.;sa,sr=np.arctan2(SL[:,0],SL[:,2]-ZC),np.hypot(SL[:,0],SL[:,2]-ZC);ln=[]
    for x in ab:
        r0=f([[x,.400]])[0];g=[.016*max(0,-np.cos(x))**2]
        for yy in np.linspace(.37,.17,21):
            k=(np.abs(np.arctan2(np.sin(sa-x),np.cos(sa-x)))<.12)&(np.abs(SL[:,1]-yy)<.010)
            if k.any():g.append((sr[k].max()+.0085-r0)/(.400-yy)*.244)
        ln.append((r0,max(g)))
    ln=np.array(ln);ln=np.minimum(ln,ln[::-1]);print('자락 선',ln[::6].round(3).tolist());ln=G1(ln,1.4,axis=0,mode='wrap');line=lambda a_,y_:np.interp(a_,ab,ln[:,0])+np.interp(a_,ab,ln[:,1])*(.400-y_)/.244
    def RN(a_,y_):
        w=sm(1.45,2.0,np.abs(a_))*sm(.405,.370,y_);return f(np.c_[a_,np.clip(y_,.302,.48)])*(1-w)+line(a_,y_)*w
    Y0,y0=.455,.302;h=HEM(a);y=P[:,1];k=np.clip((Y0-y)/(Y0-y0),0,1);m=tb&(y<Y0);yn=np.where(m,Y0-(Y0-h)*k,y);P2=P.copy();P2[m,1]=yn[m];dr=RN(a[m],yn[m])-f(np.c_[a[m],np.clip(y[m],.302,.48)]);s=(r[m]+dr)/r[m];P2[m,0]*=s;P2[m,2]=ZC+(P2[m,2]-ZC)*s
    # 무게: 윗부분은 그 높이의 블레이저, 자락은 아래로 갈수록 장삼 등판
    PJ,NJ,WJ=outer('장삼');b=(WJ[:,ARM].sum(1)<.25)&(PJ[:,2]<ZC+.03);PJ,WJ=PJ[b],WJ[b].copy();WJ[:,ARM]=0;WJ/=WJ.sum(1)[:,None];TJ=cKDTree(PJ)
    t=cKDTree(P[ou]);D=np.zeros((len(P),27));np.add.at(D,(np.arange(len(P))[:,None],Jn),W);ix=np.nonzero(m)[0];qq=P2[ix].copy();qq[:,1]=np.maximum(qq[:,1],.366);d,j=t.query(qq,6);w=1/(d+.004)**2;w/=w.sum(1)[:,None];wb=(D[ou][j]*w[...,None]).sum(1)
    qq=P2[ix].copy();qq[:,1]=np.maximum(qq[:,1],.105);d,j=TJ.query(qq,24);w=1/(d+.014)**2;w/=w.sum(1)[:,None];wa=(WJ[j]*w[...,None]).sum(1);k=(sm(.16,.62,(.400-P2[ix,1])/.244)*sm(1.4,1.9,np.abs(a[ix])))[:,None];D[ix]=wa*k+wb*(1-k)
    # 덮개 주머니는 뺀다
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    n=len(P);e=np.vstack([I[:,[0,1]],I[:,[1,2]]]);_,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);cnt=np.bincount(l);fl=(cnt[l]>20)&(np.abs(ja[:,1]*10-2)<.2);print('주머니',fl.sum());I=I[~fl[I].any(1)]
    N=PT(q['n'],'i1').reshape(-1,3)/127.;OQ=P.copy();A4=dict(ja=ja.copy(),jb=jb.copy());G_=PT(q['g'],'u1').copy();n0=len(P)
    # 등 가운데 트임: 가운데 줄 점을 둘로 나눠 벌리고, 겉과 안감 사이를 막는다
    c=m&(np.abs(P[:,0])<2e-4)&(P2[:,2]<ZC)&(P2[:,1]<YS);ci=np.nonzero(c)[0];new=np.full(n0,-1);new[ci]=n0+np.arange(len(ci));lf=(P2[I][:,:,0].mean(1)<0)&c[I].any(1);I=I.copy();I[lf]=np.where(new[I[lf]]>=0,new[I[lf]],I[lf])
    cat=lambda M:np.concatenate([M,M[ci]]);P2,OQ,D,N,G_=map(cat,(P2,OQ,D,N,G_));A4={k:cat(v) for k,v in A4.items()};m=cat(m);side=np.sign(P2[:,0]);side[ci]=1;side[n0:]=-1;tt=np.clip((.3520-P2[:,1])/(.3520-YB),0,1);bk=m&(P2[:,2]<ZC)&(P2[:,1]<YS);P2[bk,0]+=(side*(.0005*(tt>0)+.0150*tt**1.25)*np.exp(-np.abs(P2[:,0])/.045))[bk]
    lin=A4['jb'][ci,3]>.5;yo=P[ci,1];edge=yo<.3030;oc=ci[~lin&~edge];lc=ci[lin];oc=oc[np.argsort(-P[oc,1])];lc=lc[np.argsort(-P[lc,1])];K=min(len(oc),len(lc));hz=ci[edge];hz=hz[np.argsort(P[hz,2])];ex=oc[:-K];prof=[(x,-x-1) for x in ex]+list(zip(oc[-K:],lc[-K:]))+[(hz[0],hz[1])];print('트임 마디',len(prof),[round(float(P2[a_,1]),3) for a_,_ in prof][:3])
    for sd in(1,-1):
        mp=(lambda v:v) if sd>0 else (lambda v:new[v]);b0=len(P2);v_=np.array([mp(x if x>=0 else -x-1) for pr in prof for x in pr]);in_=np.array([x<0 for pr in prof for x in pr]);P2,OQ,D,G_=[np.concatenate([M,M[v_]]) for M in(P2,OQ,D,G_)];A4={k:np.concatenate([M,M[v_]]) for k,M in A4.items()};A4['jb'][b0:,3]=0;P2[b0:][in_]+=[0,0,.0050];N=np.concatenate([N,np.tile([-sd*1.,0,0],(len(v_),1))]);m=np.concatenate([m,np.zeros(len(v_),bool)])
        for i_ in range(len(prof)-1):
            a_,b_,c_,d_=b0+2*i_,b0+2*i_+1,b0+2*i_+3,b0+2*i_+2;T_=np.array([[a_,b_,c_],[a_,c_,d_]]);nn=np.cross(P2[b_]-P2[a_],P2[c_]-P2[a_]);I=np.vstack([I,T_ if nn[0]*-sd>0 else T_[:,::-1]])
    # 법선: 늘어난 자리는 다시 잰다
    fn=np.cross(P2[I[:,1]]-P2[I[:,0]],P2[I[:,2]]-P2[I[:,0]]);V_=np.zeros_like(P2)
    for c_ in range(3):np.add.at(V_,I[:,c_],fn)
    V_=un(V_);sg_=np.sign((V_*N).sum(1));N=np.where(m[:,None],V_*np.where(sg_==0,1,sg_)[:,None],N);o=np.argsort(-D,1)[:,:4];V=np.take_along_axis(D,o,1);V/=V.sum(1)[:,None]
    q.update(n=b64(np.round(N.ravel()*127),'i1'),g=b64(G_,'u1'),oq=b64(np.round(OQ.ravel()*16384),'<i2'),**{k:b64(np.round(v.ravel()*16384),'<i2') for k,v in A4.items()});ou=np.r_[ou,np.zeros(len(P2)-n0,bool)];arm=np.r_[arm,np.zeros(len(P2)-n0,bool)]
    q.update(p=b64(np.round(P2.ravel()*16384),'<i2'),i=b64(I.ravel(),'<u2'),j=b64(o.ravel(),'u1'),w=b64(np.round(V.ravel()*65535),'<u2'))
    # 단추: 소매 단추 넷은 그대로, 앞 단추는 여섯 알로
    s=q['snap'];K={k:PT(s[k],t).reshape(-1,c) for k,t,c in(('p','<i2',3),('n','i1',3),('j','u1',4),('w','u1',4),('g','u1',1),('k','u1',1))};si=PT(s['i'],'<u2').reshape(-1,3);b0=si[(si<70).all(1)];cf=si[(si>=140).all(1)]-140;O={k:[v[140:420]] for k,v in K.items()};F=[cf];c0=K['p'][:70].mean(0)/16384.;ot=cKDTree(P2[ou][:,:2]);Pu=P2[ou];fr=Pu[:,2]>ZC+.02;ot=cKDTree(Pu[fr][:,:2]);Df=D[ou][fr]
    for sx in(1,-1):
        for x,y in((.0700,.4560),(.0640,.4280),(.0580,.4000)):
            d,j=ot.query([sx*x,y],10);z=np.sort(Pu[fr][j][:,2])[-5:].mean();p=K['p'][:70]/16384.-c0;p[:,0]*=1;p=p*[1,1,1]+[sx*x,y,z+.0010];wv=Df[j].mean(0);oj=np.argsort(-wv)[:4];wv=wv[oj]/wv[oj].sum();F.append(b0+sum(len(v) for v in O['p']))
            O['p'].append(np.round(p*16384));O['n'].append(K['n'][:70]);O['j'].append(np.tile(oj,(70,1)));O['w'].append(np.tile(np.round(wv*255),(70,1)));O['g'].append(K['g'][:70]);O['k'].append(K['k'][:70])
    q['snap']={**{k:b64(np.vstack(O[k]).ravel(),t) for k,t in(('p','<i2'),('n','i1'),('j','u1'),('w','u1'),('g','u1'),('k','u1'))},'i':b64(np.vstack(F).ravel(),'<u2')}
    # 가리는 자리: 새 밑단보다 위만
    PS={'body':J['n2']['body'],**{k:J['n2']['tops'][k] for k in J['n2']['tops']},**{'니트_'+k:v for k,v in J['n2'].get('knit',{}).items()},**{k+'/'+a_:v for k,qq in J['shirt2'].items() for a_,v in qq.items()}}
    for k,v in list(q['hide'].items()):
        if k not in PS:print('없음',k);continue
        pp=PT(PS[k]['p']).reshape(-1,3)/16384.;h_=np.unpackbits(np.frombuffer(base64.b64decode(v),np.uint8),bitorder='little')[:len(pp)].astype(bool);aa=np.arctan2(pp[:,0],pp[:,2]-ZC);isarm=np.abs(pp[:,0])>.135;h_&=isarm|(pp[:,1]>np.maximum(HEM(aa),.3640)+.026);q['hide'][k]=base64.b64encode(np.packbits(h_.astype('u1'),bitorder='little').tobytes()).decode()
    return q,P2[ou],D[ou],P2[~arm]
class FT:
    def __init__(s,P):s.P=P;s.ga=lambda x:0.
O_=lambda b,P:out(b,FT(P))
def vest(PA):
    """흰 조끼: 깊은 V, 숄 깃, 단추 셋, 거의 곧은 밑단에 가운데만 얕은 홈(뾰족한 두 끝은 이빨처럼 보였다 — 사용자). 옆은 연미복 속으로 들어간다"""
    T=exact(mk('긴팔티'));R={};of=lambda x,y:.0095-.0050*float(sm(.060,.105,abs(x)))+.0030*float(sm(.400,.372,y));yV=.4700;xi=lambda y:float(np.interp(y,[yV,.49,.53,.580],[0,.0150,.0370,.0590]))
    fr=PA[PA[:,2]>ZC];tf=cKDTree(fr[:,:2])
    def ins(G,N,e=.0052):
        """연미복 앞판에 덮이는 자리는 안감보다 안쪽으로"""
        D=np.zeros(G.shape[:2])
        for i in np.ndindex(D.shape):
            j=tf.query_ball_point(G[i][:2],.0062)
            if len(j)>1:D[i]=max(0,(G[i][2]+e-fr[j,2].min()))
        D=np.maximum(D,GF(D,1.2,mode='nearest'))*sm(.026,.036,np.abs(G[...,0]))*sm(.3660,.3760,G[...,1]);return G-N*D[...,None]
    L=[];B=[]
    for s in(-1,1):
        nv,nu=44,31;ys=np.linspace(.5860,0,nv);G=[];N=[]
        for i in range(nv):
            a,b=[],[]
            for k in range(nu):
                u=k/(nu-1);x_=.1180*u;yb=.3555+.0045*float(1-sm(0,.0095,x_))+.0165*float(sm(.050,.118,x_));y=.5860+(yb-.5860)*i/(nv-1);x0=xi(y)-(.0050 if s>0 else .0035)*float(sm(yV+.006,yV-.004,y));x=x0+(.1180-x0)*u;q,m=T.at(s*x,y) if abs(x)>1e-4 else T.at(s*1e-4,y);m=un(m);a.append(q+m*of(x,y));b.append(m)
            G.append(a);N.append(b)
        G,N=np.array(G),np.array(N)
        for _ in range(3):G[1:-1]=(G[:-2]+2*G[1:-1]+G[2:])/4;N[1:-1]=(N[:-2]+2*N[1:-1]+N[2:])/4
        N=un(N);G=G+N*(.0012 if s>0 else 0);G=ins(G,N);q_=sheet(G,N,[T.wt(x) for x in G.reshape(-1,3)],.0040);k_=np.array(q_[3]).reshape(nv,nu);k_[-4]*=.90;L.append((q_[0],q_[1],q_[2],k_.ravel().tolist()))
        e=G[:int(nv*.60),0]+N[:int(nv*.60),0]*0;j=e[:,1]>yV-.012;X=e[j]+np.array([s*.0085,0,0]);Tg=cKDTree(G.reshape(-1,3));Gf,Nf=G.reshape(-1,3),N.reshape(-1,3);B.append(ribbon(T,X,.0080,lambda q:max(.0010,float(((Gf[Tg.query(q+np.array([0,0,.006]))[1]]-q)*Nf[Tg.query(q+np.array([0,0,.006]))[1]]).sum()))+.0026,.0030))
    R['조끼']=O_(join(L),T.P);R['조끼깃']=O_(join(B),T.P);S_=[]
    for y in(.4480,.4200,.3920):
        q,n=T.at(.0008,y);n=un(n*[0,1,1]);S_.append(solid(T,disc(q*[0,1,1]+n*(of(0,y)+.0040),n,[(.0060,-.0030),(.0064,.0006),(.0054,.0024),(.0026,.0030)],16),[.7,1,1,1],T.wt(q)))
    R['조끼단추']=O_(join(S_),T.P);return R
def backbuttons(Pj,Dj):
    L=[];bk=Pj[:,2]<ZC;t=cKDTree(Pj[bk][:,:2])
    for s in(1,-1):
        d,j=t.query([s*.0330,.3900],10);z=np.sort(Pj[bk][j][:,2])[:5].mean();n=un(np.array([s*.15,0,-1.]));w=Dj[bk][j].mean(0);L.append(solid(None,disc(np.array([s*.0330,.3900,z])+n*.0012,n,[(.0070,-.0030),(.0076,.0006),(.0064,.0026),(.0030,.0034)],16),[.7,1,1,1],w))
    return O_(join(L),Pj)
if __name__=='__main__':
    q,Pj,Dj,PA=body();O=dict(뒷단추=backbuttons(Pj,Dj),**vest(PA));J=json.load(open(GJ));J['outer']['연미복']=q;J['one']['연미복']=O;json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
