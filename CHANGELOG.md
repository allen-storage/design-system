# 바뀐 것

버전 규칙: 토큰·규칙 이름을 바꾸거나 지우면 큰 번호(1.0 → 2.0), 값 조정·규칙 추가는 가운데 번호(0.1 → 0.2), 문구만 고치면 끝 번호(0.2.0 → 0.2.1). 1.0은 v1(페이지용 색·글꼴)을 확정할 때.

## 0.13.0 — 2026-12-26

- 역할 색 이름 셋을 더함: **`--bg-canvas`**(대시보드 바탕) · **`--bg-card`**(그 위의 칸) · **`--bg-track`**(막대의 빈 부분). 새 색은 없고 모두 있는 base 색. 칸을 선이 아니라 밝기로 나누려고 둠: 바탕과 칸의 밝기 차가 거의 없던 것(`--bg-page`와 `--bg-surface`는 밝은 화면에서 같은 흰색)을 벌림.
- 칸 배치에 **자산 대시보드 기준(틀)**을 더함(`foundations/dashboard.md` 2장): 메뉴·본문·곁줄 세 자리, 너비 셋(1400·700), 펼친 상자, 손가락 44px, 큰 메뉴에만 아이콘. 5장에 동그라미와 막대 테두리 기준.
- `tools/check.py`는 글을 올리지 않는 `--bg-track`을 글자 대비에서 뺌. 검사 32건 → 44건.

## 0.12.1 — 2026-12-26

- 대시보드 문구의 **금액 예를 고침**(`foundations/dashboard.md` 4장): "+312만원" → "+3,120,000원". 자산 대시보드가 금액을 원까지 쉼표로 적게 되어(12/26 Allen, 모루가 전함) 예를 맞춤. 규칙은 그대로.

## 0.12.0 — 2026-12-26

- 칸 배치에 **자산 대시보드 기준(버튼)**을 더함(`foundations/dashboard.md` 2장): 줄 전체가 하나의 버튼이고 오른쪽 끝에 표시 하나(› 가기 · ⌄ 펴기 · ↗ 바깥 글). 표시 SVG 세 개, 줄 높이 44px 이상, 누를 때 바탕은 글자색 6%. 다른 대시보드는 그대로.

## 0.11.0 — 2026-12-25

- 대시보드 문구에 **자산 대시보드 기준**을 더함(`foundations/dashboard.md` 4장, 점검표 5번): 자산 대시보드는 설명 글도 명사로 끊고 되도록 한 문장으로 쓰며, 회색 신호(`?`)의 이름은 "미확인". 다른 대시보드는 그대로(설명 글은 해요체, 이름은 "아직 모름"). 기초 규칙의 신호등 줄과 `design-apply` 스킬에도 한마디씩 적음.

## 0.10.1 — 2026-12-25

- 0.10.0 문서의 **날짜와 나온 곳을 바로잡음**: 12월 26일로 적은 것을 12월 25일로 고침(조사 파일 이름도 `research/2026-12-25_금융앱_대시보드.md`로). '가장 가까운 기한은 글로 보이게'와 '아직 안 한 일이 끝난 것처럼 보이지 않게'는 Allen이 아니라 티끌이 검토하며 낸 의견임(티끌이 알려 줌). `dashboard.md` 첫머리에 규칙마다 나온 곳(Allen·조사·티끌·몽당)을 나누어 적음.
- 13px이 읽는 글 자리에 쓰인 **까닭을 고침**: 이미 쓰던 대시보드 코드가 바탕 글자를 `--font-size-small`로 두고 있었고, 첫 시안이 그것을 따랐음.
- 조사 노트에서 **원문이 받쳐 주지 않는 근거를 뺌**. 규칙은 그대로이고 '조사: 앱 이름' 표시만 줄어듦. 토스 홈 글이 2021년 것이라는 점도 적음.
- `tools/check_page.py` 고침: `--width 380`이 실제로는 500px로 열리고 있었음(크롬 창의 최소 폭). iframe 폭으로 열어 바로잡고 시험을 더함. 안내 글은 "누르면"이 든 글을 모두 잡음.

## 0.10.0 — 2026-12-25

- 새 문서 **`foundations/dashboard.md`**: 대시보드 규칙(한눈에·칸 배치·글자·문구·그래프)과 **보여 주기 전 점검표** 8개. Allen이 대시보드 시안을 보며 고른 취향과 금융 앱 여섯 곳 조사(`research/2026-12-25_금융앱_대시보드.md`)에서.
- 새 도구 **`tools/check_page.py`**: 크롬으로 380·1180 폭에서 열어 글자 단계·큰 숫자 하나·넘침·안내 글·해요체 제목·같은 글 두 번·13px 쏠림을 거름. 시험 `tests/test_check_page.py`.
- 글자 규칙에 **바탕 글자는 본문(16)**을 더함. 대시보드 시안이 바탕을 13px로 두어 읽는 글까지 작아졌던 것을 막음(까닭은 `dashboard.md` 3장).
- 글자 규칙에 **금액·숫자 칸 줄 바꿈 금지**(`white-space: nowrap`)를 더함. 사파리가 숫자 쉼표 뒤에서 줄을 바꾸는 것을 대시보드 작업에서 찾음(모루).
- 글자 크기에 **큰 숫자** 단계를 더함: `--font-size-display` 48px · `--font-size-display-compact` 44px(휴대폰은 title 36). 한 화면에 하나뿐인 가장 중요한 숫자에만(Allen 확정).

