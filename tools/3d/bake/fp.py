# 묶음마다 모양을 정하는 원본 파일. 하나라도 바뀌면 지문이 달라져 구운 것을 싣지 않는다(pages.py)
import os,hashlib
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS={'tree':['tree.js'],'dab':['tree.js'],'dog':['myhome/dogtree.js','myhome/goorm.js','tree.js']}
def fp(g):
    h=hashlib.sha1()
    for f in GROUPS[g]:h.update(open(os.path.join(D,f),'rb').read())
    return h.hexdigest()[:16]
