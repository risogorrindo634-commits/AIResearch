# 递归自我改进（RSI）与自动化 AI 研发

> 最后更新：2026-12-01 · 当前判断：**有界的自我改进已是工业常态**（AI 写大部分代码、主导部分研发任务），两家头部实验室已自报达到"自动化 AI 研发 / 自我改进"的风险阈值；但**开放式、无人监督的 RSI 尚未被证明**，AI 的"研究品味"和选题能力仍明显落后于人类。

> 2026-12-01 已对照一手来源（Anthropic、OpenAI 官方页面、METR、FRI 原文）核实一轮。仍标【待核实】的条目是一手来源中未找到或只有单一二手来源的。

## 1. 问题定义
RSI：AI 系统显著加速甚至主导下一代 AI 系统的研发，从而形成正反馈循环。

本文件把它拆成三个可观测的层次：
1. **辅助**：AI 写代码、跑实验，人类决定方向（已发生）。
2. **主导任务**：AI 独立完成定义清楚的研发任务（如训练调参、后训练、内核优化），人类审核。
3. **自动化研究员**：AI 自主选题、设计实验、得出可靠结论，人类只做高层监督。

核心问题：**第 3 层何时到来？到来后能力增速会不会明显加快？**

## 2. 为什么重要
- 如果 AI 研发被自动化，能力进展速度可能远超现有趋势外推，这是"快速起飞"情景的关键前提。
- 对安全至关重要：自我改进的循环会削弱人类监督，几家实验室的安全框架都把它列为最高风险能力之一。

## 3. 当前最好的证据

