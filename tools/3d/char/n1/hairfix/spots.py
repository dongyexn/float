from c5 import *
def spots(O):
    # ---- 가르마: 귀 앞 밑머리(0)의 찢긴 뒤끝은 뒷머리(1) 밑으로 곧게 들어가고, 앞은 0이 덮는다
    m=O['garma'];v=np.nonzero(m['K']==0)[0];P=m['P'][v]-C;r=np.linalg.norm(P,axis=1);d=P/r[:,None];a,e=azel(d);x=rad(m,[1],d);t=ss(80,90,abs(a));m=dict(m,P=m['P'].copy());n=np.where((x>0)&(abs(a)>78),np.minimum(np.maximum(r,x+.0016),x+.0016-.0065*t),r);n=np.where((x>0)&(abs(a)>88),np.minimum(n,x-.0055),np.maximum(n,skin(d)+.0006));m['P'][v]=C+d*n[:,None]
    v=np.nonzero(m['K']==1)[0];P=m['P'][v]-C;r=np.linalg.norm(P,axis=1);d=P/r[:,None];a,e=azel(d);x=rad(m,[0],d);g=ss(82,76,abs(a));n=np.where(x>0,r+(np.minimum(r,x-.0025)-r)*g,r);m['P'][v]=C+d*np.maximum(n,np.minimum(r,skin(d)+.0004))[:,None];O['garma']=m
    # ---- 가일컷
    g=O['guile'];U=[26,27,28,29,30,31]
    g=sink(g,[21,22],[9],.003,3.,)
    g=sink(g,[15],[6],.003,3.)
    g=sink(g,[18,19,20],[21],.003,2.)
    g=sink(g,[12,13,14],[15],.003,2.)
    g=sink(g,U,[21,18,15,12],.004,2.6)
    g=sink(g,[56,57,58,59,40,41],U+[21,18,15,12],.003,3.)
    g=sink(g,[66,67,76,77],[9,6,21,15],.003,3.)
    g=sink(g,[37],[0,3,6,9,32,70,72,80,82,84,68,78],.005,6.)
    g=sink(g,[32],[0,3],.0035,5.,el=(64,72))
    g=sink(g,[30,31],[29],.0016,.81);g=sink(g,[27,28],[26],.0016,.81);O["guile"]=g
    return O
