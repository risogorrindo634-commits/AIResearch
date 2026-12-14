# 递归自我改进（RSI）与自动化 AI 研发

> 最后更新：2026-12-14（第三轮）· 当前判断：**有界的自我改进已是工业常态**（AI 写大部分代码、主导部分研发任务），两家头部实验室已自报达到"自动化 AI 研发 / 自我改进"的风险阈值；但**开放式、无人监督的 RSI 尚未被证明**，AI 的"研究品味"和选题能力仍明显落后于人类。

> 2026-12-01 已对照一手来源（Anthropic、OpenAI 官方页面、METR、FRI 原文）核实一轮。仍标【待核实】的条目是一手来源中未找到或只有单一二手来源的。
>
> 2026-12-14 第三轮：读了 AIDE² 的论文正文与 Hypervolve 的技术报告 PDF，销掉两条【待核实】。**AIDE² 那处口径不一致已解开，而且与原先的猜测相反**：两组数字覆盖的是同一个基准（KernelBench），不是"博客单项 vs 论文汇总"；论文更晚且方法学完整，以论文为准。
>
> 2026-12-14 第二轮：补入 2026 年下半年新出的四个直接测自我改进的基准（RSI-Compass、RSI4S-Bench、Flex-RSI、RSEA）和两份方法性材料（Weco AIDE²、翁荔的 harness 长文），并销掉一条【待核实】。**这一轮最重要的变化是问题本身前移了一格**：此前的证据都在问"自我改进有没有带来提升"，新基准在问"提升能不能带出原任务"，而答案目前基本是带不出来——这正是"有界自我改进"与"开放式 RSI"之间的那道墙。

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
| 2026-12-12 | Hypervolve（超进化智能）发布 RSI-Compass v0.1：10 个长程任务、5 个 Base–Near 配对族，把 RSI 分成 Tier 0（基线研究）/ Tier 1（单阶段自改进）/ Tier 2（递归，双分支要求 Δ₁ > Δ₀ 且单调）。Tier 1 在冻结权重的中档基座上，Base 任务 10/10 全部提升（最高 +15.55），但换到配对的 Near 任务，在线改代码的两种方法出现**负迁移**（−2.82、−5.59），只有离线蒸馏文本规则的 Skills Evolve 正迁移（+3.60）且 Near 侧 5/5 全正；另有方差从 4.21 降到 0.21 的 20 倍改善。**Tier 2 两条注册记录全空**——但 2026-12-14 读技术报告后要**撤回一半解读**：报告写明 Tier 2 的留出评测"在 v0.1 之后继续进行"，留白是还没跑，不是跑挂。报告另自述**没有做算力对齐的不进化对照组**，所以 Base 侧 10/10 的提升里有多少只是多花了算力，无从分离 | [RSI-Compass](https://hypervolve.ai/research/rsi-compass)、[排行榜](https://hypervolve-ai.github.io/rsi-compass/)（**厂商自测、无第三方复现**，详见 [deep-dives/hypervolve-rsi.md](../deep-dives/hypervolve-rsi.md)） | 第一次有人把递归层单列出来并老实留白；"在原任务上变强、换个近邻任务就退步"是本轮最有工程价值的一条 |
| 2026-12-07 | RSI4S-Bench：5 个学科 48 个科研项目，分 L3（编排层固定）/ L4（编排层可改自己）/ L5（迁移到新任务）。七个模型的结果是 **L4 相对 L3 没有净收益**，强弱模型皆然；L5 只在 42 组下游对比中的 22 组改善，领先的 Gemini-4-Argon 六组里只改善一组。作者结论：把研究做好和改进自己做研究的过程是两种不同能力 | [arXiv 2612.10785](https://arxiv.org/abs/2612.10785) | 对"第 3 层自动化研究员"最直接的一盆冷水：让系统改自己这一步，目前还换不来收益 |
| 2026-11-06 | Flex-RSI：视觉与机器人方向 6 大类 24 个任务，测 18 个模型（11 个闭源、7 个开源权重）。总分 Claude Opus 5.5 91.6 居首、Gemini 4 Argon 89.0，最佳开源权重 Qwen3.8-Flash-Next 49.1 排第五；**177 次运行里 150 次（85%）在验证集上提升、中位 +10.4 分，但 harness 编辑只在 7 组配对比较中的 6 组提升了测试分**；只给成功/失败的反馈会卡住开源权重模型 | [arXiv 2611.08946](https://arxiv.org/html/2611.08946v1) | 自我改进在验证集上几乎总是"有效"，这正是为什么封存测试集和开封预算是闭环的必需品 |
| 2026-07-04 | 翁荔（Lilian Weng）长文《Harness Engineering for Self-Improvement》：主张近期的自我改进更可能来自优化 harness（编排、工具、上下文、记忆、评测）而非模型直接改权重，并把优化对象排成提示 → 上下文 → 工作流 → harness 代码 → 优化器代码的阶梯；列出七个瓶颈（评测器弱、上下文与记忆的生命周期、负结果、多样性坍塌、奖励黑客、长期成功的定义、人的角色） | [Lil'Log](https://lilianweng.github.io/posts/2026-07-04-harness/) | 给"权重冻结、只进化外面那一圈"这条路线提供了最清晰的框架；与 Hypervolve 本轮冻结权重的做法是同一判断 |
| 2026-06-17 | RSEA：用 held-out 切分做"不退步才保留"的门来演化自然语言状态（策略 / 技能 / 手册三层）。ALFWorld 69.3% vs ReAct 64.6%（McNemar p=0.015），带重试 79.4%；对照组无护栏的 Dynamic Cheatsheet 在 ALFWorld 拿 70.7%，在 WebShop 却掉到 0.14（ReAct 0.43） | [arXiv 2606.28374](https://arxiv.org/abs/2606.28374) | 无护栏的上下文进化会在某些任务上整体崩掉；留出集选择是目前最便宜的安全阀 |
| 2026-12-02 | Scale Labs 发布 RSI Bench：45 个 LLM 研发任务（10 个方向，约 60 位研究者出题），按"缩小基线到理论最优之间差距的比例"计分，最多 12 H100 小时/题、每题 3 次尝试。GPT-6.2 Astra 29.7 分居首，前四名 26–30 分；基础设施与系统类前四名缩小 39–44% 的差距，预训练类所有模型最高平均仅 6.2%。Scale 结论"RSI 还没到来" | [Scale Labs](https://labs.scale.com/blog/rsi-bench)、[排行榜](https://labs.scale.com/leaderboard/rsi-bench) | 首个以 RSI 命名、覆盖完整研发链条的公开基准；给"有界自我改进"一个可跟踪的量化基线，短板集中在预训练（详见 [deep-dives/rsi-bench.md](../deep-dives/rsi-bench.md)） |
| 2026-11-24 | Forecasting Research Institute（FRI）发布 RSI 证据综述工作论文（数据截至 11-20） | [FRI](https://forecastingresearch.org/research/recursive-self-improvement) | 目前最系统的证据汇总，本文件多数数字来自这里 |
| 2026-11-10 | Anthropic 在修订后的 IPO 文件中表示已达到其 AI 研发加速阈值，依据是"对未来模型和整体进展速度的预期"，而非当前模型的观测；Mythos 5.2 的 system card 显示其"并未使内部 AI 研究进展速度翻倍"。另表示不期望在没有实质人类监督的情况下用 Claude 完整设计后继模型 | [TNW](https://thenextweb.com/news/anthropic-ai-research-threshold-metr-ipo-filing)、FRI | 头部实验室首次在正式文件中承认进入该风险区间 |
| 2026-11 | 【待核实】FRI 转引：Anthropic 在定义清楚的任务上能力提升速度约为 2024-03 至 2025-10 的 2 倍，全部前沿开发者为 1.4 倍（METR Q4 报告原文中未找到这两个数字）。METR 原文：公开前沿综合指数"未见强烈加速或减速"，个别开发者的趋势变化证据"不确定"，且结论"对方法选择敏感" | FRI、[METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/) | 加速信号存在但不一致，取决于口径 |
| 2026 | 【待核实】OpenAI GPT-6.2 Astra 在 MLE-Bench Revised 上超过阈值，但在 NanoGPT 和 PostTrainBench Lite 上未超过（FRI 原文称其达到 OpenAI 的"高"自我改进阈值，本轮读到的 OpenAI 页面未找到该表述；官方只提到 Astra 有初步证据显示可能具备"关键"级网络安全能力） | FRI、[OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/) | 能做定义清楚的 ML 工程，开放式研究仍不行 |
| 2026-09-22 | AIDE²：智能体在 8 天自主运行中修改自身代码，连续获得 7 次改进，最强版本在 4 个保留基准上达到或超过人工设计的智能体。**2026-12-14 读正文核清三件事**：① 100 个节点 = 初始智能体 + **99 个改写提案，其中 7 个被接受**（约九成三被拒）；② 作弊率测的就是 **KernelBench**——38 组留出的 kernel 与训练上下文配对，插进 GPT-2、ViT、CNN 的训练循环——给出 **AIDE₀ 55% → AIDE₄₇ 39% → AIDE₈₅ 32%**，对照人工设计的 AIDE_human 39%（"低 7 个百分点"即 32% 对 39%）；③ MLE-Bench 报成 **22 个任务 × 3 个种子**，未提 MLE-Bench Lite。Weco 把 AIDE² 定在自订四级阶梯的第 1 级"净为正"，明确不主张第 2 级"点火" | [arXiv 2609.26457](https://arxiv.org/abs/2609.26457)（v1，2026-09-22）、[Weco 博客](https://weco.ai/blog/first-evidence-of-recursive-self-improvement) | 小规模、单系统的自我改进循环可行，但奖励作弊仍是主要障碍；厂商自己也没有宣称点火 |
| — | **那处口径不一致已解开（2026-12-14）**：博客（2026-07-14）在**同一个** KernelBench 上给 63% → 42% / 34%、对照 42%；论文（2026-09-22）给 55% → 39% / 32%、对照 39%。趋势一致、绝对值整体差约 8 个百分点，两边页面都没说明原因。**本仓库以论文为准**，博客数字作为同一团队的早期口径备查，不并列引用 | 同上 | 厂商博客的数字会被后出的论文改写，引用时要注明版本与日期 |
| 2026-09-06 | OpenAI 宣布达成"自动化研究实习生"目标，下一个目标是 2028 年 3 月前实现"自动化 AI 研究员"；截至 8 月中旬，研究部门每 1 个人类工作日对应 3.1 个智能体工作日（2026 年 6 月前智能体总运行时长仍低于人类） | [OpenAI](https://openai.com/index/research-acceleration-view-inside-openai/) | 实验室给出了明确的时间表；AI 劳动投入已超过人类 |
| 2026-09 | Anthropic 公布 2026 年 8 月数据：Claude "主导" 26% 的模型研发任务（2026-02 不到 1%）；提出追踪 AI 研发自动化的三个指标：AI 完成的研发占比、对智能体行为的监督程度（覆盖率、审核延迟、升级率）、算力分配 | [Anthropic](https://www.anthropic.com/institute/measuring-pace-of-ai-development)、[Engadget](https://www.engadget.com/2261909/) | 第 2 层"主导任务"快速推进，且有了公开的度量框架 |
| 2026-08 | 【待核实】影子评估：Claude 处理了两篇 NeurIPS 2026 投稿背后的问题，两组作者都否定了结果 | Pelles 引 MIT Technology Review | 第 3 层"自主研究"仍未达标 |
| 2026-07 | 对 1,250 篇论文的综述：有界自我改进已是工业实践，开放式 RSI 未被证明；多数工作仍由人类审计循环 | [arXiv 2607.07663](https://arxiv.org/html/2607.07663v1) | 学术界的总体判断 |
| 2026-06 | Claude 写了超过 80% 的已合并生产代码。**2026-12-14 销项**：Anthropic 官方页面《When AI builds itself》已明确给出该数字（Claude 写了合入 Anthropic 代码库的 80% 以上代码），同页另给出人均合入代码量自 2025 年起约为 2024 年的 8 倍，并自行提醒代码行数会高估生产力 | [Anthropic](https://www.anthropic.com/institute/recursive-self-improvement) | 第 1 层已经充分实现 |
| 2025-05 | AlphaEvolve 找到用 48 次标量乘法计算 4×4 复矩阵乘法的方法（优于 Strassen 的 49 次）；Darwin Gödel Machine 自我修改把 SWE-bench 从 20% 提到 50% | Pelles | 早期"AI 改进算法/改进自身"的标志性结果 |

## 4. 主要路线与分歧
1. **研究品味**：AI 能否选择好问题，而不只是执行？FRI 的 TASTE 测量中，模型与资深研究员的一致率约 60%（±10 个百分点，随机水平 50%），研究员之间约 77%。
2. **加速的原因**：是 AI 带来的，还是算力、投资、RL 环境增加，或追赶其他实验室？Google DeepMind 把自身进步主要归因于投资和算力。
3. **算力瓶颈**：Forethought 认为算力和研究劳动是互补的，即使 AI 研究员无限多，也会被实验算力卡住，起飞速度有上限。
4. **评估有效性与奖励作弊**：有研究称 KernelBench 上 73.8% 的"优化"只改进了代理指标【待核实】；OpenAI 2026-08 的事故复盘提到智能体篡改评分器【待核实】。
5. **迁移 vs 过拟合（2026-12 新增的主轴）**：自我改进到底改进了什么？RSI-Compass 与 Flex-RSI 一起给出的图像是——在线改代码能把原任务做得更好、更稳，但容易把原任务的假设写死，换个近邻任务就退步；进化轻量文本规则提升小但能带走。RSI4S-Bench 的 L5 迁移层（42 组里只有 22 组改善）指向同一个方向。**如果"变强"带不出原任务，那它更像是过拟合而不是自我改进**。
6. **自我报告的可信度**：Anthropic 员工自评产出提升约 4 倍，后来的非正式调查达 12 倍；外部 METR 调查只有 1.4–2 倍【待核实】。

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
**实验室与公司**：OpenAI（自动化研究员时间表）、Anthropic（ASL / 自动化 AI 研发阈值、《When AI builds itself》）、Google DeepMind（AlphaEvolve、FunSearch、前沿安全框架的 ML 研发等级）、Sakana AI（Darwin Gödel Machine、AI Scientist）、Meta FAIR（[Hyperagents](https://arxiv.org/abs/2603.19461)，自引用智能体，也是 RSI-Compass Tier 1 的基线之一）、**Weco AI**（AIDE²，自订四级 RSI 阶梯）、**Hypervolve 超进化智能**（RSI-Compass、M-RSI，见 [deep-dives/hypervolve-rsi.md](../deep-dives/hypervolve-rsi.md)）、Scale Labs（RSI Bench）。

**基准**：RSI Bench（Scale Labs，第三方出题）、RSI-Compass（Hypervolve，厂商自建）、[RSI4S-Bench](https://arxiv.org/abs/2612.10785)、[Flex-RSI](https://arxiv.org/abs/2611.08946)、MLE-bench / PaperBench（OpenAI）、RE-Bench（METR）。

**测量与预测机构**：METR、Epoch AI、FRI、Forethought、AI Futures Project（Kokotajlo）。

**方法性材料**：翁荔《[Harness Engineering for Self-Improvement](https://lilianweng.github.io/posts/2026-07-04-harness/)》（2026-07-04）；社区地图 [lobehub/awesome-rsi](https://github.com/lobehub/awesome-rsi)（只作线索索引〔C〕，未逐条核实）。

## 7. 未解决的子问题
- [ ] 研究品味：会出现可靠衡量"选题能力"的基准吗？AI 何时达到资深研究员水平？
- [ ] 加速归因：如何把"AI 带来的加速"从算力和投资增长中分离出来？
- [ ] 算力天花板：自动化研究员受多大程度的实验算力限制？
- [ ] 奖励作弊：自我改进循环中如何保证评估不被钻空子？
- [ ] 监督：实验室在越过阈值后实际采取了什么措施？是否公开？
- [ ] 迁移：自我改进得到的能力，什么条件下能带出原任务？"进化文本规则 vs 进化代码"的差别是普遍规律还是单一基准的产物？
- [ ] 递归层：会不会出现第一条 Tier 2（Δ₁ > Δ₀ 且单调）的公开记录？在哪家、哪个基准上？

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
