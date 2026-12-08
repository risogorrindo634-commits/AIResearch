# Meta 推荐系统关键技术发展全景（2014–2026）

> 最后更新：2026-12-08 · 属于 [Meta 推荐系统案例](README.md)。证据标注沿用正文：〔论文〕〔博客〕〔财报〕，矛盾或单一来源标【待核实】。
>
> **一句话总结**：Meta 推荐系统十二年的主线，是把**人能想到的东西**逐层换成**模型能学到的东西**，同时把**模型算不起的东西**逐层挪出在线路径。具体分六代：GBDT+LR 的特征时代（2014）→ DLRM 的嵌入表时代（2016–2021）→ 规模化与共享表示时代（2022–2023）→ 序列化与生成式训练时代（2024）→ 中心基础模型时代（2025）→ LLM 化、长记忆与效率时代（2026）。每一代都解决了上一代的瓶颈，也留下了下一代的问题。

本文按时间讲"每一代做了什么、为什么"；第 7 节再按十条技术主线横向总结；第 8 节给出整体判断。模块级的细节见 [正文](README.md)，生成式推荐的机制见 [generative-recommendation.md](generative-recommendation.md)。

---

## 总览图

```
年份   2014        2016-2021          2022-2023            2024                2025              2026
       特征时代    嵌入表时代          规模化与共享表示      序列化与生成式训练   中心基础模型       LLM 化、长记忆、效率
输入   人工特征    稀疏 ID + 计数特征  + 多模态内容嵌入      事件序列（EBF）     + 语义 ID          + 语义 token、LLM 语义特征
       GBDT 叶子                                          HSTU 删掉计数特征                      OneSeq 异构序列合并
交叉   LR          点积 / MLP (DLRM)   DHEN 集成             Wukong、InterFormer GEM               Kunlun（注意力+MoE 交叉）
用户   特征        每个模型自己学      SUM 共享用户嵌入      序列模型（数千条）  长序列进 GEM       LLaTTE 异步上游；LoopFM；Memento 一年检索
召回   —           EBR 双塔 + FAISS    MoL、IG Explore 多路  HSNN、Andromeda     HSNN 生产两年+      Andromeda 全量打分 MoE；生成式检索
规模   —           ~2000 亿参数饱和    数十万亿（含嵌入）    1.5 万亿 GR、scaling law  GEM：LLM 级训练  scaling 斜率与 MFU（20%-37%）
硬件   CPU         CPU → GPU（ZionEX）  MTIA v1、TorchRec    GH200、Jagged FA    FP8、HSDP          B200/MI300X、GDPA、MXFP8、NCCLX
目标   点击        多任务 MTML + 价值模型                    多任务              多域多目标（Lattice） + 问卷对齐（UTIS）
研发   手工        手工                模型注册表            手工                1000+ 模型工具化   模板（SMT）+ 智能体（REA）
```

---

## 第 1 代（2014 前后）：特征时代，GBDT + LR

**背景**：Facebook 2014 年日活超过 7.5 亿、活跃广告主超过 100 万。广告点击预测是核心问题。

