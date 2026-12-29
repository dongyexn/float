import sys;sys.path.insert(0,'/home/claude/float/tools/icon/og')
import numpy as np;from PIL import Image
i=Image.open('/home/claude/og/mini.png').convert('RGBA');b=i.getbbox();i=i.crop(b);a=np.asarray(i).astype(np.float32).copy()
h=a.shape[0];pass
i=Image.fromarray(a.round().astype(np.uint8));i.thumbnail((1500,1700),Image.LANCZOS);i.save('/home/claude/float/tools/icon/og/mini_day.webp',quality=90,method=6);print(b,i.size)
