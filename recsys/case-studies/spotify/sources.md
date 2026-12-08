# Spotify 推荐系统案例：来源清单

检索日期 2026-12-08。以 Spotify 一手来源为主（论文、Spotify Research 博客、Spotify Engineering 博客、财报与投资者日讲稿、新闻稿），辅以少量第三方报道（产品发布、早期历史），第三方来源只用于 Spotify 未自行披露或本轮无法直接读取的事实，并在正文标注〔第三方〕。"要点"一列只记录本案例引用的数字，方便追溯。

**读取说明**：本轮检索环境不能直接下载网页，所有来源通过检索工具读取摘要或正文片段；部分 arXiv 论文只读到摘要页（标"摘要页"），数字以论文正文为准。【待核实】表示正文未读到、来源之间矛盾，或凭公开常识补充。

## 1. 生成式推荐与语义 ID

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Deploying Semantic ID-based Generative Retrieval for Large-Scale Podcast Discovery at Spotify（GLIDE，arXiv 2603.17540）](https://arxiv.org/abs/2603.17540)（D'Amico、De Nadai、Bennett 等约 30 人） | 论文 | 2026-03-18（KDD 2026） | 习惯性 = 28 天内 >10 分钟；BGE-M3 微调编码器；残差 K-means 4×256，1,024 个新 token；R-KMeans vs RQ-VAE HR@30 +9.52%、vs R-LFQ +4.76%，同桶余弦 0.856/0.713/0.657；Llama 3.2 1B；软 token（两层 MLP）；落地后 Recall@5 +8.34%；陌生模式 +11.8%、熟悉 +4.9%；束宽 30，贪心 −27.07%，前 2 token −12.53%；吞吐 ×8，束宽 14→30；离线 Recall@30 +29.9%、NDCG@30 +31.2%（陌生 +29.5% / +35.4%）；21 天 A/B 每组约 2,000 万曝光：非习惯 +5.4%、新节目 +14.3%，占实验组约 34% 推荐 | [HTML v1](https://arxiv.org/html/2603.17540v1) |
| [A Unified Language Model for Large Scale Search, Recommendation, and Reasoning（NEO，arXiv 2603.17533）](https://arxiv.org/abs/2603.17533)（De Nadai、D'Amico、Lefarov 等，末位 Chandar） | 论文 | 2026-03-18（KDD 2026） | Qwen3-0.6B 主骨干、Llama 3.2 1B 验证；Qwen3 8B 文本嵌入 + LLM 摘要增强；艺人用音频；残差 K-means 4 码本，单集 / 节目 / 有声书 256、艺人 1,024，按类型分词表；三阶段；32B LLM 蒸馏画像与解释；1,000 万+ 物品、约 1,500 万用户、对齐约 500 万样本、指令约 1,000 万、测试约 10 万；基线 GNN + 双塔、稠密检索；HR@10 消融：原子 ID −59.7%、LSH −51.2%、原始元数据 −2.9%、协同型语义 ID −25.6%；无线上结果 | [HTML v1](https://arxiv.org/html/2603.17533v1) |
| [From Models to Products: LLMs for Recommendation at Spotify Scale](https://research.atspotify.com/2026/8/from-models-to-products-llms-for-recommendation-at-spotify-scale)（D'Amico、De Nadai、Lalmas、Bennett、Ravichandran） | 博客 | 2026-08-03 | 落地问题；语义 ID 前作 2025-11；NEO 三阶段与语言可操控；GLIDE 非习惯收听、软 token、束搜索；LLM 评委兴趣一致性 0.44→0.91；A/B +5.4%、+14.3% | 直接读取 |
| [Advancing Generative Recommendation Inference: our collaboration with NVIDIA on TensorRT LLM](https://engineering.atspotify.com/2026/10/advancing-generative-recommendation-inference-our-collaboration-with-nvidia-on-tensorrt-llm) | 博客 | 2026-10-16 | LLM 播客推荐 2026-01 上线，首发 vLLM + 低档加速卡；Qwen3 1.7B；束搜索成本最多 −54%、打分最多 −7%；SGLang 多物品打分；三种个性化方式（文本 / 用户语义 ID / 软 token），软 token 最成功；自定义 Qwen3 插件；计划扩展到首页和下一首 | 直接读取 |
| [Text2Tracks: Prompt-based Music Recommendation via Generative Retrieval（arXiv 2503.24193）](https://arxiv.org/abs/2503.24193)（Palumbo、Penha 等） | 论文 | 2025-03-31 | ID 策略是最重要因素；语义 ID 显著优于歌名 ID；超过稀疏、稠密检索基线（摘要未给数值） | 摘要页 |
| [Semantic IDs for Joint Generative Search and Recommendation（arXiv 2508.10478）](https://arxiv.org/abs/2508.10478)（Penha、D'Amico、De Nadai 等） | 论文 | RecSys 2025 | flan-t5-base；MovieLens25M 6.2 万部、每部 20 条生成查询；RQ-KMeans 2×256；Recall@30：搜索型 0.072/0.026、推荐型 0.004/0.062、双任务 0.046/0.049；RQ-VAE 0.002/0.024 | [HTML v1](https://arxiv.org/html/2508.10478v1) |
| [Semantic IDs for Music Recommendation（arXiv 2507.18800）](https://arxiv.org/abs/2507.18800)（Mei 等，SiriusXM 与 Spotify） | 论文 | RecSys 2025 | 残差 VAE 4 码字；参数 −99%（Spotify 跳过数据）/ −75%（Pandora）；Pandora 1,000 万听众 30 天 A/B：参数 −50%、训练成本 −20%、核心指标持平、低活跃完播率显著提升 | [HTML v1](https://arxiv.org/html/2507.18800v1) |
| [Hypothesis-Driven Shelf Generation for Personalised Recommendation](https://research.atspotify.com/2026/9/hypothesis-driven-shelf-generation-for-personalised-recommendation) | 博客 | 2026-09（RecSys 2026） | 规划 / 执行解耦；大模型蒸馏为小模型；生成式检索 0.71 vs 最强基线 0.56；对齐 0.71→1.27、标题兑现 0.66→1.31；随机曝光 30 秒播放率：专辑 +36%、艺人 −8%、歌单 −14%、播客节目 −41%、单集 +2%；服务时不跑 LLM | 直接读取 |

## 2. LLM 产品与可操控推荐

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Bootstrapping Conversational Recommendation Agents at Spotify](https://research.atspotify.com/2026/9/bootstrapping-conversational-recommendation-agents-at-spotify-synthetic-data-generation-and-self-improvement-loops) | 博客 | 2026-09（RecSys 2026） | 五类能力；计划 LLM + UserLLM + 评委；人工验证 98%/93%/94%/97%；超过四轮下降；自我改进 pass@1 +8%；两周、约 1,500 万用户 A/B：收听 +14%、周活 +5%、跳过 −5%，已全量 | 直接读取 |
| [Contexts, Conversations & Connections: Spotify Research at RecSys 2026](https://research.atspotify.com/2026/9/contexts-conversations-and-connections-spotify-research-at-recsys-2026) | 博客 | 2026-09 | 十篇论文清单（智能体作为用户、对话智能体、假设货架、文本化用户口味、LLM 交叉编码器行为特征、因果增量更新、LLM 评委锚定偏差、Cranfield 式评测、序列基准、推理轨迹与效果脱节） | 直接读取 |
| [Spotify Prompted Playlists（Söderström）](https://newsroom.spotify.com/2025-12-10/spotify-prompted-playlists-algorithm-gustav-soderstrom) | 新闻稿 | 2025-12-10 | 新西兰 Premium 2025-12-11 起；读取全部收听历史；按日 / 周刷新；每首歌附理由；"你的想法……能驱动 Spotify 的算法" | 直接读取 |
| [Prompted Playlist expansion](https://newsroom.spotify.com/2026-01-22/prompted-playlists-expansion/) | 新闻稿 | 2026-01-22 | 扩展到更多市场 | 检索结果 |
| [Spotify's Prompted Playlist feature will now work for podcasts too（TechCrunch）](https://techcrunch.com/2026/04/07/spotifys-prompted-playlist-feature-will-now-work-for-podcasts-too/) | 第三方 | 2026-04-07 | 支持播客 | 检索结果 |
| [Spotify Taste Profile US launch（TechCrunch）](https://techcrunch.com/2026/09/23/spotify-is-giving-you-the-keys-to-its-recommendation-algorithm-with-u-s-launch-of-taste-profile/) | 第三方 | 2026-09-23 | 2026-03 SXSW 公布、新西兰测试；美国 Premium 18 岁以上；自然语言编辑；影响 Discover Weekly、Made for You、Wrapped；几小时后首页生效；无采用数字 | 直接读取 |
| [DJ X（Wikipedia）](https://en.wikipedia.org/wiki/DJ_X)；[Meet your AI DJ（新闻稿）](https://newsroom.spotify.com/2023-02-22/spotify-debuts-a-new-ai-dj-right-in-your-pocket/) | 第三方 / 新闻稿 | 2023–2025 | 2022 收购 Sonantic；2023-02-22 美加上线；2023-08 全球；2024-07 西语 Livi，DJ 使用量同比 +200% 以上；2025-05 语音请求（60+ 市场）；2025-10 文字请求 | 直接读取 |
| [Spotify personalized recommendations built with Llama（Meta AI 博客）](https://ai.meta.com/blog/spotify-personalized-recommendations-built-with-llama/) | 第三方 | 2024 | 告知理由后互动可能性约 4 倍；领域微调比原版 Llama 最多 +14% | 直接读取 |
| [Spotify brings music recommendations to ChatGPT（MBW）](https://www.musicbusinessworldwide.com/spotify-brings-music-recommendations-to-chatgpt-via-new-integration) | 第三方 | 2025-10-07 | 2025-10-06 上线；145 国；免费用户用现有歌单，付费用户可按提示生成歌单 | 直接读取 |
| [Personalization in the Era of LLMs（Shivam Verma 演讲摘要）](https://www.sean-weldon.com/blog/2026-05-24-personalization-in-the-era-of-llms-shivam-verma-spotify)；[ZenML 摘要](https://www.zenml.io/llmops-database/personalized-music-recommendation-at-scale-using-llms-and-user-embeddings) | 演讲·摘要 | 2026 | 7.5 亿用户、184 市场、1 亿+ 曲目、约 40 万有声书；每天 10 亿+ 用户基础嵌入；自编码器 → 序列 Transformer；共享嵌入空间；语义 ID 4–6 token（约 1,000 维压缩）；软 token；Llama、Qwen 继续训练；灾难性遗忘；Next Episode 已生产 | 二手 |

## 3. 用户表示、首页与跨品类

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Generalized User Representations for Transfer Learning（arXiv 2403.00584）](https://arxiv.org/abs/2403.00584)（Fazelnia、Koh、Gupta、Anderson、Keum、Lalmas） | 论文 | KDD 2024 | 自编码器；音频 / 协同曲目嵌入各 80 维；1 周 / 1 月 / 6 月；120 维；每天批量 6 亿+ 用户，近实时每天多次；当前 / 旧批次；vs NMF +15.2%/+18.6%，vs LightFM +26.2%/+37.1%；冷启动 vs 热门 +26.2%/+27.0%；下游 +3.8%/+3.6%；消融 −13.8% / −4.2% AUC / −37.1% / −12.1% | [HTML v1](https://arxiv.org/html/2403.00584v1) |
| Generalized User Representations for Large-Scale Recommendations | 博客 | 2025-09 | 线上 A/B：首页货架召回发现 +2.9%、i2s +13%；搜索重排 +0.06%、播客搜索 +0.76%；首页排序音乐发现 +0.20%、消费份额 +0.05%；6 亿+ 月听众 | [聚合镜像](https://scour.ing/p/https://research.atspotify.com/2025/9/generalized-user-representations-for-large-scale-recommendations) |
| [Explore, Exploit, and Explain: Personalizing Explainable Recommendations with Bandits（BaRT）](https://static1.squarespace.com/static/5ae0d0b48ab7227d232c2bea/t/5ba85dac7817f764cdda68f4/1537760712983/bart_recsys.pdf)（McInerney 等） | 论文（幻灯片） | RecSys 2018 | 货架 + 解释；因子分解机；倾向分；反事实最大似然；随机曝光；自述局限；未读到线上数字 | 幻灯片 PDF |
| [Calibrated Recommendations with Contextual Bandits（arXiv 2509.05460）](https://arxiv.org/abs/2509.05460)（Feijer、Abdollahpouri 等） | 论文 | 2025-09 | MLP 256-64；ε-贪心 1.5%；MMR + KL；vs 90 天校准：播客 i2s +36.6%、总 i2s +3.93%、消费 +1.28%、活跃 +1.54%；2025-03 部署 | [HTML v1](https://arxiv.org/html/2509.05460v1) |
| [Recommending Podcasts for Cold-Start Users Based on Music Listening and Taste（arXiv 2007.13287）](https://arxiv.org/abs/2007.13287)（Nazari 等） | 论文 | SIGIR 2020 | nDCG@10 0.220 vs 0.153；元数据比嵌入好约 11%；线上 80 万用户一周：播客分钟近 +50%、新关注 +50% 以上 | PDF |
| [Personalized Audiobook Recommendations at Spotify Through Graph Neural Networks（arXiv 2403.05185）](https://arxiv.org/abs/2403.05185)（De Nadai 等） | 论文 | WWW 2024 | 用户不进图；三类边；Sentence-BERT 节点特征；两层 GraphSAGE；<100ms；90 天 8 亿+ 播放；约 1,000 万用户、350 万+ 播客、25 万+ 有声书；线上约 1,150 万：2T 新书开始 +23.87%，2T-HGNN 收听 +25.82%、新书开始 +46.83%（摘要写 +23%） | [HTML v1](https://arxiv.org/html/2403.05185v1) |
| [Do Sequential Recommendation Benchmarks Require Higher-Order Sequence Modelling?](https://research.atspotify.com/2026/10/do-sequential-recommendation-benchmarks-require-higher-order-sequence-modelling) | 博客 | 2026-10（RecSys 2026） | 五个基准中四个成对模型不输 Transformer；ML-20M 例外（eSASRec 0.1969 vs PCTM 0.1431）；约 80% 历史权重在最近 7–10 个物品 | 直接读取 |

## 4. 目标函数、长期价值与因果

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Algorithmic Effects on the Diversity of Consumption on Spotify](https://www.cs.utoronto.ca/~ashton/pubs/alg-effects-spotify-www2020.pdf)（Anderson、Maystre、Anderson、Mehrotra、Lalmas） | 论文 | WWW 2020 | 2019-07、1 亿+ 付费用户；GS 分数；流失：低活跃专听 +30pp vs 泛听 +5pp，高活跃专听 +3pp vs 泛听 −7pp，最多差 25pp；转付费差 35pp（38 vs 3）；月度相关 0.72、一年 0.56；相关性排序：专听播放 +25.66%、泛听 +10.03%，跳过 +2.89% / +4.71% | PDF |
| [The Engagement-Diversity Connection: Evidence from a Field Experiment on Spotify](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Holtz_Spotify_Podcast_Recs_1.pdf)（Holtz、Carterette、Chandar、Nazari、Cramer、Aral） | 论文 | 2020（实验 2019-04-18 至 05-02） | 852,937 用户、17 国；收听播客用户 +36.33%、人均播放 +28.90%；个人熵 −11.51%；群体多样性 +5.96%（0.710→0.753）；首页来源个人熵 −17.70%、群体 +14.04% | PDF |
| [Impatient Bandits: Optimizing Recommendations for the Long-Term Without Delay（arXiv 2307.09943）](https://arxiv.org/abs/2307.09943)（McDonald、Maystre、Lalmas、Russo、Ciosek） | 论文 | KDD 2023 | 59 天黏性、Δ = 60 天；877 万轨迹、2,600 万活跃天；200 + 200 节目；四分位 2.6/3.4/4.6 天；约 10 天解释 >50% 偶然不确定性；方差 50% 在 8 天、95% 约一个月；180 轮离线模拟，优于延迟与次日代理；无线上 A/B | PDF |
| [Estimating long-term outcome of algorithms（LOPE）](https://research.atspotify.com/2024/05/estimating-long-term-outcome-of-algorithms) | 博客 | 2024-05-09（WWW 2024） | 代理效应 + 动作效应；vs DR MSE −36%（n=200）；vs LCI −71%（n=1,000）；在若干真实 A/B 上更准确 | 直接读取 |
| [Causal Representations for Generalisable Recommendation](https://research.atspotify.com/2026/12/causal-representations-for-generalisable-recommendation)（Gilligan-Lee、O'Riordan、Corcoll） | 博客 | 2026-12-03（NeurIPS 2026；npj AI 2026） | InfoNCE + NCE-CLUB + 梯度反转；KuaiRand：DeepFM 0.725→0.691，CRL 0.722→0.721；线上（个性化歌单生成）播放 +0.75% [+0.54, +0.96]、跳过 −0.61%、分钟 +0.50%；离线持平 | 直接读取 |
| [Automatic Music Playlist Generation via Simulation-based Reinforcement Learning（arXiv 2310.09123）](https://arxiv.org/abs/2310.09123)（Tomasi 等） | 论文 | KDD 2023 | 用户模拟器；AH-DQN；线上 A/B 满意度优于基线；模拟器与线上高度相关（未给数字） | 摘要页 |
| [Why We Use Separate Tech Stacks for Personalization and Experimentation](https://engineering.atspotify.com/2026/1/why-we-use-separate-tech-stacks-for-personalization-and-experimentation) | 博客 | 2026-01 | ML 平台 vs Confidence；实验不用 Bandit 的理由（多指标、留存要几周）；300+ 团队数千实验；移动首页一年 58 团队 520 个实验 | 直接读取 |
| [When Proxy Metrics Break（Confidence 博客）](https://confidence.spotify.com/blog/proxy-metrics) | 博客 | — | 代理指标被优化坏的风险 | 检索结果 |
| [Using Survival Models to Estimate Long-Term Engagement in Online Experiments](https://research.atspotify.com/publications/using-survival-models-to-estimate-long-term-engagement-in-online-experiments) | 论文 | WWW 2022 | 用生存模型在实验期内估计长期互动【待核实：正文未读到】 | 未读到正文 |

## 5. 业务、财报与历史

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Q3 2026 Earnings Call Transcript（Investing.com）](https://www.investing.com/news/transcripts/earnings-call-transcript-spotify-shares-jump-on-q3-2026-margin-gains-93CH-4966266) | 财报 | 2026-10-22 | MAU 7.88 亿（+11%）、订阅 3.06 亿；Q4 指引 8.18 亿 / 3.16 亿；收入 50 亿欧元（+14%）；毛利率 33%；营业利润 6.72 亿欧元（13.5%）；大口味模型"发现两位数增长""每年数十亿小时"；"最后一个取消的订阅"；"不押注 breakage"；有声书收听 +40%、年底 180+ 市场；150+ 市场涨价；未披露流失率 | 直接读取 |
| [Investor Day 2026 Remarks（Norström、Söderström）](https://newsroom.spotify.com/2026-05-21/alex-norstrom-gustav-soderstrom-co-ceos-investor-day-remarks/) | 财报 | 2026-05-21 | Large Taste Model（曾称 Large Personalization Model）；每天 3.4 万亿事件（+43%）；100 亿+ 歌单；"很早把 ML 当作留存的驱动力"；多数订阅用户每月 25 天以上，1 亿+ 用户 28 天以上；Audiobooks+ LTV 数倍；"Save to Spotify" 接外部智能体；7.61 亿用户；约 90% 时间"感觉良好" | 直接读取 |
| [Spotify Reports Fourth Quarter 2025 Earnings](https://newsroom.spotify.com/2026-02-10/spotify-q4-2025-earnings/) | 财报 | 2026-02-10 | 订阅 2.90 亿（+10%）、MAU 7.51 亿（+11%）；收入 45 亿欧元；毛利率 33.1%；营业利润 7.01 亿欧元；Wrapped 3 亿+ 互动用户 | 直接读取 |
| [The little hack that could: the story of Spotify's Discover Weekly（IEEE Spectrum）](https://spectrum.ieee.org/amp/the-little-hack-that-could-the-story-of-spotifys-discover-weekly-recommendation-engine-2650274671) | 第三方 | — | 2014 原型 → 员工 → 1% → 2015 年中约 1 亿用户；一年后 4,000 万用户；每周日晚约 1 亿歌单、约 1 TB；输入日志、歌单、网络文本、频谱；过滤已听 | 直接读取 |
| Spotify F-1（2018） | 财报 | 2018 | 付费流失率 2015 年 7.7%、2016 年 6.0%、2017 年 5.1%【待核实：凭公开常识，本轮未重新打开】 | 未读取 |

## 6. 本轮未能核实、凭公开常识补充的事实

- 2008 年欧洲上线、2011 年进入美国；早期隐式 ALS 与 logistic 矩阵分解；Annoy 开源（2013）；2014 年收购 The Echo Nest；Dieleman 音频 CNN（2014）；Release Radar 与 Daily Mix（2016）；有声书在美国上线（2022）；daylist（2023）；Discover Weekly 每人 30 首。正文均标【待核实】。
