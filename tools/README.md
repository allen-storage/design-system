# tools

토큰 원본(`tokens/*.tokens.json`, DTCG 2025.10 형식)을 CSS 변수로 바꾸고(`build_tokens.py`), 색이 읽기 좋은지·허용된 색만 쓰는지 검사합니다(`check.py`). Python 3.11 이상, 표준 라이브러리만 씁니다.

**`tokens.css`는 고치지 말고 원본 json을 고친 뒤 다시 만드세요.**

```sh
python3 tools/build_tokens.py          # tokens/*.tokens.json → tokens.css
python3 tools/check.py                 # 대비 검사(light·dark)
python3 tools/check.py page.html a.css # 토큰에 없는 색 찾기
python3 tools/check_page.py page.html  # 화면 점검(크롬으로 380·1180 폭에서)
python3 -m unittest discover -s tests  # 시험
```

옵션 `--base --light --dark`(입력)와 `--out`(build만)으로 경로를 바꿀 수 있습니다.

## 이름 규칙
경로를 `-`로 잇고 맨 앞 `color.`는 뺍니다: `color.bg.page` → `--bg-page`, `color.family.x.bg` → `--family-x-bg`, `size.avatar` → `--size-avatar`.
색은 `hex`, dimension은 `48px` 꼴, 그 밖의 타입은 값 그대로 씁니다. 별칭 `"{경로}"`은 끝까지 풀어서 실제 값으로 씁니다.

## 다크 모드 출력 위치
- **dark만 있을 때(현재 구성):** base + dark를 `:root` 한 곳에 넣고 `color-scheme: dark;`를 함께 씁니다. `prefers-color-scheme`·`data-theme` 블록은 만들지 않습니다. light가 없는 건 정상이라 경고도 없습니다.
- **light·dark가 둘 다 있을 때(나중에 밝은 화면을 다시 더할 때):** base + light는 `:root`, dark는 같은 값을 두 곳에 넣습니다.
  - `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { … } }`
  - `:root[data-theme="dark"] { … }`
- light만 있거나 둘 다 없으면 없는 파일에 대해 경고만 내고 있는 것으로 만듭니다.

## check.py
- 인자 없음: 있는 테마(지금은 dark 하나)만, 없는 테마는 경고 없이 건너뛰고 `color.text.*` × `color.bg.*`는 4.5:1(글을 올리지 않는 `color.bg.track`은 뺌), `color.chart.*` × `color.bg.page`는 3:1 이상인지(WCAG 2.2) 표로 보여 줍니다.
- 파일 인자: `#rgb`·`#rrggbb`·`#rrggbbaa`·`rgb()`·`rgba()` 중 토큰에 없는 색을 `파일:줄: 색 — … var(--가까운-토큰)(ΔE n)` 으로 알립니다(가까운 정도는 CIELAB ΔE76). 주석, `var(--…)`, `href="#…"`, `tokens.css`는 건너뜁니다.

## check_page.py
대시보드·화면 시안을 넘기기 전에 셀 수 있는 것을 거릅니다(`foundations/dashboard.md` 6장). 맥의 Google Chrome을 headless로 씁니다(`--chrome`으로 경로 변경). 크롬 창은 500px보다 좁아지지 않아서, 창이 아니라 iframe의 폭으로 380을 맞춥니다.
- 처음 열린 모습만 봅니다. 접힌 `details` 안은 보지 않습니다.
- **고칠 것**(종료 코드 1): 글자 크기가 `font.size` 단계 밖 · 큰 숫자(36px 이상 숫자 글)가 둘 이상 · 틀 밖으로 나간 요소 · 안내 글("누르면"이 든 글)
- **볼 것**: 제목(h1~h6·summary·`data-title`)이 해요체로 끝남 · 같은 글(10자 이상)이 두 번 · 13px 글이 보이는 글의 70% 넘음
- `--width`(여러 번), `--root '#frame'`(시안 도구 띠 빼기), `--query 'page=tax&w={w}'`(`{w}`는 폭).
- 점검용 사본(`.check_page_<번호>.html`)을 같은 폴더에 잠깐 만들었다가 지웁니다.
- 정리 문서(`examples/report.html`)는 숫자 타일 줄이 있어 '큰 숫자 하나'에 걸립니다. 이 점검은 대시보드용입니다.

## 종료 코드
- `0`: 문제 없음
- `1`: 오류. build는 별칭 미해결·순환·CSS 이름 중복·JSON 오류, check는 대비 미달 또는 토큰에 없는 색이 하나라도 있을 때
