# -*- coding: utf-8 -*-
"""模型调用：mock（零成本跑通链路） / deepseek / qwen。
只用标准库 urllib，不引第三方 SDK —— 部署时少一个依赖。"""
from __future__ import annotations
import json
import os
import ssl
import urllib.request


class MockLLM:
    """不联网也能跑：用统计数据拼一份结构完整的报告，用于开发和评测链路。"""

    name = "mock"

    def generate(self, system: str, user: str, facts: dict) -> str:
        subj = facts["分学科"]
        lines = []
        for k, v in subj.items():
            lines.append(f"- {k}：{v['人数']} 人，平均分 {v['平均分']}，及格率 {v['及格率']}%")
        cls = facts.get("班级对比", {})
        cls_txt = (
            f"最高班 {cls.get('最高班','-')}（均分 {cls.get('最高班均分','-')}）与最低班 "
            f"{cls.get('最低班','-')}（均分 {cls.get('最低班均分','-')}）相差 {cls.get('差值','-')} 分。"
            if cls else "本次数据仅含单个班级，无法做班际对比。"
        )
        return f"""## 一、总体概况
本次分析覆盖 {facts['样本数']} 条成绩样本，平均分 {facts['平均分']}，最高分 {facts['最高分']}，最低分 {facts['最低分']}。按及格线 {facts['及格线']} 分统计，及格率 {facts['及格率']}%；按优秀线 {facts['优秀线']} 分统计，优秀率 {facts['优秀率']}%。

## 二、分学科表现
{chr(10).join(lines)}

## 三、班级对比
{cls_txt}

## 四、问题与建议
1. 针对及格率偏低的学科，先做失分点归因（按知识点拆解），再定专项练习。
2. 班际差距较大的情况下，优先做同年级同层次班级的教研对齐。
3. 优秀率提升空间主要在中间段学生，建议设置分层作业。
4. 下一周期复测时，同步采集及格线与优秀线，保证口径一致。
"""


class OpenAICompatLLM:
    """DeepSeek / 千问 都兼容 OpenAI 格式，改 base_url 与 model 即可。"""

    def __init__(self, base_url: str, api_key: str, model: str, name: str = "api"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.name = name

    def generate(self, system: str, user: str, facts: dict) -> str:
        body = json.dumps({
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "temperature": 0.3,
        }).encode()
        req = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=body,
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.api_key}"},
        )
        ctx = ssl._create_unverified_context() if os.getenv("SKIP_SSL_VERIFY") == "1" else None
        with urllib.request.urlopen(req, timeout=120, context=ctx) as resp:
            data = json.loads(resp.read().decode())
        return data["choices"][0]["message"]["content"]


def get_llm(provider: str = "mock"):
    if provider == "mock":
        return MockLLM()
    if provider == "deepseek":
        return OpenAICompatLLM(
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
            api_key=os.getenv("DEEPSEEK_API_KEY", ""),
            model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
            name="deepseek",
        )
    if provider == "qwen":
        return OpenAICompatLLM(
            base_url=os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
            api_key=os.getenv("QWEN_API_KEY", ""),
            model=os.getenv("QWEN_MODEL", "qwen-plus"),
            name="qwen",
        )
    raise ValueError(f"unknown provider: {provider}")