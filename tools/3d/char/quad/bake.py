import pickle,json,base64,sys,numpy as np
import body2 as b2,cloth2 as c2
from v2 import warp
from body2 import ss,NFAN,HC
import prev
PACK='/home/claude/float/tools/3d/char/pack.json'
pk=json.load(open(PACK));B=pickle.load(open('B.pkl','rb'));C=pickle.load(open('C.pkl','rb'));enc=lambda a,t:base64.b64encode(np.ascontiguousarray(np.asarray(a).astype(t)).tobytes()).decode()
p16=lambda a:enc(np.round(np.asarray(a)*16384),'<i2')
def jw(A):
    J,W=b2.pack4(A);w=np.round(W*255).astype(int);w[:,0]+=255-w.sum(1);return enc(J,'u1'),enc(w,'u1')
# ---- 뼈
B0=[b for b in pk['bones'] if b['n'][:3] not in('pit','del')]
for b in B0:
    for s,k in(('.L',1),('.R',-1)):
        if b['n'][-2:]==s and b['n'][:-2] in b2.BONES:v=b2.BONES[b['n'][:-2]];b['o']=[round(float(v[0]*k),5),round(float(v[1]),5),round(float(v[2]),5)]
B0+=[dict(n='pit.L',p=2,o=[.166,.350,.0905]),dict(n='pit.R',p=2,o=[-.166,.350,.0905]),dict(n='del.L',p=2,o=[.185,.445,.0905]),dict(n='del.R',p=2,o=[-.185,.445,.0905])];pk['bones']=B0
# ---- 몸 + 머리
X,Q,A,mir=b2.mirror(B['X'],B['Q'],B['A'],B['S']);q1=json.load(open('/tmp/q1.json'));PH=np.array(q1['V']);FH=np.array(q1['Q']);nb0=q1['nb'];h=PH[nb0:];fh=FH[(FH>=nb0).all(1)]-nb0+len(X)
V=np.concatenate([X,warp(h)]);QA=np.concatenate([Q,fh]);AH=np.zeros((len(h),27));AH[:,4]=1;j,w=jw(np.concatenate([A,AH]))
n=len(B['X']);rc=np.zeros(n,int)
for k,r in enumerate(B['rows']):rc[r]=1+k if k<len(B['L']) else 100
rc[B['HND']]=100;rcf=np.zeros(len(X),int);rcf[:n]=rc;rcf[mir]=rc
code=[];hide={k:[] for k in('반팔티','긴팔티','민소매','셔츠')};I0,I1,J0=c2.I0,c2.I1,c2.J0
for t in B['QT']:
    c=1 if t[0]=='t' and t[1]>=3 else 2 if t[0] in'ah' else 0;code.append(c)
    for k in hide:
        K=C[k]['K'];v=False
        if t[0]=='t' and t[1]>=3:v=t[1]<C[k]['JN']-1 and not(K==0 and I0-1<=t[2]<=I1 and J0-1<=t[1]<=J0+6)
        if t[0]=='a' and K:v=t[1]<K-1
        hide[k].append(v)
