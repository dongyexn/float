"""모자 × 머리 표: python3 hm.py 나갈이름 [모자,..] [머리번호,..]"""
import json,subprocess,sys,cv2,numpy as np
out=sys.argv[1];HT=(sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!='-' else '볼캡,버킷,베레모,페도라,제모,밀짚모자').split(',');HR=[int(x) for x in (sys.argv[3] if len(sys.argv)>3 else '2,3,4,5,6,7,8,-1').split(',')];P=int(sys.argv[4]) if len(sys.argv)>4 else 230
Q=["f:[0,.73],cam:[0,.25,4],ry:0","f:[0,.73],cam:[0,.25,4],ry:-.75","f:[0,.73],cam:[0,.25,4],ry:-1.5708","f:[0,.73],cam:[0,.25,4],ry:-2.6"]
if len(sys.argv)>5:Q=[Q[int(i)] for i in sys.argv[5].split(',')]
for h in HT:
    js="""(async()=>{const H=%s,Q=[%s],P=%d,c=document.createElement('canvas');__dbg.FCX_().mat('F07');await new Promise(r=>setTimeout(r,400));c.width=H.length*P;c.height=Q.length*P;const x=c.getContext('2d');x.fillStyle='#e9eef3';x.fillRect(0,0,c.width,c.height);for(let j=0;j<Q.length;j++)for(let k=0;k<H.length;k++){const i=new Image();i.src=__dbg.chShot(Object.assign({px:P,hh:.34,top:'반팔티',hc:'#8a5a3c',hat:'%s',hr:Math.max(0,H[k]),bald:H[k]<0},Q[j],{fx:(a,b,o)=>{o.g.getObjectByName('face01').material=__dbg.FCX_().mat('F07');}}));await i.decode();x.drawImage(i,k*P,j*P);}return c.toDataURL();})()"""%(HR,','.join('{%s}'%q for q in Q),P,h)
    json.dump([["save",js,f'/tmp/w/{out}_{h}.png']],open('/tmp/w/hm.json','w'));r=subprocess.run(['python3','/home/claude/float/tools/3d/tcli.py','@/tmp/w/hm.json'],capture_output=True,text=True);print(h,(r.stdout+r.stderr)[-300:].strip())
