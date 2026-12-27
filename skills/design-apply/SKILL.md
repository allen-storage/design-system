---
name: design-apply
description: Allen 개인 산출물(아티팩트·HTML 페이지·차트·슬라이드·공유 페이지·봇 사진·아이콘)을 만들 때 Allen 디자인 시스템(~/Documents/Claude/design-system)을 따르게 한다. 보이는 개인 산출물을 만들거나 고치기 전에 쓴다. 회사(다락·어피닛·SRST) 산출물과 메일·문서 초안에는 쓰지 않는다.
---

# design-apply — Allen 디자인 시스템 따르기

원본: `~/Documents/Claude/design-system` (공개 GitHub `allen-storage/design-system`). 관리: 몽당.

## 쓰지 않는 곳

- **회사 산출물**(다락·어피닛·SRST 등): 그 회사 브랜드를 따른다. 이 시스템을 입히지 않는다.
- **메일·문서 초안**: 서식 없이 볼드만.

## 페이지·차트·슬라이드를 만들 때

1. `README.md`(짧음)와 `foundations/README.md`를 읽는다.
2. **색·글자·간격은 `tokens.css`의 변수만** 쓴다. #hex를 직접 쓰지 않는다.
   - 아티팩트처럼 외부 CSS를 못 불러오는 곳: `tokens.css` 내용을 `<style>` 맨 앞에 그대로 붙여 넣는다.
   - 글꼴: Orca 채팅 그림·HTML 파일은 `https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css`. claude.ai 아티팩트는 외부 글꼴 CSS를 넣지 않는다(Google Fonts만 열림, 대체 글꼴로 보임).
3. 그래프가 있으면 **모양부터 고른다**(`foundations/README.md` 4장 첫 줄). 그다음 맞는 정답 예시가 `examples/`에 있으면 베껴 시작한다: 정리 문서·표·막대 = `examples/report.html`, 선 차트 = `examples/chart.html`. 맞는 예시가 없다고 고른 모양을 막대나 선으로 바꾸지 않는다.
4. 다 만들면 `python3 ~/Documents/Claude/design-system/tools/check.py <파일>`. 목록 밖 색이 나오면 메시지가 알려 주는 변수로 바꾼다.
   - **대시보드·화면**이면 `foundations/dashboard.md`도 읽는다. 바탕 글자는 16(13은 덧붙임에만), 큰 숫자는 하나, 제목은 명사로 끊고 설명은 해요체(자산 대시보드는 설명도 명사로, 되도록 한 문장). 보여 주기 전에 6장 점검표를 지나고 `python3 ~/Documents/Claude/design-system/tools/check_page.py <파일>`을 돌린다.
5. 화면은 **놓이는 곳을 따른다**. `tokens.css`에 밝은·다크 값이 짝으로 있어 보는 사람(Orca 채팅 그림은 Orca 화면) 설정을 따른다. 페이지에서 테마나 색을 따로 만들지 않는다. PDF·인쇄·남에게 보내는 페이지는 `<html data-theme="light">`.
6. **구글 시트·문서·슬라이드**는 밝은 화면 값과 맑은 고딕(`foundations/README.md` 8장). 칸을 검게 칠하지 않는다.

## 그림·캐릭터가 필요할 때

- 봇 사진·프로젝트 아이콘 규칙은 `characters/README.md`.
- **새 색·아이콘·캐릭터가 필요하면 직접 만들지 말고 몽당에게 묻는다**: `orca orchestration send --to bot:몽당 --type question --subject "..." --body "쓰일 곳·크기·합격 기준"`.
