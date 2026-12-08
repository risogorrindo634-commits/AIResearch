# 生成式推荐（语义 ID、序列转导、端到端统一）

> 最后更新：2026-12-02 · 一句话判断：**这是 2023 年以来推荐系统最重要的范式转变。** 两个思想汇合：(1) 把物品编码成离散"语义 ID"，用自回归模型直接生成推荐结果（TIGER）；(2) 把推荐重写成大规模序列转导，用一个可扩展的 Transformer 吃下原始行为序列（HSTU）。2025–2026 年快手 OneRec 系列已在主场景用单一生成模型替代召回-排序级联并承担相当比例流量，Meta、字节、美团、X 都有生产级部署。尚未解决的是推理成本、新物品与多目标控制，以及与"推理/思考"能力的结合是否真有线上价值。

## 1. 要解决的问题
传统推荐是多阶段级联（召回 → 粗排 → 精排 → 重排），每个阶段独立训练、目标不一致，大量手工特征和规则，GPU 利用率低（排序模型 MFU 常在个位数百分比）。生成式推荐的目标：
- **统一**：一个模型端到端产出推荐列表；
- **可扩展**：复用 LLM 的结构、训练和推理栈，享受 scaling law；
- **去特征工程**：直接从原始行为序列学习。

## 2. 两个核心概念
- **语义 ID（Semantic ID）**：用 RQ-VAE、残差 K-means 等方法把物品的内容/协同表示量化成一串离散码（如 `(12, 803, 45)`），相似物品共享前缀。好处：词表可控、可泛化到新物品、可直接用 LLM 解码。
- **生成式检索 / 序列转导**：模型输入用户行为 token 序列，输出下一个（或下一批）物品的语义 ID 或打分。

## 3. 关键工作

