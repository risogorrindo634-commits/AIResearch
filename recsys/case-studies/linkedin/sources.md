# LinkedIn 推荐系统案例：来源清单

检索日期 2026-12-08。以 LinkedIn 一手来源为主（arXiv 与会议论文、工程博客、官方新闻稿），辅以第三方报道（工程博客转述、财报转述、360Brew 状态的转述）。第三方来源只用于 LinkedIn 一手来源读不到的事实，正文标注〔第三方〕或〔第三方转述〕。"要点"一列只记录本案例引用的数字，方便追溯。

**读取说明**：2024 年以后的 LinkedIn 工程博客迁到 linkedin.com/blog/engineering，**本轮检索环境被该站 robots 规则挡住**，2026-03 的 Feed 重建博客通过 ByteByteGo、PPC Land 的转述读取，关键数字已与对应 arXiv 论文核对。2016–2023 年的旧博客（engineering.linkedin.com）可直接读取。Tim Jurka 2026-04 关于 360Brew 的帖子也在 linkedin.com 上，未能读到原文，内容来自三篇独立转述。【待核实】表示正文未读到、来源之间矛盾，或凭公开常识补充。

## 1. 2026 Feed 重建

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Large Scale Retrieval for the LinkedIn Feed using Causal Language Models（arXiv 2510.14223）](https://arxiv.org/abs/2510.14223)；[AAAI 2026](https://ojs.aaai.org/index.php/AAAI/article/view/41445) | 论文 | 2025-10 | LLaMA-3 3B（也试 1B），3,072 维，Matryoshka；替代时间序索引、趋势、协同过滤、双塔；百分位 token：相关系数 −0.0037 → 0.1156，Recall@10 0.158 → 0.184；正反馈历史 InfoNCE 0.398 → 0.4238；困难负样本 +2.0% / +3.6%；均值池化（最后 1 token −12.36%）；500 万对、8×H100；GPU kNN < 50 ms、每秒数万 QPS、召回 2,000 取 1,000；48×H100 嵌入、24 GPU 索引；新帖约 1 分钟、互动约 30 分钟；线上全体收入 +0.8%、专业互动者 +0.2%；低连接人群 DAU +0.23%、专业互动 +1.17%、收入 +3.29% | [HTML](https://arxiv.org/html/2510.14223v1) |
| [An Industrial-Scale Sequential Recommender for LinkedIn Feed Ranking（arXiv 2602.12354）](https://arxiv.org/abs/2602.12354)（Hertel、Srivastava 等 24 人） | 论文 | 2026-02（v3 2026-09，CIKM 2026） | 替换 TensorFlow DCNv2；1,000 条曝光、每帖 2 token；RoPE、Pre-LN、softmax；并行 DCNv2 头；消融（线性头 −1.20%、无位置 −0.91%、HSTU 块 −0.23%、候选热度 +2.5%、去亲密度 −0.3%）；特征少约 80%；Qwen3 0.6B 档案嵌入日更，行为少于 10 次 AUC +2% 以上；16×H200 冷启动、8×H200 日增量；每 10 倍 FLOPs +0.0093 AUC；共享上下文约 80 倍、自定义内核约 2 倍；CPU 解析 450 → 2 ms；线上时长 +2.10%、互动 +3.52%，大部分流量超过三个月；LLM 排序器（Llama 3 Yes/No）线上未胜出 | [HTML v3](https://arxiv.org/html/2602.12354v3) |
| Engineering the next generation of LinkedIn's Feed（Hristo Danchev） | 博客 | 2026-03-12 | 五类召回源合一；百分位 token、+15%；正反馈历史内存 −37%、批 +40%、训练 2.6 倍；GR 排序 1,000+ 条历史、MMoE 头（博客口径；论文为并行 DCNv2 头）；GRMIS 内核 2 倍；三条近线流水线；审计不依赖人口统计属性 | 原文无法打开；经 [ByteByteGo](https://blog.bytebytego.com/p/how-linkedin-feed-uses-llms-to-serve)、[PPC Land](https://ppc.land/linkedin-rebuilds-its-feed-from-scratch-with-llms-and-gpu-powered-ranking/) 转述 |
| [LinkedIn Algorithm 2026: March Update and 360Brew Fact Check（upGrowth）](https://upgrowth.in/linkedin-algorithm-2026-360brew-update/) | 第三方 | 2026 | 2026-03-12 会员说明：LLM 统一召回、序列排序、打击互动群组和评论自动化、减少诱导互动帖、兴趣选择器测试 | 直接读取 |

**口径差异**：博客转述说 GR 用 MMoE 头，论文说并行 DCNv2 头（MMoE 消融 −0.16%）。本案例以论文为准。

## 2. 360Brew 与 LLM 压缩

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [360Brew: A Decoder-only Foundation Model for Personalized Ranking and Recommendation（arXiv 2501.16450）](https://arxiv.org/abs/2501.16450)（Firooz 等） | 论文（已撤稿） | 2025-01-27（v1）至 2025-08-23（v4） | Mixtral 8x22B，约 150B；30+ 任务、8+ 推荐面；提示结构；不含欧盟数据；离线"可比或超过"；冷启动（100 → 5）优势最大；时间外推；无线上数字、无成本讨论。arXiv 页面：所有版本已撤稿，原因是提交者无权同意许可 | [ar5iv](https://ar5iv.labs.arxiv.org/html/2501.16450)；[arXiv 撤稿页](https://arxiv.org/abs/2501.16450) |
| [360Brew 演讲（AI Engineer World's Fair 2025）](https://ai.engineer/talks/360brew-llm-based-personalized-ranking-and-recommendation-hamed-firooz-and-maziar-sanjabi-linked) | 演讲 | 2025 | 演讲页面；内容未读 | 未读 |
| Tim Jurka 关于 360Brew 的帖子 | 第三方转述 | 2026-04 | "是否用于排序：简短回答是否"；去年初对小部分会员测试，认为不适合，测试关闭 | 经 [Liam Hayward](https://liamhayward.co.uk/blog/linkedin-does-not-use-360brew/)、[Leaders.social](https://www.leaders.social/linkedin-advanced-coaching/linkedin-360brew-visibility-engagement-reach)、[Sett Social](https://www.settsocial.com/post/the-myth-of-linkedins-360brew) 转述 |
| [Scaling Down, Serving Fast: Compressing and Deploying Efficient LLMs for Recommendation Systems（arXiv 2502.14305）](https://arxiv.org/abs/2502.14305)（Behdin 等） | 论文 | 2025-02（v2 2025-10） | 教师：超过 1,000 亿参数的内部基础模型（16 专家、激活 4 个，Llama 3.1 8B 初始化）；学生 8B、3B；剪到 6.4B（KD −0.06%）、2.4B、2.1B；FP8；8B H100 FP8 首 token 122 ms；推理型推荐 1.5B，1% A/B 内部质量指标 +20.29%；预测任务 A/B 无数字 | [HTML v2](https://arxiv.org/html/2502.14305v2) |

## 3. 排序框架与序列模型

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [LiRank: Industrial Large Scale Ranking Models at LinkedIn（arXiv 2402.06859）](https://arxiv.org/abs/2402.06859)（Borisyuk 等） | 论文 | 2024-02（KDD 2024） | Residual DCN、等渗校准、门控、TransAct（2 层、50 条）、QR 哈希、8 位量化（广告 CTR +0.9%）、Fisher 增量训练（+1.02%、时间 −96%）、Thompson 采样；Feed 会话 +0.5%、Jobs 合格申请 +1.76%、广告 CTR +4.3%；训练 70 → 20 小时；预热 5% → 50% | [PDF](https://arxiv.org/pdf/2402.06859) |
| [From Features to Transformers: Redefining Ranking for Scalable Impact（LiGR，arXiv 2502.03417）](https://arxiv.org/abs/2502.03417) | 论文 | 2025-02 | 门控 Transformer；特征几百 → 7；集合式注意力；54 亿稀疏 + 1,000 万稠密参数、16 层、1,024 条；Long Dwell AUC 0.755 → 0.773；语义 ID 54 亿 → 13 亿；DAU +0.27%、时长 +0.28%；去多样性规则 DAU −0.18%；p90 增量 10 ms；每 10 倍 FLOPs +0.015 | [HTML v2](https://arxiv.org/html/2502.03417v2) |
| [CADET: Context-Conditioned Ads CTR Prediction With a Decoder-Only Transformer（arXiv 2602.11410）](https://arxiv.org/abs/2602.11410) | 论文 | 2026-02（正文未写日期，按编号） | 替换 DCNv2 + TransAct；12 个信号、数据 −98%；位置条件化头（−0.61%）、会话掩码（−0.31%）、时间戳 RoPE（−0.13%）；语义 ID +0.02% 未采用；8 层、d=352、4,096；330 请求/秒/GPU、p99 < 50 ms；内核 792 → 262 µs；CTR +11.04%、收入 +0.14% | [HTML](https://arxiv.org/html/2602.11410v1) |
| [LiMAML: Personalization of Deep Recommender Models via Meta Learning（arXiv 2403.00803）](https://arxiv.org/abs/2403.00803) | 论文 | 2024-03 | 元模块日更、元嵌入入特征库；推送点击 AUC +1.47%、少于 25 样本 +1.38%；PYMK 邀请（按邀请方）+10.56%；周更 −0.5% | [ar5iv](https://ar5iv.labs.arxiv.org/html/2403.00803) |

## 4. 召回、图与 PYMK

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [LiGNN: Graph Neural Networks at LinkedIn（arXiv 2402.11139）](https://arxiv.org/abs/2402.11139) | 论文 | 2024-02（KDD 2024） | 最多约 1,000 亿节点、几千亿条边；时序 GNN +5.83% AUC；图加密；2 跳 PPR（约 90% 收益、快 3 倍）；ID 嵌入 +15.3%；24 → 3.3 小时、成功率 30% → 90%+；PYMK 会话 +0.2%、新连接 +2.4%；Jobs 回复率 +1.0%；Feed 参与 DAU +0.5%；广告 CTR 约 +2% | [PDF](https://www.arxiv.org/pdf/2402.11139) |
| [LiNR: Model Based Neural Retrieval on GPUs at LinkedIn（arXiv 2407.13218）](https://arxiv.org/abs/2407.13218) | 论文 | 2024-07（CIKM 2024） | 嵌入与模型同存；属性预过滤后穷举；1 位量化；网络外帖子专业互动 +7%、专业 DAU +3%、跳过率 −20%；实时更新 +6% | [HTML v3](https://arxiv.org/html/2407.13218v3) |
| [Optimizing PYMK for equity in network creation](https://engineering.linkedin.com/blog/2021/optimizing-pymk-for-equity-in-network-creation) | 博客 | 2021 | 曝光折扣：过载 −50%、总会话 +1%；公平重排：低频会员邀请 +5.44%、连接 +4.8% | 直接读取 |
| [Building a heterogeneous social network recommendation system](https://engineering.linkedin.com/blog/2020/building-a-heterogeneous-social-network-recommendation-system) | 博客 | 2020 | My Network 两阶段排序、5% 随机桶、重要性系数、保底曝光；无数字 | 直接读取 |
| [PAIR: Preference-Aligned Intent Retrieval for Premium People Recommendation at LinkedIn（arXiv 2610.30941）](https://arxiv.org/abs/2610.30941) | 论文 | 2026（按编号约 2026-10） | Qwen3-Embedding-0.6B；曝光条件化多负样本对比；最近 10 次点击位置注意力；MAR@100 0.288 → 0.450；CTR +7.5%、Premium 留存 +2.1% | [PDF](https://arxiv.org/pdf/2610.30941) |

## 5. 职位、人才与搜索

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Learning to Retrieve for Job Matching（arXiv 2402.13435）](https://arxiv.org/abs/2402.13435) | 论文 | 2024-02（KDD 2024） | 确认录用学习属性段连接、L1 逻辑回归、连接少约 77 倍；推广职位预算利用率约 +15%；自然搜索成功会话 +2.37%、申请 +1.45%、点击 +1.49% | [ar5iv](https://ar5iv.labs.arxiv.org/html/2402.13435) |
| [LinkSAGE: Optimizing Job Matching Using Graph Neural Networks（arXiv 2402.13430）](https://arxiv.org/abs/2402.13430) | 论文 | 2024-02 | GNN 用于职位匹配；本轮未读正文 | 未读【待核实】 |
| [A Scalable and Efficient Signal Integration System for Job Matching（STAR，arXiv 2507.09797）](https://arxiv.org/abs/2507.09797) | 论文 | 2025-07（KDD 2025） | E5-Mistral-7B 微调 AUC 0.6886 → 0.7385；GNN 0.8447 → 0.8489；7.63 亿节点、123 亿边；申请 +1.5%、忽略/申请比 −3.2%；InMail 接受 +3.0%；Top Applicant Jobs 正向回复 +2.4% | [PDF](https://arxiv.org/pdf/2507.09797) |
| [LANTERN: Scalable Distillation of LLMs for Job-Person Fit and Explanation（arXiv 2510.05490）](https://arxiv.org/abs/2510.05490) | 论文 | 2025-10 | GPT-4o → Qwen2.5-7B → 1.5B；0.4B ModernBERT 分类 P95 0.3 s；ROUGE-1 0.714 → 0.773；申请率 +0.24%、合格申请 +0.28% | [HTML](https://arxiv.org/html/2510.05490v1) |
| [Semantic Search at LinkedIn（arXiv 2602.07309）](https://arxiv.org/abs/2602.07309) | 论文 | 2026-02-07 | 职位、人才搜索；GPU 穷举召回；SLM 重排前 250；NDCG +24.48%（职位）/ +9.97%（人才）；吞吐 75 倍以上；每 GPU 每秒最多 2.2 万条（嵌入输入）；延迟目标 < 500 ms | [Emergent Mind 摘要](https://www.emergentmind.com/papers/2602.07309)（数字以原文为准） |
| [Scaling Up LLM Serving Systems for Semantic Job Search（arXiv 2510.22101）](https://arxiv.org/abs/2510.22101) | 论文 | 2025-10 | 0.6B → 375M；1.7B GSPO 摘要器压缩约 93%；SGLang；线上差匹配率@10 −26.69%、NDCG@10 +8.45%、职位会话 +0.59%、职位周活 +1.49%、忽略 −7.15%；约 2,000 条/秒/GPU | [HTML](https://arxiv.org/html/2510.22101v1) |
| [Unified Semantic Modeling Framework for Large-Scale Job Understanding at LinkedIn（arXiv 2607.24783）](https://arxiv.org/abs/2607.24783) | 论文 | 2026-06（SIGIR 2026） | Flan-T5-XL + 多 LoRA；GPT-4 合成任务；职业合格申请 +0.49%、资历 +0.38%、工作方式 +0.48%；护士人群职位周活 +0.62% | [PDF](https://arxiv.org/pdf/2607.24783) |
| [AI-Powered Semantic Job Search at Scale（ZenML 摘要）](https://www.zenml.io/llmops-database/ai-powered-semantic-job-search-at-scale) | 第三方 | 2025 | 九阶段管线简化；LLM 工具调用做查询理解；硬条件过滤、软条件入嵌入；RL 训练召回 | 直接读取 |
| [LinkedIn AI multi-teacher distillation（InfoQ）](https://infoq.com/news/2026/09/linkedin-ai-multi-teacher) | 第三方 | 2026-09-11 | 8B 相关性教师、1.7B 互动教师 → 0.6B；NDCG@10 0.7583 → 0.9432；290 → 2,000+ 条/秒/GPU；训练约 8 倍加速（Liger 2 倍批大小等） | 直接读取 |
| [Inside LinkedIn's generative AI cookbook（VentureBeat）](https://venturebeat.com/technology/inside-linkedins-generative-ai-cookbook-how-it-scaled-people-search-to-1-3) | 第三方 | 2025-11-13 | AI 人才搜索上线；7B 政策模型 → 1.7B 教师；440M → 220M；摘要缩短 20 倍；吞吐 10 倍；20–30 页政策文档 | 直接读取 |
| [AI behind LinkedIn Recruiter search and recommendation systems](https://engineering.linkedin.com/blog/2019/04/ai-behind-linkedin-recruiter-search-and-recommendation-systems) | 博客 | 2019-04 | 线性 → GBDT → 成对 GBDT → GLMix；LINE 嵌入；InMail 接受两年翻倍 | 直接读取 |
| [LinkedIn at KDD 2016](https://engineering.linkedin.com/blog/2016/08/linkedin-at-kdd-2016) | 博客 | 2016-08 | GLMix：职位申请 +20%～+40% | 直接读取 |

## 6. 通知

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Large Scalable Cross-Domain Graph Neural Networks for Personalized Notification at LinkedIn（arXiv 2506.12700）](https://arxiv.org/abs/2506.12700) | 论文 | 2025-06 | 约 86 亿节点（边数前后不一致）；会话 +0.07%、周活 +0.10%、站内 CTR +0.62%、推送 CTR +0.30%；跨域图 AUC +8.089% | [PDF](https://arxiv.org/pdf/2506.12700) |
| [Generative Sequential Notification Optimization via Multi-Objective Decision Transformers（arXiv 2509.02458）](https://arxiv.org/abs/2509.02458) | 论文 | 2025-09 | 对比 CQL：会话 +0.72%、通知量 −1.68%、CTR 无显著变化（2% 用户、一周） | [PDF](https://arxiv.org/pdf/2509.02458) |
| [Multi-objective Optimization of Notifications Using Offline Reinforcement Learning（arXiv 2207.03029）](https://arxiv.org/abs/2207.03029) | 论文 | 2022-07 | 离线 RL 通知决策；本轮未读正文 | 未读 |
| [Using Bayesian optimization for balancing metrics in recommendation systems](https://engineering.linkedin.com/blog/2022/using-bayesian-optimization-for-balancing-metrics-in-recommendat) | 博客 | 2022 | 多目标权重的 Bayesian 优化；本轮未读正文 | 未读 |

## 7. 属性体系

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [Building LinkedIn's Skills Graph to Power a Skills-First World](https://engineering.linkedin.com/blog/2022/building-linkedin-s-skills-graph-to-power-a-skills-first-world) | 博客 | 2022 | 3.9 万技能、26 种语言、20 万条关系、37.4 万别名、5,900 万公司与组织；用于职位、Feed、学习、PYMK、广告 | 直接读取 |
| [Understanding and Modeling Job Marketplace with Pretrained Language Models（PLM4Job，arXiv 2408.04381）](https://arxiv.org/abs/2408.04381) | 论文 | 2024-08（CIKM 2024） | LinkedIn 与弗吉尼亚大学合作；语言模型 + 职位市场图；结果数字未读到 | [HTML](https://arxiv.org/html/2408.04381) |

## 8. 业务、产品与合规

| 来源 | 类型 | 日期 | 要点 | 读取 |
|---|---|---|---|---|
| [LinkedIn Q4 earnings and business highlights](https://news.linkedin.com/2026/q4-earnings-and-business-highlights) | 官方 | 2026-07-29 | FY2026 收入约 198 亿美元，Q4 +12%；内容时长 +10%、知识类帖子 +24%、阅读评论 +18%；营销解决方案 +16%；2 万+ 公司用 AI 招聘、企业席位环比 +140% | 直接读取 |
| [LinkedIn increases user time, members and creator ads（Social Media Today）](https://socialmediatoday.com/news/linkedin-increases-user-time-members-and-creator-ads/873266) | 第三方 | 2026-10-29 | 微软 FY27 Q1：会员超过 14 亿；时长 +15%；付费视频广告 +25%、创作者广告 +63%；Premium 公司订阅 +121%；2.5 万客户用智能体招聘；欧盟活跃 28%–30% | 直接读取 |
| [Hiring Assistant to launch globally in English](https://news.linkedin.com/2025/hiring-assistant-globally-available) | 官方 | 2025-09-03 | 2024-10 首批客户；每职位节省 4 小时以上、审阅档案 −62%、InMail 接受率 +69% | 直接读取 |
| [LinkedIn AI profile training（The Register）](https://www.theregister.com/2025/10/27/linkedin_ai_profile_scraping) | 第三方 | 2025-10-27 | 2025-11-03 起，欧盟、欧洲经济区、英国、瑞士、加拿大、香港会员档案和公开帖子用于训练生成式 AI，默认同意可退出；与微软共享广告数据 | 直接读取 |
