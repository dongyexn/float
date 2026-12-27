"""face7.py가 만든 f7.json → 본편 자료 nface.json (머리 살만 추려 16비트로, 귀 자리 머리카락을 뒤로 넘기는 표 포함)"""
import sys,json,base64,numpy as np
sys.path.insert(0,'/tmp/w')
import ear2 as E
K=json.load(open('/tmp/w/f7.json'));R='/home/claude/float/tools/3d/char/';nb=json.load(open(R+'n1game.json'))['body']['nb']
f=lambda s,t:np.frombuffer(base64.b64decode(s),t);b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
q=lambda s:b(np.round(f(s,'<f4')*16384).clip(-32767,32767).astype('<i2')) if isinstance(s,str) else b(np.round(s*16384).clip(-32767,32767).astype('<i2'))
B=K['body'];I=f(B['i'],'<u4').reshape(-1,3);h=I[I[:,0]>=nb];u,iv=np.unique(h,return_inverse=True);g=lambda k,c:f(B[k],'<f4').reshape(-1,c)[u]
o={'head':dict(p=q(g('position',3)),n=q(g('normal',3)),j=b(g('skinIndex',4).astype('u1')),w=b(np.round(g('skinWeight',4)*255).astype('u1')),i=b(iv.astype('<u2')))}
F=K['face'];o['face']=dict(p=q(F['position']),n=q(F['normal']),uv=b(np.round(f(F['uv'],'<f4')*65535).astype('<u2')),i=b(f(F['i'],'<u4').astype('<u2')))
# 머리카락 넘김 표: 옆에서 본 자리(z,y)마다 [바깥 한계 x, 세기]
Y0,Y1,Z0,Z1,NY,NZ=.60,1.02,-.12,.30,64,64;Y,Z=[a.ravel() for a in np.meshgrid(np.linspace(Y0,Y1,NY),np.linspace(Z0,Z1,NZ),indexing='ij')]
s=E.UC-(Z-E.CE[2])/E.KP;v=367-(Y-E.CE[1])/E.KP;L=E.loop(E.OUT,800)-[E.UC,E.VC];a=np.arctan2(L[:,1],L[:,0]);k=np.argsort(a);r=np.hypot(s-E.UC,v-E.VC)/np.interp(np.arctan2(v-E.VC,s-E.UC),a[k],np.hypot(*L.T)[k],period=2*np.pi)
w=E.ss(1.38,1.06,r)*E.ss(150,215,s);lim=np.where(r<1.6,E.HX(Y,Z)+np.maximum(E.LIFT(s,v)-.032,.004),0)
o['tuck']=dict(y=[Y0,Y1,NY],z=[Z0,Z1,NZ],lim=b(np.round(lim*65535).clip(0,65535).astype('<u2')),w=b(np.round(w*255).astype('u1')))
json.dump(o,open(R+'nface/nface.json','w'),separators=(',',':'));print(len(json.dumps(o)),len(u),len(h),len(f(F['i'],'<u4'))//3)
