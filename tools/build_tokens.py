#!/usr/bin/env python3
"""DTCG 토큰(tokens/*.tokens.json)을 CSS 변수(tokens.css)로 바꾼다."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tokens as T  # noqa: E402

HEADER = "/* 자동 생성 — 고치지 말 것. 원본은 tokens/*.tokens.json (tools/build_tokens.py) */"


def _lines(vars_, indent):
    return [f"{indent}{n}: {T.format_value(t, v)};" for n, (_, t, v) in sorted(vars_.items())]


def render(base_vars, light_vars, dark_vars):
    if dark_vars and not light_vars:
        # 다크 하나만 쓰는 구성: base + dark를 :root 한 곳에
        root = {**base_vars, **dark_vars}
        return "\n".join([HEADER, "", ":root {", "  color-scheme: dark;", *_lines(root, "  "), "}"]) + "\n"
    root = {**base_vars, **light_vars}
    out = [HEADER, "", ":root {", *_lines(root, "  "), "}"]
    if dark_vars:
        out += ["", "@media (prefers-color-scheme: dark) {",
                '  :root:not([data-theme="light"]) {', *_lines(dark_vars, "    "), "  }", "}",
                "", ':root[data-theme="dark"] {', *_lines(dark_vars, "  "), "}"]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", default=T.DEFAULT_BASE)
    ap.add_argument("--light", default=T.DEFAULT_LIGHT)
    ap.add_argument("--dark", default=T.DEFAULT_DARK)
    ap.add_argument("--out", default=T.DEFAULT_OUT)
    a = ap.parse_args(argv)
    try:
        b, l, d = T.load_all(a.base, a.light, a.dark, warn=lambda m: print(m, file=sys.stderr))
    except (T.TokenError, OSError) as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    Path(a.out).write_text(render(b, l, d), encoding="utf-8")
    print(f"{a.out}: 변수 {len(b) + len(l)}개(root) + 다크 {len(d)}개")
    return 0


if __name__ == "__main__":
    sys.exit(main())
