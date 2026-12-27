"""poses.npz 만들기: view/dump_poses.py(/tmp/pose.json) → 서로 먼 자세 240개. 동작을 새로 만들거나 바꾸면 다시 돌린다"""
from pose_ev import *
FL=[0,1,2,3,4,9,10,11,12,5,6,7,8,16,17,18,13,14,15,20,19,22,21,24,23,26,25]
S=np.diag([-1.,1,1,1]);M=np.concatenate([BM,S@BM[:,FL]@S]);nm=[a+'|%g'%t for a,t in NM]*2
# 몸통(1) 기준으로 상대 자세 → 멀리 떨어진 것부터 고른다
R0=np.linalg.inv(M[:,1:2])@M;K=[2,6,7,6,7,23,25];F=np.concatenate([(R0[:,K,:3,:3]).reshape(len(M),-1)*.3,R0[:,K,:3,3].reshape(len(M),-1)*4],1)
must=[i for i,n in enumerate(nm) if n.split('|')[0] in('가만히',)][:1];pick=list(must);d=np.linalg.norm(F-F[pick[0]],axis=1)
while len(pick)<240:i=int(d.argmax());pick.append(i);d=np.minimum(d,np.linalg.norm(F-F[i],axis=1))
print('남은 거리',d.max().round(3),sum(n.startswith('생각') for n in [nm[i] for i in pick]))
M=np.linalg.inv(M[pick,1:2])@M[pick];q=np.array([qm(m[:,:3,:3]) for m in M]);np.savez_compressed('/home/claude/float/tools/3d/char/n2/poses.npz',q=q.astype('f4'),t=M[:,:,:3,3].astype('f4'),name=np.array([nm[i] for i in pick]))