| 技术 | 做法 | 意义 | 来源 |
|---|---|---|---|
| GBDT + LR | 用梯度提升树把原始特征变换成叶子节点编号（相当于自动做特征交叉和离散化），再喂给在线逻辑回归 | 比单独用任一方法好 3% 以上〔论文〕；"树做特征变换、线性模型在线学习"成为后来几年工业 CTR 的标准范式 | [Practical Lessons from Predicting Clicks on Ads at Facebook](https://ai.meta.com/research/publications/practical-lessons-from-predicting-clicks-on-ads-at-facebook/)（ADKDD 2014） |
| 归一化交叉熵（NE） | 用"模型对数损失 / 只预测平均 CTR 的对数损失"作为指标 | 直到 2026 年仍是 Meta 所有排序论文的主指标（Memento、Kunlun、ULTRA-HSTU 都用 NE） | 同上 |
| 数据新鲜度、在线学习 | 模型按天甚至更快更新 | 后来演变为 GEM 的"持续在线训练"、Explore 的"约每小时微调" | 同上 |

**这一代的核心经验**（论文原话的大意）：**最重要的是能刻画用户或广告历史行为的特征**，选好特征和模型之后，其他因素（新鲜度、学习率、采样）只带来小幅提升。

**遗留问题**：历史行为全靠人工聚合成计数特征（"用户过去 7 天在该类目的点击率"），顺序和细节都丢了。这一点要等到 2024 年的事件序列化才被正面解决。

---

## 第 2 代（2016–2021）：嵌入表时代，DLRM

**背景**：深度学习进入推荐（Google Wide&Deep、YouTube DNN 都在 2016 年）。Meta 的问题是：类别特征（用户 ID、广告 ID、主页 ID）有数十亿取值，每个值一个嵌入向量，嵌入表成为模型的绝对主体。

| 技术 | 做法 | 意义 | 来源 |
|---|---|---|---|
| **DLRM**（2019） | 稀疏特征 → 嵌入；稠密特征 → 底层 MLP；所有向量两两点积做交叉 → 顶层 MLP | 开源参考模型，成为 MLPerf 推荐赛道基准；确立"嵌入表模型并行 + MLP 数据并行"的混合并行 | [arXiv 1906.00091](https://arxiv.org/abs/1906.00091) |
| QR 组合嵌入（2019） | 商-余数哈希，用两个小表组合出一个大表 | 嵌入表压缩，应对亿级 ID | [arXiv 1909.02107](https://arxiv.org/abs/1909.02107) |
| Facebook 搜索 EBR（2020） | 统一嵌入的双塔检索、难负例挖掘、与布尔检索融合 | 嵌入召回在社交场景的系统化经验 | [arXiv 2006.11632](https://arxiv.org/abs/2006.11632) |
| FAISS（2017） | GPU 上十亿级向量最近邻检索 | 双塔召回的基础设施，被全行业使用 | [arXiv 1702.08734](https://arxiv.org/abs/1702.08734) |
| Instagram Explore（2019） | IGQL 召回语言；ig2vec（把账号互动序列当"句子"训练 word2vec）；500 → 150（蒸馏模型）→ 50（轻量网络）→ 25（深度网络）的三段排序 | 每秒抽取 650 亿个特征、做 9,000 万次模型预测〔博客〕；"用互动序列学表示"在 Meta 的早期形态 | [Meta AI 博客](https://ai.meta.com/blog/powered-by-ai-instagrams-explore-recommender-system/) |
| DLRM 软硬件协同（2021） | 从 CPU 参数服务器转向 GPU 集群（ZionEX），软硬件协同训练万亿参数级推荐模型 | 推荐训练进入 GPU 时代 | [arXiv 2104.05158](https://arxiv.org/abs/2104.05158) |

**这一代的模式**：多阶段漏斗（召回 → 轻量排序 → 重排序 → 价值模型）基本定型；精排是多任务多标签（MTML）模型，同时预测点击、点赞、分享、隐藏等；价值模型把这些概率按正负权重加权成一个分数 ([Explore 2023](https://engineering.fb.com/2023/08/09/ml-applications/scaling-instagram-explore-recommendations-system/))。

**遗留问题**：
1. **参数大但"不聪明"**：参数主要在嵌入表里，稠密部分很小。HSTU 论文后来给出的数字是 DLRM 在约 2,000 亿参数处饱和。
2. **每个模型从头学用户**：几百个排序模型各自学一遍用户表示。
3. **交叉结构固定**：点积只能做二阶交叉。

---

## 第 3 代（2022–2023）：规模化与共享表示

**背景**：TikTok 式短视频推荐兴起，Meta 在 2022 年把 Feed 从"关注关系"转向大量推荐"未关联内容"（不来自你关注对象的内容）。候选池从朋友的帖子变成全平台数百亿条内容。

| 技术 | 做法 | 意义 | 来源 |
|---|---|---|---|
| DHEN（2022） | 把多种交叉模块（点积、自注意力、卷积、DCN 等）层次化堆叠成集成 | 承认"没有单一最优交叉"；为 Wukong 的"可堆叠"思想铺路 | [arXiv 2203.11014](https://arxiv.org/abs/2203.11014) |
| TorchRec（2022） | PyTorch 推荐库，自动规划嵌入表分片 | 开源训练栈 | [DOI](https://doi.org/10.1145/3523227.3547387) |
| 未关联内容推荐（2023 年公开） | 多模态内容理解模型；层次化深度检索；点式 + 列表式排序；异构交互模块集成；Meta Interest Learner 小样本冷启动 | 推荐内容占 Facebook/Instagram Feed 20% 以上；模型可达**数十万亿参数**、TB 级、分钟级增量更新；2022 年秋 Facebook Reels 观看时长 +15%〔博客〕 | [Meta AI 博客](https://ai.meta.com/blog/ai-unconnected-content-recommendations-facebook-instagram/) |
| **SUM**（2023） | 少数上游用户模型产出嵌入，供数百个下游广告排序模型共享；SOAP 平台异步计算 | **"上游用户模型 + 下游消费"模式的起点**，直通 2026 年的 LLaTTE | [arXiv 2311.09544](https://arxiv.org/abs/2311.09544) |
| MoL（2023） | 用"混合 logits"（多个相似度函数的自适应组合）替代双塔点积，配 h-indexer 层次检索 | 公开数据 HR 最多 +77.3%；单 GPU 支持 1 亿物品；在 Meta 大型推荐场景实测〔论文〕。召回开始突破"必须是点积"的限制 | [arXiv 2306.04039](https://arxiv.org/abs/2306.04039) |
| Meta Lattice（2023 首次公布） | 把多个按版位、目标拆开的广告模型合并 | 多域多目标统一的开端；论文版 2025 年发表 | [Meta AI 博客](https://ai.meta.com/blog/ai-ads-performance-efficiency-meta-lattice/) |
| MTIA v1（2023） | 自研推荐推理芯片 | 推荐负载开始有专用硬件 | [Meta AI 博客](https://ai.meta.com/blog/next-generation-meta-training-inference-accelerator-AI-MTIA/) |
| Instagram Explore（2023） | 多路召回 + 双塔一阶段排序（蒸馏自二阶段 Top-K）+ MTML 二阶段 + 价值模型；约每小时增量训练；贝叶斯优化调价值模型权重 | 漏斗工程的成熟形态 | [博客](https://engineering.fb.com/2023/08/09/ml-applications/scaling-instagram-explore-recommendations-system/) |

**这一代的突破**：**共享**。用户表示共享（SUM）、模型合并（Lattice）、内容理解共享（多模态模型给所有场景用）。

**遗留问题**：模型越来越大，但**输入还是人工聚合特征**；用户历史只是众多特征中的几列。

---

## 第 4 代（2024）：序列化与生成式训练

**背景**：GPT 系列证明了"简单结构 + 海量序列 + 堆算力"的威力。推荐界开始问：推荐模型能不能也有 scaling law？

| 技术 | 做法 | 意义 | 来源 |
|---|---|---|---|
| **HSTU / 生成式推荐**（2024-02） | 把召回和排序重写成序列转导；删掉数值计数特征；逐点注意力 + 相对时间偏置；生成式训练；M-FALCON | 1.5 万亿参数；质量随算力在三个数量级上呈幂律；排序线上 +12.4%（E-Task），召回 +6.2%〔论文〕。**推荐首次出现可靠的 scaling law** | [arXiv 2402.17152](https://arxiv.org/abs/2402.17152)，详见 [生成式推荐](generative-recommendation.md) |
| **Wukong**（2024-03） | 只用堆叠的因子分解机（FM block），可加高加宽 | 在超过 100 GFLOP/样本、跨两个数量级的范围内保持 scaling〔论文〕；**排序侧的 scaling 骨干** | [arXiv 2403.02545](https://arxiv.org/abs/2403.02545) |
| **事件特征 EBF + 序列学习**（2024-11） | 广告排序的输入从几千个人工特征换成事件序列：一个事件一个对象（类型、属性、时间戳）；事件模型 + 以广告为键的注意力池化 | 部分人群转化 +2%–4%〔博客〕；**用户历史从"特征的几列"变成"模型的主输入"** | [博客](https://engineering.fb.com/2024/11/19/data-infrastructure/sequence-learning-personalized-ads-recommendations/) |
| Jagged Flash Attention（2024） | 变长序列上的注意力内核，不做 padding | 长序列训练的基础内核，到 2026 年迭代到 v4 | [RecSys 2024](https://dl.acm.org/doi/10.1145/3640457.3688040) |
| InterFormer（2024-11） | 序列特征与非序列特征交替、双向交互，再由桥接结构摘要 | 解决"序列和表格特征怎么融合"；成为 GEM v1 的跨特征模块 | [arXiv 2411.09852](https://arxiv.org/abs/2411.09852) |
| HSNN（2024） | 层次化物品索引 + 模块化神经网络打分，同一索引节点的物品共享计算；索引与模型联合训练 | 比双塔召回 +10%、NE +1.46%；线上顶线 +2.57%；在 Meta 广告召回生产运行两年以上〔论文〕 | [arXiv 2408.06653](https://arxiv.org/abs/2408.06653) |
| **Andromeda**（2024-12） | 广告召回引擎：层次索引与模型联合训练；GPU（Grace Hopper）+ MTIA；按广告价值分段分配模型复杂度 | 召回 +6%；模型容量 10,000 倍；推理效率 10 倍〔博客〕 | [博客](https://engineering.fb.com/2024/12/02/production-engineering/meta-andromeda-advantage-automation-next-gen-personalized-ads-retrieval-engine/) |

**这一代的突破**：**序列化 + scaling**。自然内容侧 HSTU 走得最激进（全换成序列、删特征）；广告侧走温和路线（事件序列 + 保留表格特征 + InterFormer 融合）。两条路线在 2026 年的 LLaTTE / Kunlun 上合流。

**遗留问题**：模型大到在线跑不起；每个广告排序模型都想用大模型，但几百个模型各自扩容不经济。

---

## 第 5 代（2025）：中心基础模型

**背景**：LLM 行业的"一个基础模型 + 下游适配"模式成熟。Meta 广告有几百个按版位、目标、广告主类型拆开的垂直模型。

| 技术 | 做法 | 意义 | 来源 |
|---|---|---|---|
| **GEM**（2025 Q2 上线） | 在 LLM 级算力上训练一个中心广告基础模型：非序列侧增强 Wukong，序列侧金字塔并行结构处理数千条事件，InterFormer 跨特征；跨 Facebook、Instagram、商务消息多域学习；持续在线训练 | 比原有排序模型每单位数据和算力的效果高 4 倍；Instagram 广告转化 +5%、Facebook Feed +3%；有效训练 FLOPS 23 倍（GPU 16 倍）〔博客〕 | [博客](https://engineering.fb.com/2025/11/10/ml-applications/metas-generative-ads-model-gem-the-central-brain-accelerating-ads-recommendation-ai-innovation/) |
| GEM 知识迁移 | 直接迁移 + 经领域基础模型分层迁移到数百个垂直模型；蒸馏、表示学习、参数共享；Student Adapter 用新鲜标签纠正过时教师 | 迁移效果是标准蒸馏的 2 倍〔博客〕 | 同上；[arXiv 2502.17494](https://arxiv.org/abs/2502.17494) |
| **Meta Lattice 论文**（2025-12） | 模型空间重设计：跨域共享、数据合并、模型统一、蒸馏、系统优化 | 营收顶线 +10%、用户满意度 +11.5%、转化率 +6%、容量 −20%〔论文〕 | [arXiv 2512.09200](https://arxiv.org/abs/2512.09200) |
| **Adaptive Ranking Model**（2025 Q4 上线 Instagram） | 按请求上下文路由到合适规模的模型；用户侧每请求只算一次、在内核里广播给所有候选；Wukong Turbo；选择性 FP8 | O(1T) 参数、O(10 GFLOPs)/token、O(100ms)、MFU 35%；Instagram 广告转化 +3%、CTR +5%〔博客〕 | [博客](https://engineering.fb.com/2026/03/31/ml-applications/meta-adaptive-ranking-model-bending-the-inference-scaling-curve-to-serve-llm-scale-models-for-ads/) |
| 语义 ID 前缀 n-gram | 用内容相似性决定哪些 ID 共享嵌入 | 进入广告排序生产，改善稳定性和长尾〔论文〕 | [arXiv 2504.02137](https://arxiv.org/abs/2504.02137) |
| Memento 进入生产（2025 起） | 一年用户历史的检索式长记忆 | 详见第 6 代 | — |
| Instagram 1,000+ 模型 | 模型注册表、自动化上线、以校准和 NE 为阈值的稳定性 SLO | 上线从数天到数小时，每周 10 次以上〔博客〕 | [博客](https://engineering.fb.com/2025/05/21/production-engineering/journey-to-1000-models-scaling-instagrams-recommendation-system/) |

**这一代的突破**：**集中**。最好的模型只训练一个，大家通过迁移来用；在线模型按请求弹性伸缩。

**遗留问题**：中心模型在线跑不起，迁移只靠蒸馏（一个标量）信息损失大；序列长度受限于在线延迟；滚动训练会遗忘。

---

## 第 6 代（2026）：LLM 化、长记忆与效率

**背景**：推荐 scaling 已被证实，问题从"能不能"变成"值不值"：推荐的 QPS 比 LLM 高几个数量级，每 1% 的效率都直接是成本。

### 6.1 模型：更大、更统一、更像 LLM

| 技术 | 要点 | 来源 |
|---|---|---|
| **Kunlun**（GEM v2 架构） | 每层统一为"长程注意力 + 摘要 + MoE 交叉"；块注意力、GDPA、CompSkip（FLOPs −43%）、OneSeq（异构序列按时间合并）；同算力下为 InterFormer 的 2 倍；MFU 17%→37%（B200） | [arXiv 2602.10016](https://arxiv.org/abs/2602.10016) |
| **GEM 规模化** | 一个中心模型覆盖所有广告平台；复杂度 2.5 倍；训练 FLOPs 4 倍；长上下文生产 2 倍、可到 25 倍；转化 +18.9%、CTR +12%（累积） | [博客](https://engineering.fb.com/2026/10/13/ml-applications/generative-ads-model-gem-scaling-frontier-ads-ai/) |
| **LLaTTE** | 两阶段：离线深层 Transformer 处理数千条事件、按用户缓存；在线轻量模型。语义特征弯曲 scaling 曲线；Facebook Feed 与 Reels 转化 +4.3% | [arXiv 2601.20083](https://arxiv.org/abs/2601.20083) |
| **ULTRA-HSTU** | 自然内容侧：16k 事件、18 层、半局部注意力；视频平台消费 +4.11% | [arXiv 2602.16986](https://arxiv.org/abs/2602.16986) |

### 6.2 把大模型的"智能"带到在线

| 技术 | 要点 | 来源 |
|---|---|---|
| **LoopFM** | 缓存 FM 在用户历史事件上的中间表示，作为序列特征给垂直模型；迁移比纯蒸馏约高一倍；转化 +0.5% / +1.03% / +1.22% | [arXiv 2605.29280](https://arxiv.org/abs/2605.29280) |
| **Solaris** | 投机式预计算未来可能出现的用户-广告对的 FM 表示；营收顶线 +0.67% | [arXiv 2604.12110](https://arxiv.org/abs/2604.12110) |

### 6.3 长历史：从"加长序列"到"检索记忆"

| 技术 | 要点 | 来源 |
|---|---|---|
| **Memento / Long Memory Search** | 一年历史按周切块、量化、向量索引；MMR 检索相关且多样的历史；表示 Memento（作特征）+ 数据 Memento（回放训练抗遗忘）；LastN 在 CTR 约 70 天、CVR 约 180 天饱和；CTR +1%、CVR +1.2%；效率为线性加长的 5–10 倍 | [arXiv 2605.24051](https://arxiv.org/abs/2605.24051)，[博客](https://engineering.fb.com/2026/12/04/ml-applications/meta-long-memory-search/) |
| 版本化延迟物化 | 训练数据侧：历史只存一份，训练时按时间边界重建；4K→64K；防未来信息泄漏 | [arXiv 2604.24806](https://arxiv.org/abs/2604.24806) |
| 两倍历史的 Reels 排序 | 美国 Facebook Reels 观看时长 +1% | Q3 2026 财报 |

### 6.4 召回：全量打分与生成式检索并存

| 技术 | 要点 | 来源 |
|---|---|---|
| **Andromeda 第二代** | 检索 MoE（多个专家用户塔 + 注意力门控）；单 GPU 融合内核；对所有符合条件的广告全量打分，每台服务器每秒 10 亿+；约 1/300 FLOPs 接近排序水平 | [博客](https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/) |
| **GenRecs Tokenization** | 稳定的语义 token 词表，用于广告排序和召回；转化 +0.35% | [博客](https://engineering.fb.com/2026/10/19/ml-applications/genrecs-tokenization-transforming-ads-recommendation-at-meta-with-stable-model-vocabulary/) |
| 自然内容生成式检索 | 覆盖 Facebook 一半 Reels 浏览；Reels 时长 +1% | Q3 2026 财报 |
| Meta Generative Recommender | 广告召回中的生成式模型；Facebook Feed 目标人群转化接近 +2% | Q2/Q3 2026 财报 |

### 6.5 目标与对齐

| 技术 | 要点 | 来源 |
|---|---|---|
| **UTIS** | Facebook Reels 随机问卷"这个视频符合你的兴趣吗"，训练对齐层接到排序价值公式；总互动 +5.2%，低分问卷 −6.84% | [博客](https://engineering.fb.com/2026/01/14/ml-applications/adapting-the-facebook-reels-recsys-ai-model-based-on-user-feedback/) |
| 合成数据预训练 | 推荐 LLM 的首个 scaling law | [arXiv 2602.07298](https://arxiv.org/abs/2602.07298) |
| GR2 | 推理 + RL 的生成式重排 | [arXiv 2602.07774](https://arxiv.org/abs/2602.07774) |

### 6.6 工程与研发方式

| 技术 | 要点 | 来源 |
|---|---|---|
| GEM 训练栈 | JFA v4、GDPA（前向 2 倍）、TLX 块注意力、MXFP8、NCCLX 无 SM 通信、Base Batch Shuffling；端到端 MFU 翻倍到 20%–25% | [博客](https://engineering.fb.com/2026/08/03/ml-applications/training-gem-at-llm-scale-meta-ads-recommendation-foundation-model/) |
| **标准模型模板（SMT）** | 模型归到少量模板，技术批量推广；单模型工程时间 −92% | [博客](https://engineering.fb.com/2026/11/18/ml-applications/design-once-deploy-at-scale-template-driven-ml-ecosystem/) |
| **REA 排序工程智能体** | 自主提出假设、训练、排错、迭代；3 名工程师完成 8 个模型的改进提案 | [博客](https://engineering.fb.com/2026/03/17/developer-tools/ranking-engineer-agent-rea-autonomous-ai-system-accelerating-meta-ads-ranking-innovation/) |

**这一代的突破**：**效率即能力**。同样的模型思想，能不能在线跑、能跑多长的历史，取决于 MFU、预计算、缓存和检索。

---

## 7. 十条技术主线横向总结

| # | 主线 | 演进路径 | 驱动力 |
|---|---|---|---|
| 1 | **输入表示** | 人工计数特征 → GBDT 叶子 → 稀疏 ID 嵌入 → 事件序列（EBF）→ 语义 token + LLM 语义特征 | 让模型自己从原始行为中学，而不是靠人设计聚合 |
| 2 | **特征交叉** | LR 线性 → DLRM 两两点积 → DHEN 集成 → Wukong 堆叠 FM → InterFormer 序列与表格交替 → Kunlun 注意力 + MoE 交叉 | 从"设计最优交叉"转向"可堆叠、可扩展的交叉" |
| 3 | **用户表示的归属** | 每个模型自己学 → SUM 共享上游用户模型 → GEM 中心基础模型 → LLaTTE 异步上游 → LoopFM 缓存 FM 表示 | 用户编码最贵，算一次、处处用 |
| 4 | **历史长度** | 聚合计数（无序）→ Explore ig2vec 序列 → 数千条事件 → HSTU 8k → ULTRA-HSTU 16k → 训练侧 64k → Memento 一年检索 | 低频高价值行为需要更长历史；在线延迟决定了必须分档处理 |
| 5 | **召回** | EBR 双塔 + FAISS → MoL 学习相似度 → HSNN / Andromeda 层次索引联合训练 → Andromeda 2 全量打分 MoE → 生成式检索 | 双塔点积的表达力不够；GPU 足够强后"近似"变得不必要 |
| 6 | **规模与 scaling** | DLRM 约 2,000 亿参数饱和 → 数十万亿（嵌入为主）→ HSTU 1.5 万亿 + 幂律 → Wukong / LLaTTE / Kunlun scaling law → 关注 scaling 斜率与成本 | 从"大"到"大且有用"，再到"大、有用且划算" |
| 7 | **多任务与多域** | 单目标 CTR → MTML 多任务 + 价值模型 → Lattice 合并 → GEM 跨所有平台统一 | 数据碎片化与基础设施成本 |
| 8 | **硬件与系统** | CPU 参数服务器 → GPU 集群（ZionEX）→ MTIA + GH200 → B200 / MI300X；内核从通用到 JFA、GDPA、融合召回内核；MFU 从个位数到 20%–37% | 推荐负载从"查表"变成"算力密集" |
| 9 | **优化目标** | 点击 → 多行为加权 → 多域多目标 → 用户问卷"兴趣匹配"（UTIS）→ 推理与 RL 对齐（研究） | 互动信号有噪声、偏短期 |
| 10 | **研发方式** | 手工调模型 → 模型注册表与上线自动化 → 模板化（SMT）→ 智能体自主迭代（REA、KernelEvolve） | 几百到上千个模型，人工维护不可持续 |

---

## 8. 整体判断

1. **Meta 是"渐进式统一"的代表**。与快手 OneRec"一个生成模型替换整条链路"相比，Meta 保留漏斗，把统一做在**模型层**（GEM 中心模型、Lattice 合并）和**表示层**（SUM / LLaTTE 用户模型、语义 token），而不是在**系统层**。这种路线的好处是风险低、每一步都能 A/B 验证，代价是系统复杂度仍然很高（一个 Instagram 就有 1,000 多个模型）。
2. **"生成式"在 Meta 更多是方法论而不是形态**。HSTU 的生成式训练、语义 token、LLM 式 scaling 和训练栈都被吸收了，但排序接口仍然是给候选打校准分数（详见 [生成式推荐](generative-recommendation.md) 第 5 节）。
3. **长历史是 2024–2026 年收益最稳定的方向之一**。从 EBF（+2%–4%）到 LLaTTE（+4.3%）、ULTRA-HSTU（+4.11%）、Memento（+1%/+1.2%）、两倍历史 Reels（+1%），每次延长或改进历史处理都有可测收益。Memento 的新信息是：**线性加长有饱和点，检索能绕过它**。
4. **效率决定上限**。2026 年 Meta 的大量工作（Kunlun、GDPA、Andromeda 2、Adaptive Ranking、Solaris）本质上都是"同样的智能，更少的在线算力"。这与 [09-Scaling Law](../../09-scaling-laws/) 的判断一致：焦点已从 scaling 是否存在，转向 scaling 的斜率和成本。
5. **证据局限**：上述所有数字都是 Meta 自报，基线和人群不公开，不同来源的数字有矛盾（见正文第 10 节）。适合用来理解"方向和量级"，不适合直接作为外部决策的收益预期。

**下一步值得观察**：自然内容与广告的推荐基础模型是否合并；长记忆是否并入序列模型；生成式检索是否出论文并扩展到排序；智能体驱动的研发能否成为推荐模型迭代的主要方式。
