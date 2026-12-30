"""레이어드컷 = 가르마 + 댄디컷. python3 mix.py [n1game.json] [나갈 파일] — 'layer' 하나만 바꾼다.
 바탕·뒷머리·정수리·가르마 골·가닥 틀은 가르마를 만든 bang.py 그대로 돌리고(뒷머리는 원래 댄디컷 다발), 앞·윗 가닥의 자리(LK)만 시안에서 딴 선으로 준다."""
import sys,os,json,subprocess
D0=os.path.dirname(os.path.abspath(__file__));SRC=sys.argv[1] if len(sys.argv)>1 else D0+'/../../../n1game.json';OUT=sys.argv[2] if len(sys.argv)>2 else SRC;_a=sys.argv;sys.argv=[_a[0]]
os.environ['HSRC']=SRC;sys.path[:0]=[D0+'/../layer',D0+'/../seethru']
import base,warp,numpy as np
C=np.array([0,1.10,.05]);DK=[0,1,16,17,18,19]+list(range(24,46))
def g2r(k,P):
    P=np.asarray(P,float).reshape(-1,2);x,y=P[:,0],P[:,1];S=base.S_
    if k=='top':t=base.CAM['top'];return np.stack([(x-500)/t['s']+t['u0'],(y-50-t['v1'])/t['s']+t['v0']],-1)
    return np.stack([(x-50-base.CAM['sx'])/S+78 if k=='side' else (x-500)/S+(491 if k=='front' else 490),(y-640)/S+655],-1)
def A(k,*P):
    """그림 화소 → 저장 자리의 (방위, 높이각)"""
    d=np.array(base.pk(k,g2r(k,P)) if k!='top' else base.pick(k,g2r(k,P)));q=warp.inv(base.HO+d*base.H(d)[:,None])-C;return [(float(a),float(e)) for a,e in zip(np.degrees(np.arctan2(q[:,0],q[:,2])),np.degrees(np.arcsin(q[:,1]/np.linalg.norm(q,axis=1))))]
