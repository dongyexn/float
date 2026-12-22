# 새 치비 몸 N1 (2026-12-22, 비교 시안 — 게임에는 아직 안 붙임)
본편 원형(v398)과 나란히 보는 비교 페이지: `python3 nb.py && python3 cl.py && python3 ex.py && python3 mkpage.py`.
- `nb.py` 몸(치수 → 겉면 → 사각 격자 → 가중치), `hd.py` 머리·귀, `cl.py` 티·반바지·속옷·신발(몸과 같은 칸), `ex.py` 옛 모델 덤프와 묶고 헤어·얼굴 그림을 새 두상으로 옮김, `page.html` 뷰어, `sh.py` 화면 찍기.
- 몸통·목·다리 축은 모두 z=0. 키 1.386, 머리 .809 → 1.71등신(본편 원형 1.61).
- `../quad`의 body2·cloth2·corr2·prev를 불러 쓴다(경로는 /home/claude/work 기준). 옛 모델 덤프는 v398 작업본의 `__dbg`에 `hook.js`를 넣어 뽑는다.
