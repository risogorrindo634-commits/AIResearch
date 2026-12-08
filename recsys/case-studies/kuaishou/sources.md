# 快手推荐系统案例：来源清单

检索日期 2026-12-08。以快手一手来源为主（arXiv 论文、快手科技季度业绩公告）；技术沙龙的媒体报道只用于发布时间和发布会口径，标为"媒体"；第三方复现标为"第三方"。"要点"一列只记录本案例引用的数字，方便追溯。【待核实】表示来源内部或来源之间存在矛盾，或本轮未逐篇核对原文。

**归属说明**：OneRec 系列论文署名多为 "OneRec Team"，arXiv 摘要页不列单位；本文依据正文描述的部署场景（快手主站、极速版、Kwai）归为快手。RecoGEM 为港大、快手、人大、北大合作。

## 1. OneRec 系列

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [OneRec（arXiv 2502.18965）](https://arxiv.org/abs/2502.18965) | 论文 | 2025-02-26 | 编码器-解码器 + 稀疏 MoE；会话级生成；IPA（DPO + 奖励模型）；主站观看时长 +1.6% |
| [OneRec 技术报告（arXiv 2506.13695）](https://arxiv.org/abs/2506.13695)（[PDF v1](https://arxiv.org/pdf/2506.13695v1)） | 论文 | 2025-06-16（v4 2025-09-16） | 0.015B / 0.121B / 0.935B / 2.633B；RQ-Kmeans 3 × 8,192，重建 loss 比 RQ-VAE −25.18%；miniCPM-V-8B 1,280 token → QFormer 4 token；四路用户编码（20 / 256 / 终身 10 万→2,000 + QFormer 128）；每天 180 亿样本、540 亿 token；90 台 8 卡；MFU 训练 23.7%（原 4.6%）、推理 28.8%（原 11.2%）【结论处为 28.6%】；OPEX 10.6%；级联 >50% 服务资源用于通信与存储；L20 + TensorRT；RSFT 前 50%；RL 1% 用户、每请求 512；ECPO δ=0.1；格式奖励 +0.13%；产业奖励爆款曝光 −9.59%；P-Score RL 主站停留 +0.26%；pass@32/128/512 RL 增益 +0.49% / +0.38% / +0.09%；单目标 RL 视频播放 −9.87%；组大小 512 最佳 +1.82%；特征扩展 P-Score +28.88%；码本 8K→32K +4.75%；2.6B 语义 ID 输入 ≈ 稀疏 ID（+1.74%）；5% 流量一周、约 4 亿日活；纯生成停留 +0.01% / +0.06%，加奖励模型 +0.54% / +1.24%；LT7 +0.05% / +0.08%；观看时长 +1.98%、点赞 +2.43%、关注 +3.24%、评论 +5.27%、转发 +5.90%；25% 请求（含降级流量）；本地生活 GMV +21.01%、订单 +17.89%、100% 流量；显著性门槛停留 0.1%、LT7 0.01% |
| [OneRec-V2（arXiv 2508.20900）](https://arxiv.org/abs/2508.20900)（[HTML](https://arxiv.org/html/2508.20900v1)） | 论文 | 2025-08 | 懒惰解码器；KV 共享、GQA KV 94M→7M；计算 −94%、训练资源 −90%、同预算 16 倍参数；稠密 0.1B/1B/2B/4B/8B loss 3.57/3.27/3.23/3.20/3.19，4B MoE（0.5B 激活）3.22，"不严格遵循 scaling law"；时长分桶百分位奖励（前 25% 正、不喜欢 −1）；GBPO；对 V1：主站停留 +0.467%、LT7 +0.069%、观看时长 +1.367%，极速版 +0.741%、+0.034%、+0.762%；1B、上下文 3,000、束宽 512、L20、36ms、MFU 62%；冷启动播放 −44.704% / −36.730%，聚集度 +11.692% / +7.933% |
| [OneRec-Think（arXiv 2510.11639）](https://arxiv.org/abs/2510.11639)（[PDF v2](https://arxiv.org/pdf/2510.11639v2)） | 论文 | 2025-10-13 | Qwen3-8B（工业）/ 1.7B（公开）；物品对齐、推理激活、推理增强；Think-Ahead 离线前缀 + 在线补完；1.29% 流量一周，停留 +0.159%、观看时长 +0.169%、转发 +0.758% |
| [OpenOneRec（arXiv 2512.24762）](https://arxiv.org/abs/2512.24762) | 论文 | 2025-12 | 1.7B / 8B（Qwen3），Standard / Pro；RecIF-Bench 8 项任务；Amazon 10 数据集 Recall@10 平均 +26.8%；MMLU-Pro 0.7235→0.5204、IFEval 0.8577→0.7634；【开放数据规模 9,600 万 / 16 万 vs 1.2 亿 / 20 万，不一致】；无线上结果 |
| [OpenOneRec GitHub](https://github.com/Kuaishou-OneRec/OpenOneRec) | 代码 | 2025-12 | 训练与评测代码 |
| [OneReason（arXiv 2606.06260）](https://arxiv.org/abs/2606.06260) | 论文 | 2026-06-04 | 承认 OneRec-Think、OpenOneRec 思考模式不优于非思考模式；物品 token 感知预训练、三层认知 CoT、先专精后统一 RL；摘要无数字 |
| [KUAISHOU Explorer LLM-Rec Challenge 2026（arXiv 2609.39828）](https://arxiv.org/abs/2609.39828) | 论文 | 2026-09 | 与 SIGIR 2026 联合；OneReason-0.8B / 8B-pretrain（Qwen3，>5,000 亿 token）；50 万用户、约 7.33 亿条记录、3,590 万物品语义；2,031 人、1,206 队；OneRec 系列"广泛部署"、OneReason 已部署在广告；【SFT 样本 944,802 vs 792,797，不一致】 |
| [Multi-Decoder OneRec（arXiv 2607.26500）](https://arxiv.org/abs/2607.26500)（[HTML](https://arxiv.org/html/2607.26500)） | 论文 | 2026-07（KDD 2027） | 全部作者来自快手；LoRA 秩 32；配额 86/85/85/256；Recall@512 +1.69% ~ +5.62%；Kwai 巴西 7 天：使用时长 +0.37%、7 日留存 +0.19%、冷启动 +2.09%；生成式召回占总曝光 57%；Kwai26：2026-05-02 至 06-30，13.1 亿条记录、2,503 万带语义 ID 物品、5 万测试用户 |
| [RecoGEM（arXiv 2611.12296）](https://arxiv.org/abs/2611.12296)（[HTML](https://arxiv.org/html/2611.12296)） | 论文 | 2026-11-10 | 港大、快手、人大、北大；上线 9 个月以上；OneRec-V1/V2、OneModel、UniSearch 等 10 多个模型家族；约 4 亿日活；集群峰值 6 万 QPS、P99 <80ms；平均 MFU 55.3%；OneModel（0.2B）P99 30.8ms、1,053 QPS、2.88 倍；OneRec-V2（4B）61.5ms、526 QPS、1.84 倍；行分块 7.2–9.4 倍；按步编译 39.5→30.4ms；两阶段 top-K 1.40–2.24 倍 |

## 2. One 系列在其他业务

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [OneLoc（arXiv 2508.14646）](https://arxiv.org/abs/2508.14646) | 论文 | 2025-08 | 本地生活；地理感知语义 ID（3 × 8,192）、地理感知自注意力、邻近提示；地理 + GMV 奖励 DPO；A10，MFU 25%；10% 流量 A/B：GMV +21.016%、订单 +17.891%、付费用户 +18.585%、新付费用户 +23.027%；现全量 |
| [OneMall（arXiv 2601.21770）](https://arxiv.org/abs/2601.21770) | 论文 | 2026-02-02（v2） | 商品卡、短视频、直播；Res-Kmeans + FSQ（4,096）；QFormer；排序模型作 RL 奖励；GMV +14.7% / +10.3% / +4.9%；约 4 亿日活 |
| [OneSearch（arXiv 2509.03236）](https://arxiv.org/abs/2509.03236)（[HTML v4](https://arxiv.org/html/2509.03236v4)） | 论文 | 2025-09（v4 2025-09-30） | KHQE、多视角行为注入、PARS；订单 +3.22%、商品 CTR +1.67%、买家 +2.40%；OPEX −75.40%；MFU 3.26%→27.32%；详情页全量、商城 50%、首页 20% |
| [OneSearch-V2（arXiv 2603.24422）](https://arxiv.org/abs/2603.24422) | 论文 | 2026-03 | Qwen3-32B 关键词 CoT 缓存；自蒸馏；TPMA-GRPO；对 V1：商品 CTR +3.98%、PV CVR +2.90%、订单 +2.11%、GMV +3.45%；【摘要与正文数字有互换】 |
| [OneSug（arXiv 2506.06913）](https://arxiv.org/abs/2506.06913) | 论文 | 2025-06 | 电商搜索联想；全量一个月以上；CTR +2.01%、订单 +2.04%、收入 +1.69%；响应时间 −43.21% |
| [GR4AD（arXiv 2602.22732）](https://arxiv.org/abs/2602.22732) | 论文 | 2026-02-26（v3 2026-04-02） | UA-SID、LazyAR、VSL、RSPO、动态束宽；4 亿以上用户；广告收入最高 +4.2%（对 DLRM） |
| [TAGR（arXiv 2608.24034）](https://arxiv.org/abs/2608.24034) | 论文 | 2026-08 | 快手 + 清华；直播电商广告生成式召回；10% 流量：收入 +16.1%、冷启动直播 +18.4%；OneRec-V2 同场景 +6.1%；单卡 L20 >2,500 QPS、<100ms |
| [GoalRank（arXiv 2509.22046）](https://arxiv.org/abs/2509.22046) | 论文 | 2025-09 | 快手 + 国科大；单生成器大排序模型；N=120、L=6；混合版全量；延迟 34.235→18.611ms；观看时长 +0.111%（混合）/ +0.197%（纯） |

## 3. 生成式之前的快手

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [TWIN（arXiv 2302.02352）](https://arxiv.org/abs/2302.02352) | 论文 | 2023-02（KDD 2023） | CP-GSU 一致性检索；GSU 1 万条、ESU top-100；计算瓶颈 −99.3%；3.46 亿日活、每天 462 亿样本、峰值每秒 3,000 万视频；对 SIM hard 观看时长 +4.893% / +3.712% / +6.249%，对 SIM soft +2.778% / +1.374% / +2.705%；AUC 0.7962 vs SIM soft 0.7939 |
| [TWIN V2（arXiv 2407.16357）](https://arxiv.org/abs/2407.16357) | 论文 | 2024-07（CIKM 2024） | 上限 10 万条；按完播率分 5 组；簇最大 20；压到约 10%；两周重聚类；对 TWIN 观看时长 +0.672% / +0.800% / +0.728%；约 4 亿日活；【"可达 10⁶"未在实验中验证】 |
| [MARM（arXiv 2411.09425）](https://arxiv.org/abs/2411.09425) | 论文 | 2024-11（CIKM 2025） | 缓存注意力结果；L=4、n=6,000、约 60TB、约 120 万元/年；FLOPs 105 亿→2.38 亿；人均使用时长 +2.079%，累计 >5%；每天 500 亿以上样本 |
| [KuaiFormer（arXiv 2411.10057）](https://arxiv.org/abs/2411.10057) | 论文 | 2024-11 | 2024-05 上线；256 条行为压到约 55 token；多兴趣查询；单列观看时长 +0.360%、使用时长 +0.184% |
| [QARM（arXiv 2411.11739）](https://arxiv.org/abs/2411.11739) | 论文 | 2024-11 | 2024-03 起部署；物品对齐 + VQ / RQ 码（K=25、L=6）；广告冷启动收入 +9.704% / +9.555%；电商 GMV +2.296% / +1.568% |
| [QARM V2（arXiv 2602.08559）](https://arxiv.org/abs/2602.08559) | 论文 | 2026-02 | 推理式用户序列建模；【本轮未核对线上数字】 |
| [PEPNet（arXiv 2302.01115）](https://arxiv.org/abs/2302.01115) | 论文 | 2023-02（KDD 2023） | EPNet + PPNet；3 亿以上日活；多任务指标 +1% 以上 |
| [HoME（arXiv 2408.05430）](https://arxiv.org/abs/2408.05430) | 论文 | 2024-08 | 专家塌缩（>90% 零激活）、退化、欠拟合 |
| [Persia（arXiv 2111.05897）](https://arxiv.org/abs/2111.05897) | 论文 | 2021-11 | 混合同步/异步训练，100 万亿参数 |
| [POSO（arXiv 2108.04690）](https://arxiv.org/abs/2108.04690) | 论文 | 2021-08 | 冷启动个性化模块【本轮未核对数字】 |
| [D2Q（arXiv 2206.06003）](https://arxiv.org/abs/2206.06003) | 论文 | 2022-06 | 时长去混淆 |
| [RLUR（arXiv 2302.01724）](https://arxiv.org/abs/2302.01724) | 论文 | 2023-02（WWW 2023） | 留存 RL |
| [两阶段约束 Actor-Critic（arXiv 2302.01680）](https://arxiv.org/abs/2302.01680) | 论文 | 2023-02 | 时长 + 互动约束 |

## 4. 财报与活动

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [快手 2025Q3 业绩公告](https://ir.kuaishou.com/news-releases/news-release-details/kuaishou-technology-announces-third-quarter-2025-unaudited/) | 财报 | 2025-11 | OneRec 带来国内线上营销收入约 4%–5% 额外增长；商城信息流 GMV 高个位数增长；OneSearch 商城搜索订单近 5%；日活 4.162 亿；线上营销 201 亿元 +14.0% |
| [快手 2025Q4 及全年业绩公告](https://kuaishou.gcs-web.com/news-releases/news-release-details/kuaishou-technology-announces-fourth-quarter-and-full-year-2025) | 财报 | 2026-03-25 | 生成式推荐与智能出价带来国内营销收入约 5% 增长；OneSearch 订单近 3%；日活 4.077 亿；线上营销 236 亿元 +14.5% |
| [快手 2026Q2 业绩公告](https://technode.global/prnasia/kuaishou-technology-announces-second-quarter-and-interim-2026-unaudited-financial-results/) | 财报 | 2026-08-19 | 生成式推荐与智能出价推广到更多场景（无数字）；日活 4.123 亿；线上营销 206 亿元 +4.4% |
| [快手 2026Q3 业绩公告（中文 PDF）](https://ir.kuaishou.com/zh-hans/node/11901/pdf) | 财报 | 2026-11-19 | GoalRank 提升时长（无数字）；未出现 OneRec；日活 4.173 亿、月活 8.185 亿；线上营销 179 亿元 −11.1%；总收入 316 亿元（上年同期 356 亿元） |
| [智东西：快手技术沙龙（新浪转载）](https://finance.sina.com.cn/stock/t/2025-10-26/doc-infvesvs4872415.shtml) | 媒体 | 2025-10-26 | OneRec 落地主站、极速版、电商；端到端多目标融合排序极速版停留约 +2%、7 日留存 +3‰ 以上；OneSearch 订单 +3.22%、成本 −75% |
| [中国证券网：快手技术沙龙第四期](https://www.cs.com.cn/ssgs/07/2026/06/16/detail_2026061610018634.html) | 媒体 | 2026-06-16 | OneReason、Pool-Rec、OneSearch V2、GR4AD；GR4AD 在广告平台全面落地；均无数字 |

## 5. 第三方

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [生成式推荐冷启动复现（arXiv 2603.29845）](https://arxiv.org/abs/2603.29845) | 第三方 | 2026-03 | SFT 后加 RL 轻微降低物品冷启动 Recall@10（OneRec −4.4%、TIGER −6.5%）（引自仓库 [电信专题笔记](../../applications/telecom-research-notes/03_generative_recommendation.md)） |
