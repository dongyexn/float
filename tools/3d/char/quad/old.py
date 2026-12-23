from prev import *
D=json.load(open('/tmp/dt.json'))
def ms(nm,only=None):
    out=[]
    for x in D[nm]:
        a=x['A'];n=x['n'];
        if only and not only(x):continue
        I=x['I'] or list(range(len(a['position'])//3))
        col={'chrBody':(1,.86,.72),'chrShoe':(.35,.5,.8)}.get(n,(.35,.52,.82) if x.get('cn')!='반바지' else (.3,.31,.35))
        out.append(M(np.array(a['position']).reshape(-1,3),np.array(I).reshape(-1,3),np.array(a['skinIndex']).reshape(-1,4),np.array(a['skinWeight']).reshape(-1,4),col,n!='chrBody',np.array(a['normal']).reshape(-1,3)))
    return out
if __name__=='__main__':
    m=ms('반팔티');b=ms('b없음')
    ims=[];lab=[]
    for M_,t in((b,'body'),(m,'tee')):
        for ry in(0,-40,-90,180):ims.append(draw(M_,ry,c=(0,.3,.09),half=.33));lab.append(t)
    for n,p in POSES[1:]:ims.append(draw(m,-35,c=(0,.3,.09),half=.33,pose=p));lab.append(n)
    sheet(ims,6,'old.png',lab)
