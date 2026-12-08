# Netflix 推荐系统案例：来源清单

检索日期 2026-12-08。以 Netflix 一手来源为主（论文、技术博客、演讲讲稿、股东信与电话会讲稿），辅以少量第三方报道（产品发布、流失率数据），第三方来源只用于 Netflix 未自行披露的事实，并在正文标注〔第三方〕。"要点"一列只记录本案例引用的数字，方便追溯。

**读取说明**：Netflix 技术博客托管在 Medium（netflixtechblog.com），本轮检索环境无法直接打开。**2024 年以后的博客全文通过 noise.getoto.net 的 RSS 全文镜像读取**（表中"读取"列给出镜像链接，原文链接以镜像页标注的为准）；2015 年博客通过 gwern.net 存档读取；2025 年 FM 演讲只读到 ZenML 的摘要。镜像不含图表中的数值，图表数字未纳入本案例。【待核实】表示正文未读到、来源之间矛盾，或凭公开常识补充。

## 1. 推荐基础模型（FM）与生成式推荐器

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| Foundation Model for Personalized Recommendation（Hsiao、Feng、Lamkhede） | 博客 | 2025-03 | 3 亿+ 会员、数千亿交互；BPE 式事件合并；请求时 / 动作后特征分离；多 token 预测；加权损失；辅助目标（类型、语言）；稀疏注意力 + 滑动窗口，推理几百条事件；ID + 元数据混合嵌入（按年龄注意力加权）；scaling law 趋势图（无数值）；嵌入 / 微调两种用法；正交低秩变换稳定嵌入 | [镜像](https://noise.getoto.net/2025/03/29/foundation-model-for-personalized-recommendation/) |
| Foundation Model for Unified Personalization at Scale（演讲） | 演讲·摘要 | 2025 | 约 2.5 年从百万扩到十亿参数；因延迟停止扩容而非收益递减；多 token 预测（DeepSeek 式）；分层监督与自蒸馏；下游变为"薄层"；语义 ID、生成式检索、软提示列为未来方向 | [ZenML 摘要](https://www.zenml.io/llmops-database/foundation-model-for-unified-personalization-at-scale) |
| FM-Intent: Predicting User Session Intent with Hierarchical Multi-Task Learning | 博客 | 2025-05 | 四类意图（动作类型、类型、电影/剧集、上线时间）；层次化：先意图后下一作品；对 TransAct 下一作品准确率 +7.4%；K-means++（K=10）聚类意图嵌入 | [镜像](https://noise.getoto.net/2025/05/21/fm-intent-predicting-user-session-intent-with-hierarchical-multi-task-learning/) |
| [Orthogonal Low Rank Embedding Stabilization（arXiv 2508.07574）](https://arxiv.org/abs/2508.07574)（Zielnicki、Hsiao） | 论文 | 2025-08 | QR + 小 SVD 低秩变换 + 正交 Procrustes（只用作品对齐）；用户余弦 2 周 0.013→0.82、4 周 0.014→0.75；作品 0.042→0.82、0.095→0.82；RBO 0.035→0.62、0.041→0.53；论文未明确说已部署 | arXiv |
| Post-Training Generative Recommenders with Advantage-Weighted Supervised Finetuning | 博客 | 2025-10 | 三个难点（无反事实、奖励噪声、日志策略未知）；HSTU 骨干 1–5 分奖励模型未显著优于均值基线；A-SFT 只用奖励方向、限制偏离；对比 BC、PPO、IPO、DPO、CQL、RS-DPO/IPO、SFT；百万用户、十亿 token；未给百分比 | [镜像](https://noise.getoto.net/2025/10/26/post-training-generative-recommenders-with-advantage-weighted-supervised-finetuning/) |
| [Towards Generalizable and Efficient Large-Scale Generative Recommenders（arXiv 2605.23312）](https://arxiv.org/abs/2605.23312)（Xu、Hsiao、Bhattacharya） | 论文 | 2026-05-22 | 2M–1B 骨干（不含嵌入）；每周期 2 万亿行为 token；d→d/8 投影（4096→512）；语义塔（知识图谱、LLM2Vec、编辑标注）；带上限幂律（任务 A P0=0.311，RMSE 降 48.4%/61.8%/14.9%）；1% 负采样 + 投影 FLOPs 降 35.5 倍（10⁶ 作品）、约 249 倍（10⁷）；MTP 缓存 48h +22.1%/+27.8%/+27.9%，在线 A +19.6%；过期 B 24h −31%、48h −41%；影子 1B 对 2M：+22.5%/+11.3%/+7.4%，冷启动 +28.1%；未点名 FM【待核实：与 FM 的关系】 | arXiv |
| Integrating Netflix's Foundation Model into Personalization Applications | 博客 | 2026-10 | 嵌入 / 子图 / 微调三种方式及取舍；每月预训练、每天微调、每天推理；Embedding Store；子图每请求每用户算一次；近实时嵌入框架；蒸馏小 FM 在研；无量化结果 | [镜像](https://noise.getoto.net/2026/10/14/integrating-netflixs-foundation-model-into-personalization-applications/)；[原文](https://netflixtechblog.com/integrating-netflixs-foundation-model-into-personalization-applications-cf176b5860eb) |

## 2. LLM 与生成式

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| GenRec: Towards LLM-Native Recommendation at Netflix（Li、Rao、Sehgal） | 博客 | 2026-07-30 | 两阶段；1B/10B 骨干；数千亿事件转对话；上下文工程（保留高信号、丢低信号、压缩连刷、摘要旧历史、详述新作品）；奖励加权损失；GRPO 暂缓；vLLM prefill-only；Phase 1 比现成 LLM +10%–20%；Phase 2 +35%–50%（过期两周 +80%）；1/10–1/40 数据匹配或超过生产；上下文压到 1/3；10% 流量 4 周 A/B 短期长期指标显著 | [镜像](https://noise.getoto.net/2026/07/30/genrec-towards-llm-native-recommendation-at-netflix/) |
| [GenRec: An LLM-Backed Recommendation Ranker at Netflix（arXiv 2608.10257）](https://arxiv.org/abs/2608.10257)（Li、Sehgal、Rao、Houthooft、Zhu、Rastogi） | 论文 | 2026-08-10（v2 08-21） | 损失 α·排序 + β·语言 + γ·其他；约 5,000→1,700 token；约 40 倍少数据离线 MRR +1.6%；线上核心指标 +0.006%（显著）；Phase 2 数据 1×–20× 单调；生产骨干规模、硬件与延迟未公开 | [HTML v2](https://arxiv.org/html/2608.10257v2) |
| [GenPage: Towards End-to-End Generative Homepage Construction at Netflix（arXiv 2606.31031）](https://arxiv.org/abs/2606.31031)（Wang、Pan、Che、Baltrunas） | 论文 | 2026（InfoQ 07-19 报道） | 约 2 亿参数；一行 / 一作品一个 token（GPT-5 16 token vs 4 token）；预训练损失 0.321 vs 0.333，行 AUC 0.884 vs 0.879，作品 AUC 0.920 vs 0.910；120M→900M 损失 −1.3%，丰富上下文 −6.9%；WBC 上线、Dr. GRPO 未上线；14 天 A/B 核心互动 +0.24%（CI [0.17%, 0.30%]）；延迟 −20% | [PDF](https://arxiv.org/pdf/2606.31031) |
| [Netflix LLM homepage generation（InfoQ）](https://infoq.com/news/2026/07/netflix-llm-homepage-generation) | 第三方 | 2026-07-19 | GenPage 报道；"两者差距惊人"引语 | 直接读取 |
| Engineering AI Discover | 博客 | 2026-11-17 | TV 主题式探索；控制器 / 规划器 / 执行器；计划校验；能力包装现有搜索和排序；MemberLLM 口味摘要；Memory Hub；异步生成；LLM 评委与回放评估；无量化结果 | [镜像](https://noise.getoto.net/2026/11/17/engineering-ai-discover/) |
| MediaFM: The Multimodal AI Foundation for Media Understanding at Netflix | 博客 | 2026-02-23 | 三模态（SeqCLIP、wav2vec2、text-embedding-3-large）2304 维；最多 512 镜头；掩码镜头建模 20%；Muon；数千万镜头 | [镜像](https://noise.getoto.net/2026/02/23/mediafm-the-multimodal-ai-foundation-for-media-understanding-at-netflix/) |
| MAPS: Netflix's Multimodal Asset Personalization at Scale | 博客 | 2026-08-28 | 五版面合并 + 768 维 CLIP（V3）；V1、V2 线上不显著；V3 短横版离线 IPS +5.691%，线上显著；ρ 长期奖励加权；TV 改版 holdback 增益更大；预告片 5 周 A/B：MediaFM > SeqCLIP > ID | [镜像](https://noise.getoto.net/2026/08/28/maps-netflixs-multimodal-asset-personalization-at-scale/) |

## 3. 目标函数、长期满意度与因果测量

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| Recommending for Long-Term Member Satisfaction at Netflix（Pan、Tang、Wang、Basilico） | 博客 | 2024-08-29 | 上下文 Bandit；留存四个问题（噪声、只对临近退订者敏感、难归因、慢）；代理奖励与奖励工程；延迟反馈预测；离线在线不一致；开放问题 | [镜像](https://noise.getoto.net/2024/08/29/recommending-for-long-term-member-satisfaction-at-netflix/)；[原文](https://netflixtechblog.com/recommending-for-long-term-member-satisfaction-at-netflix-ac15cada49ef) |
| Reward Innovation for Long-Term Member Satisfaction（RecSys 2023，Tang、Pan、Wang、Basilico） | 论文 | 2023 | 代理奖励方法的正式发表版本，第 396–399 页【待核实：正文未读到】 | [Crossref](https://api.crossref.org/works/10.1145%2F3604915.3608873) |
| [From Hypothesis to Member Satisfaction（KDD 2024 WAMLM 摘要）](https://wamlm-kdd.github.io/wamlm/papers/wamlm_kdd24_abstract_swanand_joshi.pdf) | 演讲摘要 | 2024 | 观察性因果推断与 A/B 元分析评估假设 | 直接读取 |
| [The Value of Personalized Recommendations: Evidence from Netflix（arXiv 2511.07280）](https://arxiv.org/abs/2511.07280)（Zielnicki、Aridor、Bibaut 等） | 论文（IJIO；EC '26） | 2025-11（v5 2026-06） | 约 200 万美国用户、35 天、约 7,000 部；8 组 × 约 100 万、5 周随机实验验证（相关 0.86、R² 0.73）；随机 −16%、热门 −12%、MF −4%；HHI 热门 +42.5%、MF +37.5%；曝光约翻三倍消费；选择 51.3%、曝光 6.8%、精准 41.9%；无留存数字 | [HTML v5](https://arxiv.org/html/2511.07280v5)；[博客镜像](https://noise.getoto.net/2026/10/14/measuring-the-impact-of-personalized-recommendations/) |
| [Recommendation Quality and the Concentration of Consumption（arXiv 2608.21274）](https://arxiv.org/abs/2608.21274)（Aridor、Chou、Kallus、Scheid、Tran、Zielnicki） | 论文 | 2026-11-19 | 856 万会员、60 天累积 holdback；观看时长 +0.37%、播放 +0.62%、不同作品 +1.2%、有播放天数 +0.21%；推荐 HHI −5.7%、播放 HHI −1.2%；收益流向中腰部；无留存 | [PDF](https://arxiv.org/pdf/2608.21274) |
| [Beyond Raw Engagement: A Counterfactual Observability Framework（arXiv 2609.22747）](https://arxiv.org/abs/2609.22747)（Guo、Lee、Tong、Chen） | 论文（RecSys CONSEQUENCES '26） | 2026 | Leave-One-Out SNIPS；增量 = 不可替代性 × 普遍性；11 个 A/B R² 0.8212；标签错配案例 | [PDF](https://arxiv.org/pdf/2609.22747) |

## 4. 首页、素材、搜索与多任务

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [The Netflix Recommender System: Algorithms, Business Value, and Innovation（ACM TMIS）](https://dl.acm.org/doi/10.1145/2843948)（Gomez-Uribe、Hunt） | 论文 | 2015 | 6,500 万会员、每天 1 亿小时；推荐约 80%、搜索 20%；首页 2/3；60–90 秒；40 行 × 75；数万候选行；每年省 10 亿美元+；ECS 约 4 倍；留存 0.1 个百分点有意义；每组约 200 万；2–6 个月；离线指标预测力弱 | [PDF（gwern 存档）](https://gwern.net/doc/reinforcement-learning/exploration/2015-gomezuribe.pdf) |
| Learning a Personalized Homepage（Alvino、Basilico） | 博客 | 2015-04-09 | 贪心 / 分阶段前瞻 / 整页；二维布局相关性与多样性；Recall@m×n | [gwern 存档](https://gwern.net/doc/www/netflixtechblog.com/2f5717e8bbdc98d2caf5c7a972359fbb7e7c0b28.html) |
| [Artwork Personalization @ Netflix（QCon SF 2018 讲稿）](https://qconsf.com/sf2018/system/files/presentation-slides/2018-11_-_qcon_artwork_personalization_talk.pdf) | 演讲 | 2018-11 | 上下文 Bandit；取用率；ε-greedy 健全性检查、LinUCB、Thompson Sampling；Replay + DR；1.3 亿+ 会员；冷门作品受益最大；EVCache 预计算；2,000 万+ 请求/秒 | 直接读取 |
| Lessons Learnt From Consolidating ML Models in a Large Scale Recommendation System | 博客 | 2022 前后【待核实：日期】 | 通知、相关作品、搜索、类别探索合并；统一上下文 + task_type；无量化结果 | [原文](https://netflixtechblog.medium.com/lessons-learnt-from-consolidating-ml-models-in-a-large-scale-recommendation-system-870c5ea5eb4a)（经缓存读取） |
| [UniCoRn: Joint Modeling of Search and Recommendations（arXiv 2408.10394）](https://arxiv.org/abs/2408.10394)（Bhattacharya、Ostuni、Lamkhede） | 论文（RecSys 2024） | 2024-08 | 上下文：用户、查询、国家、源实体、任务；缺失查询用实体名填充；个性化离线搜索 +7%、推荐 +10% | [HTML](https://arxiv.org/html/2408.10394v1) |
| Behind the Streams: Real-Time Recommendations for Live Events Part 3 | 博客 | 2025-10-21 | 预取 + 低基数广播；Pushy + Kafka + KV；1 亿+ 设备 1 分钟内 | [镜像](https://noise.getoto.net/2025/10/21/behind-the-streams-real-time-recommendations-for-live-events-part-3/) |
| [Netflix overhauls its TV app（Engadget）](https://www.engadget.com/entertainment/streaming/netflix-overhauls-its-tv-app-with-a-fresh-ui-and-responsive-recommendations-121511958.html) | 第三方 | 2025-05-07 | 新 TV UI；响应式推荐；OpenAI 生成式搜索测试（澳新）；竖版视频测试；CTO 引语 | 直接读取 |
| [Netflix launches vertical video feed（StartupFeed）](https://startupfeed.in/netflix-launches-vertical-video-feed-mobile-app/) | 第三方 | 2026-04-27 | 移动端竖版发现流；初期来自"为你精选"；GenAI 增强 | 直接读取 |

## 5. 实验方法、深度学习与 Netflix Prize

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Amatriain：Mining Large Streams of User Data for Personalized Recommendations（KDD 2013 BigMine）](https://chbrown.github.io/kdd-2013-usb/workshops/BIGMINE/doc/a0-amatriain.pdf) | 论文 | 2013 | 进步奖 8.43%、107 个算法、2,000+ 小时；MF 0.8914、RBM 0.8990、混合 0.88；投产；1 亿 → 50 亿+ 评分；最终集成未采用 | 直接读取 |
| [Statistical Significance of the Netflix Challenge（arXiv 1207.5649）](https://arxiv.org/abs/1207.5649) | 论文 | 2012 | Netflix Prize 背景与数据集【待核实：数据集规模数字据公开常识】 | 未细读 |
| [Netflix Cancels Contest over Privacy Concerns（EPIC）](https://archive.epic.org/2010/03/netflix-cancels-contest-over-p.html) | 第三方 | 2010-03 | 第二届取消；隐私诉讼与 FTC | 搜索结果 |
| [Goodbye Stars, Hello Thumbs（Netflix 官方新闻）](https://about.netflix.com/en/news/goodbye-stars-hello-thumbs) | 官方 | 2017-03 | 点赞替代五星；"+200% 评分"【待核实：本轮未打开原文】 | 搜索结果 |
| [Deep Learning for Recommender Systems: A Netflix Case Study（AI Magazine 42(3)）](https://ojs.aaai.org/index.php/aimagazine/article/view/18140)（Steck 等） | 论文 | 2021 | 异构特征才让深度学习有效；离线在线不一致【待核实：正文因反爬未打开】 | 未读到正文 |
| [Greedy Optimized Multileaving for Personalization（arXiv 1907.08346）](https://arxiv.org/abs/1907.08346) | 论文（RecSys 2019） | 2019 | 多路交错 | 搜索结果 |
| Innovating Faster on Personalization Algorithms at Netflix Using Interleaving | 博客 | 2017-11 | 交错实验所需样本量远小于 A/B【待核实：倍数】 | 未读到 |
| Calibrated Recommendations（Steck，RecSys 2018） | 论文 | 2018 | 类型比例校准、KL 散度、贪心重排【待核实：据公开常识】 | 未重新打开 |

## 6. 财报与业务数据

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Q4 2025 股东信](https://s22.q4cdn.com/959853165/files/doc_financials/2025/q4/FINAL-Q4-25-Shareholder-Letter.pdf) | 财报 | 2026-01-20 | 3.25 亿+ 付费会员；2025 年收入 452 亿美元（+16%）；H2 观看 960 亿小时（+2%）；广告收入 15 亿美元+；2026 年计划"响应心情的实时个性化推荐"、竖版视频 |
| [Q1 2026 股东信](https://s22.q4cdn.com/959853165/files/doc_financials/2026/q1/FINAL-Q1-26-Shareholder-Letter.pdf) | 财报 | 2026-04-16 | 用 GenAI 做更深的内容理解以"在对的时刻推荐对的作品"；测试对话式发现；4 月底上线带竖版视频发现流的移动端；主要质量互动指标创新高；广告计划占广告国家新注册 60%+ |
| [Q2 2026 股东信](https://s22.q4cdn.com/959853165/files/doc_financials/2026/q2/FINAL-Q2-26-Shareholder-Letter.pdf) | 财报 | 2026-07 | H1 观看 970 亿小时+（+2%）；用 LLM 改进发现与偏好理解；语音搜索与 AI 自然语言搜索 |
| [Q2 2026 电话会讲稿](https://s22.q4cdn.com/959853165/files/doc_financials/2026/q2/Netflix-Inc-_Earnings-Call_2026-07-16T00_00_00_English-1.pdf) | 财报 | 2026-07-16 | "一流的发现与个性化"；留存"行业领先"；竖版片段进展令人鼓舞；GenAI 用于约 300 部作品制作 |
| [Q3 2026 股东信](https://s22.q4cdn.com/959853165/files/doc_financials/2026/q3/FINAL-Q3-26-Shareholder-Letter.pdf) | 财报 | 2026-10 | Q3 收入 129 亿美元；全年约 511 亿美元；流失同比改善、好于预测；广告收入预期下调至约 27 亿美元 |
| [Netflix Subscriber Churn Rate Remains at 2% Monthly（Qwixter，转述 Antenna）](https://www.qwixter.com/2026/06/26/netflix-subscriber-churn-rate-remains-at-2-monthly/) | 第三方 | 2026-06-26 | 5 月 Netflix 2%，连续 12 个月；Disney+ 3%、Hulu 4%、Paramount+/Apple TV/HBO Max 5%、Peacock 7%、Starz 8%；行业加权平均 4% |
