"""h.npz → data.json의 새 설계 헤어로 넣고 페이지를 만든다"""
import sys,json,base64,numpy as np
sys.path[:0]=['/home/claude/new','/home/claude/work'];SRC=sys.argv[1] if len(sys.argv)>1 else '/home/claude/new/hair/h.npz';KEY=sys.argv[2] if len(sys.argv)>2 else 'hair';z=np.load(SRC);b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
V=z['V']-[0,.015,0];F,N,AO,T,U,K,G=[z[k] for k in('F','N','AO','T','U','K','G')];n=len(V);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
occ=np.clip((AO-.42)/.5,0,1);rng=np.random.default_rng(3);tint=1+.05*(rng.random(K.max()+1)-.5)
c=(1-.62*occ**1.2)*(.86+.14*ss(0,.35,T))*tint[K];c=np.where(G>=0,c*(1-.30*ss(.70,1,np.abs(U))),c);c=np.where(G<0,c*.80,c);dz=z['V']-[0,.958,.004];az=np.degrees(np.arctan2(np.abs(dz[:,0]),dz[:,2]));c=np.where((G<0)&(az<35),np.maximum(c,.34+.3*(1-occ)),c)
if 'cv' in z:
    cv=z['cv'];c=(1-.60*occ**1.15)*np.clip(1+np.where(cv<0,cv*1.6,cv*.5),.62,1.12);c=np.where(G<0,c*.80,c)
col=np.array([.105,.062,.046])*.74    # 짙은 갈색(레퍼런스)
C=np.clip(c,0,1)[:,None]*np.ones(3);J=np.zeros((n,4),np.uint8);J[:,0]=4;W=np.zeros((n,4),np.uint8);W[:,0]=255
D=json.load(open('/home/claude/new/data.json'));e=z['Q'];e=np.unique(np.sort(np.concatenate([e[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0);e=e[e[:,0]!=e[:,1]]
D['new']['m'][KEY]=dict(n=n,p=b(np.round(V*20000).astype('<i2')),i=b(F.astype('<u2')),j=b(J),w=b(W),no=b(np.round(N*127).astype('i1')),c=b(np.round(C*65535).astype('<u2')),e=b(e.astype('<u2')),col=[float(x) for x in col],nf=len(F),nq=len(z['Q']))
if 'uv' in z:
    import io,os;from PIL import Image
    TS=1.7;m=np.exp(float(os.environ.get('PK','1.45'))*np.load('/tmp/paint.npy'))/TS;m=np.clip(m,0,1);sr=np.where(m<=.0031308,m*12.92,1.055*m**(1/2.4)-.055);bio=io.BytesIO();Image.fromarray(np.uint8(sr[::-1]*255+.5)).convert('RGB').save(bio,'JPEG',quality=88)
    h=D['new']['m'][KEY];h['uv']=b(np.round(np.clip(z['uv'],0,1)*65535).astype('<u2'));h['tx']='P'+KEY;cc=np.array(json.load(open('/home/claude/new/hair/tone.json'))) if os.path.exists('/home/claude/new/hair/tone.json') else np.ones(3);h['col']=[float(x)*TS for x in col*cc];C=np.clip(1-.42*np.clip((z['AO']-.45)/.5,0,1),0,1)[:,None]*np.ones(3);h['c']=b(np.round(C*65535).astype('<u2'));D['tex']['P'+KEY]='data:image/jpeg;base64,'+base64.b64encode(bio.getvalue()).decode()
names=[str(x) for x in z['names']];cen=[V[K==i].mean(0) for i in range(len(names))]
D['new']['m'][KEY].update(k=b(K.astype('u1')),lk=[dict(n=a,g=int(g),c=[round(float(x),4) for x in c]) for a,g,c in zip(names,z['layer'],cen)])
json.dump(D,open('/home/claude/new/data.json','w'));s=open('/home/claude/new/page.html').read().replace('/*DATA*/',json.dumps(D));open('/home/claude/new/index.html','w').write(s)
