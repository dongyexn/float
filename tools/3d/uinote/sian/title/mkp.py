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
A={i+n:im(f'/tmp/w/gm/g{i}{n}.png',dict(m=1200,n=700).get(n,420),88) for i in'1' for n in'mabcs'}
A.update({n:u(open(D+'load/'+n+'.webp','rb').read(),'image/webp') for n in('gdb','gdo','gds','gdj','block','blockf','pot','stem','leaf','flower','c0','c1','c2')})
A.update({'lg'+k:im('/tmp/w/gm/lg%s.png'%k,1200,92) for k in'abcd'})
A['city']=im('/tmp/m/i/isl.png',1400)
for n in('port','resort','farm'):
    i=Image.open(f'/tmp/m/i/i_{n}.webp').convert('RGBA');i.crop(i.getbbox()).save('/tmp/w/t.png');A[n]=im('/tmp/w/t.png')
A['hero']=u(open('/tmp/m/i/hero.webp','rb').read(),'image/webp')
A['codi']=im('/tmp/m/n/cz.png',crop=(993,12,1657,778),rad=[(0,2,663,623,28),(0,630,663,762,28)])
A['cork']=im('/home/claude/mobpub/FLOAT_mobile_saver.png',crop=(466,136,1650,770),rad=[(0,0,1183,633,30)])
s=open('/tmp/w/proto.html').read().replace('@ASSETS@',','.join("'%s':'%s'"%k for k in A.items()))
for f in('MisoB','MisoM'):s=s.replace('@%s@'%f,u(open(D+f+'.woff2','rb').read(),'font/woff2'))
open('/tmp/w/pub/index.html','w').write(s);print(len(s)/1e6,'MB')
