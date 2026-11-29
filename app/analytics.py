# -*- coding: utf-8 -*-
"""统计计算：从原始学情数据算出所有可用的 ground truth 数字。
原则：模型不负责算数，所有数字都在这里算好，Prompt 只负责组织语言。"""
from __future__ import annotations
import csv
from collections import defaultdict


def _rate(n: int, d: int) -> float:
    return round(n * 100.0 / d, 1) if d else 0.0


def load_rows(path: str) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def compute(rows: list[dict]) -> dict:
    """返回 facts：一份纯数字字典，既用于 Prompt，也用于生成后的数字校验白名单。"""
    scores = [float(r["分数"]) for r in rows]
    n = len(scores)
    pass_line = float(rows[0]["及格线"])
    exc_line = float(rows[0]["优秀线"])

    by_subject: dict[str, list[float]] = defaultdict(list)
    by_class: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        by_subject[r["学科"]].append(float(r["分数"]))
        by_class[r["班级"]].append(float(r["分数"]))

    facts = {
        "样本数": n,
        "平均分": round(sum(scores) / n, 1),
        "最高分": round(max(scores), 1),
        "最低分": round(min(scores), 1),
        "极差": round(max(scores) - min(scores), 1),
        "及格率": _rate(sum(1 for s in scores if s >= pass_line), n),
        "优秀率": _rate(sum(1 for s in scores if s >= exc_line), n),
        "及格线": pass_line,
        "优秀线": exc_line,
        "分学科": {
            k: {
                "人数": len(v),
                "平均分": round(sum(v) / len(v), 1),
                "及格率": _rate(sum(1 for s in v if s >= pass_line), len(v)),
            }
            for k, v in by_subject.items()
        },
        "分班级": {
            k: {
                "人数": len(v),
                "平均分": round(sum(v) / len(v), 1),
            }
            for k, v in by_class.items()
        },
    }

    # 校际/班级对比：最高班与最低班的平均分差
    if len(by_class) >= 2:
        avg_by_class = {k: sum(v) / len(v) for k, v in by_class.items()}
        top = max(avg_by_class, key=avg_by_class.get)
        low = min(avg_by_class, key=avg_by_class.get)
        facts["班级对比"] = {
            "最高班": top,
            "最高班均分": round(avg_by_class[top], 1),
            "最低班": low,
            "最低班均分": round(avg_by_class[low], 1),
            "差值": round(avg_by_class[top] - avg_by_class[low], 1),
        }
    return facts


def flatten_numbers(facts: dict) -> set[str]:
    """把 facts 里的所有数字摊平成字符串集合，作为校验白名单。"""
    out: set[str] = set()

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            out.add(str(v))
        elif isinstance(v, str):
            try:
                float(v)
                out.add(v)
            except ValueError:
                pass

    walk(facts)
    return out