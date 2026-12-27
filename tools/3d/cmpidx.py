# 두 index.html을 덩이(<script id=…>)별로 견준다. 압축 덩이는 풀어서 본다: python3 tools/3d/cmpidx.py A.html B.html
import re,sys,json,zlib,base64
def parts(f):
    s=open(f,encoding='utf-8').read();o={}
    def r(m):o[m[1]]=m[2];return m[1]
    o['나머지']=re.sub(r'<script type="application/json" id="(\w+)">(.*?)</script>',r,s,flags=re.S);return o
un=lambda v:zlib.decompress(base64.b64decode(v),-15) if isinstance(v,str) and len(v)>99 else v
A,B=parts(sys.argv[1]),parts(sys.argv[2]);bad=0
for k in sorted(set(A)|set(B)):
    a,b=A.get(k),B.get(k)
    if a==b:continue
    try:
        x,y=json.loads(a),json.loads(b);same=x.keys()==y.keys() and all(un(x[q])==un(y[q]) for q in x)
    except Exception as e:same=False
    if not same and k=='나머지':n=[re.sub(r'__LD\.dl\([\d.]+\)','',v) for v in(a,b)];same=n[0]==n[1]
    print(k,len(a or ''),len(b or ''),'압축 방식만 다름(내용 같음)' if same else '내용이 다름');bad+=not same
print('다른 덩이',bad);sys.exit(bad>0)
