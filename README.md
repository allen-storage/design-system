# Allen 디자인 시스템

Allen 개인 산출물의 모양 규칙. 관리: 몽당. 페이지 방향은 **C 차분한 업무용**, 화면은 **놓이는 곳을 따름**(밝은 화면·다크 화면 값이 짝, 구글 문서류·인쇄는 밝게), 캐릭터는 **2번 이모티콘 손그림** 식구.

## 먼저 알 것

1. 페이지·차트·슬라이드의 색·글자·간격은 **`tokens.css` 변수만** 쓴다. #hex 직접 금지. 글꼴은 Pretendard 하나.
2. 강조색 남색은 한 화면에 한 가지 일에만. 그림자 대신 선. 제목은 결론을 말한다.
3. 만든 파일은 `python3 tools/check.py <파일>`로 검사한다. 대시보드·화면은 `foundations/dashboard.md`의 점검표와 `python3 tools/check_page.py <파일>`까지.
4. 봇 사진·아이콘은 한 식구: 캐릭터마다 바탕색·몸 색·실루엣·소품만 다르고, 새 캐릭터는 기존 봇과 **D24 ≥ 35**.
5. 회사 산출물에는 쓰지 않는다(회사 브랜드를 따름). 메일·문서 초안은 볼드만.

## 어디를 읽나

| 할 일 | 읽을 곳 |
|---|---|
| 페이지·차트·슬라이드 | `foundations/README.md`, 정답 예시 `examples/report.html`·`examples/chart.html` |
| 대시보드(자주 들여다보는 숫자 화면) | `foundations/dashboard.md`(보여 주기 전 점검표 포함) |
| 캐릭터·봇 사진·아이콘 | `characters/README.md`, `characters/gen_template.txt` |
| 색·글자·간격 값 | `tokens.css`(자동 생성) ← 원본 `tokens/base·light·dark.tokens.json`(DTCG 2025.10) |
| 검사·변환 | `tools/README.md` |
| 결정 이유·접은 안 | `decisions.md` |
| 바뀐 것 | `CHANGELOG.md` |
| 봇이 이 시스템을 따르게 | `skills/design-apply/SKILL.md` |
| 설계 근거 | `research/` |

## 운영

- 이 저장소가 유일한 원본이다. claude.ai 사본은 두지 않는다.
- 토큰을 고치면 `python3 tools/build_tokens.py`로 `tokens.css`를 다시 만들고 `python3 tools/check.py`로 대비를 확인한다.
- 공개 저장소다. 개인적인 내용(결혼·여행·회사 자료·개인 경로·개인정보)은 넣지 않는다.
- 적용 도구(코드는 모루 관리, 실행은 Allen "해" 뒤): `~/Documents/Claude/bot-avatars/_src/apply_avatar.js`, `~/Documents/Claude/project-icons/_src/apply_icon.js`
