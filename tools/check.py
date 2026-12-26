#!/usr/bin/env python3
"""대비 검사(인자 없음) 또는 닫힌 색 목록 검사(html/css 파일을 인자로)."""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tokens as T  # noqa: E402

HEX_RE = re.compile(r"(?<![\w&])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![\w-])")
RGB_RE = re.compile(r"rgba?\(\s*([\d.]+%?)[\s,]+([\d.]+%?)[\s,]+([\d.]+%?)(?:\s*[,/]\s*[\d.]+%?)?\s*\)", re.I)
COMMENT_RE = re.compile(r"/\*.*?\*/|<!--.*?-->", re.S)


NO_TEXT = {"color.bg.track"}  # 막대의 빈 부분이라 글을 올리지 않는다


def _is_color(entry):
    typ, val = entry[1], entry[2]
    return typ == "color" and isinstance(val, dict) and "hex" in val


def theme_colors(base, theme):
    """테마에서 보이는 {경로: rgb}. base 위에 theme을 덮는다."""
    merged = {n: v for n, v in base.items()}
    merged.update(theme)
    return {v[0]: T.hex_to_rgb(v[2]["hex"]) for v in merged.values() if _is_color(v)}


def contrast_rows(base, theme, name):
    cols = theme_colors(base, theme)
    texts = sorted(p for p in cols if p.startswith("color.text."))
    bgs = sorted(p for p in cols if p.startswith("color.bg.") and p not in NO_TEXT)
    charts = sorted(p for p in cols if p.startswith("color.chart."))
    rows = []
    for t in texts:
        for b in bgs:
            rows.append((name, t, b, T.contrast(cols[t], cols[b]), 4.5))
    if "color.bg.page" in cols:
        for c in charts:
            rows.append((name, c, "color.bg.page", T.contrast(cols[c], cols["color.bg.page"]), 3.0))
    return rows


def run_contrast(a):
    try:
        base, light, dark = T.load_all(a.base, a.light, a.dark, warn=lambda m: print(m, file=sys.stderr))
    except (T.TokenError, OSError) as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    rows = []
    for name, th in (("light", light), ("dark", dark)):
        if th:
            rows += contrast_rows(base, th, name)
    if not rows:
        print("검사할 text/bg/chart 색이 없어요.")
        return 0
    fails = 0
    print("테마\t글자\t배경\t비율\t기준\t결과")
    for name, fg, bg, ratio, need in rows:
        ok = ratio >= need
        fails += not ok
        print(f"{name}\t{fg}\t{bg}\t{ratio:.2f}:1\t{need}:1\t{'통과' if ok else '실패'}")
    print(f"\n{len(rows)}건 중 실패 {fails}건")
    return 1 if fails else 0


def _norm(rgb, alpha=None):
    s = "#%02x%02x%02x" % tuple(rgb)
    return s + alpha if alpha and alpha != "ff" else s


def parse_hex(h):
    h = h.lower()
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    return T.hex_to_rgb(h), (h[6:8] if len(h) == 8 else None)


def parse_rgb_args(r, g, b):
    def ch(x):
        return round(float(x[:-1]) * 2.55) if x.endswith("%") else round(float(x))
    return tuple(max(0, min(255, ch(v))) for v in (r, g, b))


def palette(base, light, dark):
    """{정규화hex: [css이름...]}, 가까운 색 탐색용 {css이름: rgb}"""
    by_hex, rgbs = {}, {}
    for vars_ in (base, light, dark):
        for name, e in sorted(vars_.items()):
            if _is_color(e):
                rgb, al = parse_hex(e[2]["hex"].lstrip("#"))
                by_hex.setdefault(_norm(rgb, al), []).append(name)
                rgbs.setdefault(name, rgb)
    return by_hex, rgbs


def blank_comments(text):
    return COMMENT_RE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def nearest(rgb, rgbs):
    # 거리가 같으면 먼저 등록된 이름(base 원시값)이 이긴다
    return min(((T.delta_e76(rgb, v), n) for n, v in rgbs.items()), key=lambda x: x[0])


def check_file(path, by_hex, rgbs):
    text = blank_comments(Path(path).read_text(encoding="utf-8"))
    msgs = []
    for ln, line in enumerate(text.split("\n"), 1):
        found = []
        for m in HEX_RE.finditer(line):
            if re.search(r"""href\s*=\s*["']$""", line[:m.start()]):
                continue
            rgb, al = parse_hex(m.group(1))
            found.append((m.start(), m.group(0), rgb, _norm(rgb, al)))
        for m in RGB_RE.finditer(line):
            rgb = parse_rgb_args(*m.groups())
            found.append((m.start(), m.group(0), rgb, _norm(rgb)))
        for _, shown, rgb, key in sorted(found):
            if key in by_hex:
                continue
            de, name = nearest(rgb, rgbs)
            msgs.append(f"{path}:{ln}: {shown} — 토큰에 없는 색. 대신 var({name})를 쓰세요(ΔE {de:.1f})")
    return msgs


def run_files(a):
    try:
        base, light, dark = T.load_all(a.base, a.light, a.dark, warn=lambda m: print(m, file=sys.stderr))
    except (T.TokenError, OSError) as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    by_hex, rgbs = palette(base, light, dark)
    if not rgbs:
        print("오류: 토큰에 색이 없어요.", file=sys.stderr)
        return 1
    bad = []
    for f in a.files:
        if Path(f).name == "tokens.css":
            continue
        bad += check_file(f, by_hex, rgbs)
    for m in bad:
        print(m)
    if not bad:
        print("토큰에 없는 색이 없어요.")
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*", help="검사할 html/css 파일 (없으면 대비 검사)")
    ap.add_argument("--base", default=T.DEFAULT_BASE)
    ap.add_argument("--light", default=T.DEFAULT_LIGHT)
    ap.add_argument("--dark", default=T.DEFAULT_DARK)
    a = ap.parse_args(argv)
    return run_files(a) if a.files else run_contrast(a)


if __name__ == "__main__":
    sys.exit(main())
