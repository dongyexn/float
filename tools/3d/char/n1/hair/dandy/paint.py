"""다발 하나짜리 결 그림(가로 = 다발 폭, 세로 = 뿌리→끝). 선형 밝기 배율, 1/2.2가 바탕색
2026-12-23 가르마와 맞춤: 줄광을 낮추고, 다발 안에 가르마처럼 넓고 옅은 결 두 줄이 흐르게"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
n=768;v,u=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij')
m=np.ones((n,n));e=np.minimum(u,1-u);m*=.66+.34*ss(0,.10,e)**.8                      # 가장자리 그늘
m*=1+.34*np.exp(-((u-.46)/.24)**2)*ss(.05,.36,v)*ss(.92,.50,v)                       # 넓고 옅은 빛
w=u+.07*np.sin(v*2.4+.5)-.03                                                          # 결은 살짝 휘며 흐른다
for c,a,v0,v1 in((.33,-.13,.22,.70),(.66,-.10,.40,.92)):                             # 넓은 골 둘: 한쪽은 또렷하게, 한쪽은 길게 풀린다. 길이도 서로 다르게
    d=w-c-.05*(v-.5);f=ss(v0-.14,v0+.16,v)*ss(v1+.12,v1-.18,v);m*=1+a*np.where(d<0,np.exp(-(d/.030)**2),np.exp(-(d/.13)**2))*f;m*=1+.10*np.exp(-((d+.075)/.05)**2)*f
m*=.84+.16*ss(0,.25,v);m*=1-.17*ss(.62,1,v)                                          # 뿌리·끝 짙게
m=G(m,(8,5),mode='nearest')
np.save('/tmp/dpaint.npy',m);a=np.clip(m/2.2,0,1);s=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055);Image.fromarray(np.uint8(s*255+.5)).convert('RGB').save('/tmp/dpaint.jpg',quality=92)
