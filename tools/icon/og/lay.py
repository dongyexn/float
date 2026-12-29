import re,json,os
p='/home/claude/wt/tools/3d/gen.js';s=open(p).read();L={}
for k,f in((2,'user'),(3,'fix')):
    f=f'/home/claude/og/{f}.json'
    if os.path.exists(f):L[k]=json.load(open(f))
s=re.sub(r"/\*LAY\*/.*?/\*YAL\*/",lambda m:"/*LAY*/const LAY="+json.dumps(L,separators=(',',':'))+";/*YAL*/",s);open(p,'w').write(s)
