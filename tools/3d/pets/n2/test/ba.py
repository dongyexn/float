import json,subprocess,sys,math
D=json.load(open('/home/claude/float/tools/3d/pets/n2/pets2.json'));L='shiba jindo husky corgi golden dachs poodle bull kshort siam persian fold'.split();C=[]
for n in L:
    y,z=D[n]['J']['_hc'][1:]
    C.append(f"{{n:'{n}',c:0,a:'stand',sec:1,ry:1.25,el:.06,ds:2.05,ty:{y+.02:.3f},tz:{z+.06:.3f}}}")
subprocess.run(['python3','r2.py',f"{sys.argv[1]}::shots([{','.join(C)}],6,{{asp:.94}})"])
