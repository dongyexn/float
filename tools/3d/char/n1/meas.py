import sys;sys.path.insert(0,'/home/claude/work')
import json,numpy as np
D=json.load(open('/tmp/d398.json'));x=[r for r in D['nude']['R'] if r['n']=='chrBody'][0];P=np.array(x['A']['position']).reshape(-1,3)-[0,0,.094];F=np.array(x['I']).reshape(-1,3)
T=P[F]
def sec(ax,c):
    d=T[:,:,ax]-c;o=[]
    for a,b in((0,1),(1,2),(2,0)):
        m=d[:,a]*d[:,b]<0;t=d[m,a]/(d[m,a]-d[m,b]);o.append(T[m,a]+t[:,None]*(T[m,b]-T[m,a]))
    return np.concatenate(o)
s=sec(0,.0007)
print('y  h%  중앙앞z 뒤z | x=.1앞z x=.2앞z x=.3앞z | 반폭(귀 뺀 z>.05) ')
for y in np.arange(.53,1.38,.03):
    q=sec(1,y);
    def fz(x0):m=(np.abs(q[:,0]-x0)<.022)&(q[:,2]>-.02);return q[m,2].max() if m.any() else np.nan
    c=s[np.abs(s[:,1]-y)<.012];m=q[:,2]>.06
    print('%.2f %.2f  %.3f %.3f | %.3f %.3f %.3f | %.3f'%(y,(y-.5223)/.853,c[:,2].max() if len(c) else np.nan,c[:,2].min() if len(c) else np.nan,fz(.1),fz(.2),fz(.3),np.abs(q[m,0]).max() if m.any() else 0))
