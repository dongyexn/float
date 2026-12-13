# FLOAT UI·편집 일부 효과음(2026-12-12 사용자 배치 확정) — Epic Stock Media 'Hyper Casual Game UI'(사용자 보유 유료 팩) + SFX Kit(CC0) 셔터
# 팩 원본은 저장소에 없다: python3 tools/3d/sfx/mkesm.py <팩 폴더> [SFX Kit 폴더]  — 반드시 mksfx.py 다음에 돌린다(같은 이름 wav를 덮어씀)
# 처리(잔향·딜레이·음높이·자르기)는 배치 페이지에서 사용자가 들은 것과 같고, 마지막에 모두 0.5배(사용자 요청), 24kHz 모노로 저장
import glob, os, sys, numpy as np, soundfile as sf, json
from scipy.signal import resample_poly, fftconvolve, butter, sosfilt
SR=48000
ESM=sys.argv[1] if len(sys.argv)>1 else '/home/claude/hcui/src/Epic Stock Media Hyper Casual Game UI'
def esm(cid):
    c,n=cid.split('/'); p=[q for q in glob.glob(f'{ESM}/{c}/*.wav') if os.path.basename(q)[:-4].endswith(n)][0]; return p
def load(p):
    x,sr=sf.read(p,always_2d=True); x=x[:, :2] if x.shape[1]>=2 else np.repeat(x,2,1)
    x=resample_poly(x,SR,sr,axis=0) if sr!=SR else x
    e=np.abs(x).max(1); i0=max(0,int(np.argmax(e>e.max()*.02))-24); return x[i0:]
def shift(x,semi):
    r=2**(semi/12); n=int(len(x)/r); t=np.arange(n)*r
    return np.stack([np.interp(t,np.arange(len(x)),x[:,c]) for c in range(2)],1)
rng=np.random.default_rng(3)
def ir(dec=0.7,pre=0.012):
    n=int((dec*1.6)*SR); t=np.arange(n)/SR; h=rng.standard_normal((n,2))*np.exp(-t/(dec/6.9))[:,None]
    h=sosfilt(butter(2,[300,5000],'band',fs=SR,output='sos'),h,axis=0); h[:int(pre*SR)]=0; return h/np.sqrt((h**2).sum(0))
def verb(x,wet,dec=0.7):
    h=ir(dec); y=np.stack([fftconvolve(x[:,c],h[:,c]) for c in range(2)],1); x=np.pad(x,((0,len(y)-len(x)),(0,0)))
    return x+y*wet*np.sqrt((x**2).mean())/np.sqrt((y**2).mean()+1e-12)
def delay(x,dt,fb,n=2):
    d=int(dt*SR); out=np.pad(x,((0,d*n),(0,0))); 
    for k in range(1,n+1):
        y=sosfilt(butter(2,3500,'low',fs=SR,output='sos'),x,axis=0)*(fb**k); out[d*k:d*k+len(x),k%2]+=y.mean(1)
    return out
def trim(x,L,fade=.04):
    n=int(L*SR); x=x[:n].copy(); k=min(int(fade*SR),len(x)//2); x[-k:]*=np.linspace(1,0,k)[:,None]**2; return x
def tail(x,db=-60):
    e=np.abs(x).max(1); thr=e.max()*10**(db/20); i=np.where(e>thr)[0][-1]+int(.02*SR); return x[:i]
def norm(x,rms_db):
    e=np.abs(x).max(1); a=e>e.max()*.05; cur=20*np.log10(np.sqrt((x[a]**2).mean())+1e-12); x=x*10**((rms_db-cur)/20)
    pk=np.abs(x).max(); return x*(.89/pk if pk>.89 else 1)
KIT=(sys.argv[2] if len(sys.argv)>2 else '/home/claude/ext/sfx-kit')+'/sounds/'
P={ # 슬롯: (출처, 처리, 목표 크기)
 'tap':  (esm('Select/click_knocked_wood_01'), lambda x:x, -28),
 'pick': (esm('Select/beep_high_sine_bounce'), lambda x:x, -28),
 'item': (esm('Select/confirm_tonal_mallet_double_click_mid'), lambda x:x, -27),
 'open': (esm('Positive/selection_rapid_marimba_01'), lambda x:verb(x,.18,.6), -26),
 'close':(esm('Negative/back_clean_tap_long_tail'), lambda x:trim(x,.45), -27),
 'on':   (esm('Select/confirm_mallet_double_tap'), lambda x:x, -27),
 'off':  (esm('Select/confirm_mallet_double_tap'), lambda x:shift(x,-4), -28),
 'photo':(KIT+'mechanical/mechanical-shutter-light.wav', lambda x:verb(x,.12,.5), -26),
 'save': (esm('Positive/item_unlocked_bell_echo_short'), lambda x:verb(x,.25,.9), -27),
 'paint':(esm('Positive/selection_tap_hit_mallet_ring_out_short'), lambda x:trim(shift(x,-5),.2), -30),
 'build':(esm('Positive/item_unlocked_bright_bellish_04'), lambda x:x, -24),   # 사용자가 바꿈(원본 그대로). 원본이 다른 소리보다 15dB 커서 크기만 맞춤
 'no':   (esm('Negative/denied_hard_tap_bass_impact'), lambda x:x, -26),
 'undo': (esm('General_Button/fast_delay_tapped_03'), lambda x:trim(x,.45), -27),
 'redo': (esm('Positive/selection_rapid_marimba_04'), lambda x:verb(x,.12,.5), -27),
}
OUT=os.path.dirname(os.path.abspath(__file__)); GAIN=0.5; OSR=24000
P['rotate']=P['redo']   # 사용자 배치: 회전 = 다시하기 소리
for k,(src,f,db) in P.items():
    if 'mechanical-shutter' in src and not os.path.exists(src): src=glob.glob(KIT+'**/mechanical-shutter-light.wav',recursive=True)[0]
    x=tail(f(load(src)))
    if db is not None: x=norm(x,db)
    x=resample_poly(x.mean(1),OSR,SR)*GAIN
    k2=min(int(.004*OSR),len(x)//4); x[:k2]*=np.linspace(0,1,k2)
    sf.write(f'{OUT}/{k}.wav',x.astype(np.float32),OSR,subtype='PCM_16')
    print(f'{k:7s} {len(x)/OSR:5.2f}s peak {20*np.log10(np.abs(x).max()):5.1f}dB  <- {os.path.basename(src)}')
