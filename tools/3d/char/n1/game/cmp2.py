import json,subprocess,sys,os
from PIL import Image
def run(L,o,out,old=True):
    for f in('/tmp/c0.png','/tmp/c1.png',out):
        if os.path.exists(f):os.remove(f)
    J=[dict(f='/tmp/c1.png',L=L,o=o)]+([dict(f='/tmp/c0.png',old=1,L=L,o=o)] if old else []);json.dump(J,open('/tmp/jc.json','w'));r=subprocess.run(['python3','shot.py','/tmp/jc.json'],capture_output=True,text=True);print((r.stdout+r.stderr)[-1200:])
    a=[Image.open(x) for x in(['/tmp/c0.png'] if old else [])+['/tmp/c1.png']];c=Image.new('RGB',(a[0].width,sum(x.height for x in a)));y=0
    for x in a:c.paste(x,(0,y));y+=x.height
    c.save(out)
if __name__=='__main__':
    n=dict(top='없음',bot='없음',shoe=False)
    run([dict(),dict(ry=.8),dict(ry=1.57),dict(ry=3.14),n,dict(n,ry=.8)],dict(w=1500,h=520,dx=.42,cy=.33,hh=.37),'/tmp/a.png')
