import sys;sys.path.insert(0,'/home/claude/work')
import nb,hd,pickle,numpy as np
from prev import *
def shot(ms,L,cols,fn,S=420,wire=0):
    ims=[draw(m if isinstance(m,list) else [m],ry,c=c,half=h,S=S,pose=p,legd=0,wire=wire) for m,ry,c,h,p in L];sheet(ims,cols,fn)
def skinM(X,Q,A,col=(1,.86,.72),two=False):J,W=nb.pack4(A);return M(X,Q,J,W,col,two)
def rigid(P,Q,b='head',col=(1,.86,.72),two=False):J=np.zeros((len(P),4),int);J[:,0]=nb.IX[b];W=np.zeros((len(P),4));W[:,0]=1;return M(P,Q,J,W,col,two)
def body():
    B=pickle.load(open('B.pkl','rb'));return skinM(*nb.mirror(B['X'],B['Q'],B['A'],B['S'])[:3])
if __name__=='__main__':
    w=float(sys.argv[1]) if len(sys.argv)>1 else 0
    b=[body(),rigid(*hd.head()[:2]),rigid(*hd.ear())];c=(0,.68,0)
    L=[(b,r,c,.71,{}) for r in(0,-45,-90,180)]+[(b,r,(0,.31,0),.33,{}) for r in(0,-45,-90,140)]
    L+=[(b,-35,(0,.33,0),.36,p) for n,p in(('w',walk(1.57)),('r',walk(1.57,1,True)),('v',wave(.12)),('c',clap(0)),('s',sit()),('j',jump()))]+[(b,0,(0,.35,0),.36,dict(upper_armL=Z(.9),upper_armR=Z(-.9))),(b,0,(0,.35,0),.36,dict(upper_armL=Z(1.5),upper_armR=Z(-1.5)))]
    shot(None,L,4,'p.png',wire=w)
