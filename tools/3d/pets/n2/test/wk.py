import subprocess,sys
o,*L=sys.argv[1:];C=[]
for l in L:
    n,v=l.split(':')
    for k in range(8):C.append(f"{{n:'{n}',v:{v},ph:{k/8},ry:1.57,ds:{4.0 if n in('dachs','golden') else 3.6},ty:.46,el:.02}}")
subprocess.run(['python3','r2.py',f"{o}::strip([{','.join(C)}],8)"])