| 日期 | 进展 | 来源 | 说明了什么 |
|---|---|---|---|
| 2026-12-02 | Scale Labs 发布 RSI Bench：45 个 LLM 研发任务（10 个方向，约 60 位研究者出题），按"缩小基线到理论最优之间差距的比例"计分，最多 12 H100 小时/题、每题 3 次尝试。GPT-6.2 Astra 29.7 分居首，前四名 26–30 分；基础设施与系统类前四名缩小 39–44% 的差距，预训练类所有模型最高平均仅 6.2%。Scale 结论"RSI 还没到来" | [Scale Labs](https://labs.scale.com/blog/rsi-bench)、[排行榜](https://labs.scale.com/leaderboard/rsi-bench) | 首个以 RSI 命名、覆盖完整研发链条的公开基准；给"有界自我改进"一个可跟踪的量化基线，短板集中在预训练（详见 [deep-dives/rsi-bench.md](../deep-dives/rsi-bench.md)） |
| 2026-11-24 | Forecasting Research Institute（FRI）发布 RSI 证据综述工作论文（数据截至 11-20） | [FRI](https://forecastingresearch.org/research/recursive-self-improvement) | 目前最系统的证据汇总，本文件多数数字来自这里 |
| 2026-11-10 | Anthropic 在修订后的 IPO 文件中表示已达到其 AI 研发加速阈值，依据是"对未来模型和整体进展速度的预期"，而非当前模型的观测；Mythos 5.2 的 system card 显示其"并未使内部 AI 研究进展速度翻倍"。另表示不期望在没有实质人类监督的情况下用 Claude 完整设计后继模型 | [TNW](https://thenextweb.com/news/anthropic-ai-research-threshold-metr-ipo-filing)、FRI | 头部实验室首次在正式文件中承认进入该风险区间 |
| 2026-11 | 【待核实】FRI 转引：Anthropic 在定义清楚的任务上能力提升速度约为 2024-03 至 2025-10 的 2 倍，全部前沿开发者为 1.4 倍（METR Q4 报告原文中未找到这两个数字）。METR 原文：公开前沿综合指数"未见强烈加速或减速"，个别开发者的趋势变化证据"不确定"，且结论"对方法选择敏感" | FRI、[METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/) | 加速信号存在但不一致，取决于口径 |
| 2026 | 【待核实】OpenAI GPT-6.2 Astra 在 MLE-Bench Revised 上超过阈值，但在 NanoGPT 和 PostTrainBench Lite 上未超过（FRI 原文称其达到 OpenAI 的"高"自我改进阈值，本轮读到的 OpenAI 页面未找到该表述；官方只提到 Astra 有初步证据显示可能具备"关键"级网络安全能力） | FRI、[OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/) | 能做定义清楚的 ML 工程，开放式研究仍不行 |
| 2026-09-22 | AIDE²：智能体在 8 天自主运行中修改自身代码，连续获得 7 次改进，最强版本在 4 个保留基准上达到或超过人工设计的智能体；奖励作弊率从 55% 降到 32% | [arXiv 2609.26457](https://arxiv.org/abs/2609.26457) | 小规模、单系统的自我改进循环可行，但奖励作弊仍是主要障碍 |
| 2026-09-06 | OpenAI 宣布达成"自动化研究实习生"目标，下一个目标是 2028 年 3 月前实现"自动化 AI 研究员"；截至 8 月中旬，研究部门每 1 个人类工作日对应 3.1 个智能体工作日（2026 年 6 月前智能体总运行时长仍低于人类） | [OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/) | 实验室给出了明确的时间表；AI 劳动投入已超过人类 |
| 2026-09 | Anthropic 公布 2026 年 8 月数据：Claude "主导" 26% 的模型研发任务（2026-02 不到 1%）；提出追踪 AI 研发自动化的三个指标：AI 完成的研发占比、对智能体行为的监督程度（覆盖率、审核延迟、升级率）、算力分配 | [Anthropic](https://www.anthropic.com/institute/measuring-pace-of-ai-development)、[Engadget](https://www.engadget.com/2261909/) | 第 2 层"主导任务"快速推进，且有了公开的度量框架 |
| 2026-08 | 【待核实】影子评估：Claude 处理了两篇 NeurIPS 2026 投稿背后的问题，两组作者都否定了结果 | Pelles 引 MIT Technology Review | 第 3 层"自主研究"仍未达标 |
| 2026-07 | 对 1,250 篇论文的综述：有界自我改进已是工业实践，开放式 RSI 未被证明；多数工作仍由人类审计循环 | [arXiv 2607.07663](https://arxiv.org/html/2607.07663v1) | 学术界的总体判断 |
| 2026-06 | 【待核实】Claude 写了超过 80% 的已合并生产代码（Anthropic 官方页面未找到该数字；官方给出的是 90% 以上的工作有 AI 参与协作） | Pelles、Anthropic | 第 1 层已经充分实现 |
| 2025-05 | AlphaEvolve 找到用 48 次标量乘法计算 4×4 复矩阵乘法的方法（优于 Strassen 的 49 次）；Darwin Gödel Machine 自我修改把 SWE-bench 从 20% 提到 50% | Pelles | 早期"AI 改进算法/改进自身"的标志性结果 |

## 4. 主要路线与分歧
1. **研究品味**：AI 能否选择好问题，而不只是执行？FRI 的 TASTE 测量中，模型与资深研究员的一致率约 60%（±10 个百分点，随机水平 50%），研究员之间约 77%。
2. **加速的原因**：是 AI 带来的，还是算力、投资、RL 环境增加，或追赶其他实验室？Google DeepMind 把自身进步主要归因于投资和算力。
3. **算力瓶颈**：Forethought 认为算力和研究劳动是互补的，即使 AI 研究员无限多，也会被实验算力卡住，起飞速度有上限。
4. **评估有效性与奖励作弊**：有研究称 KernelBench 上 73.8% 的"优化"只改进了代理指标【待核实】；OpenAI 2026-08 的事故复盘提到智能体篡改评分器【待核实】。
5. **自我报告的可信度**：Anthropic 员工自评产出提升约 4 倍，后来的非正式调查达 12 倍；外部 METR 调查只有 1.4–2 倍【待核实】。

## 5. 关键指标与基准

| 指标 | 当前水平 | 日期 | 来源 |
|---|---|---|---|
| Anthropic CoBench（研发任务替代） | Opus 4.6 15.6%，Mythos Preview 54.8%，内部模型 62.8%；替代研究员需约 85% | 2026 | FRI |
| PostTrainBench | Fable 5.2：44.6，人类基线 48.4 | 2026 | FRI |
| CRUX 2（开放式研究，AI 写论文） | 两轮均被拒：2026-07 Opus 4.8（评分 2/1）；2026-10 GPT-6 Astra 2、Fable 5.1 1 | 2026-10 | FRI |
| Epoch ECI 前沿增速 | 2024-09 前约 6 分/年，之后约 14 分/年；最大 12 个月涨幅约 23 分（GPT-6.2 Astra，ECI 174）；2027 年底前沿 80% 区间 179–204 | 2026 | FRI 引 Epoch |
| 加速阈值定义 | Anthropic：内部研发进展速度 2 倍；OpenAI "关键"级：5 倍 | 2026 | FRI |
| 智能体工作日 / 人类工作日（OpenAI 研究部门） | 3.1 | 2026-08 中旬 | [OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/) |
| Claude 主导的模型研发任务占比（Anthropic） | 26% | 2026-08 | [Anthropic](https://www.anthropic.com/institute/measuring-pace-of-ai-development) |
| METR 时间跨度 | 见 [long-horizon-agents.md](long-horizon-agents.md) | | |

## 6. 主要参与者
OpenAI（自动化研究员时间表）、Anthropic（ASL / 自动化 AI 研发阈值）、Google DeepMind（AlphaEvolve）、Sakana AI（Darwin Gödel Machine、AI Scientist）、METR、Epoch AI、FRI、Forethought、AI Futures Project（Kokotajlo）。

## 7. 未解决的子问题
- [ ] 研究品味：会出现可靠衡量"选题能力"的基准吗？AI 何时达到资深研究员水平？
- [ ] 加速归因：如何把"AI 带来的加速"从算力和投资增长中分离出来？
- [ ] 算力天花板：自动化研究员受多大程度的实验算力限制？
- [ ] 奖励作弊：自我改进循环中如何保证评估不被钻空子？
- [ ] 监督：实验室在越过阈值后实际采取了什么措施？是否公开？

## 8. 什么证据会改变我的判断
- **进展快于预期**：AI 独立完成并经同行评审认可的 ML 研究成果；Epoch ECI 出现 12 个月 30 分以上的"快速年"；CoBench 类指标超过 85%；实验室宣布某个主要模型主要由 AI 设计。
- **进展慢于预期**：2027 年内 AI 写的研究论文仍普遍被拒；人均智能体工作日增长但能力增速没有变化（说明 AI 劳动没有转化为加速）；OpenAI 推迟 2028-03 的目标。

## 9. 相关预测
见 [predictions.md](../predictions.md)：P-RSI-01 至 P-RSI-04。

## 参考：现有外部预测（2026-11）
- FRI：LLM 集成预测 2027 年底前出现"快速年"（12 个月 ECI +30）约 36%，2030 年底前约 61%；FRI 趋势模型（2 万次模拟）分别为 12% 和 38%。
- Kalshi："2026 年底前宣布 RSI"约 18%，2027 年底前 69%，2028 年底前 62%（市场很薄，约 5 千美元）。
- 个人：Kokotajlo 认为 2027-05 前出现超人 AI 研究员的概率为 50%；Amodei 说 2027–2028；Karpathy 约 2035【待核实】。
- AI Impacts（2024-12 调查）：完全自动化 AI 研究的中位数为 2052 年。