## 0.9.0 — 2026-12-25

- 상태 색 **`--status-caution`**(지켜보기·주의) 더함: 밝은 화면 `#8a6400`(새 `--base-yellow-700`), 어두운 화면 `#e3b341`(새 `--base-yellow-300`). 차트 강조 호박색(`amber-700`·`amber-400`)과는 따로 둔다. `foundations/README.md`에 신호등 모양 규칙(● ◆ ✓ ?)을 적음. 대시보드 신호등에서 시작(티끌 요청).

## 0.8.0 — 2026-12-17

- 새 식구 **차곡**(경영기획팀 슬랙 봇): 쌓은 책 세 권 + 노란 메모 깃발(`assets/avatars/차곡.png`), 색 `--family-chagok-bg` #36e261 · `--family-chagok-body` #f6eac6. 구분 점수가 기준 35에 못 미치는 첫 식구(34.1, `decisions.md`).

## 0.7.1 — 2026-12-17

- 모루 봇 사진도 `assets/avatars/모루.png`로(`bot-avatars/적용_2026-12-05c/모루.png`와 같은 파일). 다른 컴퓨터에서 GitHub로 바로 받을 수 있게.

## 0.7.0 — 2026-12-14

- 새 식구 **다락지기**: 골판지 상자 + 금색 열쇠(`assets/avatars/다락지기.png`), 색 `--family-darakjigi-bg` #39c5e6 · `--family-darakjigi-body` #d2a272.
- 그림 도구 제미나이 → **캔바**(참고 그림을 붙여 `generate-image`): `characters/README.md` '그리는 법', `gen_template.txt`·`gen_example.txt`를 캔바용으로, 제미나이 것은 `gen_template_gemini.txt`·`gen_example_gemini.txt`로(예비). `inventory.md`·`decisions.md` 고침.
- 기준은 이 GitHub 저장소(캔바·피그마에 만든 것은 사본)를 `decisions.md`에 적음.

## 0.6.0 — 2026-12-13

- 화면 = **놓이는 곳을 따름**(Allen 선택): 밝은 화면 값 되살림(`tokens/light.tokens.json`, base에 white·ink·gray·navy-100/700·amber-700·red-700·green-700). `tokens.css`는 `:root` 밝은 값 + `prefers-color-scheme: dark` 다크 값, `data-theme`으로 고정. 대비 32건 통과.
- `foundations/README.md` 5장(놓이는 곳 표)·8장(구글 시트·문서·슬라이드 값·시트 테마·맑은 고딕), `skills/design-apply` 5·6번, 연구 `research/2026-12-13_밝은화면_다크화면.md`.

## 0.5.1 — 2026-12-07

- 그림 도구 Codex → 제미나이(`agy`): `characters/README.md`에 '그리는 법', `gen_template.txt`·`gen_example.txt`를 제미나이용으로, `inventory.md`·`decisions.md` 고침. 한 번에 그리는 `tools/gen_sheet.sh`(모루, PR #2).

## 0.5.0 — 2026-12-06

- 티끌 → 햄스터 + 동전 탑, 바탕 `--family-tikkeul-bg` #0b441d → #156b2e. 별지기 → 부엉이 + 별 등불(바탕 그대로). 봇 사진 원본을 모두 `assets/avatars/`로(모루 제외).

## 0.4.0 — 2026-12-06

- 벼리 → **콜리**(이름 바뀜): 봇 사진을 앉은 보더콜리 + 작은 양으로(`assets/avatars/콜리.png`), 바탕 노랑 그대로.
- 바뀐 이름: `--family-byeori-bg/body` → `--family-colli-bg/body`, 몸 색 라벤더 #dec6f6 → 크림 #fff6ea.

## 0.3.0 — 2026-12-05

- 페이지 방향 **C 차분한 업무용** 확정(Allen 선택), 화면은 **다크 모드 하나**: 짙은 바탕·밝은 글자·푸른 남색 하나, Pretendard 하나.
- 토큰을 DTCG 2025.10 형식으로: `tokens/base.tokens.json`(원시값·식구 색·글자·간격·모서리), `tokens/dark.tokens.json`(역할 색). 옛 `tokens.json`은 이것으로 바뀜.
- `tokens.css` 자동 생성, `tools/build_tokens.py`·`tools/check.py`(대비 32건 통과, 목록 밖 색 검사) — 모루 작성.
- `foundations/README.md`(색 닫힌 목록·글자·간격·차트·테마·하지 말 것), 정답 예시 `examples/report.html`·`examples/chart.html`.
- `skills/design-apply/SKILL.md`(봇이 이 시스템을 따르게 하는 스킬 원본).

## 0.2.0 — 2026-12-05

- 이모티콘 규칙을 `characters/`로 옮겨 **공통 문법 표 + 캐릭터 칸 표 + 새 식구 절차**로 정리.
- 생성 지시문 틀 `characters/gen_template.txt`와 참고 그림 `characters/ref/2_이모티콘_시트.png` 추가.
- README를 짧은 입구(먼저 알 것 5줄 + 어디를 읽나)로 줄임.
- 방법론 조사 보고서 `research/` 추가.

## 0.1.0 — 2026-12-05

- 첫 공개: 이모티콘 화풍·식구 규칙·식구 색·하지 말 것, 몽당 봇 사진.
