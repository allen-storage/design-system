import json
import os
import shutil
import stat
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "gen_sheet.sh"

FAKE_AGY = """#!/bin/sh
# 가짜 agy: usage 출력만 한다(숫자 줄만 지어낸 것)
printf 'Gemini Models\\tWeekly Limit Remaining\\t%s%%\\t2026-12-14T06:53:39Z\\n' "$FAKE_PCT"
"""

FAKE_RUN = """import json, os, sys
brain = os.environ["GEN_SHEET_BRAIN_DIR"]
open(os.environ["FAKE_CALLED"], "a").close()
d = os.path.join(brain, "session one")
os.makedirs(d, exist_ok=True)
for i, name in enumerate(["a b.jpg", "c.jpg"]):
    p = os.path.join(d, name)
    open(p, "w").write("new%d" % i)
    os.utime(p, (os.stat(p).st_atime, os.stat(p).st_mtime + i))
print("answer")
denied = json.loads(os.environ["FAKE_DENIED"])
print("AGY_RUN_SUMMARY " + json.dumps({"exit_code": int(os.environ["FAKE_RC"]), "denied": denied}), file=sys.stderr)
sys.exit(int(os.environ["FAKE_RC"]))
"""


class GenSheet(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d)
        self.brain = self.d / "brain"
        (self.brain / "old").mkdir(parents=True)
        self.old = self.brain / "old" / "before.jpg"
        self.old.write_text("old")
        self.w = self.d / "work"
        (self.w / "gen").mkdir(parents=True)
        (self.w / "gen" / "k.txt").write_text("그려 줘", encoding="utf-8")
        self.ref = self.d / "ref.png"
        self.ref.write_bytes(b"png")
        self.agy = self.d / "agy"
        self.agy.write_text(FAKE_AGY)
        self.agy.chmod(self.agy.stat().st_mode | stat.S_IXUSR)
        self.run_py = self.d / "agy_run.py"
        self.run_py.write_text(FAKE_RUN)
        self.called = self.d / "called"
        time.sleep(0.05)

    def go(self, pct=80, rc=0, denied=(), keys=("k",)):
        env = dict(os.environ, AGY_BIN=str(self.agy), AGY_RUN=str(self.run_py),
                   GEN_SHEET_BRAIN_DIR=str(self.brain), FAKE_PCT=str(pct), FAKE_RC=str(rc),
                   FAKE_DENIED=json.dumps(list(denied)), FAKE_CALLED=str(self.called))
        p = subprocess.run(["bash", str(SCRIPT), str(self.w), str(self.ref), *keys],
                           env=env, capture_output=True, text=True)
        return p.returncode, p.stdout

    def gen(self, name):
        return self.w / "gen" / name

    def test_rc3_denied_in_brain_is_ok(self):
        code, out = self.go(rc=3, denied=[{"tool": "read", "target": f"{self.brain}/x/y", "why": "deny"}])
        self.assertEqual(code, 0, out)
        self.assertNotIn("WARN", out)
        self.assertIn("k rc=3 jpg=2", out)
        self.assertEqual(self.gen("k_1.jpg").read_text(), "new0")
        self.assertEqual(self.gen("k_2.jpg").read_text(), "new1")
        self.assertEqual(self.gen("k.jpg").read_text(), "new1")

    def test_rc3_denied_outside_warns(self):
        code, out = self.go(rc=3, denied=[{"tool": "write", "target": "/elsewhere/secret", "why": "deny"}])
        self.assertIn("WARN k 막힌 동작: /elsewhere/secret", out)
        self.assertTrue(self.gen("k.jpg").exists())
        self.assertEqual(code, 0, out)

    def test_low_limit_stops(self):
        code, out = self.go(pct=20)
        self.assertEqual(code, 7, out)
        self.assertIn("STOP 제미나이 주간 남은 한도 20% (30% 미만)", out)
        self.assertFalse(self.called.exists())

    def test_rc5_fails(self):
        code, out = self.go(rc=5)
        self.assertEqual(code, 1, out)
        self.assertIn("FAIL k rc=5", out)

    def test_old_jpg_not_copied(self):
        code, out = self.go()
        self.assertEqual(code, 0, out)
        copies = sorted(p.name for p in self.gen("").glob("*.jpg"))
        self.assertEqual(copies, ["k.jpg", "k_1.jpg", "k_2.jpg"])
        self.assertNotIn("old", [self.gen(n).read_text() for n in copies])

    def test_usage_error(self):
        p = subprocess.run(["bash", str(SCRIPT), str(self.w), str(self.ref), "nokey"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
