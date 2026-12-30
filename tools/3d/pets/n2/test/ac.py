import subprocess,sys
L='mix shiba jindo corgi poodle bichon dachs husky golden bull kshort siam persian munch fold'.split()
def go(o,L,V):
    C=','.join(f"{{n:'{n}',c:0,a:'{a}',sec:2.5,ry:{ry},el:{el},ds:3.5,ty:.42{v}}}" for n in L for a,ry,el,v in V);subprocess.run(['python3','r2.py',f"{o}::shots([{C}],10,{{asp:1.2}})"],stdout=subprocess.DEVNULL)
V=[('stand',2.45,.25,''),('walk',.8,.12,',v:.6'),('lie',.6,.2,''),('sleep',.6,.2,''),('paw',.5,.12,'')]
go('ac0.png',L[:10],V);go('ac1.png',L[10:],V)
