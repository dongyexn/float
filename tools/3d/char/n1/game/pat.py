from gs import go
z="(()=>{const z=__dbg.CHR.rand();__dbg.CHR.setTop(z,'%s');z.hat='없음';z.vest='없음';z.c.pat='%s';z.c.body='#ece6d8';z.c.acc='#2f5d8a';return z})()"
go(["{hh:.25,f:[0,.3],cam:[0,.2,4],ry:.4,hr:2,z:%s}"%(z%(t,p)) for t,p in(('반팔티','줄무늬'),('반팔티','래글런'),('긴팔티','투톤'))]+["{hh:.34,f:[0,.75],cam:[0,.3,4],ry:%s,hr:%d,hat:'%s'}"%(r,h,k) for r,h,k in((2.6,2,'볼캡'),(2.6,3,'볼캡'),(2.6,2,'비니'))],'/tmp/pat.png',cols=3,px=420)
