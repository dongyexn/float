import subprocess,sys
# python3 sitv.py out act n:c ...
o,a,*L=sys.argv[1:];C=[]
for l in L:
    n,c=(l.split(':')+['0'])[:2];C+=[f"{{n:'{n}',c:{c},a:'{a}',sec:3,ry:{ry},el:.12,ds:2.7,ty:.48}}" for ry in(.55,0,1.57,2.6)]
subprocess.run(['python3','r2.py',f"{o}::shots([{','.join(C)}],4,{{asp:1.1}})"])
