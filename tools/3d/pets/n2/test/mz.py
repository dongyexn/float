import subprocess,sys,cv2,numpy as np
R,*L=sys.argv[1:];subprocess.run(['python3','js.py',R,*L],stdout=subprocess.DEVNULL)
I=[cv2.resize(cv2.imread(f"{R}/{(l.split(':')+['0'])[0]}{l.split(':')[1] if ':' in l else ''}.png"),(800,500)) for l in L]
if len(I)%2:I.append(I[0]*0)
for k in range(0,len(I),8):cv2.imwrite(f'q{k//8}.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(k,min(k+8,len(I)),2)]))
