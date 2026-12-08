# Google / YouTube 推荐系统案例：来源清单

检索日期 2026-12-08。以 Google / Google DeepMind / YouTube 一手来源为主（论文、Alphabet 财报讲稿）；LRM 公开演讲只读到第三方摘要，标注为"演讲·摘要"。"要点"一列只记录本案例引用的数字，方便追溯。

**读取说明**：本轮检索环境无法直接用命令行访问 arXiv，论文正文通过网页抓取工具读取（部分为 ar5iv 或缓存副本），个别只给图不给表的数字没有记录。"未点名"表示论文只写"服务数十亿用户的（短）视频平台"，本案例按作者与场景推断为 YouTube。【待核实】表示来源内部或来源之间存在矛盾，或正文未读到。

## 1. 经典体系与召回

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Google News Personalization（WWW 2007）](https://dl.acm.org/doi/10.1145/1242572.1242610) | 论文 | 2007 | MinHash、PLSI、共同访问的可扩展协同过滤 |
| [The YouTube Video Recommendation System（RecSys 2010）](https://dl.acm.org/doi/10.1145/1864708.1864770) | 论文 | 2010 | 共同观看相关图 + 种子扩展；首页约六成视频点击来自推荐 |
| [Deep Neural Networks for YouTube Recommendations（RecSys 2016）](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/) | 论文 | 2016 | 召回数百万 → 数百、排序 → 几十；约 10 亿参数、数千亿样本；数千负例、快 100 倍以上；100 万视频 / 100 万搜索词 × 256 维；最近 50 次观看与搜索；样本年龄；加权逐用户损失 41.6% → 34.6%；等权使损失 +4.1% |
| [Sampling-Bias-Corrected Neural Modeling（RecSys 2019）](https://research.google/pubs/sampling-bias-corrected-neural-modeling-for-large-corpus-item-recommendations/) | 论文 | 2019 | 约 1,000 万视频；128 维；α=0.01；Recall@50 0.4586 → 0.5322；线上参与度 +0.37%（不修正 +0.20%）；15 天以上数据。数字经 [第三方笔记](https://calwoo.github.io/notes/papers/sampling-bias-corrected-retrieval/) 读取 |
| [Mixed Negative Sampling（WWW 2020 Companion）](https://dl.acm.org/doi/10.1145/3366424.3386195) | 论文 | 2020 | 批内 + 全语料均匀负例；Google Play |
| [Self-supervised Learning for Large-scale Item Recommendations（arXiv 2007.12865）](https://arxiv.org/abs/2007.12865) | 论文（CIKM 2021） | 2020 | 相关特征掩码 + 对比学习 |
| [Learning from Negative User Feedback（arXiv 2308.12256）](https://arxiv.org/abs/2308.12256) | 论文（RecSys 2023，未点名） | 2023-08 | 首页不喜欢率 −2.44%（只作特征 −0.34%、规则 −0.84%）；同创作者重复不喜欢 −9.60%；跳过建模满意 +0.40%、1 小时以上 DAU +0.61%；响应度 −60.8% vs −22.7% |
| [Online Matching（arXiv 2307.15893）](https://arxiv.org/abs/2307.15893) | 论文（RecSys 2023） | 2023-07 | Diag-LinUCB；策略更新中位 45 分钟；延迟 20 分钟 CTR −2.82%、总奖励 −11.82%；满意参与 +0.15%、新内容参与 +8.33%；保留组 DAU +0.04%；探索成本 −0.16%~−0.19% |
| [Fresh Content Needs More Attention（arXiv 2306.01720）](https://arxiv.org/abs/2306.01720) | 论文（KDD 2023，未点名） | 2023-06 | 低漏斗阈值 200 次正互动；80/20 查询分流；新内容 7 日正互动 +2.52%；整体停留 −0.12%；小创作者停留 +5.5% |

## 2. 排序、多任务与稳定性

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Wide & Deep（arXiv 1606.07792）](https://arxiv.org/abs/1606.07792) | 论文 | 2016-06 | 10 亿以上用户、100 万以上应用；每秒 1,000 万应用打分；5,000 亿样本；32 维嵌入、约 1,200 维、三层 ReLU；AUC 0.726/0.722/0.728；应用获取 +2.9%（深）/ +3.9%（联合）；延迟 31ms → 14ms；热启动 |
| [DCN（arXiv 1708.05123）](https://arxiv.org/abs/1708.05123) | 论文（ADKDD 2017） | 2017-08 | 交叉层 |
| [DCN-V2（arXiv 2008.13535）](https://arxiv.org/abs/2008.13535) | 论文（WWW 2021） | 2020-08 | 矩阵交叉、低秩 + 混合专家；在 Google 多个排序系统部署 |
| [MMoE（KDD 2018）](https://dl.acm.org/doi/10.1145/3219819.3220007) | 论文 | 2018 | 多专家 + 每任务门控 |
| [Latent Cross（WSDM 2018）](https://dl.acm.org/doi/10.1145/3159652.3159727) | 论文 | 2018 | 上下文与 RNN 隐状态乘法交叉 |
| [Practical Diversified Recommendations on YouTube with DPP（CIKM 2018）](https://dl.acm.org/doi/10.1145/3269206.3272018) | 论文 | 2018 | 行列式点过程多样性重排 |
| [Recommending What Video to Watch Next（RecSys 2019）](https://dl.acm.org/doi/10.1145/3298689.3346997) | 论文 | 2019 | 月活 19 亿；MMoE 4/8 专家；乘法 370 万 / 610 万；8 专家参与 +0.45%、满意 +3.07%；浅塔 +0.24%（特征 −0.07%、对抗 +0.01%）；约 20% 门控极化，10% 专家丢弃。数字经 [PDF 副本](https://daiwk.github.io/assets/youtube-multitask.pdf) 读取 |
| [DHE（arXiv 2010.10784）](https://arxiv.org/abs/2010.10784) | 论文（KDD 2021） | 2020-10 | 无嵌入表的哈希 + 深度网络嵌入 |
| [DSelect-k（arXiv 2106.03760）](https://arxiv.org/abs/2106.03760) | 论文（NeurIPS 2021） | 2021-06 | 可微稀疏专家选择 |
| [Clippy（arXiv 2302.09178）](https://arxiv.org/abs/2302.09178) | 论文（KDD 2023） | 2023-02 | 裁剪更新、L∞ 范数；λ_rel=0.5、λ_abs=1e-2；Large+DCN AUC 72.37 vs GC 72.27；已投产；开源于 TFRS |
| [Better Generalization with Semantic IDs（arXiv 2306.08121）](https://arxiv.org/abs/2306.08121) | 论文（RecSys 2024） | 2023-06；v2 2024-05 | 2048 维内容嵌入；8 层 × 2048；n-gram / SPM；千万级哈希桶基线；半年前码本效果相当；已在数十亿视频投产替换视频 ID |

## 3. 强化学习与探索

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Top-K Off-Policy Correction for a REINFORCE Recommender（arXiv 1812.02353）](https://arxiv.org/abs/1812.02353) | 论文（WSDM 2019） | 2018-12 | CFN 循环单元；动作空间数百万；离策略修正观看视频数 +0.53%；top-K 修正观看时长 +0.85%；K=16 生产、K=1 −0.66%、K=8 +0.15%；截断 e³→e⁵ −0.52%；探索数据 +0.07%。"两年来最大上线"仅见二手【待核实】 |
| [SlateQ（arXiv 1905.12767）](https://arxiv.org/abs/1905.12767) | 论文（IJCAI 2019） | 2019-05 | 整屏 Q 值分解；YouTube 线上实验 |
| [RecSim（arXiv 1909.04847）](https://arxiv.org/abs/1909.04847) | 论文 | 2019-09 | 推荐 RL 模拟器 |
| [Long-Term Value of Exploration（arXiv 2305.07764）](https://arxiv.org/abs/2305.07764) | 论文 | 2023-05 | 用长期保留组度量探索价值 |
| [Self-Evolving Recommendation System（arXiv 2602.10226）](https://arxiv.org/abs/2602.10226) | 论文 | 2026-02-10；v3 2026-08-02 | Gemini 智能体双循环；YouTube 多次上线；摘要无数字 |

## 4. LLM 与生成式

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [TIGER（arXiv 2305.05065）](https://arxiv.org/abs/2305.05065) | 论文（NeurIPS 2023） | 2023-05 | RQ-VAE 语义 ID + 编码器-解码器生成式检索；Amazon 三数据集 |
| [LLMs for User Interest Exploration（arXiv 2405.16363）](https://arxiv.org/abs/2405.16363) | 论文（未点名） | 2024-05 | Gemini-Pro 微调；761 个簇、57.9 万簇对离线成表；约 7,610 条微调样本；线上只给图 |
| [User Feedback Alignment for LLM-powered Exploration（arXiv 2504.05522）](https://arxiv.org/abs/2504.05522) | 论文（未点名） | 2025-04；v4 2025-05 | best-of-n（5 个样本）；RL 微调格式遵从率 99%+ → 2%；已上线；线上只给图 |
| [Teaching Gemini to Speak YouTube（AI Engineer 演讲页）](https://ai.engineer/talks/LxQsQ3vZDqo-teaching-gemini-speak-youtube-adapting-llms-video)；[ZenML 摘要](https://www.zenml.io/llmops-database/large-recommender-models-adapting-gemini-for-youtube-video-recommendations) | 演讲·摘要 | 2025 | LRM 召回上线、排序测试；200 亿以上视频；最近 100 次观看；服务成本 −95% 以上；用 Flash 与更小检查点；过度训练语义 ID 会忘掉英语；"近几年最大提升" |
| [PLUM（arXiv 2510.07784）](https://arxiv.org/abs/2510.07784)；[ACM DOI](https://dl.acm.org/doi/10.1145/3774904.3792802) | 论文（DOI 前缀推断为 WWW 2026） | 2025-10-09 | SID-v2 唯一率 94.0% → 96.7%、Recall@10 12.3% → 14.4%，去共同观看 91.8%；CPT 100 万步、约 2,600 亿 token；9 亿激活 / 约 42 亿总参数 MoE；1,024 颗 TPU v6e；每天约 2.5 亿样本；FLOPs < 0.55×；有效词表 2.60× / 13.24×；线上长视频 / Shorts：参与用户 +0.07%/+0.28%、面板 CTR +0.76%/+4.96%、观看量 +0.80%/+0.39%、满意度 +0.06%/+0.39%；Recall@10 0.19/0.23/0.27/0.28；幻觉 < 5% |
| [STATIC（arXiv 2602.22647）](https://arxiv.org/abs/2602.22647) | 论文 | 2026-02-26 | 每步 0.033ms、占推理 0.25%；比 CPU 前缀树快 948 倍；比二分查找快 47–1,033 倍；平台未点名，代码在 YouTube 的 GitHub 组织下 |
| [GEM-Rec：One Model, Two Markets（arXiv 2603.22231）](https://arxiv.org/abs/2603.22231) | 论文（Google Research） | 2026-03-23 | <ORG>/<AD> 控制 token + 出价感知解码；Steam 收入 535 → 1,173；仅模拟实验，未部署 |
| [Token Factory（arXiv 2606.19635）](https://arxiv.org/abs/2606.19635) | 论文 | 2026 | 排序：1.1 亿 MoE 编码器，提示 1,536 → 480，训练快约 200%；召回：2.1 亿 MoE 解码器，768 → 256；首页召回去重曝光 +16.8%、一天内新视频 +67.1%、满意观看时长 +0.05%；历史 200 → 500 AUC +0.08% |
| [TokenMinds（arXiv 2606.25147）](https://arxiv.org/abs/2606.25147) | 论文 | 2026 | 3.7 亿 MoE 编码器 + 3.7 亿解码器；约 1,000 次观看 + 50 次搜索；1,152 维嵌入 + 40 token；24 小时内最多 15 次、前 4 层；消融 −8.9%/−4.5%/−15.1%（Session）；双向 +3.8%/+8.8%；缓存命中 96.4%、每秒 144 万读；存储 −72%；统一训练 −50%、服务 −31%；线上 Shorts 嵌入 + token：时长 +0.08%、满意 +0.13%、参与用户 +0.11%；冻结码本 −0.07% vs 共训 +0.14%；"100% 流量、九个月以上"与"自 2026 年初"不一致【待核实】 |
| [LLM-Based User Personas（arXiv 2606.12198）](https://arxiv.org/abs/2606.12198) | 论文（未点名） | v2 2026-07-15 | Gemini 1.5 Pro 教师 → Flash / Nano；30 天以上 A/B：观看时长 +0.04%、活跃用户 +0.03%；探索曝光 −40.91%、被看概率 +13.6%；八成以上用户认为贴切 |
| [Dual-purpose Semantic IDs（arXiv 2607.24865）](https://arxiv.org/abs/2607.24865) | 论文（RecSys 2026） | 2026 | 原始 64 维内容向量吞吐 −28.2%；SID v1 + scaling HitRate@100 0.2910 最高；观看页排序全站 +0.09%、首页排序全站 +0.08%、召回全站 +0.06%；嵌套 n-gram 替换首页排序视频 ID |

## 5. 广告与基础设施

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Ad Click Prediction: a View from the Trenches（KDD 2013）](https://research.google/pubs/ad-click-prediction-a-view-from-the-trenches/) | 论文 | 2013 | FTRL-Proximal 在线逻辑回归 |
| [On the Factory Floor（arXiv 2209.05310）](https://arxiv.org/abs/2209.05310) | 论文 | 2022-09 | 数十亿权重、1,000 亿以上样本、每秒 10 万以上请求；排序损失 +0.81%、蒸馏 +0.46%、Shampoo +0.44%、DCN-V2 +0.18%、DNN×2 +0.13%（训练 +36%）；低秩 −7%、NAS −16% 步时；采样到 25% 以下；PD 可达 20%；SmeLU |
| [Unified Embedding（arXiv 2305.12102）](https://arxiv.org/abs/2305.12102) | 论文（NeurIPS 2023） | 2023-05 | 特征复用的共享嵌入表 |
| [TPU v4（arXiv 2304.01433）](https://arxiv.org/abs/2304.01433) | 论文（ISCA 2023） | 2023-04 | SparseCore 嵌入加速 5–7 倍、约 5% 芯片面积 |
| [Scalable ML Training Infrastructure for Online Ads（arXiv 2501.10546）](https://arxiv.org/abs/2501.10546) | 论文 | 2025-01 | 性能 +116%、成本 −18%；SIG 输入成本降 4.3–7.5 倍、命中 95% 以上、平均 22 个模型复用；初训 64–256 芯片约两天、追流 1–4 芯片 |

## 6. 财报（电话会讲稿）

| 来源 | 日期 | 要点 |
|---|---|---|
| [Alphabet Q1 2026（Equibles 转录）](https://equibles.com/stocks/googl/calls/2026-q1) | 2026-04-29 | 在整个广告基础设施加速部署 Gemini；地图推广地标相关性近 +10%；每天 1,000 万以上频道发布 Shorts；YouTube 广告收入 99 亿美元（+11%）。转录稿把发言人职务写错，只采用发言内容 |
| [Alphabet Q3 2026（Yahoo Finance 转录）](https://finance.yahoo.com/markets/stocks/articles/alphabet-googl-q3-2026-earnings-054403755.html) | 2026-10-28 | Gemini 用于解读意图、提升广告相关性；AI 模型更好地预测点击和转化；Discover 广告个性化：广告主增量价值 +18%、用户好感 +8%；每天上传 2,000 万以上视频；YouTube 广告收入 112 亿美元（+9%） |
| [Alphabet Q4 2025 活动页](https://abc.xyz/investor/events/event-details/2026/2025-Q4-Earnings-Call-2026-Dr_C033hS6/default.aspx) | 2026-02 | 本轮未读到讲稿正文 |

## 7. 二手来源（只用于背景，不作数字证据）

| 来源 | 用途 |
|---|---|
| [PLUM 解读（tullie.ai）](https://tullie.ai/blog/youtube-semantic-ids-ctr-lift) | 与 PLUM 原文数字交叉核对 |
| [40 RecSys + LLM Papers（yuan-meng.com）](https://www.yuan-meng.com/notes/recsys_papers_2026/) | 发现 STATIC、自演化系统、GEM-Rec 三篇论文 |
| "YouTube 七成以上观看时长来自推荐"（2018 年 CES，媒体转述） | 【待核实】，正文只作背景 |

## 8. 本仓库内的相关材料

- [电信用户行为预测专题](../../applications/telecom-user-behavior-prediction.md)
- [Meta 推荐系统案例](../meta/README.md)、[阿里巴巴推荐系统案例](../alibaba/README.md)、[Pinterest 推荐系统案例](../pinterest/README.md)
- [07-生成式推荐](../../07-generative-recommendation/)（已提及 PLUM，本案例展开）
