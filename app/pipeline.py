# -*- coding: utf-8 -*-
"""主流程：CSV → 统计 → Prompt → 生成 → 数字校验 → 报告。"""
from __future__ import annotations
import re
import time

from . import analytics, prompt
from .llm import get_llm

REQUIRED_SECTIONS = ["一、总体概况", "二、分学科表现", "三、班级对比", "四、问题与建议"]
NUM_RE = re.compile(r"\d+(?:\.\d+)?")


def extract_numbers(text: str) -> list[str]:
    # 先去掉 markdown 列表序号与标题符号，避免把 "1." "2." 当成报告数字
    t = re.sub(r"(?m)^\s*\d+[.)]\s", " ", text)
    t = re.sub(r"(?m)^\s*#+\s*", " ", t)
    return NUM_RE.findall(t)


def check_numbers(report: str, facts: dict, tol: float = 0.01) -> dict:
    """grounding check：报告里的数字必须能在 facts 白名单里找到。"""
    whitelist = {float(x) for x in analytics.flatten_numbers(facts)}
    nums = extract_numbers(report)
    bad = []
    for s in nums:
        v = float(s)
        if not any(abs(v - w) <= max(tol, abs(w) * tol) for w in whitelist):
            bad.append(s)
    return {
        "total_numbers": len(nums),
        "unmatched": bad,
        "number_accuracy": round((len(nums) - len(bad)) * 100.0 / len(nums), 1) if nums else 100.0,
    }


def check_sections(report: str) -> dict:
    hit = [s for s in REQUIRED_SECTIONS if f"## {s}" in report]
    return {"coverage": round(len(hit) * 100.0 / len(REQUIRED_SECTIONS), 1), "hit": hit}


def generate_report(csv_path: str, provider: str = "mock", sample_report: str = "", max_retries: int = 2) -> dict:
    t0 = time.time()
    rows = analytics.load_rows(csv_path)
    facts = analytics.compute(rows)
    system, user = prompt.build(facts, sample_report)
    llm = get_llm(provider)
    report = llm.generate(system, user, facts)
    numbers = check_numbers(report, facts)
    retries = 0

    # grounding 重试：把编出来的数字告诉模型，要求重写，最多重试 max_retries 次
    while numbers["unmatched"] and retries < max_retries:
        retries += 1
        bad = "、".join(numbers["unmatched"])
        correction = (
            f"\n\n【强制更正】你上一版报告中出现了这些未经授权的数字：{bad}。"
            "它们不在给定统计数据中。请重写整份报告，严格遵守规则："
            "只能逐字引用统计数据中的数字，禁止任何运算，宁可少写也不要编造。"
        )
        report = llm.generate(system, user + correction, facts)
        numbers = check_numbers(report, facts)

    return {
        "report": report,
        "facts": facts,
        "numbers": numbers,
        "sections": check_sections(report),
        "provider": provider,
        "retries": retries,
        "elapsed_s": round(time.time() - t0, 2),
    }