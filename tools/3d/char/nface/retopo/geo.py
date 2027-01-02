import json,base64,numpy as np
from collections import Counter,defaultdict
import os;R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..')+'/'
f=lambda s,t:np.frombuffer(base64.b64decode(s),t);b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def load(path=None):
    q=json.load(open(path or R+'nface/nface.json'));h=q['head'];return q,f(h['p'],'<i2').reshape(-1,3)/16384,f(h['n'],'<i2').reshape(-1,3)/16384,f(h['i'],'<u2').reshape(-1,3).astype(int),f(h['j'],'u1').reshape(-1,4),f(h['w'],'u1').reshape(-1,4)
def comps(n,I):
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(n,n)),directed=False)[1]
def loops(I):
    E=Counter(tuple(sorted(e)) for t in I for e in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])));nx={}
    for t in I:
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
            if E[tuple(sorted((a,b)))]==1:nx.setdefault(a,[]).append(b)
    L=[];
    while nx:
        s=next(iter(nx));l=[s];c=nx[s].pop()
        if not nx[s]:del nx[s]
        while c!=s and c in nx:
            l.append(c);d=nx[c].pop()
            if not nx[c]:del nx[c]
            c=d
        L.append(l)
    return L
s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
src=open(R+'nface/retopo/pack.py').read();exec(src[src.index('W_=[['):src.index("nin=lambda")].replace('sm_(','s_('))
if __name__=='__main__':
    q,P,N,I,J,W=load();c=comps(len(P),I);print(q['head'].keys(),q.keys(),len(P),len(I))
    for k,n in Counter(c).most_common():
        m=c==k;print(k,n,(c[I[:,0]]==k).sum(),P[m].min(0).round(4),P[m].max(0).round(4),Counter(map(tuple,np.c_[J[m],W[m]])).most_common(3))
        for l in loops(I[c[I[:,0]]==k]):print('   loop',len(l),P[l].min(0).round(4),P[l].max(0).round(4))
    G=json.load(open(R+'n1game.json'));b=G['n2']['body'];print({k:(len(v) if hasattr(v,'__len__') else v) for k,v in b.items()},[x['n'] for x in G['bones']] if 'bones' in G else list(G)[:30])
    p=f(b['p'],'<i2').reshape(-1,3)/16384;i=f(b['i'],'<u2').reshape(-1,3).astype(int);jj=f(b['j'],'u1').reshape(-1,4);w=f(b['w'],'u1').reshape(-1,4)
    for l in loops(i):
        m=p[l];print('body loop',len(l),m.min(0).round(4),m.max(0).round(4),Counter(map(tuple,np.c_[jj[l],w[l]])).most_common(3))
