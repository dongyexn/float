"""모든 옷×20품종 앉은 뒤·앞을 그림으로 펼친다: python3 allback.py → /tmp/w/s00.png… (scan.py는 구멍만 세므로 겹쳐 뚫림·밑단 휨은 이 그림을 눈으로 본다)"""
import subprocess,json,sys
N='mix shiba jindo corgi poodle bichon malt pom shih dachs chi beagle husky golden kshort siam rblue persian munch fold'.split()
W=[(k,0) for k in range(22)]+[(15,1),(15,2),(19,1),(19,2)]
W=[w for w in W if w[0] not in (4,)]
a=[]
for t,(ry,el) in enumerate([(2.7,.45),(.6,.1)]):
    C=[dict(n=n,c=0,a='sit',v=0,sec=1.3,ry=ry,el=el,ds=1.9,ty=.42,w={'st':list(w)}) for w in W for n in N]
    for i in range(0,len(C),120):
        a+=[f'/tmp/w/s{t}{i//120}.png',f'shots({json.dumps(C[i:i+120])},20,{{asp:2.0}})']
import os
for j in range(0,len(a),2):
    if not os.path.exists(a[j]):subprocess.run(['python3','w.py']+a[j:j+2])
