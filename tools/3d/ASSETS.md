# FLOAT 에셋 출처표

게임(`index.html`)에 실리는 에셋과 그 출처·라이선스. 새 에셋(모델·그림·소리·글꼴)을 넣을 때마다 한 줄 추가한다(build-hybrid-game-assets의 출처 기록).
구분: **직접 제작**(코드·Blender로 우리가 만든 것) · **사용자 시안**(사용자 그림을 옮긴 것) · **생성 그림**(AI 이미지 생성기 결과를 가공) · **외부**(남이 만든 것, 라이선스 필수) · **미확인**.

| 에셋 | 위치 | 구분 | 출처·근거 | 라이선스·제약 |
| --- | --- | --- | --- | --- |
| 지형·도로·건물·놀이기구·나무·소품 | `block3d.html`, `objs.js`, `gen.js` | 직접 제작 | three.js 코드로 생성(절차적 메시, 캔버스 텍스처) | 우리 것 |
| 주민 몸 q21 | `base15/base15.glb` | 직접 제작 | `chibi15.py`·`render15.py`로 만들고 사용자가 평면도 편집기로 고친 체형(float-cloth/BASE15-QUAD.md 8차) | 우리 것 |
| 헤어 01·02 (+ 저폴리) | `base15/hair0*_lite.json`, `hair0*_lo.json` | 직접 제작 | Chloe/Colin 모듈식 헤어를 레퍼런스로 새로 모델링(float-hair) | 우리 것. 레퍼런스 형태를 베끼지 않음 |
| 가르마 헤어 (N1 몸용) | `char/n1/hairs/garma.json` | 직접 제작 | 사용자가 Gemini로 만든 시안 4장(앞·옆·뒤·위)을 보고 모델링, 결 텍스처는 그 시안의 명암에서 추출 | 우리 것 |
| 댄디컷 (N1 몸용) | `char/n1/hairs/dandy.json` | 직접 제작 | 사용자가 Gemini로 만든 3면 시안을 보고 다발 가장자리를 따서 모델링, 결 그림은 식으로 그림(`hair/dandy/paint.py`) | 우리 것 |
| 보브컷 (N1 몸용) | `char/n1/hairs/bob.json` | 직접 제작 | 시안 3면(앞·옆·뒤)의 윤곽과 가닥을 보고 모델링, 결 그림은 식으로 그림(`hair/bob/paint.py`) | 우리 것 |
| 긴생머리 (N1 몸용) | `char/n1/hairs/long.json` | 직접 제작 | 사용자가 만든 시안 4장(앞·옆·뒤·위)을 보고 모델링, 결 그림은 보브컷과 같음 | 우리 것 |
| 주민 얼굴 M01~M08·F01~F11·U01 (20종, 옛 T1~T9·F1~F11) | `base15/facepng/w/` | 사용자 시안 | 사용자 시안 이미지에서 누끼·고화질화(float-cloth/FACE-EXPR.md 15~18차) | 우리 것 |
| 주민 얼굴 나머지 96종(옛 G001~G100 중) | `base15/facepng/w/` (`faces.json`의 old가 G로 시작) | 생성 그림 | 제미나이 생성 시트 100종을 잘라 가공(FACE-EXPR.md 19~20차) | **확인 필요**: 생성 서비스 약관상 상업 이용 가능 여부, "Gemini 파생물 베끼지 않기" 결정과의 관계 |
| 얼굴 부위(눈·눈썹·입·홍조)와 프리셋 76종 | `face/cut/parts.json`, `face/cut/w/` | 위 두 줄의 얼굴 그림에서 파생 | 남긴 얼굴에서 부위를 떼어 손질(`face/README.md`). 눈물·별·꽃 눈은 직접 제작 | 위 두 줄과 같다 |
| 주민 테스트용 옛 점토 얼굴 A~T·U·V | `base15/faces15.json` | 직접 제작 | `faces15.py`(게임에서는 v184부터 뺌, 배치 도구용) | 우리 것 |
| 개·고양이 | `pets/cat.glb`, `pets/dog.glb` | **미확인** | `animate_pets.py`로 동작만 넣음. 원본 .blend 출처 기록 없음 | 확인 필요 — 지우고 직접 만든 새 판(PETS.md)으로 바꿀 예정(2026-12-29 사용자) |
| 옛 사람 주민 템플릿(기록용) | `blender/` | 외부 각색 | CGTrader Sunny Lazy Bear 각색. 원본·각색 .blend는 재배포 금지라 레포에 없음, 게임에서도 안 씀 | 재배포 금지 |
| 배경음 메인 테마 '떠다니는 구름 사이로'(2026-12-19 새로 씀) | `bgm/main.mp3`·`main_night.mp3` (빌드 시 루트 `bgm/`로 복사) | 직접 제작(외부 재료) | `bgm/src/main.py`(E장조 96BPM, 피아노 주선율·비브라폰 B·인트로 필터 열림·점8분 딜레이·역재생 피아노 스웰) — 업라이트 피아노·비브라폰·마림바·하이햇·스네어는 VCSL, 비올라·콘트라베이스 피치카토·클라리넷은 VSCO2 CE, 뮤트 킥은 VSCO 1 | VCSL CC0 / VSCO CC0 |
| 배경음 봄 테마 '꽃의 행진'(2026-12-19 새로 씀) | `bgm/spring.mp3`·`spring_night.mp3` (빌드 시 루트 `bgm/`로 복사) | 직접 제작(외부 재료) | `bgm/src/spring.py`(F장조 90BPM, 피아노 주선율·하프 3-3-2 분산화음·피치카토 합주 A1·플루트 B·행진 타악) — 업라이트 피아노·하프·셰이커·스네어는 VCSL, 비올라·첼로·콘트라베이스 피치카토·플루트·클라리넷은 VSCO2 CE, 뮤트 킥은 VSCO 1 | VCSL CC0 / VSCO CC0 |
| 배경음 여름 테마 '별하늘밤'(2026-12-18) | `bgm/summer.mp3`·`summer_night.mp3` (빌드 시 루트 `bgm/`로 복사) | 직접 제작(외부 재료) | `bgm/src/summer.py`(여린 피아노 솔로, C장조 72BPM) — VCSL 업라이트 피아노 | VCSL CC0 |
| 배경음 가을 테마 '트렌치코트'(2026-12-18) | `bgm/autumn.mp3`·`autumn_night.mp3` (빌드 시 루트 `bgm/`로 복사) | 직접 제작(외부 재료) | `bgm/src/autumn.py`(D단조 재즈 보사 76BPM) — 하몬 뮤트·열린 트럼펫, 바이올린·비올라·첼로 섹션, 콘트라베이스 피치카토는 VSCO2 CE / 뮤트 베이스드럼·서스펜디드 심벌은 VSCO 1 Percussion / 업라이트 피아노·하이햇·크로스스틱·스네어·셰이커는 VCSL / 로즈풍 일렉 피아노는 FluidR3_GM(gleitz/midi-js-soundfonts) | VSCO2 CE·VSCO 1·VCSL CC0, FluidR3_GM CC BY 3.0(출처 표기 필요) |
| 배경음 겨울 테마 '눈 오는 밤, 불 켜진 창가'(2026-12-19) | `bgm/winter.mp3`·`winter_night.mp3` (빌드 시 루트 `bgm/`로 복사) | 직접 제작(외부 재료) | `bgm/src/winter.py`(E♭장조 3/4 왈츠 84BPM) — 업라이트 피아노는 VCSL / 비올라 섹션·프렌치 호른·바순은 VSCO2 CE | VCSL·VSCO2 CE CC0 |
| 내 집 소리: 문 열기·닫기(2026-12-23) | `sfx/dooro·doorc.wav`(`sfx/mkhome.py`) | Kenney RPG Audio(kenney.nl) doorOpen_1·doorClose_4 | 통째로, 24kHz·고역만 살짝 누름 | CC0 |
| 내 집 소리: 가구·앉기·스탠드(2026-12-23) | `sfx/furn·sit·lamp.wav`(`sfx/mkhome.py`) | wyzowl SFX Kit(github.com/wyzowl/sfx-kit) | 섞고 고역 누름 | CC0 |
| 효과음 27종(동물의 숲 풍, 2026-12-12) | `sfx/*.wav` → index.html `#sfx` | 직접 제작(외부 재료) | `sfx/mksfx.py`로 VCSL(Versilian Community Sample Library) 실연주 샘플 — 자일로폰·마림바·칼림바·우드블록·슬릿드럼·클라베스·봉고·래칫·글로켄슈필·핸드차임 — 을 자르고 음높이를 바꿔 합성음과 섞음 | VCSL은 CC0(출처 표기 의무 없음) |
| 주민 발소리(풀·포장·눈·흙/자갈·나무 각 5, 모래·돌 각 6) | `sfx/step*.wav` → index.html `#sfx` | Kenney Impact Sounds(kenney.nl, footstep_grass·concrete·snow·wood) / Fantozzi Footsteps(freesound 팩 10338, OpenGameArt 'Fantozzi's Footsteps', Sand·Stone) | `sfx/mksfx.py`로 앞 침묵 자르기·저역통과·디딤 둥글게(흙/자갈은 snow를 3반음 낮춤) | 둘 다 CC0 |
| 첨벙·헤엄 4 | `sfx/splash.wav`·`swim*.wav`(`sfx/mkctl.py`) | wyzowl SFX Kit props-splash | 통째로 / 물방울 꼬리를 잘라 낮게 | CC0 |
| UI·편집·착지 효과음 21종(버튼·창·도구·항목·켜기/끄기·사진·저장·칠하기·지형·도로·나무·건물·철거·회전·불가·되돌리기·다시하기·높이·착지, 2026-12-18 사용자 배치) | `sfx/*.wav`(`sfx/mkpack96.py`) → index.html `#sfx` | HYOSIN(@designer_hyosin, https://x.com/designer_hyosin) 공유 효과음 96종 팩 | 앞 무음 정리·끝 페이드 후 0.5배, 24kHz 모노 | 제작자 안내로 상업 이용 가능(별도 라이선스 파일 없음) — 원본 팩은 저장소에 두지 않음 |
| (2026-12-18까지) UI·편집 효과음 15종(버튼·창·도구·항목·켜기/끄기·저장·칠하기·건물·회전·불가·되돌리기·다시하기, 2026-12-13) | `sfx/*.wav`(`sfx/mkesm.py`) → index.html `#sfx` | Epic Stock Media 'Hyper Casual Game UI' 팩(사용자 보유) / 사진 셔터만 wyzowl SFX Kit | 잔향·딜레이·음높이·자르기 후 0.5배, 24kHz 모노 | Epic Stock Media 상용 라이선스(사용자 구매) — 원본 팩은 저장소에 두지 않음 / SFX Kit CC0 |
| 조작 효과음 4종(점프·첨벙·헤엄 2, 2026-12-12) | `sfx/{jump,splash,swim0,swim1}.wav` | 직접 제작 | `sfx/mkctl.py`로 사인 스윕·노이즈만 합성(샘플 안 씀) | 해당 없음 |
| 커서 | `float-cursor.js` | 직접 제작 | float-cursor | 우리 것 |
| 링크 미리보기 그림 | `icons/og.jpg` | 직접 제작 | 게임에서 찍은 섬·구름 로고·구름이를 `tools/icon/og/og.py`로 합침 | 우리 것 |
| 앱 아이콘·파비콘 | `icons/` | 직접 제작 | 게임의 구름이 모델을 `tools/icon/goorm.py`로 구움 | 우리 것 |
| three.js 0.160 | 빌드에 포함 | 외부 | three.js | MIT |
| 환경음·물체 소리·정각 차임(2026-12-19) | `amb/*.mp3`(빌드 시 루트 `amb/`로 복사) | 직접 제작(외부 재료) | `sfx/mkamb.py` — 파도(오션 드럼)·차임(튜뷸러 벨)·건널목 종(아고고)·새(볼 휘슬)·기적(장난감 기차 호루라기)은 VCSL, 바람은 HYOSIN 96종 팩, 새 지저귐·귀뚜라미·매미·비·잎·개울·분수·바퀴·엔진은 직접 합성 | VCSL CC0 / HYOSIN 상업 이용 가능 |
| 놓기 재질·이어 놓기 반짝(2026-12-19) | `sfx/mat_*.wav`·`sfx/spark.wav` | 직접 가공 | `sfx/mkamb.py` — 우드블록·트라이앵글·마크 트리는 VCSL, 유리잔·물방울은 HYOSIN 96종 팩(돌·풀·흙·모래는 기존 발소리 재사용) | VCSL CC0 / HYOSIN 상업 이용 가능 |
| 환경음·물체 소리·정각 차임(2026-12-19, 지금 게임에서 쓰는 것은 빗소리 `rainl.mp3`뿐) | `amb/*.mp3`(빌드 시 루트 `amb/`로 복사) | 직접 제작(외부 재료) | `sfx/mkamb.py` — 파도(오션 드럼)·차임(튜뷸러 벨)·건널목 종(아고고)·새(볼 휘슬)·기적(장난감 기차 호루라기)은 VCSL, 바람은 HYOSIN 96종 팩, 새 지저귐·귀뚜라미·매미·비·잎·개울·분수·바퀴·엔진은 직접 합성 | VCSL CC0 / HYOSIN 상업 이용 가능 |
- 글꼴 둥근미소(`uinote/MisoM.woff2`·`MisoB.woff2`): 학교안심 둥근미소(KERIS), SIL OFL 1.1 — github.com/projectnoonnu/2408-5. `uinote/mkfont.py`로 KS 완성형 2350자+기호만 남기고, 보통 굵기는 작은 글씨용으로 획을 2% 굵힘. 크기·가운데 맞춤은 mkplay.py
- 양피지 `uinote/paper.webp`·코르크 `uinote/cork.webp`·나뭇결 `uinote/wood.webp`: 직접 만든 무늬(잡음 + 가는 결, 이어 붙음)
- 사진첩 가죽 `uinote/leather.webp`·종이 `uinote/bpage.webp`·놋쇠 모서리 `uinote/bcorn.webp`: 직접 구운 무늬(`uinote/mkbook.py`)
- 불러오기 그림 `uinote/load/*.webp`(구름이 낮·밤 띠, 하늘 구름, 화분·줄기·잎·봉오리·꽃): 게임 모델과 직접 만든 모델을 구운 것
| 통통 효과음 세트(사진·저장·버튼·블록·도로·나무·건물·칠하기·높이·지우기·돌리기·되돌리기·다시하기·안 됨·하트·부탁·가구, 2026-12-25) | `sfx/*.wav` 17개 | 직접 합성 | `sfx/mkbounce.py` | 외부 재료 없음(예전 96종 팩·SFX Kit 소리를 대체) |
| 빈 동작 소리 12개(옷·푹신한 가구·고양이·강아지·턴테이블·선풍기·수도·물 내림·욕조·냉장고·새 이웃, 2026-12-25) | `sfx/cloth·soft·meow·bark·needle·fanon·fanoff·water·flush·tub·fridge·hello.wav` | 옷은 직접 합성, 가구·욕조·냉장고는 wyzowl SFX Kit(github.com/wyzowl/sfx-kit), 고양이는 skymary(freesound.org/s/412017), 강아지는 freewavesamples.com 'Dog Bark'(Jason Champion, 무료·게임 효과음 사용 허용·원본 파일 배포 금지라 `bark.wav`는 저장소에 두지 않고 index.html에만 실음 — CC0 아님), 나머지는 직접 합성 | `sfx/mkmore.py` | CC0(강아지만 freewavesamples 무료 이용 조건) |
| 만지작 소품·그림일기 소리 8개(wind·lid·globe·tapein·tapere·page·pencil·stamp) | `sfx/mktoys.py` | 직접 합성, 뚜껑 나무·카세트 달칵·종이 넘기기는 wyzowl SFX Kit(github.com/wyzowl/sfx-kit) | CC0 |
| 오르골 곡 여섯(브람스 자장가·엘리제를 위하여·캐논·짐노페디 1번·야상곡 Op.9-2·고요한 밤) | `myhome/tunes.py` | 가락은 Mutopia Project 악보에서 음만 옮기고 반주는 새로 짬, 소리는 게임이 합성 | 원곡 저작권 만료(1694?~1888) |
| FSR 1 화면 키우기 셰이더(EASU·RCAS, 2026-12-26) | `play_game.js`의 `fsrInit` | AMD FidelityFX FSR 1.0(github.com/GPUOpen-Effects/FidelityFX-FSR)을 WebGL2로 옮겨 적음 | MIT, © 2021 Advanced Micro Devices, Inc. |
- `uinote/load/block.webp` — 불러오기 화면 잔디 블록. 게임 지형 재질·잎(`__TMAT`·`__TUFT`)을 직접 그려 찍은 것(자체 제작, 2026-12-26)
- `uinote/load/logo.webp` — FLOAT 영문 로고. Blender로 직접 만들어 구운 것(새싹은 게임 잎 그림, 자체 제작, 2026-12-28)
- `uinote/load/blockf.webp` — 화분 밑동을 가리는 앞쪽 잎. 위 블록 그림의 잎을 `blockf.py`(OpenCV)로 옮겨 심은 것(자체 제작, 2026-12-26)
- `uinote/title/jua.woff2` — 주아(Jua) 글꼴, 한글 2350자로 줄인 것. © 2018 The Jua Project Authors, SIL OFL 1.1 (2026-12-30)
- `uinote/title/*.webp` — 타이틀의 로고·구름·섬·해·달. 게임 재질과 게임 화면으로 직접 구운 것(자체 제작, `sian/title/`, 2026-12-29)
| 펫 20품종(강아지 14·고양이 6) 모델·털·품종 그림(2026-12-30) | `pets/n2/pets2.json`·`pets2.pk.json`·`thumbs.webp` | 직접 제작 | `pets/n2/bake.py`(수식으로 만든 덩어리 → 메시), `pack.py`, `test/thumbs.py`. 바깥 모델·사진은 넣지 않음 |
| 펫 옷·액세서리와 칸 그림(2027-01-01) | `pets/n2/wear.js`·`wearthumbs.webp` | 직접 제작 | 수식으로 지은 천·물건, 칸 그림은 `test/wthumbs.py`로 게임 모델을 찍음. 바깥 모델·사진은 넣지 않음 |
| 간판 서체 윤곽(2026-12-31) | `signfont.js` | 배민 을지로체(우아한형제들) · KCC간판체(한국저작권위원회) · 카페24 클래식타입·단정해·아네모(ohsquare)·써라운드·빛나는별(카페24) · 마루부리(네이버) · LINE Seed KR(LY) · Jost · Josefin Sans · Cinzel(브랜드 간판, 2027-01-01) · DM Serif Display · Bebas Neue · Yuji Boku(외국어 간판, 2027-01-01) · Dela Gothic One에서 간판에 쓰는 글자의 윤곽만 뽑음 | `signfont.py` | 각 글꼴 저작권자, SIL OFL 1.1 |
| 공공기관 심벌·자연석 표지석(2027-01-01) | `kmod.js` `mrkD`·`rockG` | 직접 제작 | 심벌은 자체 도안. 바위는 공개 사진에서 윤곽 비율만 재어 수식으로 만듦(사진·로고는 넣지 않음) |
| 극장 그림 속 주민·펫·구름이(2027-01-01) | `cnfig.js` | 직접 제작 | 게임 모델을 찍어 `figshot.py`로 모음. 제목 글자는 주아체(우아한형제들, OFL) 윤곽 | 우리 것 · 주아 OFL |
