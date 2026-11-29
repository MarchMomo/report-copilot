# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import analytics  # noqa: E402
from app.pipeline import check_numbers, check_sections, generate_report  # noqa: E402

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "sample_scores.csv")


class TestAnalytics(unittest.TestCase):
    def setUp(self):
        self.rows = analytics.load_rows(DATA)
        self.facts = analytics.compute(self.rows)

    def test_sample_size(self):
        self.assertEqual(self.facts["样本数"], len(self.rows))

    def test_rates_in_range(self):
        self.assertGreaterEqual(self.facts["及格率"], 0)
        self.assertLessEqual(self.facts["及格率"], 100)

    def test_subject_keys(self):
        self.assertEqual(set(self.facts["分学科"].keys()), {"语文", "数学", "英语"})

    def test_class_compare(self):
        self.assertIn("差值", self.facts["班级对比"])


class TestPipeline(unittest.TestCase):
    def test_mock_report_grounded(self):
        res = generate_report(DATA, provider="mock")
        self.assertEqual(res["numbers"]["unmatched"], [])
        self.assertEqual(res["sections"]["coverage"], 100.0)

    def test_fake_number_detected(self):
        facts = {"样本数": 10, "平均分": 80.0}
        bad = check_numbers("平均分 80.0，样本 999 条。", facts)
        self.assertIn("999", bad["unmatched"])

    def test_sections_detected(self):
        self.assertEqual(check_sections("## 一、总体概况")["coverage"], 25.0)


if __name__ == "__main__":
    unittest.main()
