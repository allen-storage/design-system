# Allen 디자인 시스템

Allen 개인 산출물의 모양 규칙. 관리: 몽당. 지금 들어 있는 것은 **이모티콘 식구(봇 사진·프로젝트 아이콘)** 규칙이다. 페이지용 색·글꼴·정답 예시는 v1에서 더한다.

## 먼저 알 것

1. 봇 사진·프로젝트 아이콘은 모두 **2번 이모티콘 손그림** 화풍의 한 식구다.
2. 캐릭터마다 다른 것은 **바탕색·몸 색·실루엣·소품** 넷뿐이다. 나머지는 모두 같게.
3. 24px에선 바탕색이 구분을 거의 결정한다. 새 캐릭터는 기존 모든 봇과 **D24 ≥ 35**.
4. 봇과 그 봇이 일하는 프로젝트는 **같은 바탕색**, 나머지는 모두 다른 색.
5. 금박, 3D 인형풍, 몸에 감은 줄·띠, 코랄·와인색은 **다시 내지 않는다**.

## 어디를 읽나

| 할 일 | 읽을 곳 |
|---|---|
| 캐릭터 그리기·새 봇 사진 | `characters/README.md` (공통 문법·캐릭터 칸·절차·하지 말 것), `characters/gen_template.txt` |
| 색 값 | `tokens.json` |
| 결정 이유·접은 안 | `decisions.md` |
| 바뀐 것 | `CHANGELOG.md` |
| 자산이 있는 곳 | `inventory.md` |
| 설계 근거 | `research/` |

## 운영

- 원본은 이 저장소. claude.ai 'Allen 디자인 시스템' 아티팩트는 v1에서 만드는 사본(저장소 → 아티팩트 한 방향).
- 공개 저장소다. 개인적인 내용(결혼·여행·회사 자료·개인 경로·개인정보)은 넣지 않는다.
- 적용 도구(코드는 모루 관리, 실행은 Allen "해" 뒤): `~/Documents/Claude/bot-avatars/_src/apply_avatar.js`, `~/Documents/Claude/project-icons/_src/apply_icon.js` (`ELECTRON_RUN_AS_NODE=1 /Applications/Orca.app/Contents/MacOS/Orca <스크립트> list|set …`)
