import json,subprocess,sys
c=open('/home/claude/og/cap.js').read();n=sys.argv[1];o=sys.argv[2] if len(sys.argv)>2 else '{}'
S=[["eval","localStorage.clear();const q=JSON.stringify({cur:1,slots:{1:{seed:'g:resort:round:%s:50:43',sty:'kr',t:Date.now(),name:'x'}}});localStorage.setItem('isle3d-meta',q);localStorage.setItem('isle3d-meta-bak',q);1"%n],["reload"],["eval",c+";1"],["eval","JSON.stringify([__dbg.GS().N,__dbg.GS().ocean.reduce((a,b)=>a+b)])"]]
S.append(["save","__TT(11,Object.assign({w:1400,h:1100,f:15,d:112,y:-1,el:28},%s))"%o,"/home/claude/og/mini.png"])
json.dump(S,open('/home/claude/og/s.json','w'));print(subprocess.run(['python3','/home/claude/wt/tools/3d/tcli.py','@/home/claude/og/s.json'],capture_output=True,text=True).stdout[-3000:])
