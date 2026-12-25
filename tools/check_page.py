#!/usr/bin/env python3
"""화면 점검: 페이지를 크롬으로 실제 폭에서 열어 셀 수 있는 것을 거른다(foundations/dashboard.md 점검표).

- 글자 크기가 단계(tokens의 font.size) 밖인가
- 큰 숫자(36px 이상, 숫자가 든 글)가 한 화면에 둘 이상인가
- 틀 밖으로 나간 요소가 있나
- 안내 글("누르면 … 나와요", "달을 누르면 그 달 일정")이 있나
- 제목(h1~h6 · summary · data-title)이 해요체('요')로 끝나나
- 같은 글이 한 화면에 두 번 나오나
- 13px 글이 보이는 글의 70%를 넘나(읽는 글까지 13px로 내려앉은 흔적. 12/25 대시보드 시안: 바탕 13px일 때 91~96%, 단계를 지킨 뒤 54~59%)

처음 열린 모습(접힌 것은 접힌 채)만 본다. 판단이 필요한 것(3초 안에 보이나, 지워도 되는 글인가)은 사람이 본다.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tokens as T  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HERO_MIN = 36
SMALL_SHARE_MAX = 0.70
DUP_MIN_CHARS = 10
GUIDE_RE = re.compile(r"누르면|눌러서|누르세요|탭하면|클릭하면")
POLITE_END_RE = re.compile(r"요[.!?…]?$")

# 페이지 안에서 돌아 보이는 글을 모아 바깥 틀(WRAP)로 보낸다
COLLECT_JS = r"""
addEventListener('load', () => setTimeout(() => {
  const root = document.querySelector(__ROOT__) || document.body, rr = root.getBoundingClientRect();
  // 접힌 details 안(요약 줄 말고)은 보이지 않는 글로 친다
  const seen = e => e.getClientRects().length > 0 && !e.closest('details:not([open]) > :not(summary)')
    && (e.checkVisibility ? e.checkVisibility({ visibilityProperty: true }) : getComputedStyle(e).visibility !== 'hidden');
  const items = [], over = [];
  root.querySelectorAll('*').forEach(e => {
    if (!seen(e) || ['SCRIPT', 'STYLE', 'TITLE'].includes(e.tagName)) return;
    const r = e.getBoundingClientRect();
    if (r.width && (r.right > rr.right + 0.5 || r.left < rr.left - 0.5)) over.push(e.id || String(e.className) || e.tagName);
    const own = [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').replace(/\s+/g, ' ').trim();
    if (!own) return;
    const head = e.closest('h1,h2,h3,h4,h5,h6,summary,[data-title]');
    items.push({ t: own, px: Math.round(parseFloat(getComputedStyle(e).fontSize)),
                 title: head ? head.textContent.replace(/\s+/g, ' ').trim() : '' });
  });
  parent.postMessage({ w: innerWidth, items, over }, '*');
}, 500));
"""
# 크롬 창은 500px보다 좁아지지 않아서(맥, 2026-12 확인) 창 폭이 아니라 iframe 폭으로 연다.
# 폭마다 iframe 하나씩 나란히 두고, 돌아온 글을 <pre id="__check_page">에 폭별로 적는다.
WRAP = """<!doctype html><meta charset="utf-8"><body style="margin:0;display:flex"><script>
const got = {}, pre = document.createElement('pre'); pre.id = '__check_page'; pre.hidden = true; document.body.append(pre);
addEventListener('message', e => { if (!e.data.items) return; got[e.data.w] = e.data; pre.textContent = JSON.stringify(got); });
</script>__FRAMES__"""
DUMP_RE = re.compile(r'<pre id="__check_page" hidden="">(.*?)</pre>', re.S)


def is_number(text):
    """숫자 글인가: 빈칸 뺀 글자의 절반 이상이 숫자('D-14', '1억 2,300만원'). 숫자가 든 제목 문장은 아님."""
    chars = re.sub(r"\s", "", text)
    return bool(chars) and sum(c.isdigit() for c in chars) * 2 >= len(chars)


def allowed_sizes(base_path):
    """tokens의 font.size 값(px) 모음."""
    flat = T.flatten(T.load_json(base_path))
    return {int(v[1]["value"]) for k, v in flat.items() if k.startswith("font.size.")}


def review(data, sizes):
    """모은 글(data = {items, over})을 점검해 (fails, warns) 문장 목록을 돌려준다."""
    items, fails, warns = data["items"], [], []
    bad = sorted({i["px"] for i in items} - sizes)
    if bad:
        eg = {px: next(i["t"] for i in items if i["px"] == px) for px in bad}
        fails += [f"글자 크기 {px}px은 단계 밖이에요(예: {eg[px][:20]!r}). 단계: {sorted(sizes)}" for px in bad]
    heroes = [i["t"] for i in items if i["px"] >= HERO_MIN and is_number(i["t"])]
    if len(heroes) > 1:
        fails.append(f"큰 숫자({HERO_MIN}px 이상)가 {len(heroes)}개예요: {heroes[:4]}. 한 화면에 하나만 둬요.")
    if data["over"]:
        fails.append(f"틀 밖으로 나간 요소 {len(data['over'])}개: {data['over'][:5]}")
    guides = sorted({i["t"] for i in items if GUIDE_RE.search(i["t"])})
    fails += [f"안내 글이에요, 빼요: {t[:40]!r}" for t in guides]
    titles = sorted({i["title"] for i in items if i["title"] and POLITE_END_RE.search(i["title"])})
    warns += [f"제목이 해요체로 끝나요, 명사로 끊어요: {t[:40]!r}" for t in titles]
    dup = [t for t, n in Counter(i["t"] for i in items if len(i["t"]) >= DUP_MIN_CHARS).items() if n > 1]
    warns += [f"같은 글이 두 번 나와요: {t[:40]!r}" for t in dup]
    total = sum(len(i["t"]) for i in items)
    small = sum(len(i["t"]) for i in items if i["px"] == min(sizes))
    if total and small / total > SMALL_SHARE_MAX:
        warns.append(f"{min(sizes)}px 글이 보이는 글의 {small / total:.0%}예요({SMALL_SHARE_MAX:.0%} 넘음). "
                     "읽는 글은 16px이고, 13px은 기준일·단위·도움말에만 써요.")
    return fails, warns


def collect(page, widths, root, query, chrome):
    """크롬(headless)으로 page를 폭마다 열어 보이는 글을 모은다. {폭: {items, over}}.

    점검용 사본은 상대 경로(tokens.css 등)가 그대로 풀리게 같은 폴더에 잠깐 두었다 지운다.
    """
    src = page.read_text(encoding="utf-8")
    js = COLLECT_JS.replace("__ROOT__", json.dumps(root))
    copy = page.with_name(f".check_page_{os.getpid()}.html")
    with tempfile.TemporaryDirectory(prefix="check_page_", ignore_cleanup_errors=True) as tmp:
        try:
            copy.write_text(src.replace("</body>", f"<script>{js}</script></body>", 1), encoding="utf-8")
            url = copy.resolve().as_uri() + ("?" + query if query else "")
            frames = "".join(f'<iframe src="{html.escape(url.replace("{w}", str(w)))}" '
                             f'style="flex:none;width:{w}px;height:1200px;border:0"></iframe>' for w in widths)
            wrap = Path(tmp) / "wrap.html"
            wrap.write_text(WRAP.replace("__FRAMES__", frames), encoding="utf-8")
            out = subprocess.run([chrome, "--headless=new", f"--user-data-dir={tmp}/profile", "--hide-scrollbars",
                                  f"--window-size={max(500, sum(widths))},1200", "--virtual-time-budget=5000",
                                  "--dump-dom", wrap.as_uri()], capture_output=True, text=True, timeout=60).stdout
        finally:
            copy.unlink(missing_ok=True)
    m = DUMP_RE.search(out)
    got = {int(w): d for w, d in json.loads(html.unescape(m.group(1)) or "{}").items()} if m else {}
    missing = [w for w in widths if w not in got]
    if missing:
        raise RuntimeError(f"{missing}px: 글을 모으지 못했어요(페이지에 </body>가 있는지, 크롬 경로가 맞는지 보세요)")
    return got


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", type=Path)
    ap.add_argument("--width", type=int, action="append", help="볼 폭(여러 번 가능). 기본 380과 1180")
    ap.add_argument("--root", default="body", help="점검할 틀(CSS 선택자). 시안 도구 띠를 빼려면 예: '#frame'")
    ap.add_argument("--query", default="", help="주소 뒤에 붙일 값. {w}는 폭으로 바뀜. 예: 'page=tax&w={w}'")
    ap.add_argument("--chrome", default=CHROME)
    ap.add_argument("--base", type=Path, default=T.DEFAULT_BASE)
    a = ap.parse_args(argv)
    sizes, code = allowed_sizes(a.base), 0
    widths = a.width or [380, 1180]
    got = collect(a.page, widths, a.root, a.query, a.chrome)
    for w in widths:
        fails, warns = review(got[w], sizes)
        print(f"[{w}px] 고칠 것 {len(fails)} · 볼 것 {len(warns)}")
        for f in fails:
            print(f"  고칠 것: {f}")
        for x in warns:
            print(f"  볼 것: {x}")
        code |= bool(fails)
    return int(code)


if __name__ == "__main__":
    sys.exit(main())
