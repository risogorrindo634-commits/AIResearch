# 用户行为序列建模（排序侧）

> 最后更新：2026-12-02 · 一句话判断：这是"用户行为预测"最核心、工业收益最确定的一条线。演进路径是 **注意力（DIN）→ 兴趣演化（DIEN）→ 超长序列检索（SIM/ETA/TWIN）→ 全序列端到端 Transformer（HSTU、LLaTTE、ULTRA-HSTU）**；当前前沿是把万级乃至十万级行为序列纳入可扩展、遵循 scaling law 的用户模型。

## 1. 要解决的问题
用户历史行为（点击、观看、购买、停留时长、跳过）是预测下一次行为的最强信号。难点：
- **兴趣多样且与候选相关**：同一个用户既爱运动鞋又看育儿内容，对某个候选物品来说只有部分历史相关。
- **兴趣随时间演化**：短期意图与长期偏好混杂。
- **序列极长**：活跃用户一生行为可达数万到数十万条，但排序阶段每次请求要对数百到数千个候选打分，算力和延迟受限。

本目录关注**排序阶段**、以"候选 × 用户历史"为核心的建模；纯"预测下一个物品"的序列推荐范式见 [03](../03-sequential-recommendation/)。

## 2. 关键工作

| 年份 | 工作 | 机构 | 核心想法 | 意义 |
|---|---|---|---|---|
| 2018 | DIN（Deep Interest Network）[arXiv](https://arxiv.org/abs/1706.06978) | 阿里妈妈 | 以候选广告为 query，对历史行为做注意力加权（target attention） | **开创性**：确立"候选感知的用户兴趣表示"，此后几乎所有工业排序模型都有 target attention |
| 2019 | DIEN [arXiv](https://arxiv.org/abs/1809.03672) | 阿里妈妈 | GRU 抽取兴趣 + 带注意力的 AUGRU 建模兴趣演化，辅助损失监督 | 引入兴趣的时间演化 |
| 2019 | DSIN [arXiv](https://arxiv.org/abs/1905.06482) | 阿里 | 按会话切分行为，会话内自注意力、会话间 Bi-LSTM | 会话结构作为先验 |
| 2019 | BST（Behavior Sequence Transformer）[arXiv](https://arxiv.org/abs/1905.06874) | 阿里 | 用 Transformer 编码行为序列 | Transformer 在工业排序中的早期落地 |
| 2019 | MIMN [arXiv](https://arxiv.org/abs/1905.09248) | 阿里妈妈 | 用户兴趣中心（UIC）异步维护记忆网络，与排序解耦 | 首次把序列长度推到千级；**"用户表示异步预计算"** 的工程思想沿用至今 |
| 2020 | SIM（Search-based Interest Model）[arXiv](https://arxiv.org/abs/2006.05639) | 阿里妈妈 | 两阶段：先按类目（hard）或嵌入（soft）从超长历史中检索相关行为，再做精确注意力 | **开创性**：万级序列落地，"先检索、再注意力"成为长序列标准范式 |
| 2021 | ETA [arXiv](https://arxiv.org/abs/2108.04468) | 阿里 | 用 SimHash/LSH 实现端到端可训练的长序列检索 | 检索与主模型的一致性问题 |
| 2022 | SDIM [arXiv](https://arxiv.org/abs/2205.10249) | 美团 | 对行为做哈希分桶采样，近似 target attention，免去检索 | 长序列建模的低成本近似 |
| 2022 | PinnerFormer [arXiv](https://arxiv.org/abs/2205.04507) | Pinterest | 离线训练的长期用户嵌入，目标是预测未来一段时间而非下一个行为 | "通用用户表示"服务多个下游模型 |
| 2023 | TransAct [arXiv](https://arxiv.org/abs/2306.00248) | Pinterest | 实时短序列 Transformer + 批量长期嵌入的混合 | 实时与长期兴趣结合 |
| 2023 | TWIN [arXiv](https://arxiv.org/abs/2302.02352) | 快手 | 让检索阶段与注意力阶段使用一致的相关性度量（解决两阶段不一致） | 快手全量；长序列两阶段一致性 |
| 2024 | TWIN V2 [arXiv](https://arxiv.org/abs/2407.16357) | 快手 | 分层聚类压缩终生行为，序列长度可达十万级以上 | 终生行为序列（lifelong）建模 |
| 2024 | HSTU [arXiv](https://arxiv.org/abs/2402.17152) | Meta | 把推荐重写为序列转导任务，直接对完整行为序列（含动作类型）做生成式训练 | 不再依赖人工统计特征；详见 [07](../07-generative-recommendation/)、[09](../09-scaling-laws/) |
| 2025 | LUM [arXiv](https://arxiv.org/abs/2502.08309) | 阿里 | 三步范式：生成式预训练大用户模型 → 抽取用户表示 → 注入传统判别式排序模型 | 大用户模型与现有排序栈"兼容式"结合 |
| 2026-01 | LLaTTE [arXiv](https://arxiv.org/abs/2601.20083) | Meta | LLM 风格潜变量 Transformer；两阶段：重计算放到异步上游用户模型 | 报告广告序列建模的幂律 scaling，语义特征是 scaling 的前提；Facebook Feed 和 Reels 转化 +4.3% |
| 2026-02 | ULTRA-HSTU [arXiv](https://arxiv.org/abs/2602.16986) | Meta | 输入序列设计、稀疏注意力与模型拓扑的软硬件协同设计 | 摘要称训练 scaling 效率提高 5 倍以上、推理 21 倍；线上消费与互动 +4%~8% |

## 3. 思想脉络
1. **候选感知**（DIN）：用户表示不是固定向量，而是随候选变化。这是排序与召回在用户建模上的根本区别（召回的双塔无法做到，见 [05](../05-retrieval-two-tower-ann/)）。
2. **长度之战**（MIMN → SIM → TWIN V2）：每一次把序列长度提升一个数量级，都带来显著线上收益。主线技巧是"检索/压缩 + 精确注意力"和"异步预计算用户侧"。
3. **从特征到序列**（HSTU 之后）：2024 年起，Meta、快手、字节等开始用完整的原始行为序列替代大量手工统计特征，把用户模型做成可预训练、可扩展的"大用户模型"。
4. **用户表示作为基础设施**：PinnerFormer、LUM、LLaTTE 都把"昂贵的长序列用户编码"与"轻量的在线打分"分开，这与大模型的"预训练 + 下游适配"形态相同。

## 4. 争论与局限
- 两阶段检索带来的**不一致**（检索用的相关性和主模型注意力不同）被反复讨论，TWIN 是代表性解法。
- 长序列的收益在不同业务差异很大：内容平台（短视频）收益大，低频业务（旅行、房产）收益有限。
- 异步用户表示带来**时效性**问题：用户刚产生的行为无法立即反映。

## 5. 开放问题
- [ ] 终生序列（10⁵–10⁶ 条）在严格延迟下端到端建模的成本能否降到可普及？
- [ ] 大用户模型的预训练目标：下一行为预测、对比学习还是多任务？LLaTTE 和 Meta 合成数据工作（见 [09](../09-scaling-laws/)）提示"语义特征"是 scaling 前提。
- [ ] 跨平台/跨业务通用的用户基础模型是否可能？隐私与数据隔离如何处理？

## 6. 相关目录
应用专题：[电信用户行为预测](../applications/telecom-user-behavior-prediction.md) · [01-深度 CTR](../01-deep-ctr-feature-interaction/) · [03-序列推荐](../03-sequential-recommendation/) · [07-生成式推荐](../07-generative-recommendation/) · [09-scaling-laws](../09-scaling-laws/)
