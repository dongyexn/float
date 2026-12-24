"""무광(2026-12-23): 모양은 그대로, 거칠기 1.0 + 가르마 그림에 칠해진 밝은 얼룩만 누른다.  python3 matte.py 원본.json 결과.json"""
import sys,json,base64,io,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
g=json.load(open(sys.argv[1]));g['ro']=1.
if g['id']=='garma':
    lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
    T=lin(np.asarray(Image.open(io.BytesIO(base64.b64decode(g['texture'].split(',')[1]))).convert('L'),float)/255);n=len(T);yy,xx=np.mgrid[:n,:n];M=((xx-n/2)**2+(yy-n/2)**2<(n/2-6)**2)*1.
    L=G(T*M,55)/np.maximum(G(M,55),1e-3);md=np.median(L[M>0]);T=np.where(M>0,T*(md/np.maximum(L,.05))**.75,T);T=np.where(M>0,md+(T-md)*np.where(T>md,.55,1.),T)
    q=io.BytesIO();Image.fromarray(np.uint8(np.clip(srgb(T),0,1)*255+.5)).convert('RGB').save(q,'JPEG',quality=92);g['texture']='data:image/jpeg;base64,'+base64.b64encode(q.getvalue()).decode()
json.dump(g,open(sys.argv[2],'w'),ensure_ascii=False)
