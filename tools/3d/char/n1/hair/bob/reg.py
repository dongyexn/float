"""등록: hairs/bob.json (가르마와 같은 꼴 + 그늘 ao, 그림 배율 ts)"""
import numpy as np,json,base64
b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();import sys;ID,NAME=(sys.argv[1:3] if len(sys.argv)>2 else ('bob','보브컷'));z=np.load('/tmp/%s.npz'%ID);V=z['V']-[0,.015,0];a=1-.40*np.clip((z['AO']-.35)/.6,0,1);a=a*np.where(np.array([n.startswith('밑머리') for n in z['names']])[z['K']],.95,1.);a=np.where(np.array([n.endswith('_턱') for n in z['names']])[z['K']],np.maximum(a,.94),a)
a=np.where(np.array([n=='뒷머리' for n in z['names']])[z['K']],(1-(1-a)*.55)*.80,a);a=np.where(np.array([n.startswith('뒤사') for n in z['names']])[z['K']],a*.88,a)
nm=[str(n) for n in z['names']];tk=np.array([n.endswith('_턱') and n[0] in '뒤앞옆' for n in nm])[z['K']];a=np.where(tk,a*(1-.26*np.clip((z['UV'][:,1]-.45)/.35,0,1)),a)      # 끝 안쪽 면은 겉보다 어둡게
ib=(z['A']<.95)&np.array([n.endswith('_턱') or n=='뒷머리' for n in nm])[z['K']];a=np.where(ib,.70,a)      # 안쪽 면은 한 톤으로 조용히
if ID=='long':a=np.where((z['A']<.95)&np.array([n.endswith('_턱') and n.startswith('뒤') for n in nm])[z['K']],np.where(z['UV'][:,1]<.90,.58,.66),a)      # 뒤턱속: 앞에서 보이는 안쪽 세로줄이 창살처럼 튀지 않게
if ID=='long':a=np.where(np.array([n=='뒷머리' or n.startswith('뒤') and n.endswith('속') for n in nm])[z['K']],1.,a);a=np.where(np.array([n=='뒷머리' or n.startswith('뒤') and n.endswith('속') for n in nm])[z['K']],.95,a)      # 속면 밝게: 앞에서 보이는 안쪽이 새까맣지 않게
if ID=='long':a=np.where(np.array([n.startswith('앞') and n.endswith('_턱') for n in nm])[z['K']],np.maximum(a,.86),a)      # 앞턱: 앞머리 밑면이 검은 테처럼 보이지 않게
if ID=='long':a=np.where((V[:,1]>1.18),np.maximum(a,.97),a)      # 정수리: 가닥 옆면이 검은 홈으로 보이지 않게
if 'GR' in z:a=a*z['GR']      # 가닥 사이 골 그늘(긴 머리)
# 겹침 순서(0~255): 모자에 눌려도 이 순서로 쌓인다. 옆면은 첫 줄만 겉면과 같고 안쪽 줄은 맨 아래
def od(n):
    if n.endswith('속') and n[0] in '뒤앞옆' and n[:2]!='옆속' or n.endswith(('L속','R속')):return 20      # 판 속면
    n=n.replace('_턱','')
    for ks,v in ((('뒷머리','옆속'),30),(('밑머리',),5),(('뒤사',),50),(('뒤1',),110),(('뒤2',),130),(('뒤3',),150),(('뒤0',),170),(('뒤4',),160),(('앞2','앞6'),70),(('앞1라','앞7라'),90),(('앞1가','앞7가'),100),(('앞1나','앞7나'),110),(('앞1다','앞7다'),130),(('앞3','앞5'),150),(('앞4',),175),(('앞1','앞7'),40),(('옆겉',),235),(('옆가',),230),(('옆뒤',),225)):
        if n.startswith(ks):return v
    return 128
inn=np.array([od(n) for n in nm],float)[z['K']];inn=np.where(np.array([n.endswith('_턱') for n in nm])[z['K']]&(z['A']<.99),np.minimum(inn,20),inn);inn=b(np.uint8(np.maximum(inn,1)))
col=np.array([.105,.062,.046])*.74
m=dict(n=len(V),p=b(np.round(V*20000).astype('<i2')),i=b(z['F'].astype('<u2')),no=b(np.round(z['N']*127).astype('i1')),uv=b(np.round(np.clip(z['UV'],0,1)*65535).astype('<u2')),sw=b(np.uint8(np.clip(z['SW'],0,1)*255)),k=b(z['K'].astype('u1')),ao=b(np.uint8(np.clip(a,0,1)*255)),lk=[],inn=inn,col=col.tolist(),nf=len(z['F']),nq=len(z['Q']))
D='/home/claude/float/tools/3d/char/n1/hairs/';json.dump(dict(id=ID,name=NAME,body='N1',ts=2.2,ro=1.,kc=.70,mesh=m,texture='data:image/jpeg;base64,'+base64.b64encode(open('/tmp/bpaint.jpg','rb').read()).decode()),open(D+ID+'.json','w'),ensure_ascii=False)
import os;print(os.path.getsize(D+ID+'.json'),len(z['Q']))
