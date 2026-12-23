# 시안과 같은 카메라 찾기: 우리 모델을 같은 각도로 그려 반투명으로 겹친다.  {면:[ry,rx,cy,half]}
import subprocess,json,sys
from PIL import Image
C=json.load(open('cams.json'));C={k:C[k] for k in 'FBTS'};b={"mv":"stand","dress":True,"head":"hair","hs":"hair","face":"F12"};sh=[]
for i,(k,(ry,rx,cx,cy,h)) in enumerate(C.items()):
    s=dict(ry=ry,rx=rx);s.update(b if i==0 else {});sh.append([s,0,[cx,cy,0],h])
subprocess.run(['timeout','100','python3','/home/claude/new/zs.py','/tmp/cam.png',json.dumps(sh),str(len(C))],cwd='/home/claude/new',check=True)
im=Image.open('/tmp/cam.png').convert('RGB');o=Image.new('RGB',(864*len(C),1152))
for i,k in enumerate(C):
    n=im.crop((i*700,0,i*700+700,700)).resize((1152,1152),3).crop((144,0,1008,1152));r=Image.open(f'ref/h{k}.png').convert('RGB').resize((864,1152));n.save(f'/tmp/cam{k}.png');o.paste(Image.blend(n,r,.5),(i*864,0))
o.save('/tmp/camo.png')
