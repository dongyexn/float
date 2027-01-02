import json,re
p='/home/claude/dongyexn/float/tools/3d/gen.js'
def put(L,P=None):
    s=open(p).read();i=s.index('HANDL=')+6;H,n=json.JSONDecoder().raw_decode(s[i:]);P=json.loads(re.search(r'const HANDP=(\[.*?\])',s).group(1))
    SZ={e[5]:[e[2],e[3]] for e in json.load(open('/tmp/w/nm.json'))['BIG']}
    it=[]
    for o in L['items']:
        k=o['k'].replace('myhome','myHome');q=[k,o['x'],o['y'],o.get('r',0)]
        if k in SZ:q.append(SZ[k])
        it.append(q)
    it.sort(key=lambda q:len(q)<5)
    H.update(items=it,path=L['path'],bridge=L['bridge'],flower=L['flower']);H['terr']['10']=L['field'];H['deco']['203']=L['stone']
    if L.get('nost'):H['deco']['205']=L['nost']
    occ={}
    for q in it:
        w,d=q[4] if len(q)>4 else (1,1)
        if q[3]%2 and len(q)>4:w,d=d,w
        for y in range(q[2],q[2]+d):
            for x in range(q[1],q[1]+w):
                if (x,y) in occ or q[0]!="p94" and P[y][x] in ".wWB" and q[0]!="p94":print('겹침/물',q,x,y,occ.get((x,y)))
                occ[x,y]=q[0]
    for c in L['path']+L['flower']+L['field']:
        if tuple(map(int,c.split(','))) in occ:print('길/꽃 위',c,occ[tuple(map(int,c.split(',')))])
    open(p,'w').write(s[:i]+json.dumps(H,ensure_ascii=False,separators=(',',':'))+s[i+n:])
if __name__=='__main__':
    L=json.load(open('/tmp/w/v3.json'))
    try:exec(open('/tmp/w/v3_ov.py').read())
    except FileNotFoundError:pass
    put(L)
