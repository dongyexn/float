"""교복(2027-01-02): 동복·춘추복·하복. 블레이저·니트 조끼·셔츠·넥타이·주름치마·슬랙스는 모두 옷장에 있는 것을 쓰고, 여기서는 그 겉면에 붙는 교표(방패+구름)와 이름표만 짓는다.
 교표 자리는 사용자가 정한 가슴 로고 기준(dobok.LOGO)이고, 블레이저는 깃을 피해 가슴 주머니 위, 이름표는 반대쪽 같은 높이. python3 jacket.py 블레이저 뒤에: python3 uniform.py"""
import sys;sys.argv=sys.argv[:1]
from onep import *
LOGO=(.0880,.5240)
def outer(k):
    q=J['outer'][k];p=U(q['p'],'<i2').reshape(-1,3)/16384.;jb=U(q['jb'],'<i2').reshape(-1,4)/16384.;I=U(q['i'],'<u2').reshape(-1,3);I=I[jb[I][:,:,3].max(1)<.3];u,v=np.unique(I,return_inverse=True);g=lambda k,T_,w,s:(U(q[k],T_).reshape(-1,w)[u]/s)
    T=Tee(dict(p=p[u].ravel(),n=g('n','i1',3,127.).ravel(),i=v.reshape(-1),j=g('j','u1',4,1).astype(int).ravel(),w=g('w','<u2',4,65535.).ravel()));T.g=g('g','u1',1,255.).ravel();return exact(T)
def knit():
    D['니트조끼']=tee('니트조끼');return exact(mk('니트조끼'))
def crest(T,x,y,s):return [out(join([shield(T,x,y,s*1.16,of=.0004)]),T),out(join([shield(T,x,y,s,of=.0018)]),T),out(join([emblem(T,x,y-.0004,.66*s,of=.0038)]),T)]
def main():
    O={}
    for t,T,x,y,s in(('겉',outer('블레이저'),.1050,.4960,1.12),('조끼',knit(),.0700,.5060,1.10),('셔츠',exact(mk('반팔티')),*LOGO,1.10)):
        for n,g in zip(('교표단','교표','교표구름'),crest(T,x,y,s)):O[t+n]=g
        O[t+'이름표']=out(join([patch(T,-x,y,.0400,.0132,th=.0028,rd=.09,rt=.09,nu=11,nv=9)]),T)
        O[t+'이름']=out(join([patch(T,-x+dx,y,.0062,.0062,th=.0040,rd=.3,rt=.3,nu=7,nv=7) for dx in(-.0095,0,.0095)]),T)   # 세 글자 자리
        print(t,T.at(x,y)[0].round(4),T.at(-x,y)[0].round(4))
    return O
if __name__=='__main__':
    O=main();j=json.load(open(GJ));j['one']['교복']=O;json.dump(j,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:len(U(b['p'],'<i2'))//3 for k,b in O.items()})
