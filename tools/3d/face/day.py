import json,subprocess,base64,io,sys
from PIL import Image
R='/home/claude/fp/'
js=open(R+'face.js').read()+open(R+'presets.js').read()
def orig(k):
    im=Image.open('/mnt/user-data/outputs/facepng/v2/%s.png'%k).resize((1024,768),Image.LANCZOS);b=io.BytesIO();im.save(b,'webp',quality=92);return "'<image href=\"data:image/webp;base64,%s\" width=\"2048\" height=\"1536\"/>'"%base64.b64encode(b.getvalue()).decode()
SET="(async()=>{if(!window.FACE){%s}const T=__dbg.T3(),f=%s,s=typeof f==='string'?f:FACE.svg(f),im=new Image();im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"1024\" height=\"768\" viewBox=\"0 0 2048 1536\">'+s+'</svg>');await im.decode();const h=__dbg.hero(),m=(h.b15||h).g.getObjectByName('face01'),c=document.createElement('canvas');c.width=1024;c.height=768;c.getContext('2d').drawImage(im,0,0);const t=new T.CanvasTexture(c),o=m.material.map;t.colorSpace=o.colorSpace;t.flipY=o.flipY;t.anisotropy=8;if(!m.__c){m.material=m.material.clone();m.__c=1;}m.material.map=t;m.material.needsUpdate=true;return [__dbg.t3m(),m.visible];})()"
L=[("o",orig('M44')),("n","FACE.F.M44"),("g","({...FACE.F.F06,x:['반짝반짝','눈밑 글리터']})"),("t","({...FACE.F.F06,...FACE.FX['울음']})")]
S=[["viewport",640,640],["eval","(()=>{const T=__dbg.t3();T.a=window.__a+Math.PI-.12;T.d=.62;T.cd=.62;T.p=.05;__dbg.t3c(40);return JSON.stringify([T.d,T.cd])})()"]]
for h in sys.argv[1].split():
    S.append(["eval","(()=>{const e=document.getElementById('tval');e.value=%s;e.dispatchEvent(new Event('input'));return e.value})()"%h])
    for n,f in L:S+=[["eval",SET%(js,f)],["shot","/tmp/day_%s_%s.png"%(h,n),300]]
json.dump(S,open('/tmp/day.json','w'))
r=subprocess.run(['python3','/home/claude/float/tools/3d/tcli.py','@/tmp/day.json'],capture_output=True,text=True);print((r.stdout+r.stderr)[-2500:])