F=lambda *P:A('front',*P);S=lambda *P:A('side',*P);T=lambda *P:A('top',*P);r=lambda y:[(-1,F((500,y))[0][1])]      # 가르마 위 뿌리
LK=[
('앞넷',r(222)+F((620,280),(692,362),(727,450),(752,548),(782,592)),r(200)+F((650,235),(750,320))+S((262,400),(302,505)),S((318,600))[0],dict(flare=.004,grow=.045,q=160,bulge=.011,edge=.013,off=-.006,nc=13)),
('앞셋',r(240)+F((588,298),(636,382),(660,470),(688,543)),r(212)+F((625,262),(702,350),(737,440),(727,528)),F((702,580))[0],dict(flare=.006,grow=.045,q=170,bulge=.011,edge=.013,off=-.002,zi=.0012)),
('앞둘',r(258)+F((548,322),(582,400),(600,490),(620,550)),r(230)+F((590,282),(638,370),(658,450),(652,530)),F((634,578))[0],dict(flare=.006,grow=.045,q=180,bulge=.011,edge=.013,off=.002,zi=.0024)),
('앞하나',r(285)+F((524,326),(537,366),(548,440),(543,520)),r(250)+F((548,310),(580,380),(585,450),(562,525)),F((526,578))[0],dict(flare=.006,grow=.045,q=190,bulge=.011,edge=.013,off=.006,zi=.0036)),
('귀위',r(150)+S((270,260),(320,370),(344,435),(368,492),(420,540),(490,567)),r(80)+S((420,250),(470,350),(488,424),(508,492),(532,536)),S((556,562))[0],dict(q=150,off=-.008,flare=.014,grow=.05,bulge=.013,edge=.010,nr=28,nc=11,dep=.013)),
('윗셋',r(135)+T((590,475),(720,495))+S((412,329),(465,394),(506,421)),r(66)+S((353,88),(406,135),(447,224),(482,318),(512,376)),S((551,425))[0],dict(q=205,off=.001,zi=.0022,hb=1,dep=.005,bulge=.015,edge=.007,nr=28,nc=13)),
('윗둘',r(165)+S((190,140),(242,228),(290,350),(325,405)),r(120)+T((590,475),(720,495))+S((400,300),(396,365)),S((352,424))[0],dict(q=215,grow=.05,off=.004,flare=.012,zi=.0048)),
('윗하나',r(200)+F((570,240),(647,294),(735,376),(776,447)),r(160)+F((600,190),(700,245),(772,330),(800,430)),F((777,506))[0],dict(q=230,grow=.055,off=.006,flare=.006,zi=.0055))]
s=open(D0+'/../bang.py').read();i=s.index('LK=[(');j=s.index('UP=[]      #');s=s[:i]+'LK='+repr([(n,tuple(a),tuple(b),t,o) for n,a,b,t,o in LK])+'\n'+s[j:]
def rp(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
# 가르마의 겉 한 장은 빼고 그 자리에 댄디컷 속머리(구렛나루·목덜미까지)와 옆 가닥을 그대로 심는다
rp("# 겉면은 가닥이 덮는 만큼 내리고",'''_d=dict(H['dandy']);_d['inn']=_d['ao'];E=ld(_d);ke=E['K'][E['I'][:,0]];sel=np.isin(ke,DK);E['Q']=np.where(E['K']<2,10,np.where(E['K']<24,90,130)).astype('u1');E['Kd']=E['K'];E['K']=np.where(E['K']<2,44,46+E['K']%2).astype('u1');G['U']=G['U']*0+[.5,.86]
_e=sph(G['P'])[1];_a=np.abs(sph(G['P'])[0]);_lo=(_e<44)[G['I']].all(1);G=cat(sub(G,~(sheet&_lo)&~wing&~back),sub(E,sel));kg=G['K'][G['I'][:,0]];sheet=kg<2;wing=kg<0;back=np.isin(kg,(46,47))
# 겉면은 가닥이 덮는 만큼 내리고''')
rp("tg=tg*(1-b2)+np.minimum(tg,smp(fill(k0),a,e)-.004)*b2;w=np.maximum(w,b2);","")
rp("*(smp(distance_transform_edt(np.concatenate([np.isnan(k0)]*3,1))[:,NA:2*NA],a,e)<1.5)","*0")
rp("G=ld(H['garma']);","DK=%r;G=ld(H['garma']);"%(list(DK),))
rp("for v in(1.,.75,.5,.4)","for v in(1.,.86,.72,.62)")
rp("in_=(dn>4.5)","in_=(dn>2.2)")
rp("np.minimum(r,pr-.006-.006*ss(1,8,dn))","np.minimum(r,pr-.012-.010*ss(1,6,dn))")
rp("gw=grow*ss(0,.10,t)*ss(1,.55,t)","gw=grow*ss(0,.10,t)*ss(1,.70,t)")
rp("print('구레나룻 점'","0 and print('구레나룻 점'")
rp("for m in X:m['U']=np.stack([(X0","for m in ():m['U']=np.stack([(X0")
s=s.replace("D0=os.path.dirname(os.path.abspath(__file__))","D0=%r"%os.path.abspath(D0+'/..'));t='/tmp/_mix.py';open(t,'w').write(s)
B=json.load(open(D0+'/base.json'));B['hairs']+=[h for h in json.load(open(SRC))['hairs'] if h['id']=='dandy'];json.dump(B,open('/tmp/_mb.json','w'));r_=subprocess.run([sys.executable,t,'/tmp/_mb.json','/tmp/_mix.json'],capture_output=True,text=True);print(r_.stdout[-300:],r_.stderr[-900:])
if r_.returncode:sys.exit(1)
h=next(x for x in json.load(open('/tmp/_mix.json'))['hairs'] if x['id']=='garma');J=json.load(open(SRC))
# ---- 부피를 시안 겉선에 맞춘다: 방향마다 부드러운 배율 하나(가닥·결은 그대로, vol.py와 같은 생각)
def fit(h,n=5):
    import base64,importlib.util as iu;sp=iu.spec_from_file_location('lay_outline',D0+'/../layer/outline.py');o=iu.module_from_spec(sp);sp.loader.exec_module(o);from base import HO,R,ss,un,G2,g1,dirv,A_,E_,mc,azel
    u=lambda s,t:np.frombuffer(base64.b64decode(s),t);b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    P=warp.fwd(u(h['p'],'<i2').reshape(-1,3)/16384);I=u(h['i'],'<u2').reshape(-1,3).astype(int);N=u(h['n'],'i1').reshape(-1,3)/127.;Q=np.c_[I,I[:,2]];P0=P.copy()
    def vn(P):
        m=np.zeros_like(P);f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);[np.add.at(m,I[:,k],f) for k in range(3)];return un(m)
    from scipy.ndimage import distance_transform_edt as edt,maximum_filter
    wt=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)])/6.
    def d_out(P,sg=2.5):      # 방향마다 가장 바깥 겉면
        q=np.einsum('sk,tkc->tsc',wt,P[I]).reshape(-1,3)-HO;l=np.linalg.norm(q,axis=1);a,e=azel(q/l[:,None]);m=np.full((90,180),-1.);np.maximum.at(m,(np.clip(np.round((e+90)/2).astype(int),0,89),np.round((a+180)/2).astype(int)%180),l);bad=m<0;ix=edt(np.concatenate([bad]*3,1),return_distances=False,return_indices=True);m=np.concatenate([m]*3,1)[tuple(ix)][:,180:360];return G2(maximum_filter(m,3,mode=('nearest','wrap')),(sg,sg),mode=('nearest','wrap'))
    smp=lambda m,a,e:mc(np.concatenate([m,m[:,:1]],1),[np.clip((e+90)/2,0,89),(a+180)/2],order=1,mode='nearest')
    for _ in range(2):      # 정수리: 가르마 가닥과 댄디컷 뒷가닥이 만나는 자리의 턱을 부피째 고른다
        v=P-HO;l=np.linalg.norm(v,axis=1);d=v/l[:,None];a,e=azel(d);x=d[:,0];P=P+d*((smp(d_out(P,4.5),a,e)-smp(d_out(P,1.),a,e))*ss(50,64,e)*ss(.02,.09,np.abs(x)+.25*(d[:,2]<.06)))[:,None]
    for it in range(n+1):
        md={k:o.polar(o.mm(P,Q,k),o.cen[k]) for k in o.VK};md={k:o.from_(v,23) if k!='side' else v for k,v in md.items()};print(it,{k:(round(float(np.nanmean(np.abs(md[k]-o.tg[k])[o.RG[k]])),1),round(float(np.nanmax(np.abs(md[k]-o.tg[k])[o.RG[k]])),1)) for k in o.VK})
        if it==n:break
        q={}
        for k in o.VK:
            r_=np.where(o.RG[k],o.tg[k]/md[k],np.nan);i=np.isfinite(r_);q[k]=np.clip(g1(np.interp(o.TH,o.TH[i],r_[i]),3 if k!='side' else 6),.85,1.15)
        q['side']=np.where(o.TH>90,np.maximum(q['side'],1-.02*0),q['side']);TH=o.TH;d=dirv(A_,E_);el=E_;x,y,z=d[...,0],d[...,1],d[...,2];fb=(q['front']+q['back'])/2;fb=(fb+fb[::-1])/2;h_=np.sqrt(x*x+z*z)+1e-9;wx=(x/h_)**2
        f=wx*np.interp(el,TH,fb)+(1-wx)*np.where(z>0,np.interp(180-el,TH,q['side']),np.interp(el,TH,q['side']));f=G2(f,(8,10),mode=('nearest','wrap'));top=ss(48,66,el);fx=np.interp(np.degrees(np.arctan2(y,x)),TH,fb);fz=np.interp(np.degrees(np.arctan2(y,-z)),TH,q['side']);f=f*(1-top)+top*(1+(fx-1)*.8+(fz-1)*.4)
        v=P-HO;l=np.linalg.norm(v,axis=1);dd=v/l[:,None];a,e=azel(dd);k_=mc(f,[(e+85)*2,a+180],order=1,mode='nearest');hh=l-R(dd);k_=1+(k_-1)*ss(-38,-12,e);rs=R(dd);lo=smp(d_out(P),a,e);g=np.clip((lo*(1+(k_-1)*.8)-rs)/np.maximum(lo-rs,.02),.55,1.6);P=HO+dd*(rs+np.maximum(hh,0)*g+np.minimum(hh,0))[:,None]      # 살갗에서 뜬 높이를 비율로: 층 순서가 그대로다
    N=un(N+(vn(P)-vn(P0)));h['p']=b(np.round(warp.inv(P)*16384).astype('<i2'));h['n']=b(np.round(N*127).astype('i1'))
if not os.environ.get('NOFIT'):fit(h)
dn=next(x for x in J['hairs'] if x['id']=='dandy');h.update({k:dn[k] for k in('tex','fy','kc','ts','ro','col')});h.update(ec=1,id='layer',name='레이어드컷',bang=1)
json.dump(h,open(os.environ.get('HOUT','/tmp/w/layer_h.json'),'w'))
if OUT!='/dev/null':J['hairs']=[x for x in J['hairs'] if x['id']!='layer']+[h];json.dump(J,open(OUT,'w'),separators=(',',':'),ensure_ascii=False)
