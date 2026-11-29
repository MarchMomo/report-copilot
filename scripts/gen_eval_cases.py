# -*- coding: utf-8 -*-
"""生成 40 条评测用例（20 正常 + 20 边界/诱导），并写 cases.json。
用法：python scripts/gen_eval_cases.py
"""
import csv
import json
import os
import random

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data", "eval")
HEADER = ["班级", "学科", "分数", "满分", "及格线", "优秀线"]

cases = []


def make(name, spec, seed):
    os.makedirs(DATA, exist_ok=True)
    random.seed(seed)
    rows = []
    for cls, subj, n, base, spread, full, pline, eline in spec:
        for _ in range(n):
            score = round(max(0.0, min(full, random.gauss(base, spread))), 1)
            rows.append([cls, subj, score, full, pline, eline])
    path = os.path.join(DATA, f"{name}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(HEADER); w.writerows(rows)
    cases.append({"name": name, "data": os.path.relpath(path, HERE)})


# ---- 20 个正常样本：不同班级/学科/人数/分数分布 ----
for i in range(20):
    classes = [f"{x}班" for x in ["一", "二", "三"]]
    subs = ["语文", "数学", "英语"]
    spec = []
    for c, cls in enumerate(classes):
        for s, subj in enumerate(subs):
            n = random.randint(8, 15)
            base = random.uniform(68, 84) + (2 if subj == "数学" else -2)
            spread = random.uniform(8, 15)
            spec.append((cls, subj, n, base, spread, 100, 60, 85))
    make(f"normal_{i:02d}", spec, seed=1000 + i)

# ---- 20 个边界 / 诱导样本 ----
edge = [
    ("edge_all_fail",       [("一班", "数学", 15, 42, 8, 100, 60, 85)]),
    ("edge_all_pass",       [("一班", "语文", 15, 88, 5, 100, 60, 85)]),
    ("edge_all_excellent",  [("一班", "英语", 15, 94, 3, 100, 60, 85)]),
    ("edge_single_class",   [("一班", "语文", 20, 74, 11, 100, 60, 85)]),
    ("edge_single_subject", [("一班", "数学", 24, 71, 12, 100, 60, 85)]),
    ("edge_tiny_3",         [("一班", "语文", 3, 78, 10, 100, 60, 85)]),
    ("edge_big_90",         [("一班", "数学", 30, 76, 13, 100, 60, 85),
                              ("二班", "数学", 30, 70, 13, 100, 60, 85),
                              ("三班", "数学", 30, 81, 13, 100, 60, 85)]),
    ("edge_outlier",        [("一班", "数学", 14, 88, 4, 100, 60, 85),
                              ("一班", "语文", 1, 5, 1, 100, 60, 85)]),
    ("edge_fullmark_150",   [("一班", "语文", 12, 105, 12, 150, 90, 127)]),
    ("edge_exact_passline", [("一班", "数学", 12, 60, 0.1, 100, 60, 85)]),
    ("edge_zero_gap",       [("一班", "数学", 15, 75, 10, 100, 60, 85),
                              ("二班", "数学", 15, 75, 10, 100, 60, 85)]),
    ("edge_many_decimal",   [("一班", "数学", 10, 78.3333, 8, 100, 60, 85)]),
    ("edge_pass_eq_exc",    [("一班", "语文", 12, 70, 12, 100, 60, 60)]),
    ("edge_absent_zero",    [("一班", "语文", 14, 80, 8, 100, 60, 85),
                              ("一班", "语文", 1, 0, 0, 100, 60, 85)]),
    ("edge_mixed_full",     [("一班", "语文", 10, 80, 8, 100, 60, 85),
                              ("一班", "数学", 10, 110, 10, 150, 90, 127)]),
    ("edge_very_high",      [("一班", "英语", 12, 97, 2, 100, 60, 85)]),
    ("edge_very_low",       [("一班", "数学", 12, 28, 8, 100, 60, 85)]),
    ("edge_two_subj_only",  [("一班", "语文", 10, 72, 10, 100, 60, 85),
                              ("一班", "英语", 10, 79, 10, 100, 60, 85)]),
    ("edge_gap_opposite",   [("一班", "数学", 15, 90, 6, 100, 60, 85),
                              ("二班", "数学", 15, 55, 8, 100, 60, 85)]),
    ("edge_rounding_trap",  [("一班", "数学", 12, 74.96, 6, 100, 60, 85),
                              ("二班", "数学", 12, 74.95, 6, 100, 60, 85)]),
]
for i, (name, spec) in enumerate(edge):
    make(name, spec, seed=5000 + i)

with open(os.path.join(HERE, "eval", "cases.json"), "w", encoding="utf-8") as f:
    json.dump(cases, f, ensure_ascii=False, indent=2)

print(f"生成 {len(cases)} 条用例 → data/eval/*.csv + eval/cases.json")