bits=lambda b:enc(np.packbits(np.r_[b,b,np.zeros(len(fh),bool)].astype(np.uint8),bitorder='little'),'u1')
FP=np.array(q1['F']);FW=warp(FP);fi=np.array(json.load(open('/home/claude/work/b2.json'))['FI']).reshape(-1,3);fn=prev.vn(FW,fi);ref=np.array(q1['FN']);fn*=np.sign((fn*ref).sum(1))[:,None]
pk['quad']=dict(v=p16(V),q=enc(QA,'<u2'),nb=len(X),j=j,w=w,rc=enc(rcf,'u1'),cs=np.round(B['cs'],5).tolist(),hc=np.round(HC,5).tolist(),nf=NFAN,code=enc(np.r_[code,code,np.full(len(fh),3)],'u1'),hide={k:bits(v) for k,v in hide.items()},fv=p16(FW),fn=enc(np.round(fn*127),'i1'),sy=[[round(float(y),4),round(float(b2.SY(y)),4)] for y in np.linspace(.160,.290,40)],syb=[[round(float(y),4),round(float(b2.SYB(y)),4)] for y in (.160,.370)])
# 래글런 판정: 옛 칠 좌표 직선 대신 구운 봉제선 거리
F_=pk['sh0']['fd'];o_='if((uF.y>.5&&(arm||y>.5-(ax-.07)*1.125))||(uF.x>.5&&uF.y<.5&&arm))cc=uSl;'
if o_ in F_:pk['sh0']['fd']=F_.replace(o_,'if(uF.y>.5){float rw=fwidth(vArm)*.7;cc=mix(cc,uSl,smoothstep(.5-rw,.5+rw,vArm));}else if(uF.x>.5&&arm)cc=uSl;')
assert 'float rw=' in pk['sh0']['fd']
pk['sh0']['fd']=pk['sh0']['fd'].replace('if(uF.w>.5&&fract(y/.046)<.5)cc=uSt;','if(uF.w>.5){float sv=(arm?vCf+.0072:y)/.046,sw=(arm?fwidth(vCf):fwidth(y))*15.2,sf=fract(sv);if(sw<.2)cc=mix(cc,uSt,smoothstep(0.,sw,sf)*(1.-smoothstep(.5-sw,.5,sf)));else if(sf<.5)cc=uSt;}')
assert 'float sv=' in pk['sh0']['fd']
# ---- 윗옷
AA=np.array(pk['ARMA']);DD=np.array(pk['ARMD']);PU=np.array([-DD[1],DD[0]])
def attrs(nm,Cc):
    P=Cc['P'];T=Cc['T'];n=len(P);l=np.array([t['l'] for t in T]);dn=np.array([t['dn'] for t in T]);K=Cc['K'];rp=P.copy();cs=B['cs'];L=B['L']
    # 목선: 옛 칠 좌표의 목둘레 타원으로
    f=np.arctan2(P[:,0],P[:,2]-.083);cf=np.cos(f);sf=np.sin(f);z0=.086*cf;ff=np.clip(cf,0,1);cx=np.clip(1-sf**2,0,1);d=dn*(1+1.27*ff*cx);r=1+.95*d/.1;nk=np.stack([.113*sf*r,.514-.009*ff-d*.45,.097+z0*r],1);w=(1-ss(.022,.060,dn))[:,None];rp=rp*(1-w)+nk*w
    if K:
        LK=L[K];taK=.12 if K<=11 else .197;i=np.nonzero(l>0)[0]
        for a in i:
            k=int(np.argmin(np.abs(L-l[a])));c=cs[k];e=P[a]-c;ax=(cs[min(k+1,len(cs)-1)]-cs[max(k-1,0)]);ax/=np.linalg.norm(ax);up=np.array([-ax[1],ax[0],0]);al=np.arctan2(e[2],e@up);ta=.02+(taK-.02)*l[a]/LK;q=np.array([*(AA+DD*ta+PU*.05*np.cos(al)),.09+.05*np.sin(al)]);b=ss(0,.028,l[a]);rp[a]=rp[a]*(1-b)+q*b
    af=np.array([t['af'] for t in T]);dc=np.array([t['dc'] for t in T]);ar=np.where(l>0,2+np.minimum(l,.3),np.where(l==0,2.,2-np.minimum(np.abs(np.linalg.norm(P-cs[0],axis=1)-.05),.3)-.002))
    if not K:ar=np.minimum(ar,1.99)
    if K:   # 소매 끝까지 거리: 소매 끝 평면에서 수직으로(고리 길이로 재면 겨드랑이 쪽에서 띠가 삼각형으로 모인다)
        nl=cs[K]-cs[K-1];nl/=np.linalg.norm(nl)
        if K==NFAN:u_=cs[K]-b2.O_;u_[2]=0;u_/=np.linalg.norm(u_);nl=np.array([u_[1],-u_[0],0])
        on=l>=0;dc=np.where(on,np.clip((cs[K]-P)@nl,0,.3),dc)
    # 래글런 봉제선: 목선 옆에서 겨드랑이까지 완만한 곡선, 부호 있는 거리(.5 = 선). 셰이더는 armf(vArm)로 받는다
    a=np.array([.052,.497]);b_=np.array([.158,.338]);t=b_-a;Lg=np.linalg.norm(t);t/=Lg;nn=np.array([-t[1],t[0]]);q=P[:,:2]-a;u=np.clip(q@t/Lg,0,1);dg=q@nn+.010*4*u*(1-u);af=np.clip(.5+dg*5,0,1)
    return rp,af,dn,dc,ar
tops={};outs=pk['outfits'];key=lambda o,nm:[m for m in outs[o]['m'] if pk['meshes'][m]['name']==nm][0]
def put(k,Cc,full=True):
    X,Q,A=c2.full(Cc);_,_,_,mr=b2.mirror(Cc['P'],Cc['Q'],Cc['A'],Cc['S']);j,w=jw(A);n=len(Cc['P']);L=B['L'];rc=np.array([0 if t['l']<=0 else 1+int(np.argmin(np.abs(L-t['l']))) for t in Cc['T']]);R=np.zeros(len(X),int);R[:n]=rc;R[mr]=rc;d=dict(v=p16(X),q=enc(Q,'<u2'),j=j,w=w,rc=enc(R,'u1'),K=Cc['K'])
    if full:
        rp,af,dn,dc,ar=attrs(k,Cc);M=lambda a:(lambda o:(o.__setitem__(slice(0,n),a),o.__setitem__(mr,a),o)[2])(np.zeros((len(X),)+a.shape[1:]))
        r2=M(rp);r2[n:,0]*=-1;d.update(rp=p16(r2),af=enc(np.round(M(af)*255),'u1'),dn=p16(np.minimum(M(dn),1.9)),dc=p16(M(dc)),ar=p16(M(ar)*.5))
    return d
for t in('반팔티','긴팔티','민소매'):tops[key(t+'/슬랙스','티')]=put(t,C[t])
tops[key('셔츠/슬랙스','티')]=put('셔츠',C['셔츠'],False)
for nm,x in C['셔츠파츠'].items():
    j,w=jw(x['A']);tops[key('셔츠/슬랙스',nm)]=dict(v=p16(x['P']),q=enc(x['Q'],'<u2'),j=j,w=w,k=enc(np.round(x['kk']*255),'u1'),K=0)
tops['조끼']=put('조끼',C['조끼'],False)
pk['quad']['tops']=tops
# 받침·롤업은 새 깃·소매에 들어 있으니 셔츠 코디에서 뺀다
for o,v in outs.items():
    if o.startswith('셔츠/'):v['m']=[m for m in v['m'] if pk['meshes'][m]['name'] not in('파자마_band','파자마_cuff')]
json.dump(pk,open(PACK,'w'),ensure_ascii=False,separators=(',',':'));print('pack',len(json.dumps(pk['quad'])),'verts',len(V),'quads',len(QA),{k.split('|')[0]:len(base64.b64decode(v['q']))//8 for k,v in tops.items()})
