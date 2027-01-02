"""치마(2026-12-27): 롱·숏은 A라인(부드러운 주름), 테니스는 칼주름. 완성 자리에 한 바퀴를 바로 그린다. 허리~엉덩이는 바지(jeans)와 같은 단면이라 윗옷·넣어 입기가 그대로 맞는다.
 python3 skirt.py → ../n1game.json의 n2.skirts. 모양은 SK의 숫자만 고친다"""
import numpy as np,json,base64
from body import sm
from pants import FIT,GJ,ZC
b64=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
T=FIT['jeans']
# 단면(높이별): hx 옆 반폭, F 앞, B 뒤
# 2026-12-28 사용자: 스커트 전체적으로 통 줄이기
SK={'롱스커트':dict(hem=.1330,y=[.340,.318,.290,.240,.180,.1330],hx=[.1212,.1242,.1295,.1385,.1475,.1555],F=[.1862,.1882,.1908,.1948,.1990,.2025],B=[.0072,.0054,.0020,-.0025,-.0072,-.0110],fold=(14,.0080),tuck=1,dy=.0090),   # 핀턱에서 풀리는 롱 플레어
 '티어드 스커트':dict(hem=.1330,y=[.340,.318,.290,.240,.180,.1330],hx=[.1212,.1236,.1280,.1360,.1435,.1500],F=[.1862,.1878,.1900,.1935,.1970,.2000],B=[.0072,.0058,.0030,-.0008,-.0050,-.0085],fold=(9,.0020),lay=((.2720,13),(.2030,16),(.1330,19)),dy=.0090),   # 세 겹이 실제로 겹쳐 떨어진다(사용자 2026-12-29: 이음부가 아쉽다). 윗단은 윗옷 밑단이 놓이는 자리라 차분하게
 '테니스 스커트':dict(hem=.2080,y=[.340,.318,.290,.255,.2080],hx=[.1214,.1256,.1328,.1420,.1520],F=[.1862,.1892,.1932,.1980,.2030],B=[.0072,.0042,.0002,-.0050,-.0105],pleat=(24,.0084),dy=.0100),
 # 숏 후보(2026-12-29 사용자: 숏스커트 다른 거 없냐)
 '벌룬 스커트':dict(hem=.1940,y=[.340,.318,.290,.255,.1940],hx=[.1212,.1230,.1262,.1300,.1325],F=[.1862,.1866,.1868,.1868,.1868],B=[.0072,.0060,.0040,.0024,.0012],fold=(12,.0010),puff=(.2380,.0225,.0410),dy=.0085),   # 천 격자는 A라인, 부푼 모양은 그 위에 얹은 두께라 걷거나 앉아도 꺼지지 않는다(2026-12-29 사용자: 무슨 기저귀네)
 # 간호사 원피스의 치마(2026-12-31 한벌옷): 무릎 길이의 좁은 A라인. 옷장 하의 목록에는 없다
 '간호 스커트':dict(hem=.1760,y=[.340,.318,.290,.255,.215,.1760],hx=[.1212,.1234,.1284,.1356,.1428,.1490],F=[.1862,.1876,.1892,.1912,.1934,.1955],B=[.0072,.0060,.0040,.0015,-.0012,-.0035],fold=(5,.0022),plain=1,dy=.0095),
 # 장삼(승복)의 아랫자락(2026-12-31 한벌옷): 발목까지 곧게 떨어지고 주름이 얕다. 옷장 목록에는 없다
 '장삼 자락':dict(hem=.0900,y=[.340,.318,.290,.240,.180,.130,.0900],hx=[.1212,.1240,.1288,.1360,.1425,.1475,.1510],F=[.1862,.1880,.1900,.1935,.1965,.1990,.2005],B=[.0072,.0056,.0030,-.0008,-.0040,-.0066,-.0084],fold=(7,.0026),plain=1,dy=.0090),
 # 프릴 수영복의 치마(2027-01-01): 짧은 세 단이 아래로 갈수록 넓어진다. 옷장 목록에는 없다
 '프릴 물치마':dict(hem=.2080,y=[.340,.318,.290,.255,.2080],hx=[.1214,.1262,.1345,.1440,.1545],F=[.1862,.1896,.1940,.1990,.2045],B=[.0072,.0038,-.0006,-.0060,-.0118],fold=(9,.0020),lay=((.3070,14),(.2580,17),(.2080,20)),dy=.0080,wb=(.1100,.1752,.0174)),
 # 한복 치마(2027-01-01): 저고리 밑(.392)에서 바로 부풀어 발등까지. 허리단이 없고 촘촘히 잡은 주름이 아래로 풀린다. 옷장 목록에는 없다
 '한복 치마':dict(hem=.0800,full=1,hb=1,y=[.392,.380,.366,.340,.318,.290,.240,.180,.130,.0800],hx=[.1200,.1290,.1380,.1520,.1620,.1710,.1810,.1880,.1905,.1915],F=[.1960,.2010,.2060,.2150,.2220,.2290,.2370,.2420,.2440,.2445],B=[.0000,-.0050,-.0100,-.0190,-.0260,-.0330,-.0420,-.0480,-.0505,-.0515],fold=(22,.0070),dy=.0095),
 # 산타 치마(2027-01-01): 허리부터 한 장으로 퍼지는 짧은 A라인(허리 굴곡 없음 — 사용자), 밑단에 폭신한 흰 털단(색은 char.js pantG). 옷장 목록에는 없다
 '산타 스커트':dict(hem=.2050,full=1,y=[.392,.366,.340,.290,.2050],hx=[.1160,.1268,.1350,.1472,.1640],F=[.1880,.1948,.1990,.2048,.2120],B=[.0075,.0002,-.0040,-.0096,-.0170],fold=(7,.0040),plain=1,fur=.0340,dy=.0095),
 # 하와이안 원피스(2027-01-02): 산타 치마처럼 허리 굴곡 없이, 오버핏 몸판에서 바로 넓게 퍼지고(사용자: 통 크게, 하늘하늘) 밑단에 물결 프릴 한 단(rf, 색은 char.js pantG). 옷장 목록에는 없다
 '하와이 스커트':dict(hem=.1950,full=1,y=[.392,.366,.340,.290,.1950],hx=[.1568,.1640,.1712,.1845,.2085],F=[.2336,.2400,.2462,.2580,.2800],B=[-.0398,-.0465,-.0532,-.0655,-.0885],fold=(9,.0120),plain=1,fur=.0350,rf=1,dy=.0090),
 # 휴양 원피스의 치마(2027-01-02 사용자 사진): 맨몸 위 셔링 몸판에서 바로 이어지는 긴 세 단. 단은 겹치지 않고 이음선에서 잔주름을 잡아 잇는다(gs). 옷장 목록에는 없다
 '휴양 스커트':dict(hem=.1100,y=[.340,.318,.290,.240,.180,.1100],hx=[.1196,.1252,.1316,.1404,.1495,.1600],F=[.1836,.1884,.1934,.1996,.2058,.2128],B=[.0098,.0052,.0000,-.0062,-.0128,-.0204],fold=(9,.0020),lay=((.2960,17),(.2100,21),(.1100,25)),gs=1,dy=.0080,wb=(.1130,.1764,.0161)),
 # 멜빵 원피스의 치마(2027-01-02 사용자 사진): 허리단 밑에서 주름 없이 곧게 퍼지는 긴 A라인. 박음선(가운데·옆주머니·밑단)은 char.js skMat st. 옷장 목록에는 없다
 '멜빵 스커트':dict(hem=.1340,full=1,nb=1,y=[.392,.384,.366,.340,.290,.240,.180,.1340],hx=[.1240,.1252,.1281,.1330,.1425,.1510,.1600,.1665],F=[.1918,.1926,.1948,.1982,.2045,.2100,.2160,.2200],B=[.0018,.0010,-.0012,-.0048,-.0110,-.0165,-.0225,-.0265],fold=(6,.0030),plain=1,dy=.0095),
 '체크 스커트':dict(hem=.2060,y=[.340,.318,.290,.255,.2060],hx=[.1212,.1236,.1290,.1370,.1470],F=[.1862,.1876,.1892,.1912,.1935],B=[.0072,.0060,.0040,.0015,-.0015],fold=(5,.0022),plain=1,dy=.0095)}
