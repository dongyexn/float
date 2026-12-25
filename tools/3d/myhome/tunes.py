# 오르골 곡 만들기: python3 tools/3d/myhome/tunes.py → tunes.json (mkplay.py가 끼운다)
# 저작권이 끝난 가락만. 음은 Mutopia Project(mutopiaproject.org) 악보의 선율을 읽어 옮기고, 반주는 오르골에 맞게 단순하게 새로 짰다
# 한 음 = [때(1/48박), 미디 음, 세기 1~9]. 끝 다섯 박은 게임이 태엽 풀리듯 느리게 친다
import re,json,os
ST=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)
def pitch(n):
    a=ST[n[0]]; r=n[1:]; return a+(1 if r=='is' else -1 if r in('es','s','f') else 0)   # es·as = 미♭·라♭
def ly(txt,rel=None):
    """릴리폰드 한 성부 → [(박, 음 또는 None, 길이)]. rel = 상대 음높이의 기준 음(없으면 절대)"""
    out=[];t=0;d=1.;prev=rel;tie=False
    for m in re.finditer(r"(r|[a-g](?:is|es|f(?![a-z])|s(?![a-z]))?)([',]*)[!?]?(\d+)?(\.*)(~)?",txt):
        n,o,l,dot,ti=m.groups()
        if l: d=4/int(l); d*=(1,1.5,1.75)[len(dot)]
        if n=='r': out.append((t,None,d)); t+=d; tie=False; continue
        p=pitch(n); up=o.count("'")-o.count(",")
        if rel is None: q=48+p+12*up
        else:
            # 가장 가까운 음이름(4도 안)
            sp='cdefgab'; ps,pm=prev; k=(sp.index(n[0])-sp.index(ps)); k=k-7 if k>3 else k+7 if k<-3 else k
            octv=(pm[1]*7+sp.index(ps)+k)//7+up; q=octv*12+p; prev=(n[0],(q,octv))
        if tie and out and out[-1][1]==q: out[-1]=(out[-1][0],q,out[-1][2]+d)
        else: out.append((t,q,d))
        t+=d; tie=bool(ti)
    return out
REL=lambda name,octv:(name,(0,octv))   # c'' = 도 옥타브 6(미디 72)
def cut(v,a,b): return [(t-a,n,d) for t,n,d in v if a-1e-6<=t<b-1e-6 and n is not None]
def lead(v,at=0,g=9): return [(at+t,n,g if abs(t-round(t))<1e-6 else g-1) for t,n,d in v if n is not None]
T={}
# 1 브람스 자장가 Op.49-4 (1868) — E♭장조 3/4
v=ly("""g8 g bes4. g8 g4 bes4 r4 g8 bes es4 d4. c8 c4 bes f8 g as4 f f8 g as4 r4 f8 as d8 c bes4 d es4 r4 es,8 es8
 es'2 c8 as8 bes2 g8 es8 as4 bes c bes2 es,8 es es'2 c8 as bes2 g8 es as4 g4 f4 es2""",REL('c',6))
C={'E':(51,58,67),'B':(53,58,65),'A':(56,63,68)}; ev=lead(v)
for i,c in enumerate('EEEEBBBEAEBEAEBE'):
    a,b,d=C[c]; o=1+3*i; ev+=[(o,a+12,5)]+([(o+1,b+12-(12 if b+12>72 else 0),3),(o+2,d,3)] if i<15 else [(o+1,70,3),(o+2,75,4)])
T['brahms']=dict(n='자장가',by='브람스',bpm=74,sh=3,ev=ev)
# 2 엘리제를 위하여 WoO 59 (1810) — a단조 3/8. 1박 = 8분음표
A="e''16 dis'' e'' dis'' e'' b' d'' c'' a'8 r16 c' e' a' b'8 r16 e' gis' b' c''8 r16 e' e'' dis'' e'' dis'' e'' b' d'' c'' a'8 r16 c' e' a' b'8 r16 e' c'' b' "
B="a'8 r16 b' c'' d'' e''8. g'16 f'' e'' d''8. f'16 e'' d'' c''8. e'16 d'' c'' b'8 r16 e' e'' r r e'' e''' r r dis'' e''8 r16 dis'' "
v=ly(A+"a'4 "+A+B+A+"a'4."); ev=lead([(t*2,n,d*2) for t,n,d in v]); LA,LE,LC,LG=(57,64,69),(52,64,68),(60,67,72),(55,67,71)
def lh(o,c): return [(o,c[0]+12,4),(o+.5,c[1],3),(o+1,c[2],3)]
def aa(o): return lh(o+4,LA)+lh(o+7,LE)+lh(o+10,LA)+lh(o+16,LA)+lh(o+19,LE)
ev+=aa(0)+lh(22,LA)+aa(24)+lh(46,LA)
ev+=lh(49,LC)+lh(52,LG)+lh(55,LA)+lh(58,LE)+aa(66)+lh(88,LA)
T['elise']=dict(n='엘리제를 위하여',by='베토벤',bpm=126,sh=0,ev=ev)
# 3 파헬벨 캐논 — D장조 4/4. 바이올린 첫 성부의 앞 네 마디 + 두 번째 넷 + 이름난 32분음표 네 마디
V="""fis4 e d cis b a b cis d cis b a g fis g e d8 fis a g fis d fis e d b d a' g b a g fis d e cis' d fis a a, b g a fis d d' d8. cis16
 d cis d d, cis a' e fis d d' cis b cis fis a b g fis e g fis e d cis b a g fis e g fis e d e fis g a e a g fis b a g a g fis e d b b' cis d cis b a g fis e b' a b a g
 fis8 fis' e4 r8 d fis4 b a b cis d8 d, cis4 r8 b d4 d4. d8 d g e a a16 fis32 g a16 fis32 g a a, b cis d e fis g fis16 d32 e fis16 fis,32 g a b a g a fis g a
 g16 b32 a g16 fis32 e fis e d e fis g a b g16 b32 a b16 cis32 d a b cis d e fis g a fis16 d32 e fis16 e32 d e cis d e fis e d cis d16 b32 cis d16 d,32 e fis g fis e fis d' cis d
 b16 d32 cis b16 a32 g a g fis g a b cis d b16 d32 cis d16 cis32 b cis d e d cis d b cis d8"""
