# Report Copilot · 学情成效报告生成助手

> 一句话：把「1–2 小时人工写一份学情成效报告」压缩到 30 秒出初稿，并且**报告里的每个数字都能溯源**。

## 它解决什么问题

区域教育局和学校每个学期要出大量成效报告，数据在系统里、结论要靠人写：耗时、口径不一、数字容易错。
这个小工具做三件事：本地算数 → 模型组织语言 → 生成后逐条校验数字，保证「模型不编数」。

## 架构

```
CSV(学情数据) → analytics.py(统计计算) → prompt.py(模板+JSON)
                                        ↓
                                    LLM(deepseek/qwen/mock)
                                        ↓
                        pipeline.py(数字白名单校验 + 章节检查)
                                        ↓
                                    Markdown 报告
```

**核心设计：模型不负责算数。** 所有数字在本地算好并作为事实注入，生成后把报告里的每个数字与白名单比对，对不上就标记为疑似幻觉。

## 快速开始（3 条命令）

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.cli --data data/sample_scores.csv --out out/report.md
```

要接真实模型：`cp .env.example .env` 填入 key，然后 `--provider deepseek` 或 `--provider qwen`。

### 跑评测
```bash
python -m eval.run_eval      # 生成 eval/report.md
python -m unittest discover -s tests -v
```

### 起服务
```bash
uvicorn app.main:app --reload      # 或 docker compose up
```

## 评测结果

**40 条用例（20 正常 + 20 边界/诱导），真实模型 deepseek-chat：数字准确率 100%、章节覆盖 100%、编造数字 0。**
完整明细见 [eval/report.md](eval/report.md)。

| 指标 | 改版前（3 例） | 改版后（40 例） |
|---|---|---|
| 数字准确率 | 91.1% | **100%** |
| 编造数字数 | 7 | **0** |

> 说明：「数字准确率」是 grounding 指标——报告里每个数字是否都能溯源到统计数据（防编造）。
> 它**不包含**两个还没做的维度：① 数字是否用对位置（语义/归因正确性）；② 报告整体质量（人工 rubric 评分）。

### 改进记录（changelog）
- **v0.1**：mock 链路跑通（CLI + 评测 + 单测）
- **v0.2**：接入真实模型，发现数字准确率仅 91.1%——模型会自算差值、编数字
- **v0.3**：预计算派生数字（极差）+ 更严提示词 + grounding 校验重试 → 40 例 100%

### 评测集怎么跑
```bash
python -m eval.run_eval --provider deepseek   # 40 条，约 2-4 分钟
python -m unittest discover -s tests -v      # 单元测试
```

## 设计取舍（面试会问）

1. **为什么不用 LangChain？** 这个规模用不上；每一步可控可测比"框架感"重要。需要多工具编排时再引入。
2. **为什么数字不让模型算？** 大模型的算术不可靠，且错误不可被发现。算数交给代码，模型只做语言组织。
3. **为什么先 SQLite 后 Postgres？** 先跑通链路，再按部署场景换存储，避免过度设计。
4. **eval 为什么自己写？** 需要的是"数字准确率 / 幻觉率 / 结构覆盖"这类业务指标，通用框架给不了。
5. **数据用的是什么？** 按真实统计口径**自造的模拟数据**，不含任何真实学生信息。

## Roadmap

- [ ] 多模板（月度 / 学期 / 专项）与模板配置化
- [ ] 报告版本对比（同一批数据两次生成）
- [ ] 批量生成 + 权限与审计留痕
- [ ] LLM-as-judge 辅助人工评分（人工只做抽检）

## 目录

```
app/      analytics(算数) prompt(组装) llm(三种 provider) pipeline(校验) cli / main(FastAPI)
data/     模拟学情数据
eval/     用例、评测脚本、人工评分量表
tests/    单元测试（7 个用例全绿）
```