import asyncio,sys,json,re
sys.path.insert(0,'/tmp')
from t8 import main
s=open('/home/claude/float/tools/3d/face/presets.js').read()
g=lambda k:re.findall(r"'([^']+)'",re.search(r"\n%s:\[(.*?)\]"%k,s)[1])
E0="sh:'동글',ir:'기본',eye:'갈색'"
r=lambda it,o,**a:asyncio.run(main(it,'/tmp/pk_%s.png'%o,**a))
r([(x,"({sh:'%s',ir:'기본',eye:'갈색'%s})"%(x if x!='점눈' else '동글',",gag:'점눈'" if x=='점눈' else '')) for x in g('sh')],'sh',C=4,vb='150 350 1748 700',w=480)
r([(x,"({%s,b:'%s'})"%(E0,x)) for x in g('b')]+[(x+' 얇게',"({%s,b:'%s',t:{br:{w:.6,r:-12}}})"%(E0,x)) for x in g('b')]+[(x+' 굵게',"({%s,b:'%s',t:{br:{w:1.6,r:12}}})"%(E0,x)) for x in g('b')],'b',C=7,vb='110 90 870 837',w=280)
r([(x,"({m:'%s'})"%x) for x in g('m')],'m',C=6,vb='724 872 600 508',w=320)
r([(x,"({c:'%s'})"%x) for x in g('c')],'c',C=4,vb='150 650 860 560',w=480)
r([(x,"({sh:'동글',eye:'갈색',ir:'%s'})"%x) for x in g('ir')]+[(x,"({sh:'동글',ir:'기본',eye:'%s'})"%x) for x in g('eye')],'ir',C=8,vb='300 404 610 517',w=240)
