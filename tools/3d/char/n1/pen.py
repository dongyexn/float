import nb,hd,numpy as np
from prev import *
from scipy.spatial import cKDTree
P=hd.head()[0];P=np.concatenate([P,hd.ear()[0]]);t=cKDTree(P)
def gap(p):
    Q,T_=pose_mats(p,0);o=[]
    for c in'LR':
        i=nb.IX['hand'+c];h=nb.HC*([1,1,1] if c=='L' else [-1,1,1]);h=rot(Q[i],h)+T_[i];i=nb.IX['head'];h=rot(Q[i]*[1,-1,-1,-1],h-T_[i]);d,_=t.query(h);ins=hd.head_f(h[None])[0]<0;o.append(round((-d if ins else d)-nb.HR,3))
    return o
for a in(.8,1.,1.2,1.5):print('up',a,gap(dict(upper_armL=Z(a),upper_armR=Z(-a))))
print('wave',[gap(wave(x)) for x in(0,.12,.36)],'clap',gap(clap(0)),gap(clap(.14)),'jump',gap(jump()),'run',gap(walk(1.57,1,True)),gap(walk(-1.57,1,True)))

w=[min(gap(wave(x/30))) for x in range(0,30)];print('wave min',min(w),'jump',[min(gap(jump(r))) for r in(.3,.6,1)],'clap',min(min(gap(clap(x/40))) for x in range(20)))
J=[pose_mats(wave(x/120),0)[1][nb.IX['handR']] for x in range(120)];d=np.linalg.norm(np.diff(J,axis=0),axis=1);print('wave step max/med',d.max().round(4),np.median(d).round(4))
