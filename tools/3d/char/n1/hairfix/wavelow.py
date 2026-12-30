"""긴웨이브 낮추기(2026-12-30 사용자: 헤어라인과 머리가 너무 높다): python3 wavelow.py 손질한n1game.json 나갈.json
 가닥을 새로 만들지 않고 공간을 부드럽게 누른다. 윗머리는 살에서 뜬 높이를 방향마다 같은 비율로 줄이고(겹친 순서가 그대로다), 헤어라인·가르마 아치는 살을 따라 아래로 미끄러뜨린다.
 이미 한 자료에 두 번 돌리지 않는다. wave.py·run.py 다음에 한 번."""
import sys,copy
from util import *
def low(m,top=.30,dn=8.,el=(-4,62)):
    P=m['P'];d=un(P-C);r=np.linalg.norm(P-C,axis=1);a,e=azel(d);h=r-skin(d);a_=np.abs(a)
    dl=dn*ss(-58,14,e)*ss(86,30,e)*ss(96,24,a_);s=1-top*ss(el[0],el[1],e);h2=np.where(h>0,h*s,h);A,E=np.radians(a),np.radians(e-dl);D=np.stack([np.sin(A)*np.cos(E),np.sin(E),np.cos(A)*np.cos(E)],-1);P2=C+D*(skin(D)+h2)[:,None]
    I=m['I'];key=np.round(P*2e4).astype(int);_,g=np.unique(np.c_[key,m['K']],axis=0,return_inverse=True);g=g.ravel()
    def vn(P):
        N=np.zeros((g.max()+1,3));F=fn(P,I)
        for i in range(3):np.add.at(N,g[I[:,i]],F)
        return un(N)[g]
    w=np.linalg.norm(P2-P,axis=1)>1e-5;N=un(m['N']+(vn(P2)-vn(P))*w[:,None]);print('정수리 %.3f → %.3f'%(P[:,1].max(),P2[:,1].max()),'최대 이동 %.3f'%np.linalg.norm(P2-P,axis=1).max());return dict(m,P=P2,N=N)
if __name__=='__main__':
    kw=eval('dict(%s)'%(sys.argv[3] if len(sys.argv)>3 else ''));m=low(load('wave'),**kw)
    b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();D=copy.deepcopy(G);h=next(h for h in D['hairs'] if h['id']=='wave')
    h.update(p=b(np.round(m['P']*16384).clip(-32767,32767).astype('<i2')),n=b(np.round(un(m['N'])*127).astype('i1')));json.dump(D,open(sys.argv[2],'w'),separators=(',',':'),ensure_ascii=False)
