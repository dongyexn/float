from PIL import Image
P='/home/claude/wk/';ims=[Image.open(P+f't_{k}.png').convert('RGB').crop((0,60,1500,595)) for k in 'ABDEF']
im=Image.new('RGB',(1500,535*5));[im.paste(a,(0,i*535)) for i,a in enumerate(ims)];im.save(P+'나무 시안 25.png');im.crop((0,0,1500,1605)).save(P+'q1.png');im.crop((0,1605,1500,2675)).save(P+'q2.png')
