# -*- coding: utf-8 -*-
"""命令行入口：python -m app.cli --data data/sample_scores.csv"""
from __future__ import annotations

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import argparse
import json
import os

from .pipeline import generate_report


def main() -> None:
    ap = argparse.ArgumentParser(description="学情成效报告生成助手")
    ap.add_argument("--data", required=True, help="学情 CSV 路径")
    ap.add_argument("--out", default="out/report.md")
    ap.add_argument("--provider", default="mock", choices=["mock", "deepseek", "qwen"])
    args = ap.parse_args()

    res = generate_report(args.data, provider=args.provider)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(res["report"])
    print(f"[ok] 报告已写入 {args.out}")
    print(f"[ok] 数字准确率 {res['numbers']['number_accuracy']}%  "
          f"未匹配数字 {res['numbers']['unmatched']}  重试 {res['retries']} 次")
    print(f"[ok] 章节覆盖率 {res['sections']['coverage']}%  耗时 {res['elapsed_s']}s")


if __name__ == "__main__":
    main()