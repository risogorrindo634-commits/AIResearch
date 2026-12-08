# Pinterest 推荐系统案例：来源清单

检索日期 2026-12-08。全部为 Pinterest 一手来源（论文、工程博客、财报讲稿），外加一篇 NVIDIA 官方博客；第三方转述未作为数字证据使用，只在"读取方式"一栏说明。"要点"一列只记录本案例引用的数字，方便追溯。

**读取说明**：Pinterest 工程博客托管在 Medium，本轮检索环境无法直接打开 Medium 正文。2026-11 之后的博客通过 Medium RSS 读到全文；更早的博客只读到 Enggist、daily.dev、ZenML 等聚合站的摘要，表中标注为"摘要"，数字以原文为准。【待核实】表示来源内部或来源之间存在矛盾，或正文未读到。

## 1. 用户表示与行为序列

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [PinnerFormer（arXiv 2205.04507）](https://arxiv.org/abs/2205.04507) | 论文（KDD 2022） | 2022-05；2021 秋上线 | 最近 256 次互动；dense all-action loss，28 天窗口（Recall@10 0.229 vs 14 天 0.223）；日批只算活跃用户；实时→每会话一次损失 8.3%（SASRec 13.9%）；Homefeed 转存 +7.5%、DAU +0.4%；广告 CTR +7.1%/+7.3%/+10.0% |
| [PinnerSage（arXiv 2007.03634）](https://arxiv.org/abs/2007.03634) | 论文（KDD 2020） | 2020-07 | 90 天行为 Ward 聚类；3–5 到 75–100 个簇；λ=0.01；每次抽 3 个中心 Pin；日批 + 实时 20 条；Homefeed 互动量 +4%、购物 +20% |
| [TransAct（arXiv 2306.00248）](https://arxiv.org/abs/2306.00248) | 论文（KDD 2023） | 2023-06 | 最近 100 条；early fusion；2 层 1 头；随机时间窗掩码 0–24 小时；计算 ×65，GPU 后成本持平、8ms；Homefeed 转存 +11%、隐藏 −10%、时长 +2%；每周重训两次 |
| [TransAct V2（arXiv 2506.02267）](https://arxiv.org/abs/2506.02267) | 论文（RecSys 2026） | 2025-06 | 终身序列约 10⁴（两年，90 分位）；int8；按候选 top-K 近邻，总长 192；2 层 64 维；NAL 权重 0.01；SKUT 6.6 倍；离线 HIT@3 转存 +13.31%；线上转存 +6.35%、隐藏 −12.80%、时长 +1.41% |
| [PinFM（arXiv 2507.12704）](https://arxiv.org/abs/2507.12704) | 论文（DOI 前缀推断为 RecSys 2025） | 2025-07（v3 2025-08） | 200 亿+ 参数（主要是 ID 表）；两年、≤1.6 万条；三种预训练损失；1/10 学习率微调；DCAT 服务吞吐 +600%；int4 表 31.25%；双向注意力 −1.4%；新物品互动 +20%【论文线上表格本轮未读到】 |
| [多嵌入召回（arXiv 2506.23060）](https://arxiv.org/abs/2506.23060) | 论文（KDD 2025） | 2025-06 | 可微聚类 + 条件召回；候选重叠 3.2%；Homefeed 转存 +1.09%、全站转存 +0.48%；p90 150→205ms |
| [Scaling Recommendation Systems with Request-Level Deduplication](https://medium.com/pinterest-engineering/scaling-recommendation-systems-with-request-level-deduplication-93bd514142d9) | 博客（摘要） | 2026-04-13 | 参数约 ×100；Iceberg 按请求排序压缩 10–50 倍；1.6 万 token 序列每请求算一次；SyncBatchNorm |
| [Making User-Sequence Data More Cost-Efficient, Faster, and Easier to Use](https://medium.com/pinterest-engineering/making-user-sequence-data-more-cost-efficient-faster-and-easier-to-use-2a56a928cae1) | 博客（摘要） | 2026-05-21 | 实时与批量序列统一定义 |
| [Pinner Progression](https://medium.com/pinterest-engineering/pinner-progression-better-use-case-representation-driving-weekly-active-user-growth-at-pinterest-bd2131ab238a) | 博客（摘要） | 2026-07-27 | 最近 500 次互动在 OmniSage 空间做全链接层次聚类；UIC 贯穿召回、L1、精排、SSD；未给百分比 |
| [Safe and Efficient Multi-Epoch Embedding Training](https://medium.com/pinterest-engineering/safe-and-efficient-multi-epoch-embedding-training-103bec2abc83) | 博客（RSS 全文） | 2026-11-06 | 第二轮离线转存掉近 6%；冻结三轮 +1.25%；嵌入查找占训练 15%+；线上转存 +1.09% |
| [From Activity to Intent: Generating User Journeys with LLMs](https://medium.com/pinterest-engineering/from-activity-to-intent-generating-user-journeys-with-llms-9652b9417626) | 博客（摘要） | 2026-10-09 | 蒸馏 4B LLM 替代多阶段聚类；邮件点击率 +88% |

## 2. 召回与生成式

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Pixie（arXiv 1711.07601）](https://arxiv.org/abs/1711.07601) | 论文（WWW 2018） | 2017-11 | 30 亿节点、170 亿边；单机 1,200 请求/秒、60ms；互动最高 +50%；剪枝 +58%；支撑 80% 以上互动 |
| [Establishing a Large Scale Learned Retrieval System at Pinterest](https://medium.com/pinterest-engineering/establishing-a-large-scale-learned-retrieval-system-at-pinterest-eb0eaf7b92c5) | 博客（摘要，ZenML） | 2024 | 双塔替换启发式召回；20 多个候选生成器；用户塔版本元数据同步，保留 N 个版本 |
| [PinRec（arXiv 2504.10507）](https://arxiv.org/abs/2504.10507) | 论文（KDD 2026） | 2025-04（v7 2026-06） | 12 层 768 维约 1 亿参数；稠密嵌入不用语义 ID；Recall@10 表（TIGER 最差；相关 Pin 上 HSTU 0.539 > PinRec-OC 0.537【与"全面优于"表述不一致】）；16 步召回 +8.8%/+71.4%/+11.1%；p50 40ms；Homefeed 网格点击 +4.01%；搜索转存 +3.88%；广告 CPA −1.83%、CPC −1.41%；10 亿参数只 +2.2% |
| [UniPinRec（arXiv 2606.00422）](https://arxiv.org/abs/2606.00422) | 论文（RecSys 2026） | 2026-05-29 | 掩码动作建模（20% 最优）；Hit@3 0.10096 vs TransAct V2 + DCNv2 0.0880（+14.7%，引言写 14.8%【待核实】）；KV 复用 3.00 倍、FP8 3.92 倍；Board More Ideas 转存 +0.95%；推送打开 +0.91%；WAU +0.09%；不替代 L2 |
| [MESH（arXiv 2607.12392）](https://arxiv.org/abs/2607.12392) | 论文（RecSys 2026，只读摘要） | 2026-07 | 新内容 scaling 指数 14 倍；新内容转存 +5.5%；漏斗效率 +55%；留存 +0.46%；吞吐 2.87 倍 |
| [Scaling Conditional Learned Retrieval for Pinterest Home Feed](https://medium.com/pinterest-engineering/scaling-conditional-learned-retrieval-for-pinterest-home-feed-ecfba7e5a426) | 博客（摘要） | 2026-08-26 | 一个 Transformer 按条件生成多个用户嵌入，GPU 批处理 |
| [Evolving Pinterest's Embedding Retrieval Platform](https://medium.com/pinterest-engineering/evolving-pinterests-embedding-retrieval-platform-aede4e831e01) | 博客（摘要） | 2026-09-11 | 量化、SPANN（SSD 索引）、多嵌入检索 |
| [PinGER（arXiv 2610.33435）](https://arxiv.org/abs/2610.33435) | 论文 | 2026-10 | 语义 ID 生成式召回，强调 token 效率【只确认标题，正文因抓取限流未读到】 |

## 3. 排序、多目标与长期价值

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Pinterest Boosts Home Feed Engagement 16% With Switch to GPU Acceleration](https://blogs.nvidia.com/blog/pinterest-gpu-acceleration-recommenders/) | NVIDIA 博客 | 2022-08-04 | 模型约 ×100；CPU 服务成本和延迟会 ×100；GPU 后推理效率 100 倍；互动最高 +16% |
| [Evolution of Multi-Objective Optimization at Pinterest Home feed](https://medium.com/pinterest-engineering/evolution-of-multi-objective-optimization-at-pinterest-home-feed-06657e33cd10) | 博客（摘要） | 2026-04-07 | DPP → SSD；统一软间隔；迁到 PyTorch 服务集群；摘要未给数字 |
| [Long-term User Engagement Optimization through Model-agnostic Downstream Rewards Learning（arXiv 2607.14192）](https://arxiv.org/abs/2607.14192) | 论文（RecSys 2026，只读摘要） | 2026-07 | 筛选早期可见、预测留存的行为作奖励；部署于 Homefeed、相关 Pin、搜索、通知；摘要无数字 |
| [PinEqualizer（arXiv 2607.22518）](https://arxiv.org/abs/2607.22518) | 论文（KDD 2026） | 2026-07；2024 起部署 | 三场景约占 92% 内容曝光；新内容保留组成功会话北美 +24%、国际 +49%；毕业语料 +41%；成功创作者 +99%；组件级 A/B（排序结构 +8.63% 等）；引言称新内容曝光 +350%（无配套表） |

## 4. 内容、图与统一表示

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Visual Search at Pinterest（arXiv 1505.07647）](https://arxiv.org/abs/1505.07647) | 论文（KDD 2015） | 2015 | 视觉嵌入起点（本案例未引用数字） |
| [Related Pins at Pinterest（arXiv 1702.07969）](https://arxiv.org/abs/1702.07969) | 论文（WWW 2017） | 2017 | 相关 Pin 演进（本案例未引用数字） |
| [Learning a Unified Embedding for Visual Search at Pinterest（arXiv 1908.01707）](https://arxiv.org/abs/1908.01707) | 论文（KDD 2019） | 2019 | UVE（本案例未引用数字） |
| [PinSage（arXiv 1806.01973）](https://arxiv.org/abs/1806.01973) | 论文（KDD 2018） | 2018-06 | 30 亿节点、180 亿边、75 亿样本；重要性池化 +46%；难负例 +12%；用户研究约 60%；转存率 +10%~+30%；378 节点 Hadoop 24 小时内推理 |
| [OmniSearchSage（arXiv 2404.16260）](https://arxiv.org/abs/2404.16260) | 论文 | 2024-04 | 相关性 +8%、互动 +7%、广告 CTR +5%（均为"以上"）；30 万 QPS |
| [OmniSage（arXiv 2504.17811）](https://arxiv.org/abs/2504.17811) | 论文（KDD 2025） | 2025-04 | 图 + 内容 + 序列三种对比损失；五个应用全站转存约 +2.5%【财报口径 +450 基点，不一致】 |
| [PinCLIP（arXiv 2603.03544）](https://arxiv.org/abs/2603.03544) | 论文 | 2026-03 | 1.3 亿/9.2 亿图像塔；256 维 Matryoshka；8.9 亿 Pin、24 亿邻居对；新内容转存 +5.02%/+14.15%/+15.35%；广告 CTR +5.02%、新广告点击 +8.67% |

## 5. 广告

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Decoupled Entity Representation Learning for Pinterest Ads Ranking（arXiv 2509.04337）](https://arxiv.org/abs/2509.04337) | 论文 | 2025-09 | DERM；滑动平均 0.8；CTR +1.38%、CPA −1.61%（数字来自 Pith 评审转述，评审指出离线可能泄漏【待核实】） |
| [Multi-Faceted Large Embedding Tables for Pinterest Ads Ranking（arXiv 2508.05700）](https://arxiv.org/abs/2508.05700) | 论文 | 2025-08 | 约 4.5 亿行；冻结 −0.01%；3 个月 +0.04%、6 个月 +0.00%；int4 体积降 60%；平台 CTR +2.60%、CPC −1.34% |
| [Entity Representation Learning Through Onsite-Offsite Graph for Pinterest Ads（arXiv 2508.02609）](https://arxiv.org/abs/2508.02609) | 论文（RecSys 2026） | 2025-08 | TransRA；CTR +2.69%、CPC −1.34% |
| [ML-DCN（arXiv 2602.09194）](https://arxiv.org/abs/2602.09194) | 论文（只读摘要） | 2026-02 | 实例条件掩码 + 低秩交叉；线上 CTR 显著提升、成本中性；摘要无具体数字 |
| [Ads Candidate Generation using Behavioral Sequence Modeling](https://enggist.vercel.app/post/4fde3ca7-d170-4842-b19e-80151e367ecc) | 博客（摘要） | 2026-01-28 | 双向 Transformer 站外序列双塔；10 亿+ 物品；用户嵌入每日批量 |
| [Beyond Two Towers / GPU-Serving Two-Tower Models for Lightweight Ads Engagement Prediction](https://enggist.vercel.app/post/bb2134fd-49d0-4c2f-bdfa-75378eabed87) | 博客（摘要） | 2026-02 | 轻量排序迁 GPU，MMoE-DCN；GPU 推理延迟 4,000ms → 20ms |
| [Unifying Ads Engagement Modeling Across Pinterest Surfaces](https://enggist.vercel.app/post/d55fa8c2-8f94-482f-8035-6cd5a9695229) | 博客（摘要） | 2026-03-03 | Homefeed 与搜索广告模型合并；分场景塔与校准；DCNv2 投影层；按请求广播用户嵌入 |
| [From Clicks to Conversions: Shopping Conversion Candidate Generation](https://enggist.vercel.app/post/05956cea-70dd-4200-a899-c17ccbe02693) | 博客（摘要） | 2026-04-27 | DCNv2 + MLP 多任务双塔 |
| [Enhancing Ad Relevance: Integrating Real-Time Context into Sequential Recommender Models](https://enggist.vercel.app/post/72ad4b65-1359-484e-a516-139437dfa60f) | 博客（摘要） | 2026-05-08 | 上下文序列双塔；Recall@K 3–10 倍；ROAS +0.7% |

## 6. 系统与基础设施

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Achieving Near-Linear Training Scalability for Pinterest's Foundation Models](https://medium.com/pinterest-engineering/achieving-near-linear-training-scalability-for-pinterests-foundation-models-14d4f59fe6f6) | 博客（摘要） | 2026-06-25 | EFA + FP8 嵌入通信；多节点效率约 94% |
| [Building Pinterest's VLM Serving Stack on NVIDIA Dynamo](https://medium.com/pinterest-engineering/building-pinterests-vlm-serving-stack-on-nvidia-dynamo-0dce6e93d0f3) | 博客（摘要） | 2026-09-10 | Blackwell 上分离式服务、KV 感知路由（本案例未引用数字） |

## 7. 财报（电话会讲稿）

| 来源 | 日期 | 要点 |
|---|---|---|
| [Q3 2025 讲稿](https://s204.q4cdn.com/369458543/files/doc_earnings/2025/q3/transcript/Q3-2025-Transcript.pdf) | 2025-11 | 月活 6.00 亿；画板 150 亿；自研多模态搜索模型比现成模型"有效 30%"；Assistant 小范围测试 |
| [Q4 2025 讲稿](https://s204.q4cdn.com/369458543/files/doc_financials/2025/q4/PINS-Q4-2025-Transcript.pdf) | 2026-02-12 | OmniSage 全站转存 +450 基点；PinFM 全平台转存 +240 基点；购物推荐相关性比闭源高 30 个百分点；每月约 800 亿次搜索；月活 6.19 亿 |
| [Q1 2026 讲稿](https://s204.q4cdn.com/369458543/files/doc_earnings/2026/q1/transcript/Q1-2026-Transcript.pdf) | 2026-05 | PinRec 全站单一模型，搜索满足率 +180 基点、广告 CPA/CPC −180 基点；搜索排序上下文 30 倍、1.6 万次行为两年，满足率 +70 基点、转存 +390 基点；Taste Graph 数千亿互动；购物 ROAS 模型最高 +11%；月活 6.31 亿 |
| [Q2 2026 讲稿](https://s204.q4cdn.com/369458543/files/doc_earnings/2026/q2/transcript/Q2-2026-Transcript.pdf) | 2026-07/08 | "两年多以前已完成向 GPU 服务的全面迁移"；开源模型成本不到闭源 8%；多模态模型比闭源高 34 个百分点；月活 6.40 亿 |
| [Q3 2026 讲稿（Motley Fool 转录）](https://www.fool.com/earnings/call-transcripts/2026/11/02/pinterest-pins-q3-2026-earnings-call-transcript/) | 2026-11-02 | 月活 6.61 亿（+10%）；约 70% 搜索旅程始于主动推荐；Assistant 美国全面开放，约 80% 为商业意图；开源模型成本不到闭源 8% |

## 8. 本仓库内的相关材料

- [电信用户行为预测专题](../../applications/telecom-user-behavior-prediction.md) 及其 [研究笔记](../../applications/telecom-research-notes/)（已收录 PinnerFormer、TransAct V2、PinRec 的部分数字）
- [Meta 推荐系统案例](../meta/README.md)
