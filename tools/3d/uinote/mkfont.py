"""UI 글꼴 만들기: 학교안심 둥근미소(KERIS, SIL OFL 1.1) R·B → MisoM.woff2·MisoB.woff2
   python3 mkfont.py R.woff2 B.woff2      (받는 곳: github.com/projectnoonnu/2408-5)
   · 몽글몽글과 같은 글자(KS 완성형 2350자 + 기호)만 남긴다 · R은 작은 글씨에서 얇아 획을 EM만큼 굵힌다(윤곽점 구조는 그대로)
   필요: pip install fonttools brotli freetype-py"""
import sys,io,ctypes,freetype as ft
from fontTools.ttLib import TTFont
from fontTools import subset
EM=20
KEEP=''.join(bytes([a,b]).decode('euc-kr') for a in range(0xB0,0xC9) for b in range(0xA1,0xFF))+''.join(map(chr,range(32,127)))+'·×÷–—‘’“”…•←→↑↓○●◎△▲▽▼□■☆★♡♥♪♬℃°±½¼¾㎡、。「」『』〈〉《》ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣㄲㄸㅃㅆㅉㅐㅔㅒㅖ©'
def make(src,out,em):
    f=TTFont(src);o=subset.Options();o.flavor=None;o.hinting=False;o.layout_features=['kern'];o.name_IDs=[0,1,2,3,4,5,6,13,14];o.notdef_outline=True
    s=subset.Subsetter(o);s.populate(text=KEEP);s.subset(f)
    if em:
        f.flavor=None;b=io.BytesIO();f.save(b);b.seek(0);face=ft.Face(b);gl=f['glyf']
        for i,n in enumerate(f.getGlyphOrder()):
            g=gl[n]
            if g.isComposite() or not g.numberOfContours:continue
            face.load_glyph(i,ft.FT_LOAD_NO_SCALE|ft.FT_LOAD_NO_HINTING);O=face.glyph.outline
            # 1/64 단위로 계산되므로 키워서 굵히고 되돌린다
            K=16;m=ft.Matrix(K*0x10000,0,0,K*0x10000);ft.FT_Outline_Transform(ctypes.byref(O._FT_Outline),ctypes.byref(m));ft.FT_Outline_Embolden(ctypes.byref(O._FT_Outline),em*K);P=O.points
            assert len(P)==len(g.coordinates)
            for k,(x,y) in enumerate(P):g.coordinates[k]=(round(x/K-em/2),round(y/K-em/2))
            g.recalcBounds(gl)
        for n,(w,l) in list(f['hmtx'].metrics.items()):f['hmtx'].metrics[n]=(w,getattr(gl[n],'xMin',l) if gl[n].numberOfContours else l)
    f.flavor='woff2';f.save(out);print(out,len(f.getBestCmap()))
if __name__=='__main__':make(sys.argv[1],'MisoM.woff2',EM);make(sys.argv[2],'MisoB.woff2',0)