| 年份 | 工作 | 机构 | 核心想法 | 意义 |
|---|---|---|---|---|
| 2021 | Deep Retrieval [arXiv](https://arxiv.org/abs/2007.07203) | 字节跳动 | 物品映射到可学习的离散路径 | 语义 ID 的思想前身 |
| 2022 | P5 [arXiv](https://arxiv.org/abs/2203.13366) | 罗格斯大学 | 把多种推荐任务统一成"文本到文本"，用 T5 训练 | LLM 统一推荐任务的早期尝试，见 [08](../08-llm-for-recsys/) |
| 2023 | TIGER [arXiv](https://arxiv.org/abs/2305.05065) | Google | RQ-VAE 语义 ID + Transformer 编解码器自回归生成 | **开创性**：生成式检索推荐的起点 |
| 2023 | 语义 ID 的泛化性 [arXiv](https://arxiv.org/abs/2306.08121) | Google（YouTube） | 在 YouTube 排序模型中用语义 ID 替代/补充随机物品 ID | 语义 ID 改善长尾和新物品泛化的工业证据 |
| 2023 | LC-Rec [arXiv](https://arxiv.org/abs/2311.09049) | 人民大学 | 把语义 ID 作为新 token 注入 LLM，并做语言-协同对齐任务 | LLM 与语义 ID 结合 |
| 2024 | HSTU（Actions Speak Louder than Words）[arXiv](https://arxiv.org/abs/2402.17152) | Meta | 把检索和排序都重写为序列转导；新注意力结构 HSTU，模型达 1.5 万亿参数 | **开创性**：首次在十亿用户级平台展示推荐模型的 scaling law 与大幅线上收益（论文报告线上 A/B +12.4%） |
| 2025-02 | OneRec [arXiv](https://arxiv.org/abs/2502.18965) | 快手 | 编解码器生成整个推荐会话（session-wise generation）+ 基于奖励模型的偏好对齐 | 首个替代级联系统的工业生成式推荐 |
| 2025-03 | Netflix 推荐基础模型 [Netflix TechBlog](https://netflixtechblog.com/foundation-model-for-personalized-recommendation-1a0bd8e02d39)（Ko-Jen Hsiao、Yesu Feng、Sudarshan Lamkhede） | Netflix | 用户交互的 LLM 式自回归基础模型，作为下游多个推荐模型的共享表示 | "推荐基础模型"思路被流媒体平台采纳 |
| 2025-05 | MTGR [arXiv](https://arxiv.org/abs/2505.18654) | 美团 | 基于 HSTU 架构，同时保留原 DLRM 的特征（含交叉特征）；用户级样本压缩提升扩展效率，配合 Group-Layer Normalization 与动态掩码 | 生成式与判别式特征体系的折中 |
| 2025-06 | OneRec 技术报告 [arXiv](https://arxiv.org/abs/2506.13695) | 快手 | RQ-Kmeans 分词器 + 编解码器 + GRPO 式强化学习对齐 | 训练/推理 MFU 23.7%/28.8%（原排序模型 4.6%/11.2%），运营成本降至传统链路的 10.6%，承担约 25% QPS；快手/快手极速版 App 停留时长 +0.54%/+1.24% |
| 2025-08 | OneRec-V2 [arXiv](https://arxiv.org/abs/2508.20900) | 快手 | Lazy Decoder-Only 结构（摘要称总计算量减少 94%）；用真实用户交互做偏好对齐，采用时长感知的奖励塑形和自适应比例裁剪 | 规模扩到 8B 参数，进一步降低成本 |
| 2025-11 | Meta GEM [Engineering at Meta](https://engineering.fb.com/2025/11/10/ml-applications/metas-generative-ads-model-gem-the-central-brain-accelerating-ads-recommendation-ai-innovation/) | Meta | 生成式广告推荐基础模型，向下游模型迁移知识 | 广告领域最大规模的推荐基础模型之一，见 [06](../06-multi-task-multi-scenario/) |
| 2026-01 | X 开源 "For You" 推荐算法 [TechCrunch](https://techcrunch.com/2026/01/20/x-open-sources-its-algorithm-while-facing-a-transparency-fine-and-grok-controversies/)、[GitHub](https://github.com/xai-org/x-algorithm) | X / xAI | 候选来自关注内与关注外，排序"完全依赖"基于 Grok 的 Transformer，不使用手工相关性特征 | 首个公开代码的 LLM 骨干信息流排序器（X 未公布效果指标） |
| 2026-06 | OneReason 技术报告 [arXiv](https://arxiv.org/abs/2606.06260) | 快手 | 让生成式推荐"先思考再回答"：物品 token 感知 + 思维链 + 先专精后统一的 RL | 推理能力进入推荐；摘要称思考模式在快手多个真实业务基准上优于非思考模式。论文第 9 节有线上实验，本轮未能抽取到具体数字（PDF 抽取被截断） |
| 2026-07 | Multi-Decoder OneRec [arXiv](https://arxiv.org/abs/2607.26500v1) | 快手 | 多目标 LoRA 解码器 + 约束束搜索；发布 Kwai26 数据集（13.1 亿条交互记录） | 可控多目标生成，见 [06](../06-multi-task-multi-scenario/) |
| 2026-11 | RecoGEM [arXiv](https://arxiv.org/abs/2611.12296) | 快手、港大、人大、北大 | 生成式推荐专用推理服务系统：运行时与引擎解耦、行分块自注意力、两阶段 top-K | 已上线 9 个月以上、服务约 4 亿日活；集群 MFU 55.3%、峰值 6 万 QPS。说明**推理服务**是生成式推荐落地的关键瓶颈之一 |

> 其他值得追踪但本轮未逐一核实的工作：YouTube PLUM（用 Gemini 做生成式检索，已在 [Google / YouTube 案例](../case-studies/google-youtube/generative-recommendation.md) 中展开）、LinkedIn 360Brew（单一大模型做排序）、Pinterest 的生成式检索（已在 [Pinterest 案例](../case-studies/pinterest/generative-recommendation.md) 中展开）、快手 OneRec 系列的完整拆解（见 [快手案例](../case-studies/kuaishou/generative-recommendation.md)）、字节 OneTrans / RankMixer（见 [01](../01-deep-ctr-feature-interaction/)；字节召回端的生成式工作 GEAR、OneTrans-V2 DCGR、Next-User 见 [字节案例](../case-studies/bytedance/generative-recommendation.md)）。

## 4. 思想脉络
1. **ID → 语义 ID**：随机 ID 无法泛化，纯文本 token 太长且丢失协同信号；语义 ID 是两者的折中，目前的分歧在于量化方法（RQ-VAE vs RQ-Kmeans）和码本是否融合协同信号。
2. **判别 → 生成**：从"给每个候选打分"到"直接生成推荐列表"，并把 LLM 的整套方法（预训练、SFT、奖励模型、DPO/GRPO）搬进推荐。
3. **级联 → 端到端**：OneRec 的主要论点不仅是效果，而是**成本与效率**——更高的 MFU、更少的模块、更低的运营成本。
4. **生成 → 推理**：2026 年的 OneReason 等工作尝试加入思维链。这是否能在毫秒级延迟约束下带来线上收益，目前证据不足。

## 5. 争论与局限
- **推理成本**：自回归解码和束搜索的延迟、成本远高于双塔 + 排序；RecoGEM 等专用服务系统是对此的直接回应。
- **新物品与时效性**：语义 ID 需要先对新物品编码；码本更新会导致已有 ID 漂移。
- **线上收益的量级**：公开报告的线上提升多在 0.x% 到数个百分点（对应巨大流量是显著收益），但多数来自单一公司的自报 A/B，缺少独立复现。
- **是否真的"端到端"**：多数系统仍保留部分传统模块（过滤、规则、精排校准）。

## 6. 开放问题
- [ ] 生成式推荐会在 2027 年前成为头部平台的主力召回+排序方案，还是停留在"多路之一"？
- [ ] 推理/思维链在推荐中有没有可测量的线上价值？
- [ ] 语义 ID 能否跨平台、跨域通用，形成"推荐领域的分词器标准"？
- [ ] 学术界能否在公开数据上复现工业级生成式推荐的结论？

## 7. 相关目录
应用专题：[电信用户行为预测](../applications/telecom-user-behavior-prediction.md) · [05-召回](../05-retrieval-two-tower-ann/) · [08-LLM 推荐](../08-llm-for-recsys/) · [09-scaling-laws](../09-scaling-laws/) · [14-系统与基础设施](../14-systems-infra/)
