# 브랜드 간판 글자 윤곽: 64칸 안에 맞춘 경로와 폭(간판 높이 기준)
# npm i @fontsource/josefin-sans @fontsource/cinzel @fontsource/jost @fontsource/black-han-sans 한 폴더에서 돌리면 brand.json이 나온다 → kmod.js FR.addG({...})에 붙인다
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
import glob,json,re
def load(n,w,chars):
    out={}
    for p in sorted(glob.glob(f'node_modules/@fontsource/{n}/files/{n}-*-{w}-normal.woff2')):
        f=TTFont(p);c=f.getBestCmap()
        for ch in chars:
            if ord(ch) in c and ch not in out:out[ch]=(f,c[ord(ch)])
    return out
class P(BasePen):
    def __init__(s,gs,fx,fy):super().__init__(gs);s.o=[];s.fx=fx;s.fy=fy
    def t(s,p):return '%d %d'%(round(s.fx(p[0])*10),round(s.fy(p[1])*10))
    def _moveTo(s,p):s.o.append('M'+s.t(p))
    def _lineTo(s,p):s.o.append('L'+s.t(p))
    def _curveToOne(s,a,b,c):s.o.append('C'+s.t(a)+' '+s.t(b)+' '+s.t(c))
    def _qCurveToOne(s,a,b):s.o.append('Q'+s.t(a)+' '+s.t(b))
    def _closePath(s):s.o.append('Z')
R={}
for tag,n,w,chars,cap in [('A','josefin-sans',600,'THECIRUS',41),('B','cinzel',600,'MISTRALHOE',38),('C','jost',600,'NIMBUSALOTE',40),('K','black-han-sans',400,'모텔은하수구름아울렛바람골시장',0)]:
    G=load(n,w,chars);assert all(c in G for c in chars),[c for c in chars if c not in G]
    for ch in dict.fromkeys(chars):
        f,g=G[ch];gs=f.getGlyphSet();bp=BoundsPen(gs);gs[g].draw(bp);x0,y0,x1,y1=bp.bounds
        if cap:
            b2=BoundsPen(gs);gs[G['H' if 'H' in G else 'I'][1]].draw(b2);H=b2.bounds[3];k=cap/H;cy=H/2
        else:H=f['head'].unitsPerEm*.86;k=48/H;cy=f['head'].unitsPerEm*.36
        cx=(x0+x1)/2;adv=gs[g].width
        pen=P(gs,lambda x:32+(x-cx)*k,lambda y:32-(y-cy)*k);gs[g].draw(pen)
        # [경로, 폭, 왼쪽에서 가운데까지] — 폭은 글자 높이(cap/한글 48칸) 배수
        R[tag+ch]=[''.join(pen.o),round(adv/H,3),round(cx/H,3)]
json.dump(R,open('brand.json','w'),ensure_ascii=False,separators=(',',':'));print(len(R),len(open('brand.json').read()))
