"""새 몸·윗옷을 char/n1game.json의 n2에 담고, 셔츠 덧파츠용 /tmp/tees.json을 쓴다. 옛 몸(N1.body)은 바지·신발을 옮기는 자로만 남는다."""
import json,base64,sys,os,numpy as np
from scipy.spatial import cKDTree
from body import *;from weights import *;import cloth as C,brief as BR
H=os.path.dirname(os.path.abspath(__file__));GJ=H+'/../n1game.json';G=json.load(open(GJ));B=G['body']
b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode();P16=lambda a:b64(np.round(np.asarray(a).ravel()*16384),'<i2');N8=lambda a:b64(np.round(np.asarray(a).ravel()*127),'i1');W8=lambda a:b64(np.round(np.asarray(a).ravel()*255),'u1');tri=lambda Q:np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).reshape(-1)
old=json.load(open(H+'/oldbody.json')) if os.path.exists(H+'/oldbody.json') else None
OP=np.array(old['p']).reshape(-1,3);OT=cKDTree(OP);mv0=np.frombuffer(base64.b64decode(B['mv']),'<u2').reshape(-1,3) if len(base64.b64decode(B['mv']))//2//3>=B['nb'] else None
f,X,N,Q,I=body();n=len(X);rows=I['rows'];arm={i for r in rows[1:] for i in r}|{i for i,t in enumerate(I['tag']) if t=='d'}
W,a=weights(X,Q,crease(f),rows[0],arm,legs=True,hand=True,name='body');W=midsym(X,W);XX,(NN,),QQ,o,sg=mirror(X,[N],Q);J,V=pack4(W,o,sg);tag=np.array(I['tag'])[o]
ft=((XX[:,1]<.118)&(np.abs(XX[:,0])<.18)&np.isin(tag,['l','s'])).astype(int)
_,k=OT.query(XX);mv=mv0[k]
full=lambda X,N,W:(np.vstack([X,X*[-1,1,1]]),np.vstack([N,N*[-1,1,1]]),np.vstack([W,W[:,FL]]))
tm=np.array([i not in arm for i in range(n)]);skin=lambda:full(X[tm],N[tm],W[tm])   # 옷 진동은 몸통 쪽 살만 따른다
T={};tees={};bt=cKDTree(XX)
G8=lambda a:b64(np.round(np.clip(a,0,1)*255),'u1');gaB=GA['body'][o]   # ga: 여자 체형으로 옮길 때 '팔 몫'(뼈 무게와 따로 둔다 — 보조 뼈 무게로 재면 목 밑에 골이 파인다)
def gaT(k,t):return np.zeros(len(t['p'])) if k=='속옷' else gaAt(t['p'],np.array(t['n']))
for k in('반팔티','긴팔티','오버반','오버긴','민소매','조끼','속옷'):
    t=BR.brief() if k=='속옷' else C.top(k,{'민소매':skin,'조끼':(lambda:tee)}.get(k,lambda:None)());m=len(t['p']);tee=full(*[a[t['trunk']] for a in t['half_']]) if k=='반팔티' else tee;d=dict(p=P16(t['p']),n=N8(t['n']),i=b64(tri(t['q']),'<u2'),j=b64(t['j'],'u1'),w=W8(t['w']),rp=P16(t['rp']))
    for a_ in('dnk','dcf','arms','armf'):d[a_]=b64(np.round(t[a_]*8192),'<i2')
    gt=gaT(k,t);d['g']=G8(gt);
    if k not in('조끼','속옷'):
        # 가릴 살: 옷 겉면 안쪽이면서 테두리(목·소매·밑단)에서 1.4cm 넘게 들어간 점
        TT=cKDTree(t['p']);ds,q=TT.query(XX,6);inn=((t['p'][q]-XX[:,None])*t['n'][q]).sum(2).mean(1)>0;L=[]
        half=t['half']
        for lp in t['loops'].values():L.append(t['p'][lp]*[1,1,1]);L.append(t['p'][lp]*[-1,1,1])
        ed=cKDTree(np.vstack(L)).query(XX)[0];tt=AX.q(np.abs(XX))[0];lk=t['p'][t['loops']['neck']];pn=np.arctan2(np.abs(XX[:,0]),XX[:,2]-ZC);op=np.argsort(np.arctan2(lk[:,0],lk[:,2]-ZC));yn=np.interp(pn,np.arctan2(lk[:,0],lk[:,2]-ZC)[op],lk[op,1])
        h=(XX[:,1]<yn)&(ds[:,0]<.045)&inn&(ed>(np.where(XX[:,1]<.50,.008,.014) if k=='민소매' else .014))&(XX[:,1]>C.HEM+.012);te={'반팔티':.097,'긴팔티':.179,'오버반':.119,'오버긴':.170}.get(k,0);am=np.isin(np.arange(len(XX)),[i for i in range(len(o)) if o[i] in arm]);su=AX.side(np.abs(XX));h|=am&(tt<te-np.where(su<-.012,.003,.012))   # 소매 아랫면은 끝까지 가린다(팔을 흔들면 겨드랑이 살이 비쳤다)
        d['h']=base64.b64encode(np.packbits(h.astype('u1'),bitorder='little').tobytes()).decode();print(k,'가린 살',int(h.sum()),'/',len(XX))
        tees[k]=dict(g=gt.tolist(),p=t['p'].ravel().tolist(),n=t['n'].ravel().tolist(),j=t['j'].ravel().tolist(),w=t['w'].ravel().tolist(),i=tri(t['q']).tolist())
    T[k]=d
G['n2']=dict(arm=np.round(ARMC['C'],5).tolist(),body=dict(p=P16(XX),n=N8(NN),i=b64(tri(QQ),'<u2'),j=b64(J,'u1'),w=W8(V),nb=len(XX),mv=b64(mv.ravel(),'<u2'),ft=b64(ft,'u1'),g=G8(gaB)),tops=T)
if 'tee' in G:G['tee']={k:{'top':v['top']} for k,v in G['tee'].items()}
json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));json.dump(tees,open('/tmp/tees.json','w'));print('몸 점',len(XX),'사각형',len(QQ),'n2',len(json.dumps(G['n2'])))
import pants;pants.main()   # 바지도 n2에 함께 담는다
import knit;knit.main()   # 니트 계열과 덧조각
