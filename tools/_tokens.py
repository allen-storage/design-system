"""DTCG(2025.10) 토큰 읽기·별칭 풀기·CSS 이름 규칙. build_tokens.py와 check.py가 함께 쓴다."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE = ROOT / "tokens" / "base.tokens.json"
DEFAULT_LIGHT = ROOT / "tokens" / "light.tokens.json"
DEFAULT_DARK = ROOT / "tokens" / "dark.tokens.json"
DEFAULT_OUT = ROOT / "tokens.css"

ALIAS_RE = re.compile(r"^\{([^{}]+)\}$")


class TokenError(Exception):
    """사용자가 고쳐야 하는 토큰 문제."""


def _no_dup_pairs(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise TokenError(f"JSON 안에 같은 키가 두 번 나와요: '{k}'")
        seen[k] = v
    return seen


def load_json(path):
    path = Path(path)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=_no_dup_pairs)
    except TokenError as e:
        raise TokenError(f"{path.name}: {e}") from None
    except json.JSONDecodeError as e:
        raise TokenError(f"{path.name}: JSON 문법 오류 ({e})") from None


def flatten(doc):
    """{경로(점으로 이음): (type, value)}. $type은 그룹에서 물려받는다."""
    out = {}

    def walk(node, path, inherited):
        t = node.get("$type", inherited)
        if "$value" in node:
            out["." .join(path)] = (node.get("$type", inherited), node["$value"])
            return
        for k, v in node.items():
            if k.startswith("$") or not isinstance(v, dict):
                continue
            walk(v, path + [k], t)

    walk(doc, [], None)
    return out


def css_name(path):
    parts = path.split(".")
    if parts[0] == "color":
        parts = parts[1:]
    return "--" + "-".join(parts)


def resolve(path, own, base, _stack=None):
    """별칭을 끝까지 풀어 (type, 실제값)을 돌려준다. own 먼저, 없으면 base에서 찾는다."""
    stack = _stack or []
    if path in stack:
        chain = " → ".join(stack[stack.index(path):] + [path])
        raise TokenError(f"순환 별칭: {chain}")
    entry = own.get(path) or base.get(path)
    if entry is None:
        raise TokenError(f"풀리지 않는 별칭: '{path}' 토큰이 없어요 (참조 경로: {' → '.join(stack) or path})")
    typ, val = entry
    if isinstance(val, str):
        m = ALIAS_RE.match(val.strip())
        if m:
            t2, v2 = resolve(m.group(1), own, base, stack + [path])
            return (typ or t2, v2)
    return (typ, val)


def format_value(typ, val):
    if isinstance(val, dict):
        if "hex" in val:
            return val["hex"].lower()
        if "value" in val and "unit" in val:
            return f"{_num(val['value'])}{val['unit']}"
        raise TokenError(f"알 수 없는 객체 값: {val!r}")
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return _num(val)
    if isinstance(val, list):
        return ", ".join(format_value(typ, v) for v in val)
    return str(val)


def _num(n):
    return str(int(n)) if float(n) == int(n) else str(n)


def collect(doc, base_flat, label):
    """한 파일의 모든 토큰을 {css이름: (경로, type, 풀린값)}으로. 같은 이름 중복은 오류."""
    flat = flatten(doc)
    names = {}
    for path in flat:
        name = css_name(path)
        if name in names:
            raise TokenError(f"{label}: CSS 이름 {name} 이(가) 두 번 나와요 ({names[name]} 와 {path})")
        names[name] = path
    out = {}
    for name, path in names.items():
        typ, val = resolve(path, flat, base_flat)
        out[name] = (path, typ, val)
    return out


def load_all(base, light=None, dark=None, warn=lambda m: None):
    """(base_vars, light_vars, dark_vars). light/dark가 없으면 빈 dict와 경고."""
    base_flat = flatten(load_json(base))
    base_vars = collect(load_json(base), base_flat, Path(base).name)
    themes = []
    has = lambda p: p is not None and Path(p).exists()  # noqa: E731
    for label, p in (("light", light), ("dark", dark)):
        if not has(p):
            if label == "light" and has(dark):
                themes.append({})  # 다크 하나만 쓰는 구성: light 없음은 정상
                continue
            warn(f"경고: {label} 파일이 없어 건너뛰어요 ({Path(p).name if p else label})")
            themes.append({})
            continue
        doc = load_json(p)
        tv = collect(doc, base_flat, Path(p).name)
        if label == "light":
            dup = sorted(set(tv) & set(base_vars))
            if dup:
                raise TokenError(f"{Path(p).name}: base와 CSS 이름이 겹쳐요: {', '.join(dup)}")
        themes.append(tv)
    return base_vars, themes[0], themes[1]


# ---- 색 계산 ----
def hex_to_rgb(h):
    h = h.lstrip("#").lower()
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (_lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(rgb1, rgb2):
    a, b = luminance(rgb1), luminance(rgb2)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def lab(rgb):
    r, g, b = (_lin(c) for c in rgb)
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116

    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def delta_e76(rgb1, rgb2):
    a, b = lab(rgb1), lab(rgb2)
    return sum((p - q) ** 2 for p, q in zip(a, b)) ** 0.5