v=ly(V,REL('c',6)); Q=[(50,57,66),(57,64,73),(59,66,74),(54,61,69),(55,62,71),(50,57,66),(55,62,71),(57,64,73)]
ev=lead(cut(v,0,16))+lead(cut(v,16,32),16,8)+lead(cut(v,64,80.4),32,8); m1=cut(v,8,16); ev+=[(16+t,n,4) for t,n,d in m1]
for k in range(48):
    a,b,c=Q[k%8]; ev+=[(k,a+12,5)]+([(k+.5,b+(12 if b<60 else 0),3)] if k<16 else [])
ev+=[(48,62,6),(48,69,4),(48.0,78,6)]
T['canon']=dict(n='캐논',by='파헬벨',bpm=66,sh=0,ev=ev)
# 4 사티 짐노페디 1번 (1888) — D장조 3/4
v=ly("""r4 fis a g fis cis b cis d a2. fis2.~ fis2.~ fis2.~ fis2. r4 fis' a g fis cis b cis d a2. cis2. fis2. e,2.""",REL('c',6)); L=max(t+d for t,n,d in v); ev=lead(cut(v,0,24))+lead(cut(v,24,L),18)
ch=[(55,62,66),(50,61,66)]*6; 
for i in range(13):
    if i<11: c=[(55,(59,62,66)),(50,(57,61,66))][i%2]
    if i==10: c=(54,(57,61,66))
    if i==11: c=(59,(59,62,66))
    if i==12: c=(52,(59,62,67))
    ev+=[(3*i,c[0]+12,5)]+[(3*i+1+.04*j,n,3) for j,n in enumerate(c[1])]
ev+=[(39,62,5),(39.08,69,4),(39.16,74,4),(39.24,78,5)]
T['gymno']=dict(n='짐노페디',by='사티',bpm=72,sh=3,ev=ev)
# 5 쇼팽 야상곡 Op.9-2 (1832) — E♭장조 12/8. 1박 = 8분음표
v=ly("bf8 g'4.~ g8 f g f4. ef4 bf8 g'4 c,8 c'4 g8 bf4. af4 g8 f4. g4 d8 ef4. c4. bf8 d' c bf16 af g af c, d ef4.~ ef4",REL('c',6)); ev=lead([(t*2,n,d*2) for t,n,d in v])
G=[(51,(67,70)),(51,(68,74)),(51,(67,70)),(50,(67,70)),(48,(64,70)),(48,(64,72)),(53,(65,70)),(53,(65,68)),(46,(65,68)),(47,(65,71)),(48,(63,67)),(45,(63,66)),(46,(63,68)),(46,(62,68)),(51,(67,70)),(51,(67,70))]
for i,(b,(x,y)) in enumerate(G): o=1+3*i; ev+=[(o,b+12,5),(o+1,x-(12 if x>70 else 0),3),(o+2,y-(12 if y>72 else 0),3)]
ev+=[(49,63,5),(49.1,70,4),(49.2,75,5)]
T['noct']=dict(n='야상곡',by='쇼팽',bpm=122,sh=0,ev=ev)
# 6 고요한 밤 (그루버 1818) — B♭장조 6/8. 1박 = 8분음표
v=ly("f'8. g'16 f'8 d'4. f'8. g'16 f'8 d'4. c''4 c''8 a'4. bes'4 bes'8 f'4. g'4 g'8 bes'8. a'16 g'8 f'8. g'16 f'8 d'4. g'4 g'8 bes'8. a'16 g'8 f'8. g'16 f'8 d'4. c''4 c''8 ees''8. c''16 a'8 bes'4. d''4. bes'8. f'16 d'8 f'8. ees'16 c'8 bes2."); ev=lead([(t*2,n+12,d*2) for t,n,d in v])
H={'B':(58,62,65),'F':(53,60,63),'E':(51,58,67)}
for i,c in enumerate('BBBBFFBBEEBBEEBBFFBBBFB'):
    a,b,d=H[c]; o=3*i; ev+=[(o,a+(12 if a<56 else 0),5),(o+1,b+(12 if b<60 else 0),3),(o+2,d,3)]
ev+=[(69,58,5),(69,65,4),(69,74,5)]
T['night']=dict(n='고요한 밤',by='그루버',bpm=108,sh=3,ev=ev)
if __name__=='__main__':
    D=os.path.dirname(os.path.abspath(__file__)); R={}
    for k,o in T.items():
        s={}
        for t,n,g in o['ev']: q=(round(t*48),n+o['sh']); s[q]=max(s.get(q,0),g)
        e=[x for (t,n),g in sorted(s.items()) for x in (t,n,g)]; R[k]=dict(n=o['n'],by=o['by'],bpm=o['bpm'],e=e)
        L=max(e[::3])/48; print(k,o['n'],'%.1f박 %.0f초'%(L,L*60/o['bpm']),'음',min(e[1::3]),max(e[1::3]),len(e)//3,'개')
    json.dump(R,open(D+'/tunes.json','w'),ensure_ascii=False,separators=(',',':')); print(os.path.getsize(D+'/tunes.json'))