def lump(p,f=1.):   # 털 뭉치의 고르지 않은 결(0~1)
    p=np.asarray(p)*f;s=np.sin;return .5+.30*s(p[:,0]*330+2*s(p[:,1]*210))*s(p[:,1]*390+p[:,2]*120)*1.3+.28*s(p[:,2]*350+1.7*s(p[:,0]*190))*s(p[:,0]*240-p[:,1]*310+1)
def sec(q,y):
    u=(.36-y)/.28;g=lambda a:a[0]+(a[1]-a[0])*u+a[2]*4*u*(1-u);t=sm(.347,.361,y);o=[]
    if q.get('full'):return [np.interp(y,q['y'][::-1],q[c][::-1]) for c in('hx','F','B')]
    for k,w in zip('xfb',q.get('wb',(.1130,.1820,.0135))):
        a=g(T[k]);a=a+(w-a)*t;b=np.interp(y,q['y'][::-1],q[{'x':'hx','f':'F','b':'B'}[k]][::-1]);o.append(np.where(y>.340,a,b))
    return o
M=24   # 천 격자(char.js skSim): 둘레 칸 수. 줄은 허리 세 줄(골반에 붙음) + 아래로
def lattice(q):
    n=max(5,int(round((.340-q['hem'])/.030)));ys=np.r_[.392,.366,np.linspace(.340,q['hem'],n+1)];th=np.arange(M)/M*2*np.pi;S,C=np.sin(th),np.cos(th);L=[]
    for y in ys:
        hx,F,B=[float(v) for v in sec(q,np.array(y))];zc,b=(F+B)/2,(F-B)/2;e=2.55-.30*float(sm(.33,.24,y));r=(np.abs(S/hx)**e+np.abs(C/b)**e)**(-1/e);
        # 격자는 주름의 가장 안쪽 면: 이 면이 다리에 부딪히면 주름 골이 다리를 파고들지 않는다
        t=np.clip((.338-y)/(.338-q['hem']),0,1);o=-.45*q['pleat'][1]*(.10+.90*t**.85)*(y<.339) if 'pleat' in q else -.9*q['fold'][1]*t**1.15-(.0068*t if 'box' in q else 0);nx=S/hx*np.abs(S/hx)**(e-2);nz=C/b*np.abs(C/b)**(e-2);l=np.hypot(nx,nz);L.append(np.stack([r*S+nx/l*o,0*th+y,zc+r*C+nz/l*o],1))
    return ys,np.array(L)
