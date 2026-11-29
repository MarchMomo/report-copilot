# -*- coding: utf-8 -*-
"""评测脚本：python -m eval.run_eval  → 生成 eval/report.md"""
from __future__ import annotations
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from app.pipeline import generate_report  # noqa: E402

CASES = os.path.join(os.path.dirname(__file__), "cases.json")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="mock", choices=["mock", "deepseek", "qwen"])
    args = ap.parse_args()

    with open(CASES, encoding="utf-8") as f:
        cases = json.load(f)

    rows, acc_ok, sec_ok = [], 0, 0
    for c in cases:
        res = generate_report(c["data"], provider=args.provider)
        nums, secs = res["numbers"], res["sections"]
        acc_ok += nums["number_accuracy"] >= 98
        sec_ok += secs["coverage"] >= 100
        rows.append({
            "name": c["name"],
            "numbers": nums["total_numbers"],
            "accuracy": nums["number_accuracy"],
            "unmatched": nums["unmatched"],
            "coverage": secs["coverage"],
            "elapsed": res["elapsed_s"],
        })

    out = ["# 评测报告（自动生成）", "", f"用例数：{len(rows)}　生成时间：见 git log", "",
           "| 用例 | 数字个数 | 数字准确率 | 章节覆盖 | 耗时(s) | 未匹配数字 |",
           "|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['name']} | {r['numbers']} | {r['accuracy']}% | {r['coverage']}% | "
                   f"{r['elapsed']} | {', '.join(r['unmatched']) or '-'} |")
    out += ["", f"- 数字准确率达标（≥98%）用例：{acc_ok}/{len(rows)}",
            f"- 章节覆盖满分用例：{sec_ok}/{len(rows)}", "",
            f"> 说明：本轮 provider = {args.provider}（mock 为链路验证；deepseek/qwen 为真实模型质量）。"]
    path = os.path.join(os.path.dirname(__file__), "report.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":
    main()