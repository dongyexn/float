import subprocess,sys,cv2
o,v=sys.argv[1],float(sys.argv[2]);L=sys.argv[3:]
C=','.join(f"...[0,1,2,3,4,5,6,7].map(k=>({{n:'{l}',v:{v},ph:k/8,ry:1.57,el:.05,ds:4.2,ty:.42}}))" for l in L)
subprocess.run(['python3','r2.py',f"{o}::strip([{C}],8)"]);a=cv2.imread(o);cv2.imwrite(o,a[:200*len(L)])