def build(nm):
    q=SK[nm];hem=q['hem'];ys=np.r_[np.linspace(.392,.340,7)[:-1],np.linspace(.340,hem,int(round((.340-hem)/q['dy']))+1)]
    BT,LY,TK,PF,WR='box' in q,'lay' in q,'tuck' in q,'puff' in q,'plain' in q;SE=WR or 'gs' in q   # SE: 둘레 눈금이 한 바퀴 도는 자리의 점을 겹친다(무늬가 한 칸에 몰린 세로줄이 생기지 않게)
    ins=lambda a,near:np.sort(np.r_[[v for v in ys if min(abs(v-w) for w in a)>near],a])[::-1]
    if BT:ys=ins([.3672,.3660,.3648,.3636,.3166,.3154,.3142,.3130,.3120,.3106,.3080,hem+.0125,hem+.0113,hem+.0101],.0024)   # 허리단 · 넓은 단
    if 'hb' in q:ys=ins([hem+.0125,hem+.0113,hem+.0101],.0022)
    if TK:ys=ins([.3672,.3660,.3648,.3636,.3600,hem+.0125,hem+.0113,hem+.0101],.0022)
    if PF:   # 옆선은 밑동(yb)까지 내려와 반지름 rb로 둥글게 말려 들어간다. 다리를 조이지 않는다
        yb,rb,rv=q['puff'];ys=np.r_[ys[(ys>.3642)&(np.abs(ys-.366)>.0022)],.3672,.3660,.3648,.3636,.3618,.3590,.3550,np.linspace(.350,yb,14)];ys=np.sort(ys)[::-1];nb_=len(ys);ph=np.linspace(0,1,15)[1:]*np.deg2rad(132);ys=np.r_[ys,yb-rv*np.sin(ph)]
    if WR:ys=ins([.3672,.3660,.3648,.3636,hem+.0125,hem+.0113,hem+.0101],.0022)
    FU=q.get('fur')
    if FU:ys=np.sort(np.r_[ys[ys>hem+FU+.004],hem+FU+.0012,hem+FU*(1-np.cos(np.linspace(0,np.pi,11)))/2])[::-1]   # 털단
    RL=None
    if LY:   # 겹친 단: 단마다 위에서 펼쳐져 내려오고, 끝을 안으로 접은 뒤 그 밑에서 다음 단이 나온다
        RL=[(y,-1,0,0) for y in ys if y>.3642 and min(abs(y-v) for v in(.3672,.3660,.3648))>.0022]+[(v,-1,0,0) for v in(.3672,.3660,.3648)];RL=sorted(set(RL),key=lambda r:-r[0]);top=.3636
        for i,(bt,_n) in enumerate(q['lay']):
            m_=max(4,int(round((top-bt)/q['dy'])));vs=np.r_[0,.06,.13,np.linspace(.22,1,m_)]
            if 'gs' in q:
                RL+=[(top-(top-bt)*v,i,v,0) for v in np.r_[0,.025,.06,.11,np.linspace(.18,.93,m_),.975,1][(1 if i else 0):]];top=bt;continue
            RL+=[(top-(top-bt)*v,i,v,0) for v in vs]
            if i<len(q['lay'])-1:RL+=[(bt-.0015,i,1,1),(bt-.0008,i,1,2),(bt+.0035,i,1,3)];top=bt+.0080
        ys=np.array([r[0] for r in RL])
    if 'pleat' in q:
        n,dp=q['pleat'];u=np.array([0,.30,.62,.90,.965]);of=np.array([-1.,-.60,-.26,0,-.62]);kk=np.array([.72,.93,1.,1.,.74]);th=(np.arange(n)[:,None]+u-.45).ravel()/n*2*np.pi;of=np.tile(of,n);kk=np.tile(kk,n)
    elif BT:
        n,dp=q['fold'];SM=[]   # 맞주름은 다섯 줄(BX)이 밑으로 갈수록 벌어진다
        wr=lambda a:(np.asarray(a)+np.pi)%(2*np.pi)-np.pi;BX=[-1.6,-1.3,-1.,-.86,0,.86,1.,1.3,1.6];pa=[(float(wr(a)),c) for a in q['box'] for c in BX];ad=np.array([wr(a+d) for a in SM for d in(-.014,0,.014)])
        base=wr(np.arange(84)/84*2*np.pi);base=np.array([v for v in base if np.abs(wr(v-np.array(q['box']))).min()>.185])
        al=sorted([(v,v,9.) for v in np.r_[base,ad]]+[(a+c*.03,a,c) for a,c in pa]);th=np.array([v[0] for v in al]);ta=np.array([v[1] for v in al]);tc=np.array([v[2] for v in al]);kk=None
        near=lambda a:np.abs(wr(th-a));of=np.cos(n*(th-np.pi/6))*(.7+.3*np.cos(th))
    else:
        n,dp=q['fold'];m=177 if 'gs' in q else 176 if LY else 153 if WR else 152;th=np.arange(m)/(m-1 if SE else m)*2*np.pi;kk=None;a=n*th+.55*np.sin(2*th+.6)+.35*np.sin(3*th);of=np.cos(a)
        ga=lambda s_:np.cos(30*th+1.1*np.sin(3*th+s_)+.7*np.sin(5*th+2*s_))*(.75+.25*np.sin(4*th+s_))   # 셔링: 폭이 고르지 않은 잔주름
    P=[];K=[];m=len(th);TH=[]
    for ri,y in enumerate(ys):
        ydz=0
        if BT:bx=np.clip((.3125-y)/(.3125-hem),0,1);ed=.150 if y>.3136 else .010+.150*bx**.85;th=np.where(tc<5,ta+np.where(np.abs(tc)<=1,tc*ed,np.sign(tc)*(ed+(.185-ed)*(np.abs(tc)-1)/.9)),ta)
        S,C=np.sin(th),np.cos(th);TH.append(th)
        hx,F,B=[float(v) for v in sec(q,np.array(y))];zc,b=(F+B)/2,(F-B)/2;e=2.55-.30*float(sm(.33,.24,y));r=(np.abs(S/hx)**e+np.abs(C/b)**e)**(-1/e);t=np.clip((.338-y)/(.338-hem),0,1)
        nx=S/hx*np.abs(S/hx)**(e-2);nz=C/b*np.abs(C/b)**(e-2);l=np.hypot(nx,nz);nx,nz=nx/l,nz/l;k=np.ones(m)
        if 'pleat' in q:d=dp*(.10+.90*t**.85)*(y<.341);o=(of+.55)*d;k=1-(1-kk)*min(1,t*5)
        elif BT:
            o=of*dp*t**1.2;k=1-.06*t*np.clip(-of,0,1)
            if y>.3642:o=o+.0010;k=k*(.70 if abs(y-.3648)<.0004 else 1)     # 허리단
            elif y>.3630:k=k*.72
            else:
                yk=y>.3136;inn=(np.abs(tc)<.9)&(not yk);o=o+(.0005 if yk else 0)-inn*(.0010+.0078*bx**.7)-(.0008 if abs(y-.3130)<.0003 else 0)
                k=k*np.where(inn,.66-.10*(1-bx),1)*np.where((np.abs(np.abs(tc)-1)<.01)&(not yk),.90,1)*(.70 if abs(y-.3130)<.0003 else .84 if abs(y-.3154)<.0003 else 1)*(1 if yk else 1-.16*np.exp(-(.3130-y)/.006))   # 요크 · 맞주름 안쪽
            if abs(y-hem-.0113)<.0003:k=k*.76
        elif 'hb' in q:
            u=np.clip((.392-y)/(.392-hem),0,1);g=n*th+.35*np.sin(3*th+.4);tk=np.exp(-(u/.42)**2);vl=np.exp(-(np.sin(g/2)/.40)**2)
            a=12*th+.75*np.sin(2*th+.9)+.50*np.sin(3*th+2.1);am=.66+.34*np.sin(4*th+1.3)*np.cos(th+.4);fv=np.exp(-(np.sin(a/2)/.46)**2)*am*sm(.10,.75,u)
            o=-.0030*vl*tk*min(1,u*9)+(.25-1.45*fv)*dp*u**.9;k=1-.38*vl*tk-.34*fv
            if abs(y-hem-.0113)<.0003:k=k*.76
        elif TK:
            g=n*th/2;val=np.exp(-(np.abs(np.sin(g))/.26)**2);u=np.clip((.3636-y)/(.3636-hem),0,1);tk=np.clip(1-u/.34,0,1)**.7*(y<.3634)   # 핀턱: 위 3할에서 끝난다
            a=11*th+.80*np.sin(2*th+.9)+.55*np.sin(3*th+2.1);am=.62+.38*np.sin(4*th+1.3)*np.cos(th+.4);vl=np.exp(-(np.sin(a/2)/.42)**2)*am;fl=dp*np.clip((u-.06)/.94,0,1)**.95   # 그 아래는 폭과 깊이가 고르지 않은 주름: 골은 좁고 등은 넓다
            o=-.0019*val*tk+(.25-1.55*vl)*fl;k=1-.46*val*tk-.40*vl*np.clip(u*2.2,0,1)
            k=k*(1-.20*np.exp(-(.3636-y)/.0060)*(y<.3634))
            if y>.3642:o=0*th+.0010;k=np.ones(m)*(.70 if abs(y-.3648)<.0004 else 1)
            if abs(y-hem-.0113)<.0003:k=k*.74
        elif PF:   # 벌룬: 허리와 밑단에서 잔주름을 잡아 가운데가 부푼다
            u=np.clip((.3636-y)/(.3636-yb),0,1) if ri<nb_ else 1.;f=0. if ri<nb_ else ph[ri-nb_]
            # 주름은 허리와 밑단의 모아 박은 자리에서 시작해 가운데로 갈수록 사라진다. 곧게 이어지면 플리츠로 보인다
            on=1. if y<.3634 else 0.;h_=u+f/np.deg2rad(132)*.62   # 0 허리 → 1.62 밑단 안쪽
            g1=17*th+1.3*np.sin(2*th+.7)+.8*np.sin(5*th+2.0);A1=.78+.22*np.sin(3*th+1.1);w1=np.exp(-(np.sin(g1/2)/.42)**2)*A1*np.exp(-(h_/(.52+.22*np.sin(4*th+.5)))**2)
            g3=14*th+1.2*np.sin(3*th+2.6)+.7*np.sin(4*th+.3);A3=.82+.18*np.sin(2*th+2.4);w3=np.exp(-(np.sin(g3/2)/.42)**2)*A3*np.clip((h_-(.42+.20*np.sin(5*th+1.7)))/.66,0,1)**1.05
            sw_=np.sin(5*th+.8*np.sin(2*th)+1.3)*np.sin(np.pi*np.clip(h_/1.5,0,1))   # 크게 일렁이는 볼륨
            pf=.0066*np.sin(np.pi*.5*np.clip(u*1.05,0,1))**1.15
            o=on*(pf+.0020*sw_-.0068*w1-.0100*w3+.0016);k=1-on*(.52*w1+.56*w3)
            if f>0:o=o-rb*(1-np.cos(f));k=k-.20*np.clip((f-1.0)/1.3,0,1)
            k=k*(1-.22*np.exp(-(.3636-y)/.0050)*(y<.3634));ydz=on*(.0016*np.sin(5*th+.4)+.0050*w3)*np.clip(f,0,1)
            if y>.3642:o=0*th+.0010;k=np.ones(m)*(.70 if abs(y-.3648)<.0004 else 1)
        elif WR:   # 체크: 무늬가 주인공이라 옷 모양은 깨끗한 A라인
            o=of*dp*t**1.2;k=(1-.10*t*np.clip(-of,0,1))*(1-.18*np.exp(-(.3636-y)/.0055)*(y<.3634))
            if 'nb' in q:k=(1-.10*t*np.clip(-of,0,1))*(1-.30*np.exp(-max(0,.3835-y)/.0045))   # 허리단은 몸판 쪽이 두른다: 그 밑의 그늘만
            elif FU:k=1-.10*t*np.clip(-of,0,1)
            elif y>.3642:o=0*th+.0010;k=np.ones(m)*(.70 if abs(y-.3648)<.0004 else 1)
            if FU is None:
                if abs(y-hem-.0113)<.0003:k=k*.80
            elif y<=hem+FU+.0005 and 'rf' in q:   # 물결 프릴: 박은 줄에서 퍼져 나와 끝으로 갈수록 물결이 커진다
                v=1-(y-hem)/FU;wv=np.cos(21*th+.9*np.sin(2*th+.5)+.5*np.sin(3*th));o=o*.7+(.0016+.0105*v**.8+.0046*v**.9*wv)*min(1,v*12);k=(1-.26*np.clip(-wv,0,1)*v**.6)*(1-.30*np.exp(-v*7));ydz=-.0024*wv*v**2
            elif y<=hem+FU+.0005:
                v=(y-hem)/FU;jj=np.arange(m);jj[-1]=0;z=lump(np.stack([S*.16,0*S+y,C*.16],1));e_=np.sqrt(max(0,1-(2*v-1)**2));o=o*.6+.0030+e_*(.0085+.0045*z);k=(.86+.14*z)*(.82+.18*e_)
            elif y<hem+FU+.0020:k=k*.72
        else:
            _y,i,v,fd=RL[ri]
            if i<0:o=0*th+.0010;k=np.ones(m)*(.70 if abs(y-.3648)<.0004 else 1)
            else:
                nw=q['lay'][i][1];a=nw*th+.75*np.sin(2*th+1.3*i+.5)+.50*np.sin(3*th+2.1*i);wv=np.cos(a);wv=np.where(wv>0,np.abs(wv)**.8,-np.abs(wv)**1.25)*(.80+.20*np.sin(4*th+i));g2=np.cos(2*nw*th+1.1*np.sin(3*th+i))
                cal=.55 if i==0 else 1;fl=(.0010+.0074*v**1.25)*(1 if i<len(q['lay'])-1 else .75 if len(q['lay'])>2 else 1.25)
                o=fl+wv*(.0004+(.0036+.0010*i)*v**1.1)*cal+g2*.0010*np.exp(-v*5)*min(1,v*14)*cal;k=1-cal*(.34*np.clip(-wv,0,1)**1.1*v**.7+.26*np.clip(-g2,0,1)*np.exp(-v*4))
                if 'gs' in q:   # 이음선에서 모은 잔주름이 아래로 풀리고, 다음 이음선에서 다시 모인다
                    nl=i<len(q['lay'])-1;e_=np.exp(-v*9)+(np.exp(-(1-v)*26) if nl else 0);g3=np.cos(3*nw*th+1.6*np.sin(3*th+i)+.8*np.sin(5*th))
                    o=.0012+.0030*(1-np.exp(-v*14))*(1-.45*(sm(.93,1,v) if nl else 0))+(wv*(.0008+.0044*v**.8)+g3*.0013*np.exp(-v*2.6)*min(1,v*18))*(1-(.35*sm(.90,1,v) if nl else 0));k=1-.30*np.clip(-wv,0,1)*v**.6-.26*np.clip(-g3,0,1)*np.exp(-v*3.5)-.26*np.exp(-v*26)-(.16*np.exp(-(1-v)*40) if nl else 0)
                elif i:k=k*(1-.44*np.exp(-max(0,q['lay'][i-1][0]-y)/.0165))   # 윗단이 드리우는 그늘
                else:k=k*(1-.16*np.exp(-(.3636-y)/.0065))
                ydz=-.0026*wv*v**3*(i==len(q['lay'])-1 or 'gs' not in q)
                if fd:o=o-[0,.0012,.0032,.0052][fd];k=k*([1,1,.94,.84] if 'wb' in q else [1,.95,.74,.62])[fd]
                if i and v<.10 and not fd and 'gs' not in q:k=k*.80
        yy_=0*th+y+ydz-(.0105*np.abs(C)**1.6*np.exp(-((y-.3130)/.020)**2) if BT else 0)   # 요크선: 앞뒤 가운데가 내려온 곡선
        P.append(np.stack([r*S+nx*o,yy_,zc+r*C+nz*o],1));K.append(k*np.ones(m)*(.80 if 'pleat' in q and abs(y-.3660)<.003 else 1))
    P=np.array(P);nr=len(ys)
    # 단: 안으로 접는다
    L=P[-1];c=np.array([0,0,(L[:,2].max()+L[:,2].min())/2]);d=L-c;d[:,1]=0;d/=np.linalg.norm(d,axis=1)[:,None]
    P=np.concatenate([P,[L-d*.0009-[0,.0016,0],L-d*.0034-[0,.0024,0],L-d*.0058-[0,.0014,0],L-d*.0066+[0,.0030,0],L-d*.0066+[0,.0140,0]]]);K+=[K[-1]*1.,K[-1]*.90,K[-1]*.68,K[-1]*.60,K[-1]*.55]
    W0=P[0];d=W0-np.array([0,0,ZC]);d[:,1]=0;d/=np.linalg.norm(d,axis=1)[:,None];P=np.concatenate([[W0-d*.0046-[0,.014,0],W0-d*.0040+[0,.0010,0],W0-d*.0010+[0,.0012,0]],P]);K=[K[0]*.6,K[0]*.85,K[0]]+K;R=len(P)
    X=P.reshape(-1,3);Q=np.array([[a*m+i,(a+1)*m+i,(a+1)*m+(i+1)%m,a*m+(i+1)%m] for a in range(R-1) for i in range(m-1 if SE else m)])
    N=np.zeros_like(X);fn=np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])
    mid=Q[(R//2)*m+3];s=np.sign(fn[(R//2)*m+3]@(X[mid].mean(0)-[0,X[mid][:,1].mean(),ZC]))
    if s<0:Q=Q[:,::-1];fn=-fn
    for k in range(4):np.add.at(N,Q[:,k],fn)
    if SE:g_=np.arange(R)*m;t_=N[g_]+N[g_+m-1];N[g_]=t_;N[g_+m-1]=t_
    N/=np.linalg.norm(N,axis=1)[:,None]
    # 단면은 바로 아래를 보면 까맣게 죽어 두께가 아니라 선으로 보인다: 옆을 보게 기울여 천 색이 돌게
    e=np.arange(len(X)).reshape(-1,m)[-5:-2].ravel();o_=X[e]-[0,0,ZC];o_[:,1]=0;o_/=np.linalg.norm(o_,axis=1)[:,None];N[e]=N[e]*[1,.30,1]+o_*.45;N[e]/=np.linalg.norm(N[e],axis=1)[:,None]
    if LY and 'wb' in q and 'gs' not in q:   # 배가 드러나는 수영복: 단 끝의 접힌 면도 천 색이 돌게(까만 선 금지)
        e=(np.array([a for a,r in enumerate(RL) if r[3]])+3)[:,None]*m+np.arange(m);e=e.ravel();o_=X[e]-[0,0,ZC];o_[:,1]=0;o_/=np.linalg.norm(o_,axis=1)[:,None];N[e]=N[e]*[1,.15,1]*.5+o_*.8;N[e]/=np.linalg.norm(N[e],axis=1)[:,None]
    # 무게: 0 골반 1 허리 13·14 왼 허벅지·정강이 16·17 오른쪽
    x,y,z=X.T;y_=np.maximum(y,hem);W=np.zeros((len(X),18));pel=np.interp(y_,[.215,.25,.27,.29,.31,.33,.35,.37],[.10,.16,.26,.42,.60,.78,.92,1.]);wst=sm(.355,.40,y_)*.28;lf=sm(-.095,.095,x);kn=sm(.205,.128,y_)*.88
    W[:,0]=pel*(1-wst);W[:,1]=pel*wst
    for a,b,c_ in((13,14,lf),(16,17,1-lf)):W[:,a]=(1-pel)*c_*(1-kn);W[:,b]=(1-pel)*c_*kn
    J=np.argsort(-W,axis=1)[:,:4];w=np.take_along_axis(W,J,1);w/=w.sum(1)[:,None];wi=np.round(w*255).astype(int);wi[:,0]+=255-wi.sum(1)
    print(nm,'점',len(X),'사각형',len(Q))
    ly,L_=lattice(q);TH=[TH[0]]*3+TH+[TH[-1]]*5;uu=np.concatenate(TH)/(2*np.pi)*M;uu=uu if SE else uu%M;yy=y
    vv=np.interp(-np.clip(yy,ly[-1],ly[0]),-ly,np.arange(len(ly)))
    return dict(M=M,L=b64(np.round(L_.ravel()*16384),'<i2'),uv=b64(np.round(np.stack([uu,vv],1).ravel()*1024),'<u2'),T=[T[k] for k in 'xfb'],p=b64(np.round(X.ravel()*16384),'<i2'),n=b64(np.round(N.ravel()*127),'i1'),i=b64(np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]],1).ravel(),'<u2'),j=b64(J,'u1'),w=b64(wi,'u1'),k=b64(np.round(np.clip(np.concatenate([np.ravel(v) for v in K]),0,1)*255),'u1'))
if __name__=='__main__':
    G=json.load(open(GJ));G['n2']['skirts']={k:build(k) for k in SK};json.dump(G,open(GJ,'w'),ensure_ascii=False,separators=(',',':'))
