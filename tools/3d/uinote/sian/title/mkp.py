import base64,io
from PIL import Image,ImageDraw
D='/home/claude/float/tools/3d/uinote/';u=lambda b,t:'data:%s;base64,%s'%(t,base64.b64encode(b).decode())
def im(p,w=None,q=88,crop=None,rad=0):
    i=Image.open(p).convert('RGBA')
    if crop:i=i.crop(crop)
    if rad:
        m=Image.new('L',(i.width*4,i.height*4),0);d=ImageDraw.Draw(m)
        for b in rad:d.rounded_rectangle([v*4 for v in b[:4]],b[4]*4,fill=255)
        i.putalpha(m.resize(i.size,Image.LANCZOS))
    if w and i.width>w:i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
    o=io.BytesIO();i.save(o,'webp',quality=q,method=6);return u(o.getvalue(),'image/webp')
import glob,os
A={os.path.basename(p)[:-5]:u(open(p,'rb').read(),'image/webp') for p in sorted(glob.glob('/tmp/w/art10/*.webp'))}
A.update({n:u(open(D+'load/'+n+'.webp','rb').read(),'image/webp') for n in('gdb','gdo','gds','gdj','block','blockf','pot','stem','leaf','flower')})
for n,k in(('dawn','i03'),('day','i05'),('dusk','i09'),('night','i12')):A['city_'+n]='@@'+k
A['hero']=u(open('/tmp/m/i/hero.webp','rb').read(),'image/webp')
A['codi']=im('/tmp/m/n/cz.png',crop=(993,12,1657,778),rad=[(0,2,663,623,28),(0,630,663,762,28)])
A['cork']=im('/home/claude/mobpub/FLOAT_mobile_saver.png',crop=(466,136,1650,770),rad=[(0,0,1183,633,30)])
s=open('/tmp/w/proto.html').read().replace('@ASSETS@',','.join("'%s':'%s'"%k for k in A.items() if not k[1].startswith('@@')))
for f in('MisoB','MisoM'):s=s.replace('@%s@'%f,u(open(D+f+'.woff2','rb').read(),'font/woff2'))
open('/tmp/w/pub/index.html','w').write(s);print(len(s)/1e6,'MB')
