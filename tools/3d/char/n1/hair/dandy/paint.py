"""다발 하나짜리 결 그림(가로 = 다발 폭, 세로 = 뿌리→끝). 선형 밝기 배율, 1/2.2가 바탕색"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
n=512;v,u=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij');r=np.random.default_rng(4)
m=np.ones((n,n));e=np.minimum(u,1-u);m*=.60+.40*ss(0,.12,e)**.8                      # 가장자리 그늘
m*=1+.85*np.exp(-((u-.44)/.13)**2)*ss(.08,.36,v)*ss(.80,.44,v)                       # 은은한 빛 띠
m*=1+.16*np.exp(-((u-.90)/.035)**2)*ss(.2,.4,v)*ss(.9,.6,v)                          # 오른 가장자리 얇은 빛
m*=.72+.28*ss(0,.25,v);m*=1-.22*ss(.62,1,v)                                          # 뿌리·끝 짙게
m=G(m,(6,2),mode='nearest')
np.save('/tmp/dpaint.npy',m);a=np.clip(m/2.2,0,1);s=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055);Image.fromarray(np.uint8(s*255+.5)).convert('RGB').save('/tmp/dpaint.jpg',quality=92)
