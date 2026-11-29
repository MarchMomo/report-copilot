# -*- coding: utf-8 -*-
"""提示词组装：模板 + 统计数据 + 参考样例 → 固定结构的 Prompt。"""
from __future__ import annotations
import json

SYSTEM = """你是教育数据分析助手。规则（务必逐条遵守）：
1. 只能「逐字引用」统计数据中的数字，禁止任何运算：不得计算差值、差距、增长率、排名变化、百分比转换等任何新数字；
2. 报告中不允许出现统计数据里没有的数字；宁可少写一个数字，也不许编一个；
3. 每个结论必须能对应到统计数据里的一个字段；
4. 输出严格的 Markdown，必须包含这四个二级标题：## 一、总体概况 / ## 二、分学科表现 / ## 三、班级对比 / ## 四、问题与建议；
5. 建议部分最多 4 条，必须具体到可执行动作；
6. 不要写"显著提升""大幅改善"这类没有数据支撑的词。"""

TEMPLATE = """报告模板要求：
- 面向对象：区域教育局 / 学校管理层
- 篇幅：800 字左右
- 语气：客观、克制，不夸大
- 必须引用具体数字，并注明样本量
"""


def build(facts: dict, sample_report: str = "", template: str = TEMPLATE) -> tuple[str, str]:
    user = f"""{template}

【统计数据（唯一数字来源）】
{json.dumps(facts, ensure_ascii=False, indent=2)}

【参考样例（只学结构与语气，不要抄数字）】
{sample_report[:600]}

请生成报告。"""
    return SYSTEM, user