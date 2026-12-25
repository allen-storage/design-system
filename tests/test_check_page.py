import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_page as C  # noqa: E402

SIZES = {13, 16, 22, 36, 44, 48}


def item(t, px=16, title=""):
    return {"t": t, "px": px, "title": title}


def review(items, over=()):
    return C.review({"items": items, "over": list(over)}, SIZES)


class Review(unittest.TestCase):
    def test_clean_page_passes(self):
        fails, warns = review([item("순자산", 22, "순자산"), item("4억 8,260만원", 48), item("12월 25일 기준", 13),
                               item("지난 기록보다 312만원 늘었어요")])
        self.assertEqual((fails, warns), ([], []))

    def test_size_outside_scale(self):
        fails, _ = review([item("목표까지", 15)])
        self.assertIn("15px", fails[0])

    def test_two_big_numbers(self):
        fails, _ = review([item("45.6%", 48), item("4억 8,260만원", 48)])
        self.assertIn("2개", fails[0])

    def test_big_title_sentence_is_not_a_number(self):
        fails, _ = review([item("이번 주 봇 일, 15건 중 11건을 끝냈다", 36), item("11", 36)])
        self.assertEqual(fails, [])

    def test_guide_text(self):
        for t in ["막대를 누르면 금액과 어디서 왔는지 나와요.", "달을 누르면 그 달 일정"]:
            fails, _ = review([item(t, 13)])
            self.assertIn("안내 글", fails[0], t)

    def test_overflow(self):
        fails, _ = review([item("가")], over=["tk"])
        self.assertIn("틀 밖", fails[0])

    def test_polite_title_warns_noun_title_does_not(self):
        _, warns = review([item("하실 일이 1개 있어요", 22, "하실 일이 1개 있어요"), item("할 일 없음", 22, "할 일 없음")])
        self.assertEqual(len(warns), 1)
        self.assertIn("하실 일이 1개 있어요", warns[0])

    def test_duplicate_text(self):
        _, warns = review([item("보험 증명서 받아 두기"), item("보험 증명서 받아 두기")])
        self.assertIn("두 번", warns[0])

    def test_short_repeats_are_fine(self):
        _, warns = review([item("선택", 13), item("선택", 13), item("보험 증명서 받아 두기")])
        self.assertEqual(warns, [])

    def test_small_text_share(self):
        _, warns = review([item("가나다라마바사아자차카타파하", 13), item("가나다", 16)])
        self.assertIn("13px", warns[0])


class Numbers(unittest.TestCase):
    def test_is_number(self):
        for t in ["D-14", "1억 2,300만원", "45.6%", "+3"]:
            self.assertTrue(C.is_number(t), t)
        for t in ["연말정산 할 일 1개", "", "D-day"]:
            self.assertFalse(C.is_number(t), t)


@unittest.skipUnless(Path(C.CHROME).exists(), "크롬이 없는 컴퓨터")
class RealWidth(unittest.TestCase):
    """크롬 창은 500px보다 좁아지지 않는다. 380이 진짜 380인지 media query로 본다."""

    def test_opens_at_true_widths(self):
        page = ('<!doctype html><meta charset="utf-8"><style>body{margin:0;font-size:16px}'
                '@media(max-width:400px){p{font-size:15px}}</style>'
                '<body><p id="q"></p><script>q.textContent = location.search</script></body>')
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "이름 띄움.html"
            f.write_text(page, encoding="utf-8")
            got = C.collect(f, [380, 1180], "body", "a=1&w={w}", C.CHROME)
            seen = {w: (x["items"][0]["px"], x["items"][0]["t"]) for w, x in got.items()}
            self.assertEqual(seen, {380: (15, "?a=1&w=380"), 1180: (16, "?a=1&w=1180")})
            self.assertEqual(len(list(Path(d).iterdir())), 1)  # 점검용 사본을 남기지 않음


if __name__ == "__main__":
    unittest.main()
