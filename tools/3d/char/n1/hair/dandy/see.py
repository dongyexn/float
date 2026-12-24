import numpy as np,json,base64,sys,subprocess
from PIL import Image
z=np.load('/tmp/dandy.npz');SC=1.0164;V=(z['V']-[0,.015,0])*SC+[0,.008,.094];a=1-.40*np.clip((z['AO']-.35)/.6,0,1)
a=a*np.where(np.array([n.startswith('밑머리') for n in z['names']])[z['K']],.95,1.);a=np.where(np.array([n.endswith('_턱') for n in z['names']])[z['K']],np.maximum(a,.94),a)
json.dump(dict(position=np.round(V,5).ravel().tolist(),normal=np.round(z['N'],3).ravel().tolist(),uv=np.round(z['UV'],4).ravel().tolist(),color=np.round(np.repeat(a[:,None],3,1),3).ravel().tolist(),i=z['F'].ravel().tolist(),tex='data:image/jpeg;base64,'+base64.b64encode(open('/tmp/dpaint.jpg','rb').read()).decode()),open('/home/claude/new/dandy/h.json','w'))
D=json.load(open('/home/claude/new/data.json'));P=3.14159
J=[dict(f='/tmp/dv.png',hair='/new/dandy/h.json',face=D['tex']['F12'],o=dict(k=2.1),V=[[0,.03,.60,.93],[P/2,.03,.60,.93],[P,.03,.60,.93],[-.6,.2,.60,.93],[.6,.75,.60,1.0],[2.4,.4,.60,.95],[.45,.1,.32,1.05],[1.2,.15,.32,1.0],[2.7,.15,.34,.95]]),]
if len(sys.argv)>1:J.append(dict(J[0],f='/tmp/dw.png',o=dict(wire=1,k=2.1)))
json.dump(J,open('/tmp/jd.json','w'));print(subprocess.run(['python3','/home/claude/new/game/shot.py','/tmp/jd.json'],capture_output=True,text=True))
r=Image.open('/home/claude/new/hair/ref/r2.png').convert('RGB').resize((1800,600));v=Image.open('/tmp/dv.png').convert('RGB')
r2=Image.new('RGB',(1800,600));[r2.paste(r.crop((i*600,0,i*600+600,600)),(i*600,0)) for i in range(3)]
c=Image.new('RGB',(1800,2400));c.paste(r2,(0,0));c.paste(v,(0,600));c.save('/tmp/dc.png')
