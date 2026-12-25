import json,subprocess,sys
R='/home/claude/fp/'
def go(items,out,cols,px):      # items: [(chShot 인자 JS, svg 만들 JS 또는 None/'hide')]
    js=open(R+'face.js').read()+open(R+'facedata.js').read()
    body="(async()=>{%s;const T=__dbg.T3(),L=[%s],I=[];for(const [q,f] of L){let im=null;if(f&&f!=='hide'){const s=typeof f==='string'?f:FACE.svg(f);im=new Image();im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"1024\" height=\"768\" viewBox=\"0 0 2048 1536\">'+s+'</svg>');await im.decode();}if(f)q.fx=((o0)=>(a,b,o)=>{if(o0)o0(a,b,o);const m=o.g.getObjectByName('face01');if(f==='hide'){m.visible=false;return;}const c=document.createElement('canvas');c.width=1024;c.height=768;c.getContext('2d').drawImage(im,0,0);const t=new T.CanvasTexture(c),old=m.material.map;t.colorSpace=old.colorSpace;t.flipY=old.flipY;t.anisotropy=8;m.material=m.material.clone();m.material.map=t;m.material.needsUpdate=true;})(q.fx);const u=__dbg.chShot(Object.assign({px:%d},q)),i=new Image();i.src=u;await i.decode();I.push(i);}const n=%d,c=document.createElement('canvas');c.width=n*%d;c.height=Math.ceil(I.length/n)*%d;const x=c.getContext('2d');I.forEach((i,k)=>x.drawImage(i,(k%%n)*%d,Math.floor(k/n)*%d));return c.toDataURL('image/png');})()"%(js,','.join('[%s,%s]'%(a,b if b else 'null') for a,b in items),px,cols,px,px,px,px)
    json.dump([["save",body,out]],open('/tmp/fs.json','w'));r=subprocess.run(['python3','/home/claude/float/tools/3d/tcli.py','@/tmp/fs.json'],capture_output=True,text=True);print((r.stdout+r.stderr)[-600:])
if __name__=='__main__':
    B="hc:'%s',top:'반팔티',body:'#3d5a8a',hr:%d,fk:54,bt:'%s',hh:.27,f:[0,.76],ry:%s,cam:[0,%s,4]"
    H=[(2,'#4a3329',''),(5,'#523629','fem')];it=[]
    for h,c,b in H:
        for cc in(c,'#00ff00'):it.append(("{"+B%(cc,h,b,0,.05)+"}","'hide'"))
    it.append(("{"+B%('#523629',2,'',0,.05)+"}","'<rect width=\"2048\" height=\"1536\" fill=\"none\"/><circle cx=\"400\" cy=\"600\" r=\"40\" fill=\"#f0f\"/><circle cx=\"1648\" cy=\"600\" r=\"40\" fill=\"#f0f\"/><circle cx=\"1024\" cy=\"1200\" r=\"40\" fill=\"#f0f\"/>'"))
    go(it,'/tmp/hx.png',5,900);go(it,'/tmp/hx.png',5,900)
    A=[]
    for i,k in enumerate(('M44','F06','F33','M12','F43','M31')):
        fem=k[0]=='F'
        A.append(("{"+B%('#523629',(5 if i%2 else 4) if fem else (2 if i%2 else 3),'fem' if fem else '',-.55,.5)+"}","FACE.F.%s"%k))
    go(A,'/tmp/ga.png',6,500);go(A,'/tmp/ga.png',6,500)
