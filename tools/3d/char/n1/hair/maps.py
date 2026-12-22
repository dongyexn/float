"""네 면(앞F·옆S·뒤B·위T) 고해상 시안 → 머리 영역, 골(어두운 선), 명암 결. 2배(1728x2304)로 저장"""
import numpy as np;from PIL import Image
from scipy.ndimage import gaussian_filter as G,label,binary_opening,binary_closing,binary_fill_holes,distance_transform_edt as edt
def maps(k):
    a=np.asarray(Image.open(f'/home/claude/new/hair/ref/h{k}.png').convert('RGB').resize((1728,2304),Image.LANCZOS)).astype(float);g=a.mean(2);hue=a[...,0]-a[...,2]
    m=(g<128)&(hue>-2)&(hue<72);m[int(2304*.62):]=0;m=binary_opening(m,iterations=9);l,n=label(m);m=l==np.argmax(np.bincount(l.ravel())[1:])+1;m=binary_closing(m,iterations=4)
    ix=edt(~binary_opening(m,iterations=3),return_distances=False,return_indices=True);L=np.log(g+10)[tuple(ix)];L=G(L,2.);v=0
    for s in(5,8,12):
        xx=G(L,s,order=(0,2));yy=G(L,s,order=(2,0));xy=G(L,s,order=(1,1));e=(xx+yy)/2+np.sqrt(((xx-yy)/2)**2+xy**2);v=np.maximum(v,np.maximum(e,0)*s**2)
    d=(G(L,4)-G(L,22))+.8*(G(L,22)-G(L,64));return a,m,v,d
if __name__=='__main__':
    o=Image.new('RGB',(1728*2,1500*2))
    for i,k in enumerate('FSBT'):
        a,m,v,d=maps(k);np.savez_compressed(f'/tmp/mp{k}.npz',m=m,v=v.astype('f4'),d=d.astype('f4'));print(k,np.percentile(v[m],[50,80,90,95,99]).round(3))
        t=np.uint8(255-np.clip(v/.10,0,1)*255)*m+np.uint8(~m)*200;y0=250 if k=='T' else 80;o.paste(Image.fromarray(np.uint8(t)).crop((0,y0,1728,y0+1500)),(i%2*1728,i//2*1500))
    o.resize((1728,1500)).save('/tmp/mp.png')
