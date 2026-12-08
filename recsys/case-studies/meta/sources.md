# Meta 推荐系统案例：来源清单

检索日期 2026-12-07 至 12-08。全部为 Meta 一手来源（论文、工程博客、财报讲稿）；第三方转述未作为证据使用。"要点"一列只记录本案例引用的数字，方便追溯。【待核实】表示来源内部或来源之间存在矛盾。

## 1. 起点文章与长历史建模

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Meta Long Memory Search Modeling](https://engineering.fb.com/2026/12/04/ml-applications/meta-long-memory-search/) | 博客 | 2026-12-04 | RAG 式长历史检索；周块、量化、向量检索、异步建索引；CTR +1%、CVR +1.2%；5–10 倍效率；2025 年起生产使用 |
| [Memento（arXiv 2605.24051）](https://arxiv.org/abs/2605.24051) | 论文 | 2026-05 | 上文的论文版；LastN 在 CTR 约 70 天、CVR 约 180 天饱和；365 天检索式 NE 0.25%–0.30%；存储 701K→50K；Data Memento 回放 −0.195% NE；检索为无监督 MMR【博客称"检索模型"，与论文不一致】 |
| [Sequence learning for personalized ads（2024）](https://engineering.fb.com/2024/11/19/data-infrastructure/sequence-learning-personalized-ads-recommendations/) | 博客 | 2024-11-19 | 事件特征 EBF、事件模型、注意力池化 O(M×N)；部分人群转化 +2%–4% |
| [LLaTTE（arXiv 2601.20083）](https://arxiv.org/abs/2601.20083) | 论文 | 2026-01 | 两阶段异步用户模型；语义特征弯曲 scaling 曲线；Facebook Feed 与 Reels 转化 +4.3% |
| [From user sequences to scaling laws](https://engineering.fb.com/2026/08/05/ml-applications/from-user-sequences-to-scaling-laws-a-multi-stage-architecture-for-metas-ads-ranking/) | 博客 | 2026-08-05 | LLaTTE 博客版；四条 scaling 杠杆；Instagram 转化 +6%、Facebook 转化 +3%、Facebook 点击 +3.5%（累积口径） |
| [SUM（arXiv 2311.09544）](https://arxiv.org/abs/2311.09544) | 论文 | 2023-11 | 上游用户模型共享给数百个排序模型；SOAP 异步服务 |
| [HSTU（arXiv 2402.17152）](https://arxiv.org/abs/2402.17152) | 论文 | 2024-02 | 1.5 万亿参数；比 FA2 Transformer 快 5.3–15.2 倍；M-FALCON 285 倍复杂度；线上 +12.4% |
| [ULTRA-HSTU（arXiv 2602.16986）](https://arxiv.org/abs/2602.16986) | 论文 | 2026-02 | 16k 序列、18 层；半局部注意力（K₂=0 时 −0.35% C-NE，K₁=0 时 −0.03%）；消费 +4.11%；【scaling 效率与吞吐数字在摘要、正文、附录间不一致】 |
| [Versioned Late Materialization（arXiv 2604.24806）](https://arxiv.org/abs/2604.24806) | 论文 | 2026-04 | 用户历史只存一份、训练时重建；写带宽 −46.2%；4K→64K NE 累计 >5%；4K→16K 线上顶线 +0.22% |
| [LoopFM（arXiv 2605.29280）](https://arxiv.org/abs/2605.29280) | 论文 | 2026-05 | FM 历史中间表示作 VM 序列特征；32 维、INT4；转化 +0.5%、+1.03%、+1.22% |
| [SOLARIS（arXiv 2604.12110）](https://arxiv.org/abs/2604.12110) | 论文 | 2026-04 | 投机式预计算用户-广告 FM 表示；营收类顶线 +0.67% |

## 2. 基础模型与排序

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [GEM（2025）](https://engineering.fb.com/2025/11/10/ml-applications/metas-generative-ads-model-gem-the-central-brain-accelerating-ads-recommendation-ai-innovation/) | 博客 | 2025-11-10 | 增强 Wukong + 金字塔并行序列 + InterFormer；迁移到数百个 VM，效果为标准蒸馏 2 倍；Instagram 转化 +5%、Facebook Feed +3%（2025 Q2） |
| [GEM 规模化（2026）](https://engineering.fb.com/2026/10/13/ml-applications/generative-ads-model-gem-scaling-frontier-ads-ai/) | 博客 | 2026-10-13 | Kunlun；转化 +18.9%、CTR +12%；CompSkip −43% FLOPs；OneSeq；LoopFM 与 Solaris；长上下文生产 2 倍、可到 25 倍；MFU 20%–25% |
| [Training GEM at LLM scale](https://engineering.fb.com/2026/08/03/ml-applications/training-gem-at-llm-scale-meta-ads-recommendation-foundation-model/) | 博客 | 2026-08-03 | JFA v4、GDPA、块注意力、MXFP8、NCCLX、Base Batch Shuffling 等数字 |
| [Kunlun（arXiv 2602.10016）](https://arxiv.org/abs/2602.10016) | 论文 | 2026-02 | GDPA、HSP、滑窗注意力、CompSkip、事件级个性化；MFU 17%→37%（B200）；scaling 效率翻倍 |
| [Wukong（arXiv 2403.02545）](https://arxiv.org/abs/2403.02545) | 论文 | 2024-03 | 堆叠 FM；两个数量级 scaling，超过 100 GFLOP/样本 |
| [InterFormer（arXiv 2411.09852）](https://arxiv.org/abs/2411.09852) | 论文 | 2024-11 | 序列与非序列特征交替双向交互 |
| [DHEN（arXiv 2203.11014）](https://arxiv.org/abs/2203.11014) | 论文 | 2022-03 | 层次化交叉模块集成 |
| [DLRM（arXiv 1906.00091）](https://arxiv.org/abs/1906.00091) | 论文 | 2019 | 开源参考模型 |
| [Adaptive Ranking Model](https://engineering.fb.com/2026/03/31/ml-applications/meta-adaptive-ranking-model-bending-the-inference-scaling-curve-to-serve-llm-scale-models-for-ads/) | 博客 | 2026-03-31 | 按请求计算；O(1T) 参数、O(10 GFLOPs)/token、O(100ms)、MFU 35%；Instagram 转化 +3%、CTR +5% |
| [Meta Lattice（arXiv 2512.09200）](https://arxiv.org/abs/2512.09200) | 论文 | 2025-12（KDD 2026） | 模型空间重设计；营收顶线 +10%、满意度 +11.5%、转化率 +6%、容量 −20% |
| [Student Adapter（arXiv 2502.17494）](https://arxiv.org/abs/2502.17494) | 论文 | 2025-02 | 用新鲜标签纠正过时教师信号（GEM 迁移组件） |
| [Standard Model Templates](https://engineering.fb.com/2026/11/18/ml-applications/design-once-deploy-at-scale-template-driven-ml-ecosystem/) / [arXiv 2603.24963](https://arxiv.org/abs/2603.24963) | 博客 / 论文 | 2026-11-18 | 单模型工程时间 −92%；5,000+ 组合；离线 +0.63%；线上累计 +0.86% |
| [UTIS（Facebook Reels 问卷）](https://engineering.fb.com/2026/01/14/ml-applications/adapting-the-facebook-reels-recsys-ai-model-based-on-user-feedback/) / [RecSys 2025](https://dl.acm.org/doi/10.1145/3705328.3748119) | 博客 / 论文 | 2026-01-14 | 精确率 48.3%→63.2%；总互动 +5.2%；低分问卷 −6.84% |

## 3. 召回、语义分词与生成式

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Andromeda（2024）](https://engineering.fb.com/2024/12/02/production-engineering/meta-andromeda-advantage-automation-next-gen-personalized-ads-retrieval-engine/) | 博客 | 2024-12-02 | 层次索引与模型联合训练；召回 +6%、容量 10,000 倍、推理效率 10 倍 |
| [Andromeda 第二代](https://engineering.fb.com/2026/10/28/ml-applications/meta-andromeda-next-gen-ads-retrieval-gpu-co-design/) | 博客 | 2026-10-28 | 检索 MoE；全量打分；每台服务器每秒 10 亿+ 广告；约 1/300 FLOPs；Facebook 转化 +2.4%（自 2025） |
| [GenRecs Tokenization](https://engineering.fb.com/2026/10/19/ml-applications/genrecs-tokenization-transforming-ads-recommendation-at-meta-with-stable-model-vocabulary/) | 博客 | 2026-10-19 | 编码 → 子空间分解 → 量化；8 个版本的内在指标与 CTR 强相关；转化 +0.35% |
| [Semantic ID prefix n-gram（arXiv 2504.02137）](https://arxiv.org/abs/2504.02137) | 论文 | 2025-04 | 语义冲突代替随机哈希冲突；已进入广告排序 |
| [LLM 编码器双塔检索（arXiv 2607.25346）](https://arxiv.org/abs/2607.25346) | 论文 | 2026-07 | "The Case Against Generation for Retrieval"；LLM 作判别式编码器 |
| [GR2（arXiv 2602.07774）](https://arxiv.org/abs/2602.07774) | 论文 | 2026-02 | 语义 ID 中训练 + 推理轨迹 SFT + DAPO；比 OneRec-Think Recall@5 +2.4% |
| [合成数据 scaling law（arXiv 2602.07298）](https://arxiv.org/abs/2602.07298) | 论文 | 2026-02（ICML 2026） | 合成课程持续预训练出现幂律；SASRec recall@100 +130% |

## 4. 自然内容推荐与规模

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Scaling Instagram Explore](https://engineering.fb.com/2023/08/09/ml-applications/scaling-instagram-explore-recommendations-system/) | 博客 | 2023-08-09 | 四阶段漏斗、双塔、MTML、价值模型、约每小时增量训练 |
| [Journey to 1000 models](https://engineering.fb.com/2025/05/21/production-engineering/journey-to-1000-models-scaling-instagrams-recommendation-system/) | 博客 | 2025-05-21 | 1,000+ 模型；注册表；上线从数天到数小时 |
| [Unconnected content recommendations](https://ai.meta.com/blog/ai-unconnected-content-recommendations-facebook-instagram/) | 博客 | 2023-06-29 | 数十万亿参数级、分钟级更新；未关联推荐占 Feed 20% 以上 |
| [Meta Q2 2026 讲稿](https://s21.q4cdn.com/399680738/files/doc_financials/2026/q2/META-Q2-2026-Prepared-Remarks.pdf) | 财报 | 2026-07 | Meta Generative Recommender 进入广告召回；GEM + 用户理解模型 Facebook 点击 +8.3%、转化 +15.7%；推荐数据持续预训练大模型呈 scaling law |
| [Meta Q3 2026 讲稿](https://s21.q4cdn.com/399680738/files/content_files/META-Q3-2026-Prepared-Remarks.pdf) | 财报 | 2026-10 | 生成式检索覆盖一半 Reels 浏览、+1% 时长；两倍历史 Reels 模型 +1%；GEM 站外 +1.7%、App +9.6%；Andromeda +1.4%；Muse 单位成本 −80% |

## 5. 研发自动化

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Ranking Engineer Agent（REA）](https://engineering.fb.com/2026/03/17/developer-tools/ranking-engineer-agent-rea-autonomous-ai-system-accelerating-meta-ads-ranking-innovation/) | 博客 | 2026-03-17 | 六个模型平均精度提升为基线 2 倍；3 人完成 8 个模型的提案 |
| [KernelEvolve](https://engineering.fb.com/2026/04/02/developer-tools/kernelevolve-how-metas-ranking-engineer-agent-optimizes-ai-infrastructure/) | 博客 | 2026-04-02 | 智能体优化推荐内核（本案例未展开） |

## 6. 技术发展全景与生成式推荐专章补充来源

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Practical Lessons from Predicting Clicks on Ads at Facebook](https://ai.meta.com/research/publications/practical-lessons-from-predicting-clicks-on-ads-at-facebook/) | 论文 | 2014-08 | GBDT+LR 比单独方法好 3% 以上；7.5 亿日活、100 万广告主；历史行为特征最重要；NE 指标 |
| [Instagram Explore（2019）](https://ai.meta.com/blog/powered-by-ai-instagrams-explore-recommender-system/) | 博客 | 2019-11-25 | IGQL、ig2vec；500→150→50→25 三段排序；每秒 650 亿特征、9,000 万次预测 |
| [QR 组合嵌入（arXiv 1909.02107）](https://arxiv.org/abs/1909.02107) | 论文 | 2019 | 嵌入表压缩 |
| [Facebook 搜索 EBR（arXiv 2006.11632）](https://arxiv.org/abs/2006.11632) | 论文 | 2020 | 统一嵌入双塔检索 |
| [FAISS（arXiv 1702.08734）](https://arxiv.org/abs/1702.08734) | 论文 | 2017 | GPU 向量检索 |
| [DLRM 软硬件协同（arXiv 2104.05158）](https://arxiv.org/abs/2104.05158) | 论文 | 2021 | GPU 集群训练万亿参数级推荐模型 |
| [TorchRec](https://doi.org/10.1145/3523227.3547387) | 论文 | 2022 | 开源推荐训练库 |
| [Meta Lattice（2023 博客）](https://ai.meta.com/blog/ai-ads-performance-efficiency-meta-lattice/) | 博客 | 2023-05 | Lattice 首次公布 |
| [MTIA](https://ai.meta.com/blog/next-generation-meta-training-inference-accelerator-AI-MTIA/) | 博客 | 2024 | 自研推荐推理芯片 |
| [MoL（arXiv 2306.04039）](https://arxiv.org/abs/2306.04039) | 论文 | 2023-06（KDD 2023） | 混合 logits 替代点积；HR 最多 +77.3%；单 GPU 1 亿物品 |
| [HSNN（arXiv 2408.06653）](https://arxiv.org/abs/2408.06653) | 论文 | 2024-08 | 层次索引 + 模块化网络；召回 +10%、NE +1.46%；线上 +2.57%；生产两年以上 |
| [Jagged Flash Attention](https://dl.acm.org/doi/10.1145/3640457.3688040) | 论文 | 2024（RecSys） | 变长序列注意力内核 |
| [Scaling New Frontiers（arXiv 2412.00714）](https://arxiv.org/abs/2412.00714) | 论文 | 2024-12 | HSTU 类模型 scaling 分析 |
| [HSTU 论文表 6、表 7](https://arxiv.org/abs/2402.17152) | 论文 | 2024 | 召回新增源 E/C-Task +6.2%/+5.0%，替换源 +5.1%/+1.9%；排序 +12.4%/+4.4%；DLRM 约 2,000 亿参数饱和；M-FALCON 微批 + KV cache |
| [LLM 语义候选生成（arXiv 2605.21969）](https://arxiv.org/abs/2605.21969) | 论文 | 2026-05 | LLM 抽取广告属性建图扩展候选；顶线 +0.45%；A/A' 差异 −8.62% |
| [Token parametrization（arXiv 2607.10016）](https://arxiv.org/abs/2607.10016) | 论文 | 2026-07 | GenRecs 博客引用，未展开【待核实】 |
