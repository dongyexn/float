import json,struct,numpy as np
from prev import *
def load(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);bn=b[28+n:]
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32,5120:np.int8,5122:np.int16}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);sz=np.dtype(t).itemsize*c;st=v.get('byteStride',sz) or sz
        return np.stack([np.frombuffer(bn,t,c,o+k*st) for k in range(a['count'])])
    out=[]
    for m in g['meshes']:
        for pr in m['primitives']:out.append((m.get('name'),acc(pr['attributes']['POSITION']).astype(float),acc(pr['indices']).reshape(-1,3).astype(int)))
    return g,out
if __name__=='__main__':
    ims=[]
    for p in('/home/claude/float/tools/3d/base15/base15.glb','/home/claude/float/tools/3d/base15/base15_raw.glb','/home/claude/gar/base15_before_wfix.glb'):
        g,o=load(p);print(p,[(n,len(P),len(F),P.min(0).round(2),P.max(0).round(2)) for n,P,F in o]);ms=[M(P,F,None,None,(1,.86,.72),True) for n,P,F in o]
        h=max(P.max(0)[1] for n,P,F in o)
        for ry in(-90,0,-40,180):ims.append(draw(ms,ry,c=(0,h/2,.05),half=h*.55,S=420))
        ims.append(draw(ms,-90,c=(0,.27,.05),half=.34,S=420))
    sheet(ims,5,'glb.png')
