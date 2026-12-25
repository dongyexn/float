# hairs/<id>.json 하나를 바로 n1game.json에 넣는다(pack.py·reg.pkl 없이, 두상 계산 hd만 쓴다). 쓰는 법: python3 hput2.py long [--check]
import sys,json,base64,numpy as np
sys.path[:0]=['/home/claude/new']
import hd
ID=sys.argv[1];R='/home/claude/float/tools/3d/char/';ZC=.094
d=lambda m,k,t:np.frombuffer(base64.b64decode(m[k]),t);g=json.load(open(R+'n1/hairs/%s.json'%ID));gm=g['mesh'];GP=d(gm,'p','<i2').reshape(-1,3)/20000+[0,.015,0]
dn=GP-hd.C0;dn/=np.linalg.norm(dn,axis=1)[:,None]
for _ in range(30):
    s_=hd.surf(dn);l=((GP-s_)*dn).sum(1);e=GP-(s_+dn*l[:,None]);dn=dn+e/.45;dn/=np.linalg.norm(dn,axis=1)[:,None]
po=hd.C0+dn*(hd.r0(dn)+l/hd.S)[:,None]+[0,0,ZC];c=np.array([0,.80,.10])
def hw(P):v=P-c;L=np.linalg.norm(v,axis=1)+1e-9;w=(1-(v[:,2]*.893-v[:,1]*.45)/L)/2;k=1-.065*w*np.minimum(1,L/.25);return c+v*k[:,None]
z=po.copy()
for _ in range(20):z+=po-hw(z)
p=np.round(z*16384).clip(-32767,32767).astype('<i2');J=json.load(open(R+'n1game.json'));h=[x for x in J['hairs'] if x['id']==ID][0]
if '--check' in sys.argv:q=d(h,'p','<i2').reshape(-1,3);print('되돌림 오차',np.abs(e).max(),'지금 값과 차이(칸)',np.abs(q.astype(int)-p).max() if len(q)==len(p) else '점 수 다름')
else:
    h['p']=base64.b64encode(p.tobytes()).decode();h['n']=gm['no']
    for k in('i','uv','sw','k','lk','col','ao'):h[k]=gm[k]
    h['inn']=gm.get('inn','');h['tex']=g['texture'];json.dump(J,open(R+'n1game.json','w'),separators=(',',':'),ensure_ascii=False);print('넣음',len(p))
