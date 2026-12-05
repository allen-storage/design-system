# tools

토큰 원본(`tokens/*.tokens.json`, DTCG 2025.10 형식)을 CSS 변수로 바꾸고(`build_tokens.py`), 색이 읽기 좋은지·허용된 색만 쓰는지 검사합니다(`check.py`). Python 3.11 이상, 표준 라이브러리만 씁니다.

**`tokens.css`는 고치지 말고 원본 json을 고친 뒤 다시 만드세요.**

```sh
python3 tools/build_tokens.py          # tokens/*.tokens.json → tokens.css
python3 tools/check.py                 # 대비 검사(light·dark)
python3 tools/check.py page.html a.css # 토큰에 없는 색 찾기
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
- 인자 없음: 있는 테마(지금은 dark 하나)만, 없는 테마는 경고 없이 건너뛰고 `color.text.*` × `color.bg.*`는 4.5:1, `color.chart.*` × `color.bg.page`는 3:1 이상인지(WCAG 2.2) 표로 보여 줍니다.
- 파일 인자: `#rgb`·`#rrggbb`·`#rrggbbaa`·`rgb()`·`rgba()` 중 토큰에 없는 색을 `파일:줄: 색 — … var(--가까운-토큰)(ΔE n)` 으로 알립니다(가까운 정도는 CIELAB ΔE76). 주석, `var(--…)`, `href="#…"`, `tokens.css`는 건너뜁니다.

## 종료 코드
- `0`: 문제 없음
- `1`: 오류. build는 별칭 미해결·순환·CSS 이름 중복·JSON 오류, check는 대비 미달 또는 토큰에 없는 색이 하나라도 있을 때
