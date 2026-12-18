# FLOAT 효과음 — UI·편집·착지 21종을 HYOSIN(@designer_hyosin) 효과음 96종 팩으로(2026-12-18 사용자 배치, 상업 이용 가능 — 제작자 안내)
# python3 tools/3d/sfx/mkpack96.py <팩 폴더(ARCHIVE.ZIP)>   ※ mksfx.py 뒤에 돌린다. 팩 원본은 저장소에 두지 않는다.
# 처리: 24kHz 모노, 앞 무음 정리(어택 2ms 앞), 끝 20ms 페이드, 마지막에 0.5배(사용자: 볼륨 전체 0.5)
import os, sys, subprocess, numpy as np, soundfile as sf
SRC = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('PACK96', '/home/claude/sfx96/ARCHIVE.ZIP')
OUT = os.path.dirname(os.path.abspath(__file__)); SR = 24000
MAP = {'tap': 'Cute Pops/001 Pop', 'open': 'Cute Pops/004 Double Pop', 'close': 'Cute Pops/014 Bounce Bounce', 'pick': 'Cute Pops/003 Triple Pop',
       'item': 'Cute Pops/001 Pop', 'on': 'Cute Pops/004 Double Pop', 'off': 'Cute Pops/014 Bounce Bounce', 'photo': 'UI and Alerts/028 Notify',
       'save': 'Vlog Mood/066 Marimba', 'paint': 'Cute Pops/001 Pop', 'block': 'Cute Pops/001 Pop', 'road': 'Cute Pops/001 Pop', 'tree': 'Cute Pops/001 Pop',
       'build': 'Cute Pops/001 Pop', 'erase': 'Cute Pops/014 Bounce Bounce', 'rotate': 'Cute Pops/005 Plop', 'no': 'Cute Pops/009 Aww',
       'undo': 'Cute Pops/008 Bwoing', 'redo': 'Cute Pops/012 Bubbles', 'height': 'Cute Pops/001 Pop', 'land': 'Impacts/037 Thud'}
GAIN = {k: 1.0 for k in MAP}   # 배치 페이지 크기 칸(모두 1.00)
for k, f in MAP.items():
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{SRC}/{f}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'])
    x = np.frombuffer(raw, np.float32).copy()
    a = np.abs(x); i = max(0, int(np.argmax(a > a.max() * 0.02)) - int(0.002 * SR)); e = len(x) - int(np.argmax(a[::-1] > a.max() * 0.002))
    x = x[i:min(len(x), max(e + int(0.03 * SR), i + int(0.05 * SR)))]
    n = min(int(0.02 * SR), len(x) // 3); x[-n:] *= np.linspace(1, 0, n)
    x *= 0.5 * GAIN[k]
    sf.write(f'{OUT}/{k}.wav', np.clip(x, -1, 1), SR, subtype='PCM_16')
    print(k, f, round(len(x) / SR, 2), 's')
