# 腾讯推荐系统案例：来源清单

检索日期 2026-12-08。以腾讯一手来源为主（arXiv 与会议论文、业绩公告），辅以少量第三方来源（电话会转录、媒体报道），第三方来源只用于腾讯未在官方文件中披露的事实，并在正文标注〔第三方〕。"要点"一列只记录本案例引用的数字，方便追溯。

**读取说明**：本轮检索环境无法直接下载 arXiv PDF，论文内容通过 arXiv HTML 页面、ar5iv、alphaXiv、emergentmind、VLDB 官网等读取。凭记忆补充、未能重新核对的内容在正文标【待核实】。

## 1. 体系级广告论文

| 来源 | 类型 | 要点 |
|---|---|---|
| [Ads Recommendation in a Collapsed and Entangled World（KDD 2024，arXiv 2403.00793）](https://arxiv.org/abs/2403.00793) | 论文 | 场景：朋友圈、视频号、公众号、新闻、视频、小程序、DSP；每天数千亿请求；99.99% 以上参数为嵌入；64→192 维无收益；多嵌入朋友圈 pCTR GMV +3.9%；AME GMV +4.2%/+3.9%/+7.1%，约 30 个塔、100+ 转化类型；PLE K=128 差于 K=64；STEM-AL 小程序 +1.16%/+2.93%；TIN 微信 pCTR +1.93%、pLTV +2.45%；视觉语义 ID 朋友圈 pCVR +1.13%、新广告 +1.74%，变异系数 2.44%→0.30%；GNN 嵌入朋友圈 +1.21%、小程序 +1.47%；LLM 嵌入视频号 pCVR +2.55%、pCTR +1.41%；排序损失 +0.57%/+1.08%/+5.99%；REW 重复曝光 −14.7%/−7.8%/−9.7%；自适应等待 +0.3%/+1.49%/+1.14%，新广告偏差 10%→1%；GP+TS +1.92%；GwPFM 2018 起生产；RecScope 开源 |
| [Practice on Long Behavior Sequence Modeling in Tencent Advertising（arXiv 2510.21714）](https://arxiv.org/abs/2510.21714) | 论文 | 跨类型/场景/域合成轨迹，SPU 与类目对齐；几百→几万条；视频号 GMV +4.22%、朋友圈 +1.96%；分层硬检索 +1.73%；DARE 对 TWIN +1.47%；分层采样 +1.5%/+0.80%；解耦边信息 +0.58%；目标解耦时间编码 +0.79%；目标解耦 SASRec +0.70%；4 层堆叠 TIN +1.01%/+0.65%；吞吐 3–5 倍；TIN 2023 起全量 |
| [LFM4Ads：Large Foundation Model for Ads Recommendation（arXiv 2508.14948）](https://arxiv.org/abs/2508.14948) | 论文 | 2024 Q4 起生产；约 4 TB 参数、63 亿稀疏特征、约 2,000 特征/样本、1.45B FLOPs、50 万 QPS；比朋友圈 pCTR 大 48%、视频号 pCTR 大 233%、下游平均大 427%；每天数百亿样本，80% 内容、20% 广告；下游样本少 20 到数百倍；内容序列 4 个月、广告序列 2 年，最长 2,000；平台 GMV +2.45%，朋友圈 +2.16%、视频号 +1.18%；pCTR +0.18%、pCVR +1.33%、pLTV +0.44%；特征级朋友圈 pCTR +0.42%、pCVR +2.53%，视频号召回 +0.70%，搜索广告召回 +1.75%，DSP +0.76%，pLTV +0.93%；模块级 +1.88%；模型级视频号 CTR +1.83%、停留 +1.66%、GMV 持平；76% 用户嵌入 5 分钟余弦 >0.99；年增收"数亿美元"（估计） |

## 2. 多任务与嵌入

| 来源 | 类型 | 要点 |
|---|---|---|
| [PLE（RecSys 2020，DOI 10.1145/3383313.3412236）](https://doi.org/10.1145/3383313.3412236)；读取自 [Datawhale 镜像 PDF](https://datawhalechina.github.io/torch-rechub/zh/file/2020%20%28Tencent%29%20%28Recsys%29%20%5BPLE%5D%20Progressive%20Layered%20.pdf) | 论文 | 腾讯新闻视频推荐；VCR/VTR 跷跷板；约 10 亿样本、4,690 万用户、268 万视频；4 周 A/B 对单任务观看数 +4.17%、时长 +3.57%（CGC +3.92%/+2.75%）；对 SOTA 多任务 +2.23%/+1.84%；RecSys 2020 最佳长论文（见仓库 [06 目录](../../06-multi-task-multi-scenario/README.md)） |
| [STEM（AAAI 2024，arXiv 2308.13537）](https://arxiv.org/abs/2308.13537) | 论文 | 清华深研院 + 腾讯；共享 + 任务专属嵌入；"全部前向、专属反向"门控；公开数据集 AUC 比 PLE 高约 0.002–0.004；腾讯广告对 MMoE GMV"显著提升"（无数字） |
| [On the Embedding Collapse When Scaling Up Recommendation Models（ICML 2024，arXiv 2310.04400）](https://arxiv.org/abs/2310.04400) | 论文 | 作者含腾讯 Junwei Pan、Jie Jiang 与清华龙明盛；嵌入坍缩；特征交互的双面效应；多嵌入；代码 thuml/Multi-Embedding |
| [RankUp（arXiv 2604.17878，v2 2026-04-21）](https://arxiv.org/abs/2604.17878) | 论文 | RankMixer 类骨干有效秩阻尼振荡；随机置换切 token、多嵌入、全局 token、预训练嵌入交叉、任务 token；每场景 10M→100M，2 层，MFU 23%；14 天 20% 流量：视频号 CTCVR +1.41%、GMV +3.41%；公众号 GMV +4.81%；朋友圈 GMV +2.21%（摘要）/ +2.12%（引言） |
| [Moira：Scenario- and Value-Aware Model Scaling for Ad Ranking on Heterogeneous Traffic（arXiv 2612.00834，2026-12-01）](https://arxiv.org/abs/2612.00834)；读取自 [alphaXiv](https://www.alphaxiv.org/abs/2612.00834) | 论文 | 上万个广告位（平台×场景×媒体）；头部 20% 请求贡献 80% 以上收入；MoMixer 场景门控与前缀；全量 100M / 轻量 35M，共享嵌入；价值 = 30 天收入 / 请求；参数 16.7 倍、资源 +11.7%；12 天 GMV +1.96%（高价值 +2.64%、低价值 +0.64%） |

## 3. 长序列与冷启动

| 来源 | 类型 | 要点 |
|---|---|---|
| [SIREN（arXiv 2605.25726，2026-05-25）](https://arxiv.org/abs/2605.25726)；读取自 [emergentmind](https://www.emergentmind.com/papers/2605.25726) | 论文 | 腾讯 + 厦门大学；ID + 前缀语义 ID + 相似度桶；语义 ID 倒排索引成本 −90% 以上；20% 流量对 SIM-Hard：朋友圈 +2.28%、公众号 +3.87%、视频号 +1.61%；低活跃用户约 1.7 倍、冷启动用户约 3.6 倍、首日新广告约 1.4 倍；页面称 2025-07 全量【待核实】 |
| [RALM（KDD 2019，arXiv 1906.05022）](https://arxiv.org/abs/1906.05022)；读取自 [ar5iv](https://ar5iv.labs.arxiv.org/html/1906.05022) | 论文 | 微信"看一看"（Top Stories）；全局/局部注意力；种子 K-means 20 簇；2018-11～12 A/B：曝光 +9.112%、CTR +1.09%、类目多样性 +8.435%、标签多样性 +15.938%；离线 AUC 0.6012 |

## 4. LLM 与生成式

| 来源 | 类型 | 要点 |
|---|---|---|
| [LEADRE（VLDB 2025，arXiv 2411.13789）](https://arxiv.org/abs/2411.13789)；读取自 [VLDB PDF](https://www.vldb.org/pvldb/vol18/p4763-he.pdf) | 论文 | 混元 1B；广告文本 → RQ-VAE 语义 ID；前缀树约束；eCPM DPO；近线推理；ARPU 分 25 组分配 GPU；16 张 A100 训练、数百张 L40S 推理；20% 流量：视频号 GMV +1.57%、朋友圈 +1.17%，作为排序特征视频号再 +1.43% |
| [GPR（arXiv 2511.10138，v3 2026-02-12）](https://arxiv.org/abs/2511.10138) | 论文 | 腾讯 + 清华；视频号广告，宣称全量；U/O/E/I 四类 token；RQ-Kmeans+；HSD/PTD/HTE；MTP 4 头、一年数据；VAFT；HEPO（K≈40 候选）；ARR；稀疏约 80B，稠密 0.02B–2B 扩展实验；HitR@100 18.98%→22.38%→27.32%；nDCG 0.3868→0.4413；线上 v0.1 GMV +2.11%、CTCVR +3.16%、CTR +1.69%、CVR +1.15%，新广告 +2.97%；v0.2–v0.5 +0.70%/+0.63%/+0.71%/+0.58%；无流量比例、p 值、延迟 |
| [OneRanker（arXiv 2603.02999）](https://arxiv.org/abs/2603.02999) | 论文 | 腾讯北京；视频号广告；三步（生成、多任务/目标感知、排序）；32 个伪物品 token；分布一致性损失；5%/20%/80% 阶段 GMV +0.41%（不显著）/+0.78%/+0.08%（不显著），之后 100% |
| [UniVA（arXiv 2605.05803，2026-05-07，v2 2026-07-29）](https://arxiv.org/abs/2605.05803) | 论文 | 视频号广告；商业语义 ID、生成即排序解码、价值感知约束服务；离线 HR@100 +37.04%；线上 GMV +1.5% |
| [HiGR（arXiv 2512.24787，CIKM 2026）](https://arxiv.org/abs/2512.24787) | 论文 | PCG；PCRQ-VAE、分层整屏解码、ORPO；5% 流量：停留 +1.03%、观看时长 +1.22%、播放 +1.73%、请求 +1.57%；P99 < 50ms；GPU 比 OneRec 少约 60%；离线推理 5 倍加速 |
| [TGR 技术报告（arXiv 2609.00986，2026-09）](https://arxiv.org/abs/2609.00986) | 论文 | PCG 新闻、视频、网文；CCFormer 训练比 HSTU 快 2.21 倍、GFLOPs 约一半，8 模块、维度 256，5 场景测试 2 个全量，视频 CTR +3.57%、广告收入 +1.71%；BARGE 19.91M，6% 流量 CTR +0.60%、点击用户 +1.34%、阅读时长 +1.70%；HiGR 广告收入 +0.56%；TGR-Reason 有效消费率 +1.75%、新用户曝光转化 +13.09% |
| [TGR-EvoDAG（arXiv 2610.32326，2026-10-26）](https://arxiv.org/abs/2610.32326) | 论文 | DAG 式多智能体代码进化；腾讯离线 Hit@1 +12.16%；线上 CTR +0.40%；Agent4Rec 模拟满意度 +19.7% |
| [TAAC 2025 技术报告（arXiv 2604.04976）](https://arxiv.org/abs/2604.04976)；读取自 [TAAC 2026 资料页](https://puiching-memory.github.io/TAAC_2026/papers/taac2025/) | 论文 | 全模态生成式推荐赛题；TencentGR-1M（约 100 万用户、478 万广告、66 万候选）与 TencentGR-10M（约 1,010 万用户、1,750 万广告、364 万候选）；6 族预计算嵌入含混元多模态 7B；前三名方案要点 |
| [WeMM-Embedding（arXiv 2608.24053）](https://arxiv.org/abs/2608.24053)；[TechNode 报道（2026-08-27）](https://technode.com/2026/08/27/wechat-team-open-sources-wemm-embedding-for-multimodal-search-and-recommendation/) | 论文 / 第三方 | 微信视觉团队开源 2B/4B/9B；称已用于视频号、公众号、朋友圈、电商；无推荐收益数字 |

## 5. 财报与官方

| 来源 | 类型 | 要点 |
|---|---|---|
| [2025 年全年及第四季度业绩（PR Newswire 亚洲）](https://en.prnasia.com/releases/apac/tencent-announces-2025-annual-and-fourth-quarter-results-525781.shtml) | 财报 | 2025 营销服务 1,450 亿元、+19%；Q4 411 亿元、+17%；AI 广告定向、"升级广告技术基础模型"、AIM+；广告加载率远低于同行；视频号总时长 +20% 以上，部分归因于升级的内容推荐算法；月活 14.18 亿 |
| [Q1 2026 电话会转录（stockanalysis.com）](https://stockanalysis.com/quote/hkg/0700/transcripts/609405-q1-2026/) | 第三方（转录） | 营销服务约 380 亿元、约 +20%；"运行时广告推荐模型升级为统一的 Transformer 架构"；视频号内容推荐模型扩参；AIM+ 约 30% 投放；视频号广告加载率 4%–5%；GPU 部署到广告是"短周期投资" |
| [2026 年第二季度业绩（PR Newswire 亚洲）](https://en.prnasia.com/releases/apac/tencent-announces-2026-second-quarter-results-543788.shtml) | 财报 | 营销服务 436 亿元、+22%；"AI 驱动的广告推荐模型（决定每次曝光给每个用户展示哪个广告）"；视频号时长 +20% 以上，"新的多变量内容排序系统"；月活 14.39 亿 |
| [2026 年第三季度业绩（腾讯官网 PDF）](https://static.www.tencent.com/website-2026-upload/Tencent-Announces-2026-Third-Quarter-Results-1800-6d9a2a.pdf)；数字读取自 [Marketing China 转述](https://marketingtochina.com/tencent-q3-2026-wechat-numbers-budget/) | 财报 / 第三方 | 营销服务 430 亿元、+19%；AI 驱动的广告与内容推荐、闭环营销；视频号广告曝光 +50% 以上（电话会转述）；月活 14.49 亿。官网 PDF 本轮未能直接读取 |
| [Q3 2026 资本开支报道（Substack）](https://456xresearch.substack.com/p/tencent-q3-ai-spending-erases-rmb) | 第三方 | 资本开支 814 亿元（仅标题，未核对原文）【待核实】 |
| [中央网信办：算法治理通报（2025-05-22）](https://www.cac.gov.cn/2025-05/22/c_1749536203490537.htm) | 官方 | 视频号"好友推荐 + 算法推荐"双重机制；《一图读懂微信视频号算法推荐》；"一键开启更多兴趣探索" |
| [2026 腾讯广告算法大赛结果（科技日报，2026-08-14）](https://www.stdaily.com/web/gdxw/2026-08/14/content_563845.html) | 第三方 | 赛题"面向大规模推荐的序列建模与特征交互的统一"；13,913 名选手、5,746 支队伍；KDD Cup 2026 收官 |

## 6. 核对后排除的非腾讯工作

检索中这些工作曾被误认为腾讯，核对后排除：

| 工作 | 实际归属 |
|---|---|
| [HoME（arXiv 2408.05430）](https://arxiv.org/abs/2408.05430) | 快手 |
| [Trinity（arXiv 2402.02842）](https://arxiv.org/abs/2402.02842) | 字节跳动（抖音） |
| [MDL（arXiv 2602.07520）](https://arxiv.org/abs/2602.07520) | 字节跳动（抖音搜索） |
| [Scaling Laws for Online Advertisement Retrieval（arXiv 2411.13322）](https://arxiv.org/abs/2411.13322) | 快手 |
| [OneModel（arXiv 2608.18606）](https://arxiv.org/abs/2608.18606)、[RED-Rec（arXiv 2510.14788）](https://arxiv.org/abs/2510.14788) | 小红书 |
| [GR4AD-X（arXiv 2610.38378）](https://arxiv.org/abs/2610.38378) | 快手 |
| [NEXT（arXiv 2607.24789）](https://arxiv.org/abs/2607.24789) | Meta |
| [D2Co（arXiv 2308.08120）](https://arxiv.org/abs/2308.08120) | 人民大学 + 华为（只用了微信视频号公开数据做离线实验） |
