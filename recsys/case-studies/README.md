# 案例调研：头部公司的推荐系统

按**公司**组织的深度案例，与按**技术方向**组织的 [recsys/](../README.md) 子目录互补：方向目录回答"这类方法怎么演进"，案例目录回答"一家公司把这些方法拼成了什么样的系统、为什么这么拼"。

| 案例 | 目录 | 起点 | 一句话 |
|---|---|---|---|
| Meta | [meta/](meta/README.md) | [Long Memory Search Modeling](https://engineering.fb.com/2026/12/04/ml-applications/meta-long-memory-search/)（2026-12-04） | 保留召回-排序漏斗，走"中心基础模型 + 异步上游用户模型 + 轻量在线模型"的渐进路线；长历史分三档处理：万级事件进 Transformer、一年历史靠检索、基础模型表示缓存回放。含 2014–2026 技术发展全景、生成式推荐专章和 Mermaid 图解 |
| 阿里巴巴 | [alibaba/](alibaba/README.md) | 长序列建模谱系：[DIN（2017）](https://arxiv.org/abs/1706.06978) → [MUSE（2025-12）](https://arxiv.org/abs/2512.07216) → [DNA（2026-11）](https://arxiv.org/abs/2611.25659) | 工业长序列"检索 + 注意力"范式（MIMN、SIM）的发源地，历史长度从几十条扩到 10 万条；大模型以"多点嵌入"方式进入漏斗：LLM 意图层（RecGPT）、生成式召回新增一路、生成式预训练服务判别式精排（LUM、GPSD、SORT）、生成式混排（UGR）。含 2012–2026 技术发展全景、生成式推荐专章、16 张 Mermaid 图解和与 Meta 的对比 |
| Pinterest | [pinterest/](pinterest/README.md) | [PinnerFormer](https://arxiv.org/abs/2205.04507) 开创的离线批量用户表示路线，延伸到 PinFM、TransAct V2、UniPinRec（2025–2026） | "表示学习优先"：图、内容、查询、用户四类嵌入大多日批产出、全站复用，在线精排很小；用户历史拉长到两年 1–1.6 万条，生成式召回 PinRec 用稠密嵌入而非语义 ID 并已覆盖全站。含 2015–2026 技术发展全景、生成式推荐专章、16 张 Mermaid 图、与 Meta 的对比和对电信预测的启示 |
| Google / YouTube | [google-youtube/](google-youtube/README.md) | [YouTube DNN（RecSys 2016）](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/) 的两阶段漏斗，延伸到 [PLUM（2025-10）](https://arxiv.org/abs/2510.07784)、[TokenMinds（2026）](https://arxiv.org/abs/2606.25147) | 工业推荐经典组件的输出方（Wide & Deep、DCN、MMoE、双塔 logQ、浅塔去偏、REINFORCE、TIGER 语义 ID）；2025–2026 年走"LLM 适配"路线：语义 ID 进 Gemini 词表、继续预训练，PLUM 做生成式召回、TokenMinds 产出全站用户 token，排序仍是判别式。含 2007–2026 技术发展全景、生成式推荐专章、15 张 Mermaid 图、与 Meta 的对比和对电信预测的启示 |
| 快手 | [kuaishou/](kuaishou/README.md) | OneRec 系列：[OneRec（2025-02）](https://arxiv.org/abs/2502.18965) → [技术报告（2025-06）](https://arxiv.org/abs/2506.13695) → [V2（2025-08）](https://arxiv.org/abs/2508.20900) → [OneReason（2026-06）](https://arxiv.org/abs/2606.06260) → [RecoGEM（2026-11）](https://arxiv.org/abs/2611.12296) | 唯一公开线上数字的"端到端生成式替换级联"：语义 ID + 用户上下文 + 自回归生成 + 奖励模型 / RL 对齐，OPEX 降到 10.6%；实际是召回与粗排合一、精排保留为奖励模型挑选（纯生成 +0.01% vs 挑选后 +0.54%），主站约 25% 请求；同一架构复制到本地生活、电商、搜索、广告。含 2019–2026 技术发展全景、生成式推荐专章、15 张 Mermaid 图、与 Meta / 阿里三条路线对比和对电信预测的启示 |
| 字节跳动 / TikTok | [bytedance/](bytedance/README.md) | [Monolith（2022）](https://arxiv.org/abs/2209.07663) 的实时训练与无冲突嵌入表，延伸到 [RankMixer（2025-07）](https://arxiv.org/abs/2507.15551)、[SequenceO1（2026-09）](https://arxiv.org/abs/2609.08443)、[OneTrans-V2（2026-09）](https://arxiv.org/abs/2609.28589)、[GEAR（2026-09）](https://arxiv.org/abs/2609.39327) | "新鲜度优先 + 渐进改骨干"：嵌入和召回索引分钟级更新（稀疏快、稠密慢）；精排 MFU 4.5%→45% 后放大到在线 7B；长序列端到端 1 万条、草图 10 万条并去掉两阶段检索；统一的是用户编码而非级联；生成式只在召回端。字节无财报，证据全部来自论文。含 2012–2026 技术发展全景、生成式推荐专章、15 张 Mermaid 图、五家对比和对电信快变任务的启示 |
| Netflix | [netflix/](netflix/README.md) | 推荐基础模型 [FM（2025-03）](https://noise.getoto.net/2025/03/29/foundation-model-for-personalized-recommendation/) 与 [长期满意度代理奖励（2024-08）](https://noise.getoto.net/2024/08/29/recommending-for-long-term-member-satisfaction-at-netflix/)，延伸到 [GenRec（arXiv 2608.10257）](https://arxiv.org/abs/2608.10257)、[GenPage（arXiv 2606.31031）](https://arxiv.org/abs/2606.31031) | 订阅制、小目录（美国约 7,000 部）、二维首页：目标是留存，靠"代理奖励 + 延迟反馈预测"做日常优化；一个自回归基础模型以嵌入/子图/微调替代几十个专用模型；LLM 排序与整页生成已上 A/B；三篇因果论文测量推荐本身的价值。含 2006–2026 技术发展全景、生成式推荐专章、16 张 Mermaid 图、与 Meta GEM 的逐项对比和对电信流失预测的启示 |

## 写作约定

- 每个案例一个子目录：`README.md` 为正文，`sources.md` 为来源清单（每条一手来源及本文引用的数字）；可按需增加专题文件（如 Meta、阿里、Netflix 的 `evolution.md` 技术发展全景、`generative-recommendation.md` 生成式推荐专章、`diagrams.md` Mermaid 图解）。
- 正文统一包含：一句话判断、结论摘要、体系全景与时间线、分模块拆解、业务结果汇总、证据质量与争议、开放问题，以及对仓库已有应用专题（如 [电信用户行为预测](../applications/telecom-user-behavior-prediction.md)）的启示。
- 公司自报数字按来源类型标注（论文 / 博客 / 财报）；来源之间矛盾时标注【待核实】。
- 候选案例：暂无（可考虑腾讯、美团、LinkedIn）。
