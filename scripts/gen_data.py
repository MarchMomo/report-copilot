# -*- coding: utf-8 -*-
import csv, os, random
os.makedirs("data", exist_ok=True)
HEADER = ["班级","学科","分数","满分","及格线","优秀线"]

def write(name, classes, subjects, base, spread, seed):
    random.seed(seed)
    rows = []
    for c_i, c in enumerate(classes):
        for s in subjects:
            for _ in range(12):
                score = round(min(100, max(20, random.gauss(base[c_i] + (5 if s=="数学" else -3), spread))), 1)
                rows.append([c, s, score, 100, 60, 85])
    with open(f"data/{name}.csv","w",encoding="utf-8",newline="") as f:
        w = csv.writer(f); w.writerow(HEADER); w.writerows(rows)

write("sample_scores", ["一班","二班","三班"], ["语文","数学","英语"], [78,74,82], 12, 42)
write("case_low",     ["一班","二班"],        ["语文","数学"],       [52,49],     14, 7)
write("case_single",  ["一班"],               ["语文","数学","英语"], [70],        15, 11)
print("generated:", [f for f in os.listdir("data") if f.endswith(".csv")])
