# 字节跳动 / TikTok 推荐系统案例：来源清单

检索日期 2026-12-08。以字节跳动一手来源（论文、官方开源仓库、抖音和 TikTok 官方说明）为主；TikTok 美国合资公司的信息来自 TikTok 新闻室和主流科技媒体。字节跳动是非上市公司，没有财报口径的推荐收益数字，这是与 Meta、阿里、快手、Pinterest 案例最大的证据差别。"要点"一列只记录本案例引用的数字，方便追溯。

**读取说明**：arXiv 论文读的是 arXiv HTML 或 PDF 正文（部分为 ar5iv 镜像）。2026 年的若干论文页面没有列出机构，判断"属于字节"的依据写在"类型"一栏。【待核实】表示来源内部或来源之间存在矛盾，或正文未读到。

## 1. Monolith 与实时训练基础设施

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [Monolith: Real Time Recommendation System With Collisionless Embedding Table（arXiv 2209.07663）](https://arxiv.org/abs/2209.07663)，[CEUR 版](https://ceur-ws.org/Vol-3303/paper8.pdf) | 论文（RecSys 2022 ORSUM workshop），作者全部为字节跳动 | 2022-09 | 布谷鸟哈希无冲突嵌入表（两张表、两个哈希函数，查找和删除最坏 O(1)）；按不活跃时长过期、按出现次数准入（可配概率过滤）；Kafka 两条队列 + Flink 在线拼接（按请求键拼特征和行为，迟到行为先落磁盘 KV）；负采样 + 服务时 log odds 校正；训练 PS → 服务 PS：稀疏参数只推"本分钟被更新过的 ID"、分钟级，稠密参数天级、低峰同步；10 万 ID × 1024 维 ≈ 400 MB/分钟；PS 每天快照一次；MovieLens 哈希冲突率用户 7.73%、电影 2.86%；生产基线把 2⁴⁸ 的 ID 空间压到 2²⁵；Criteo 同步间隔 5 小时 / 1 小时 / 30 分钟，在线 AUC 79.66 / 79.78 / 79.80，批训练 79.42 / 79.44 / 79.43；广告模型 7 天线上 A/B，在线训练比批训练 AUC 高 14.0%–18.1%（7 日均值约 16.0%，本文计算）【"AUC 提升 16%"的口径论文未说明，见正文 §1.5】；可靠性估算：1,000 个 PS 分片、日故障率 0.01%、1,500 万 DAU，约 10 天坏一个分片、丢 1.5 万用户一天的更新，模型质量几乎无损；已落地 BytePlus Recommend |
| [bytedance/monolith（GitHub）](https://github.com/bytedance/monolith)，[README 镜像](https://cdn.jsdelivr.net/gh/bytedance/monolith@master/README.md) | 官方开源仓库 | 2022 起 | 基于 TensorFlow；无冲突嵌入表、实时训练、`MonolithModel` API、分布式异步训练 demo；Bazel 3.1.0 构建，仅支持 Linux；README 未写 TF 版本 |
| [Real-time Indexing for Large-scale Recommendation by Streaming Vector Quantization Retriever（arXiv 2501.08695）](https://arxiv.org/abs/2501.08695) | 论文，作者全部为字节跳动（北京） | 2025-01 | 流式 VQ：样本流入时实时给物品分簇，EMA 更新簇中心；新物品和冷门物品走单独候选流刷新索引；热度感知 + 扰动防止热门物品挤在同一簇；约 1.6 万簇、十亿级物品；**已替换抖音和抖音极速版的所有主要召回器**；线上观看时长 +0.0873%~+0.1270%【表格列对齐在抽取文本中有歧义，数字以原文为准】 |
| [MERGE: Next-Generation Item Indexing Paradigm for Large-Scale Streaming Recommendation（arXiv 2601.20199）](https://arxiv.org/abs/2601.20199) | 论文；摘要页未列机构，二手盘点归为字节【机构待核实】 | 2026-01 | 自适应从零建簇、监控簇占用、细簇层次合并成粗簇；称线上 A/B "关键业务指标显著提升"，未给数字 |

## 2. 排序骨干：RankMixer 家族

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [RankMixer: Scaling Up Ranking Models in Industrial Recommenders（arXiv 2507.15551）](https://arxiv.org/abs/2507.15551) | 论文，字节跳动 | 2025-07（结果更新于 2025-07-24） | 特征按语义分组切成 T 个 token；无参数多头 token mixing（H=T）+ 逐 token FFN；ReLU 路由稀疏 MoE，"稠密训练、稀疏推理"；16M 基线 → 1.1B：参数约 70 倍（摘要和引言写"两个数量级""100 倍以上"【不一致】）、FLOPs 107G→2106G、MFU 4.47%→44.57%、fp32→fp16、延迟 14.5→14.3ms；100M 量级对比 Finish AUC +0.64%（1B 为 +0.95%），Wukong +0.29%、DHEN +0.18%；消融：去 token mixing −0.50%、共享 FFN −0.31%；抖音信息流 8 个月 A/B：活跃天 +0.2908%、时长 +1.0836%，低活用户 +1.7412% / +3.6434%，高活 +0.1445% / +0.6259%；抖音极速版活跃天 +0.1968%、时长 +0.9869%；广告 AUC +0.73%、ADVV +3.90%；稀疏参数异步、稠密参数同步，数百 GPU |
| [TokenMixer-Large: Scaling Up Large Ranking Models in Industrial Recommenders（arXiv 2602.06563）](https://arxiv.org/abs/2602.06563) | 论文，字节跳动（AML） | 2026-02 | Mixing & Reverting、层间残差、辅助损失、逐 token SwiGLU、Pre-Norm RMSNorm、"稀疏训练、稀疏推理"的逐 token MoE + 共享专家；去掉 DCN、LHUC 等碎片算子；FP8 服务 1.7 倍；MFU 最高 60%；离线最大 15B（信息流广告）、在线 7B / 4B / 2B（广告 / 电商 / 直播）；1B 以上宽度、深度、扩展比需均衡；500M→2B 需约 60 天数据才收敛；线上：信息流广告 ADSS +2.0%（对 RankMixer-1B）、直播电商订单 +1.66%、人均 GMV +2.98%、直播收入 +1.4% |
| [Compute Only Once: UG-Separation for Efficient Large Recommendation Models（arXiv 2602.10455）](https://arxiv.org/abs/2602.10455) | 论文；摘要页未列机构，实验在抖音、红果、穿山甲、千川上，可判定为字节 | 2026-02（v2 2026-05） | 在 token mixing 里用掩码分离用户侧和物品侧信息流，用户侧 token 跨候选复用；信息补偿；W8A16 量化；推理延迟最多 −20%，线上业务指标无回退 |
| [MixFormer: Co-Scaling Up Dense and Sequence in Industrial Recommenders（arXiv 2602.14110）](https://arxiv.org/abs/2602.14110) | 论文，字节跳动 | 2026-02（v2 2026-07） | 一个模型同时做序列建模和稠密交叉：Query Mixer（HeadMixing + 逐头 SwiGLU）、逐头交叉注意力读行为序列、输出融合；UI 解耦版计算 −36%、服务提速 30% 以上；282M / 1,226M 稠密参数，序列 1 万；两周 A/B（基线 STCA→RankMixer，十亿参数以上）：抖音活跃天 +0.0415%、时长 +0.2799%，极速版 +0.0252% / +0.4105% |
| [MSN: A Memory-based Sparse Activation Scaling Framework for Large-scale Industrial Recommendation（arXiv 2602.07526）](https://arxiv.org/abs/2602.07526) | 论文，字节跳动（搜索、AML） | 2026 | 乘积键记忆（256² 槽、top-32）门控融合；激活 122M / 总参数 252M~1.19B；抖音搜索 A/B（基线为 RankMixer 生产模型）：活跃天 +0.0503%、观看时长 +0.2958%、换 query 率 −0.1337% |

## 3. 长序列

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [LONGER: Scaling Up Long Sequence Modeling in Industrial Recommenders（arXiv 2505.04421）](https://arxiv.org/abs/2505.04421) | 论文（RecSys 2025），字节跳动 | 2025-05 | 全局 token、token merge + InnerTrans、首层交叉因果注意力 + 后续自注意力、KV 缓存服务、全同步 GPU 训练（无外部 PS）、混合精度、重计算；序列约 1 万；token merge 省约 50% FLOPs；采样 40% 序列保留 95% 以上收益；AUC 与长度、参数、FLOPs 呈幂律（R² 0.987 / 0.967）；KV 缓存把吞吐损失从 −40% 降到 −6.8%；抖音广告 ADSS 直播 +1.063%、短视频 +2.097%、商城 +1.816%；抖音电商订单/人 直播 +7.92%、短视频 +4.61%；"部署在字节几十个场景" |
| [Make It Long, Keep It Fast: End-to-End 10k-Sequence Modeling at Billion Scale on Douyin Recommendation（arXiv 2511.06077）](https://arxiv.org/abs/2511.06077) | 论文（WWW 2026），字节跳动 | 2025-11 | STCA（目标对历史的堆叠交叉注意力，O(L)）；RLB 请求级批处理（同一用户样本合批，用户侧只算一次）：训练吞吐 2.2 倍（加核优化 5.1 倍）、PS CPU 减半；"稀疏训练、稠密推理"：训练平均约 2k、推理 1 万，拿到全量训练约 80% 的收益、约 1/3 算力；L 从 500 到 1 万 STCA FLOPs 增约 20 倍，Transformer 约 114 倍；离线 Finish AUC +0.49%（且去掉了 TWIN 检索）；一个月 A/B：抖音活跃 +0.1161%、停留时长 +0.9266%、完播 +3.3454%；极速版 +0.1281% / +0.8467% / +4.2275%；用户平均消费类目数 +1.6% |
| [SequenceO1: End-to-End Ultra-Long (100K) Sequence Modeling in Recommendation with Low-Rank Caching（arXiv 2609.08443）](https://arxiv.org/abs/2609.08443) | 论文（RecSys 2026），字节跳动 | 2026-09 | Sketch Attention：用可学习原型把 10 万条历史压成约 1K×128 的用户草图；最近 1 万条走 STCA、草图走另一路 STCA；草图按用户 / 模型版本 / 时间缓存；MRLB 多请求合批；理论 FLOPs 训练省约 50 倍、推理省约 64 倍；草图保留直接 10 万长度 STCA 约 83% 的收益；同预算下压缩方式对比：SA +1.07%、LONGER 式 query +0.78%、TWIN V2 式 K-means +0.30%；生产离线（对 STCA 10K + TWIN V2）Finish AUC +0.29%、Dislike +1.29%；一个月 A/B：抖音 30 天活跃 +0.1968%、时长 +1.4999%、完播 +2.3256%、评论 +3.5910%、不喜欢 −6.98%；极速版时长 +1.6655%、评论 +8.6132% |
| [Instance-as-Token Compression for Historical Sequences（IAT，arXiv 2604.08933）](https://arxiv.org/abs/2604.08933) | 论文；仅见二手盘点【未读正文，机构待核实】 | 2026-04 | 先把每次交互的多种特征压成一个实例嵌入再进序列模型 |

## 4. 统一架构与生成式

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [OneTrans: Unified Feature Interaction and Sequence Modeling with One Transformer in Industrial Recommender（arXiv 2510.26104）](https://arxiv.org/abs/2510.26104) | 论文（WWW 2026），字节跳动新加坡 / 杭州 + 南洋理工 | 2025-10 | S-token（行为序列，共享参数）+ NS-token（非序列特征，逐 token 参数）进一个因果 Transformer；金字塔堆叠（只让尾部 token 做 query）；跨请求 KV 缓存把每请求序列成本从 O(L) 降到 O(ΔL)；OneTransS 约 100M、OneTransL 330M；人均 GMV +5.68% |
| [OneTrans-V2: Unifying Retrieval, Pre-rank, and Fine-rank with One Transformer（arXiv 2609.28589）](https://arxiv.org/abs/2609.28589) | 论文，字节跳动全球电商推荐基础团队 | 2026-09 | 用户序列编码一次，召回 / 粗排 / 精排作为同一模型的三个任务、各自追加 token；精排在同一步里蒸馏给粗排；召回用 DCGR（先预测"决策前缀"再生成三层语义 ID）；GQA、门控注意力、稀疏 MoE、μP；SNT 训练提速 4.4 倍；一个 V2L 替换三模型级联：人均 GMV +9.74%、活跃天 +0.25%、同等硬件 QPS 3.2 倍；每请求 662 vs 275 GFLOPs |
| [GEAR: Generative End-to-end Ad Retrieval at Douyin（arXiv 2609.39327）](https://arxiv.org/abs/2609.39327) | 论文，字节跳动 | 2026-09 | 分词器、生成器、重排头联合训练；BasisVQ（Newton-Schulz 正交化的可学习基）、前缀感知 BasisRQ；三层码本 2048 / 512 / 128；重排头复用解码器输出区分同码物品；**作为新增一路召回**，不替换现有稠密召回；7 天、每组 5% 流量：ADSS +0.563%、ADVV +0.658%；冷启动激活率 +1.46%；KV 缓存束搜索、分钟级刷新索引、INT4 嵌入 |
| [Next-User Retrieval: Enhancing Cold-Start Recommendations via Generative Next-User Modeling（arXiv 2506.15267）](https://arxiv.org/abs/2506.15267) | 论文，字节跳动（上海） | 2025-06 | 反过来"给物品生成下一个用户"：物品特征作前缀、最近点赞评论用户作序列，生成下一个用户嵌入，HNSW 匹配；抖音 10% 用户、至少一周：DAU +0.0142%、发布 +0.1144%、互动 +7.05%（传统 Lookalike 互动 −3.18%） |
| [HLLM: Enhancing Sequential Recommendations via Hierarchical Large Language Models for Item and User Modeling（arXiv 2409.12740）](https://arxiv.org/abs/2409.12740)，[权重（Hugging Face）](https://huggingface.co/ByteDance/HLLM) | 论文 + 开源，字节跳动 | 2024-09 | 物品 LLM（文本 → [ITEM] 嵌入）+ 用户 LLM（嵌入序列 → 下一个嵌入）；TinyLlama-1.1B / Baichuan2-7B；Amazon Books R@10：HSTU-large（加负例）6.49、HLLM-7B 9.39；Pixel8M R@10 6.129 vs HSTU 4.848；工业数据 AUC 1B→7B 0.7458→0.7533；数据效率为 ID 模型的 1/6~1/4；物品嵌入入库时算、用户嵌入每天刷新；线上（排序、判别式晚融合）关键指标 +0.705%（未写产品名） |
| [HLLM-Creator: Hierarchical LLM-based Personalized Creative Generation（arXiv 2508.18118）](https://arxiv.org/abs/2508.18118) | 论文，字节跳动 | 2025-08 | 把 HLLM 的用户表示用于个性化广告创意生成【本轮只读摘要】 |
| [R³-VAE: Reference Vector-Guided Rating Residual Quantization VAE for Generative Recommendation（arXiv 2604.11440）](https://arxiv.org/abs/2604.11440) | 论文；摘要页未列机构，场景为今日头条，可判定为字节 | 2026-04 | 参考向量锚定 + 点积评分防码本塌缩；今日头条 MRR +1.62%、人均停留 +0.83%；用语义 ID 替换 CTR 模型的物品 ID，内容冷启动 +15.36% |
| [Deep Retrieval: Learning A Retrievable Structure for Large-Scale Recommendations（arXiv 2007.07203）](https://arxiv.org/abs/2007.07203) | 论文，字节跳动 | 2020-07（2021 修订） | D 层 × K 节点路径结构，每物品 J 条路径；EM 交替学习网络和物品到路径映射；路径大小惩罚 f(\|c\|)=\|c\|⁴/4；束搜索亚线性；"部署在数亿物品的线上系统，显著优于调好的 ANN"【本轮未读到线上数字】 |
| [LEMUR: Large scale End-to-end MUltimodal Recommendation（arXiv 2511.10962）](https://arxiv.org/abs/2511.10962) | 论文，字节跳动 | 2025-11 | 多模态编码器与 RankMixer 排序模型端到端联合训练；记忆库缓存文档表示（一个月）；只对 20% 样本做前后向；稠密参数 92M→139M；抖音搜索离线 QAUC 对线上 RankMixer+LONGER +0.81%；14 天 A/B 换 query 率 −0.843%【正文另一处写作 TikTok 搜索，场景待核实】；已全量 |
| [Douyin Multimodal Embedding (DME) Technical Report（arXiv 2608.02148）](https://arxiv.org/abs/2608.02148) | 技术报告，字节跳动抖音搜索多模态团队 + 人大 | 2026-08 | 2B / 9B 多模态嵌入；用于生成式搜索、图搜、AI 搜索，并作搜索排序特征；线上 LT +0.1% |
| [HAP: Not All Candidates are Created Equal: A Heterogeneity-Aware Approach to Pre-ranking（arXiv 2603.03770）](https://arxiv.org/abs/2603.03770) | 论文（WWW 2026）；摘要页未列机构，部署在今日头条 | 2026-03 | 难易样本分路径优化 + 级联路由；今日头条运行 9 个月：时长 +0.4%、活跃天 +0.05%，不增算力 |

## 5. 官方说明与产品、监管

| 来源 | 类型 | 日期 | 要点 |
|---|---|---|---|
| [How TikTok recommends videos #ForYou](https://newsroom.tiktok.com/how-tiktok-recommends-videos-for-you/?lang=en) | TikTok 官方博客 | 2020-06-18 | 信号：互动（点赞、分享、关注、评论、创作）> 视频信息（字幕、音乐、话题）> 设备和账户设置（权重低）；看完一条长视频是强信号；粉丝数不是直接因素；不连推同一音乐或作者 |
| [Introduction to the TikTok recommendation system（透明度中心）](https://www.tiktok.com/transparency/recommendation-system/) | TikTok 官方 | 未标日期（2026 检索） | 五步：选视频 → 预测（点赞、分享、评论、划走、不感兴趣、关注、完播、收藏、观看一定时长、点音乐）→ 合成一个总分排序 → 相似度检查（替换与邻居太像的）→ 规则；月活"超过 10 亿" |
| [抖音开放日公开算法原理（新华网）](https://www.xinhuanet.com/tech/20250416/cb30d07cc64f497b938b82f551204e05/c.html)，[界面新闻](https://m.jiemian.com/article/12620673.html) | 官方活动的媒体报道 | 2025-04-15 | 召回、过滤、排序；协同过滤、双塔召回、Wide&Deep；预估完播、评论、点赞、对作者的长期消费、分享、跟拍，"计算价值总和"；"几乎不依赖打标签"；"用户长期价值"是北极星指标；多目标模型有专门的探索维度；多样性打散、多兴趣召回、扶持小众兴趣、随机推荐、社交扩展、搜推联动；未公开公式和权重 |
| [How TikTok Reels You In（纽约时报）](https://www.nytimes.com/2021/12/05/technology/tiktok-algorithm.html) | 媒体报道泄露的内部文档 | 2021-12-05 | 报道称价值公式形如 Plike×Vlike + Pcomment×Vcomment + Eplaytime×Vplaytime + Pplay×Vplay【二手；字节未确认，本轮未读到原文】 |
| [Announcement from the new TikTok USDS Joint Venture LLC](https://newsroom.tiktok.com/announcement-from-the-new-tiktok-usds-joint-venture-llc?lang=en) | TikTok 官方 | 2026-01-23 | 合资公司"将用美国用户数据重训、测试和更新内容推荐算法"，算法放在 Oracle 美国云；Silver Lake、Oracle、MGX 各 15%，字节保留 19.9% |
| [Here's what you should know about the US TikTok deal（TechCrunch）](https://techcrunch.com/2025/12/30/heres-whats-you-should-know-about-the-us-tiktok-deal) | 媒体 | 2025-12-30 | 白宫官员称美国方可从字节租用（lease）算法；Oracle 复制并重训一个美国版本；字节无权访问美国用户数据、不影响美国算法【"租用"与"复制"的法律安排以官方文件为准】 |

## 6. 用于对比的其他案例

- 本仓库 [Meta 案例](../meta/README.md)、[阿里巴巴案例](../alibaba/README.md)、[Pinterest 案例](../pinterest/README.md)；快手案例见 PR #9（合并后位于 [../kuaishou/](../kuaishou/README.md)）。
- 快手 UniFormer（[arXiv 2606.27058](https://arxiv.org/abs/2606.27058)）：与 MixFormer 思路相近的统一排序骨干，作者全部为快手；用于第 10 节对比。
