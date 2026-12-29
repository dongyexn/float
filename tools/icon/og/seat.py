import sys;sys.path.insert(0,'/home/claude/float/tools/icon/og')
import numpy as np;from PIL import Image
i=Image.open('/home/claude/og/mini.png').convert('RGBA');b=i.getbbox();i=i.crop(b);a=np.asarray(i).astype(np.float32).copy()
h=a.shape[0];t=np.clip((h*.97-np.arange(h))/(h*.17),0,1);a[...,3]*=(t*t*(3-2*t))[:,None]   # 폭포 끝을 흐린다
i=Image.fromarray(a.round().astype(np.uint8));i.thumbnail((1500,1700),Image.LANCZOS);i.save('/home/claude/float/tools/icon/og/mini_day.webp',quality=90,method=6);print(b,i.size)
