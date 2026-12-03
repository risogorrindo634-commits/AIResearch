# 推荐系统的 Scaling Law 与大推荐模型

> 最后更新：2026-12-02 · 一句话判断：长期以来推荐模型"加参数不涨效果"——参数大头在嵌入表，稠密部分很小，扩大后很快饱和（嵌入塌缩是原因之一）。2024 年 Wukong 和 HSTU 首次在工业数据上展示稠密计算的幂律 scaling；2025–2026 年这已成为头部公司的主线（RankMixer、LUM、LLaTTE、ULTRA-HSTU、GEM），研究焦点从"有没有 scaling law"转到"如何让 scaling 曲线更陡、更便宜"。

## 1. 要解决的问题
- 推荐模型能否像 LLM 一样，通过增加算力/参数/数据稳定变好？
- 扩什么：嵌入表（稀疏参数）、交叉/序列网络（稠密计算）、序列长度、还是数据？
- 在严格的线上延迟和成本约束下，scaling 的投入产出比如何？

## 2. 关键工作

| 年份 | 工作 | 机构 | 发现 | 意义 |
|---|---|---|---|---|
| 2023 | 大规模序列推荐 scaling law [arXiv](https://arxiv.org/abs/2311.11351) | 人民大学 | 把 SASRec 类模型扩到约 8 亿参数，观察到幂律，数据受限时更大模型仍有收益 | 学术界早期证据 |
| 2023 | 嵌入塌缩（Embedding Collapse）[arXiv](https://arxiv.org/abs/2310.04400) | 清华、腾讯 | 推荐模型扩大后嵌入矩阵落入低维子空间；提出多嵌入设计 | 解释了"推荐模型为什么难 scale" |
| 2024 | Wukong [arXiv](https://arxiv.org/abs/2403.02545) | Meta | 堆叠 FM 结构，在两个数量级以上的算力范围内保持 scaling | **开创性**：首次在排序模型上展示清晰 scaling law |
| 2024 | HSTU [arXiv](https://arxiv.org/abs/2402.17152) | Meta | 生成式推荐质量随训练算力呈幂律，跨三个数量级，接近 GPT-3 / LLaMA-2 规模的算力 | **开创性**：推荐进入"大模型时代"的标志 |
| 2024 | Scaling New Frontiers [arXiv](https://arxiv.org/abs/2412.00714) | Meta | 分析 HSTU 类大推荐模型的 scaling 行为与工程要素 | 系统化总结 |
| 2025 | LUM [arXiv](https://arxiv.org/abs/2502.08309) | 阿里 | 生成式预训练大用户模型；摘要称可扩展到 7B 参数，效率实验覆盖 0.5B–14B，线上部署版本约 0.3B | 用户模型侧的 scaling；淘宝搜索广告线上 CTR +2.9%、RPM +1.2% |
| 2025 | RankMixer [arXiv](https://arxiv.org/abs/2507.15551) | 字节跳动 | 硬件感知的排序骨干，把稠密参数扩大约两个数量级而延迟基本不变 | 证明"提高 MFU"是 scaling 的前提 |
| 2025 | OneRec 技术报告 [arXiv](https://arxiv.org/abs/2506.13695) | 快手 | 10 倍算力、在一定范围内观察到 scaling law | 生成式推荐的工业 scaling 证据 |
| 2026-01 | LLaTTE [arXiv](https://arxiv.org/abs/2601.20083) | Meta | 广告序列模型的幂律 scaling；**语义特征是 scaling 的前提** | 输入表示决定能否 scale |
| 2026-02 | ULTRA-HSTU [arXiv](https://arxiv.org/abs/2602.16986) | Meta | 软硬件协同设计"弯曲 scaling 曲线"：训练 scaling 效率 >5 倍、推理 21 倍 | 关注 scaling 的**斜率与成本** |
| 2026 | 合成数据 scaling law [arXiv](https://arxiv.org/abs/2602.07298) | Meta | 推荐 LLM 在合成课程上呈现幂律；用户交互历史数据的 scaling 指数约 0.45–0.59，协同数据约 0.35，物品文本约 0.15 | 不同数据类型的 scaling 效率差异很大 |
| 2026-10 | GEM 规模化更新 [Engineering at Meta](https://engineering.fb.com/2026/10/13/ml-applications/generative-ads-model-gem-scaling-frontier-ads-ai/) | Meta | Kunlun 结构在同等算力下性能为 Interformer 的 2 倍；模型复杂度增长 2.5 倍；端到端训练 MFU 翻倍到 20%–25% | 工业界持续投入 scaling 的直接证据 |

## 3. 思想脉络
1. **为什么以前不 scale**：参数集中在嵌入表（记忆而非计算）；稠密网络结构碎片化、MFU 低；嵌入塌缩。
2. **转折**：把稠密部分换成可堆叠的统一结构（FM 堆叠、Transformer），把输入换成原始长序列，就能观察到幂律。
3. **新的 scaling 维度**：序列长度、语义特征、合成数据、用户表示的预训练规模，各自都有独立的 scaling 行为。
4. **从"能不能"到"值不值"**：推荐的 QPS 比 LLM 高几个数量级，推理成本是硬约束，所以 2026 年的工作集中在提升 scaling 的效率（ULTRA-HSTU、RecoGEM、两阶段异步用户模型）。

## 4. 关键指标

| 指标 | 当前水平 | 日期 | 来源 |
|---|---|---|---|
| 公开报告的最大推荐模型参数量 | HSTU 1.5 万亿（含嵌入） | 2024-02 | [HSTU](https://arxiv.org/abs/2402.17152) |
| 生成式推荐训练 / 推理 MFU | 23.7% / 28.8%（OneRec） | 2025-06 | [OneRec 技术报告](https://arxiv.org/abs/2506.13695) |
| 生成式推荐推理集群 MFU | 55.3%（RecoGEM） | 2026-11 | [RecoGEM](https://arxiv.org/abs/2611.12296) |
| 广告基础模型训练 MFU | 20%–25%（GEM） | 2026-10 | [Meta](https://engineering.fb.com/2026/10/13/ml-applications/generative-ads-model-gem-scaling-frontier-ads-ai/) |
| 独立复现的推荐 scaling 曲线 | **几乎全部来自单一公司自报** | 2026-12 | — |

## 5. 争论与局限
- 公开的 scaling 曲线几乎都来自 Meta、快手、字节、阿里的私有数据，无法独立验证；学术界缺少足够大的公开数据。
- 推荐的"损失"与业务指标（时长、留存、收入）之间的关系不如 LLM 的困惑度与能力那样清晰。
- 嵌入表规模（稀疏参数）是否仍然需要扩大，存在分歧。

## 6. 开放问题
- [ ] 推荐 scaling 的指数是否显著低于 LLM？在多大规模会饱和？
- [ ] 推荐基础模型会不会出现"跨业务、跨平台的通用模型"（类似通用 LLM），还是始终是平台私有？
- [ ] 推理成本约束下，最优的"大模型离线 + 小模型在线"蒸馏/迁移方案是什么（GEM 的知识迁移、LLaTTE 的异步上游）？

## 7. 相关目录
[01-深度 CTR](../01-deep-ctr-feature-interaction/) · [02-用户行为建模](../02-user-behavior-modeling/) · [07-生成式推荐](../07-generative-recommendation/) · [14-系统与基础设施](../14-systems-infra/)
