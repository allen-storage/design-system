import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIX = HERE / "fixtures"
sys.path.insert(0, str(ROOT / "tools"))
import _tokens as T  # noqa: E402
import build_tokens  # noqa: E402
import check  # noqa: E402

ARGS = ["--base", str(FIX / "base.tokens.json"), "--light", str(FIX / "light.tokens.json"),
        "--dark", str(FIX / "dark.tokens.json")]


def run(mod, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = mod.main(argv)
    return code, out.getvalue(), err.getvalue()


class Build(unittest.TestCase):
    def build(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        out = Path(d) / "tokens.css"
        code, _, err = run(build_tokens, ARGS + ["--out", str(out)])
        self.assertEqual(code, 0, err)
        return out.read_text(encoding="utf-8")

    def test_names_and_values(self):
        css = self.build()
        self.assertIn("--family-alpha-bg: #ffd25a;", css)
        self.assertIn("--size-avatar: 48px;", css)
        self.assertIn("--size-gap: 0.5px;", css)
        self.assertIn("--font-weight-bold: 700;", css)
        self.assertNotIn("--color-", css)

    def test_alias_chain(self):
        self.assertIn("--text-main: #000000;", self.build().split("@media")[0])
        self.assertIn("--alias2: #000000;", self.build())

    def test_dark_in_two_places(self):
        css = self.build()
        self.assertIn('@media (prefers-color-scheme: dark) {\n  :root:not([data-theme="light"]) {', css)
        self.assertIn(':root[data-theme="dark"] {', css)
        self.assertEqual(css.count("--text-main: #ffffff;"), 2)
        self.assertTrue(css.startswith("/* 자동 생성"))

    def test_deterministic_sorted(self):
        a = self.build()
        self.assertEqual(a, self.build())
        root = a.split("}")[0].splitlines()[3:]
        names = [l.split(":")[0].strip() for l in root if l.strip()]
        self.assertEqual(names, sorted(names))

    def test_missing_light_dark_warns(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        code, _, err = run(build_tokens, ["--base", str(FIX / "base.tokens.json"),
                                          "--light", d + "/no.json", "--dark", d + "/no2.json",
                                          "--out", d + "/o.css"])
        self.assertEqual(code, 0)
        self.assertIn("경고", err)
        self.assertNotIn("data-theme", (Path(d) / "o.css").read_text())

    def _err(self, base=None, light=None):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        (d / "b.json").write_text(json.dumps(base or json.loads((FIX / "base.tokens.json").read_text())))
        if light is not None:
            (d / "l.json").write_text(json.dumps(light))
        code, _, err = run(build_tokens, ["--base", str(d / "b.json"), "--light", str(d / "l.json"),
                                          "--dark", str(d / "none.json"), "--out", str(d / "o.css")])
        return code, err

    def test_unresolved(self):
        code, err = self._err(light={"color": {"$type": "color", "x": {"$value": "{color.nope}"}}})
        self.assertEqual(code, 1)
        self.assertIn("풀리지 않는 별칭", err)

    def test_cycle(self):
        code, err = self._err(light={"color": {"$type": "color", "a": {"$value": "{color.b}"},
                                               "b": {"$value": "{color.a}"}}})
        self.assertEqual(code, 1)
        self.assertIn("순환", err)

    def test_duplicate_between_base_and_light(self):
        code, err = self._err(light={"color": {"$type": "color",
                                               "chart": {"one": {"$value": "{color.gray.black}"}}}})
        self.assertEqual(code, 1)
        self.assertIn("--chart-one", err)

    def test_duplicate_within_file(self):
        code, err = self._err(base={"color": {"$type": "color", "a-b": {"$value": "#fff"},
                                              "a": {"b": {"$value": "#000"}}}})
        self.assertEqual(code, 1)
        self.assertIn("--a-b", err)

    def test_duplicate_json_key(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        (d / "b.json").write_text('{"size":{"x":{"$value":1},"x":{"$value":2}}}')
        code, _, err = run(build_tokens, ["--base", str(d / "b.json"), "--out", str(d / "o.css")])
        self.assertEqual(code, 1)


class DarkOnly(unittest.TestCase):
    NOLIGHT = ["--base", str(FIX / "base.tokens.json"), "--light", "/nonexistent/light.json",
               "--dark", str(FIX / "dark.tokens.json")]

    def test_build_single_root(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        code, _, err = run(build_tokens, self.NOLIGHT + ["--out", d + "/o.css"])
        css = (Path(d) / "o.css").read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(css.count(":root {"), 1)
        self.assertIn("color-scheme: dark;", css)
        self.assertIn("--text-main: #ffffff;", css)
        self.assertIn("--bg-page: #101418;", css)
        self.assertIn("--family-alpha-bg: #ffd25a;", css)
        self.assertNotIn("@media", css)
        self.assertNotIn("data-theme", css)

    def test_check_only_dark(self):
        code, out, err = run(check, self.NOLIGHT)
        self.assertEqual(code, 1)  # 픽스처 dark에는 일부러 넣은 실패(4.13:1)가 있다
        self.assertEqual(err, "")  # light 없음 경고가 없어야 한다
        self.assertNotIn("light\t", out)
        self.assertIn("dark\t", out)


class Contrast(unittest.TestCase):
    def test_math(self):
        self.assertAlmostEqual(T.contrast((0, 0, 0), (255, 255, 255)), 21.0, places=6)
        self.assertAlmostEqual(T.contrast((255, 255, 255), (255, 255, 255)), 1.0)

    def test_fixture_pass_and_fail(self):
        code, out, _ = run(check, ARGS)
        self.assertEqual(code, 1)  # #777 on white = 4.48 < 4.5 (text.weak), chart.two 4.48 passes 3:1
        lines = [l.split("\t") for l in out.splitlines() if "\t" in l]
        weak = [l for l in lines if l[1] == "color.text.weak" and l[0] == "light"][0]
        self.assertEqual(weak[5], "실패")
        main = [l for l in lines if l[1] == "color.text.main" and l[0] == "light"][0]
        self.assertEqual(main[3], "21.00:1")
        self.assertEqual(main[5], "통과")
        chart = [l for l in lines if l[1] == "color.chart.two" and l[0] == "dark"][0]
        self.assertEqual(chart[4], "3.0:1")
        self.assertEqual(chart[5], "통과")


class NoTextSurface(unittest.TestCase):
    def test_track_is_left_out_of_text_contrast(self):
        color = lambda path, value: (path, "color", {"hex": value})
        base = {"t": color("color.text.primary", "#1c1c1e"), "k": color("color.bg.track", "#1c1c1e"),
                "c": color("color.bg.card", "#ffffff")}
        self.assertEqual([r[2] for r in check.contrast_rows(base, {}, "light")], ["color.bg.card"])


class Files(unittest.TestCase):
    def test_html_lines_and_suggestion(self):
        code, out, _ = run(check, ARGS + [str(FIX / "sample.html")])
        self.assertEqual(code, 1)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 2, out)
        self.assertIn("sample.html:4: #fe0000 — 토큰에 없는 색. 대신 var(--", lines[0])
        self.assertIn("ΔE", lines[0])
        self.assertIn("sample.html:5: rgb(254, 0, 0)", lines[1])
        self.assertNotIn("#123456", out)   # 주석
        self.assertNotIn("#fade", out)     # href 앵커
        self.assertNotIn("#ffffff", out)   # 토큰에 있음
        self.assertNotIn("#FFD25A", out)   # 대소문자 무시

    def test_css_shorthand_and_nearest(self):
        code, out, _ = run(check, ARGS + [str(FIX / "sample.css")])
        self.assertEqual(code, 1)
        self.assertEqual(len(out.strip().splitlines()), 1)  # #000 ok
        self.assertIn("sample.css:2: #7a7a7a", out)
        self.assertIn("var(--gray-mid)", out)

    def test_clean_file_exit_0(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        (d / "ok.css").write_text("a{color:#fff;background:var(--bg-page)}")
        code, _, _ = run(check, ARGS + [str(d / "ok.css")])
        self.assertEqual(code, 0)

    def test_cli_exit_code(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "check.py"), *ARGS,
                            str(FIX / "sample.css")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
