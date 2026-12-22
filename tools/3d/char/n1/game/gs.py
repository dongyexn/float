import json,sys,subprocess,os
def go(qs,out,cols=4,px=420):
    """qs: chShot 인자 목록(JS 문자열)"""
    js="(async()=>{const L=[%s];const I=[];for(const q of L){const u=__dbg.chShot(Object.assign({px:%d},q));const i=new Image();i.src=u;await i.decode();I.push(i);}const c=document.createElement('canvas'),n=%d;c.width=n*%d;c.height=Math.ceil(I.length/n)*%d;const x=c.getContext('2d');x.fillStyle='#dfe6ee';x.fillRect(0,0,c.width,c.height);I.forEach((i,k)=>x.drawImage(i,(k%%n)*%d,Math.floor(k/n)*%d));return c.toDataURL('image/png');})()"%(','.join(qs),px,cols,px,px,px,px)
    json.dump([["save",js,out]],open('/tmp/gs.json','w'));r=subprocess.run(['python3','/home/claude/float/tools/3d/tcli.py','@/tmp/gs.json'],capture_output=True,text=True);print((r.stdout+r.stderr)[-1500:])
if __name__=='__main__':go(sys.argv[2:],sys.argv[1])
