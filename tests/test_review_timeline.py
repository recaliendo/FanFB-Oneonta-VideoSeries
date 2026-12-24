"""Synthetic timeline fixtures. No project recordings are needed."""
import unittest

from fanfb.review_timeline import check_cut, make_caps, map_frame, margin, wrap


class ReviewTimelineTests(unittest.TestCase):
    def setUp(self):
        self.line = dict(id=1, start_cs=10, speech_end_cs=260,
                         text="The score changed. The visitors win.")
        self.cut = dict(frames=75, fps=25, dialogue=[self.line],
                        shots=[dict(id=2, start_frame=0, end_frame=45),
                               dict(id=5, start_frame=45, end_frame=75)],
                        captions=make_caps(self.line, [(3, 120)]))

    def test_nonconsecutive_shot_numbers(self):
        check_cut(self.cut)
        self.assertEqual(self.cut["captions"][1]["in_cs"], 130)

    def test_reject_gap(self):
        self.cut["shots"][1]["start_frame"] += 1
        with self.assertRaises(ValueError):
            check_cut(self.cut)

    def test_reject_collision(self):
        self.cut["captions"][1]["in_cs"] -= 1
        with self.assertRaises(ValueError):
            check_cut(self.cut)

    def test_reject_dropped_words(self):
        self.cut["captions"].pop()
        with self.assertRaises(ValueError):
            check_cut(self.cut)

    def test_frame_rate_and_new_take(self):
        spans = [dict(src=2, at=0, rate=1.1), dict(src=7, at=2, rate=1)]
        self.assertEqual(map_frame(40, 25, spans), 94)
        self.assertEqual(map_frame(50, 25, spans), 175)

    def test_exact_margin(self):
        self.assertEqual(margin("10.21", "10.20"), "0.01")

    def test_caption_balancing_preserves_copy(self):
        sentence = "The scoreboard tells the whole story."
        _, rows = wrap(sentence)
        self.assertEqual(" ".join(rows), sentence)
        self.assertLessEqual(len(rows), 2)

    def test_automatic_captions(self):
        self.line["text"] *= 4
        self.cut["captions"] = make_caps(self.line)
        self.assertGreater(len(self.cut["captions"]), 1)
        check_cut(self.cut)
