"""카라 니트(2027-01-02): 니트 몸판(knit.py) 그대로, 카라티 깃·앞단의 함수(n1/shirt2/build.py)를 니트 겉면에서 다시 푼다. 결과: n1game.json shirt2['카라니트'].
   레퍼런스: 끝이 뾰족한 도톰한 깃이 목 앞에서 V로 벌어지고, 골 단으로 짠 짧은 앞단에 작은 단추 셋. 순서: knit.py → polo.py"""
import sys;sys.argv=sys.argv[:1]
from onep import *
def build():
    T=Tee(tee('니트'));T.g=np.array(tee('니트')['g']);C=S['col'];fr=S['fr'] if 'fr' in S else dict(hw=.0135,th=.0030,ny=40,by=[],br=.0088)
    cp=dict({k:v for k,v in C.items() if k not in('tip','ta','tr','arc','pw','under')},t0=.060,smooth=3,wb=.0215,ws=.0250,wt=.0430,hf=.0024,hs=.0046,hb=.0066,lift=.0058,gap=.0040,roll=.0030,tipx=.62)
    pl,bt=S['front'](T,dict(hw=.0130,th=.0030,ny=14,by=[.5640,.5370,.5100],br=.0054,y1=.4900,slit=(0,1,0)));return T,{'깃':S['collar'](T,cp),'깃조끼':S['collar'](T,dict(cp,gap=.0265,lift=.0,roll=.001,wt=.036)),'앞단':pl,'단추':bt}
if __name__=='__main__':
    T,o=build();J=json.load(open(GJ));J['shirt2']['카라니트']={k:out(b,T) for k,b in o.items()};json.dump(J,open(GJ,'w'),ensure_ascii=False,separators=(',',':'));print({k:(len(b['p'])//3,len(b['i'])//6) for k,b in o.items()})
