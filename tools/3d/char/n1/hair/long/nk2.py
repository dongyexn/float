# 외곽선을 켠 채(게임에서 가까이 볼 때) 정수리·옆 확대
import sys,json,subprocess
json.dump([["eval","(()=>{__OLE.visible=true;return __OLE.visible})()"]],open('/tmp/ol.json','w'));print(subprocess.run(['python3','/home/claude/float/tools/3d/tcli.py','@/tmp/ol.json'],capture_output=True,text=True).stdout[-80:])
exec(open('nk.py').read())
