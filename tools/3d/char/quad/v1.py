import pickle,sys
from prev import *;import prev
import body2 as b2
def bones():
    for i,n in enumerate(BN):
        for s,k in(('L',1),('R',-1)):
            for nm in b2.BONES:
                if n==nm.replace('.','')+s:prev.BO[i]=b2.BONES[nm]*[k,1,1]
LEGB=[13,14,15,16,17,18]
def shift(X,A,legd):X=X.copy();X[:,2]+=legd*(b2.SYZ(X[:,1],X[:,2])*(1-A[:,5:13].sum(1))-A[:,LEGB].sum(1));return X
def body(legd=.018,col=(1,.86,.72)):
    B=pickle.load(open('B.pkl','rb'));X,Q,A,_=b2.mirror(B['X'],B['Q'],B['A'],B['S']);X=shift(X,A,legd);J,W=b2.pack4(A);return M(X,Q,J,W,col)
def head():
    q=json.load(open('/tmp/q1.json'));P=np.array(q['V']);F=np.array(q['Q']);nb=q['nb'];f=F[(F>=nb).all(1)];J=np.zeros((len(P),4),int);J[:,0]=4;W=np.zeros((len(P),4));W[:,0]=1;return M(P,f,J,W,(1,.86,.72))
if __name__=='__main__':
    bones();m=[body(),head()];ims=[];lab=[]
    for ry,c,h,w in((0,(0,.36,.09),.3,.8),(-45,(.05,.4,.09),.2,.8),(-90,(0,.3,.09),.33,.8),(180,(0,.36,.09),.3,.8),(0,(0,.3,.09),.33,0),(-35,(0,.3,.09),.33,0),(-90,(0,.3,.09),.33,0),(180,(0,.3,.09),.33,0)):ims.append(draw(m,ry,c=c,half=h,wire=w,legd=.018))
    for n,p in POSES[1:]:ims.append(draw(m,-35,c=(0,.3,.09),half=.33,pose=p,legd=.018));lab.append(n)
    sheet(ims,6,'v1.png',['']*8+lab)
