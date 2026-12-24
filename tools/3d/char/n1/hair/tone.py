# 시안과 우리 렌더의 머리 평균색 비율로 바탕색을 맞춘다
import json,os,numpy as np;from PIL import Image
li=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);R=[]
for k in 'FSB':
    m=np.load(f'/tmp/mp{k}.npz')['m'][::2,::2];a,b=[np.asarray(Image.open(f).convert('RGB').resize((864,1152)))/255. for f in(f'ref/h{k}.png',f'/tmp/cam{k}.png')];m=m&(b.mean(2)<.55);R.append(np.median(li(a[m]),0)/np.median(li(b[m]),0));print(k,np.median(a[m],0)*255,np.median(b[m],0)*255)
c=np.array(json.load(open('tone.json'))) if os.path.exists('tone.json') else np.ones(3);c=c*np.mean(R,0);json.dump([float(x) for x in c],open('tone.json','w'));print(c)
