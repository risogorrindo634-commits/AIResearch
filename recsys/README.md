# 用户行为预测与推荐系统：突破性想法与成果（2016–）

> 最后更新：2026-12-14 · 总体判断：推荐系统在 2016 年后经历了三次范式转变——**深度化**（2016–2018，Wide&Deep、YouTube DNN）、**以用户行为序列为中心**（2018–2022，DIN → SIM → 长序列）、**大模型化与生成式**（2023–，TIGER、HSTU、OneRec、GEM）。当前最重要的问题是：生成式、可扩展的"推荐基础模型"能否以可接受的推理成本全面取代多阶段级联系统。到 2026 年底，快手、Meta、字节、美团、X 都已有生产级部署，但公开证据几乎全部来自各公司自报。

## 1. 范围与阅读方式

**关注**：预测用户下一步行为（点击、观看、购买、停留、留存）并据此推荐的模型、算法与系统。时间从 2016 年开始；更早的开创性工作在第 2 节简述。

**不包括**：纯搜索排序（除非方法通用）、广告竞价机制设计、推荐伦理与监管（只在相关处提及）。

**组织方式**：按技术方向分 14 个子目录，每个子目录一份 `README.md`，统一包含：一句话判断、要解决的问题、关键工作表（年份/机构/核心想法/意义/来源链接）、思想脉络、争论与局限、开放问题。

**证据可信度**：学术离线提升与工业线上 A/B 的可信度差别很大，阅读前建议先看 [13-评估与可复现性](13-evaluation-reproducibility/) 中的证据分级。沿用仓库约定，单一或二手来源、未核实的链接与数字标注【待核实】。

## 2. 开创性前史（2016 年前，简述）

| 年份 | 工作 | 为什么仍然重要 |
|---|---|---|
| 1994 | GroupLens 协同过滤 | "相似用户喜欢相似物品"的起点 |
| 2003 | Amazon Item-to-Item CF [DOI](https://doi.org/10.1109/MIC.2003.1167344) | 第一个大规模工业推荐算法，物品相似度可离线预计算，至今仍是召回的基础一路 |
| 2006–2009 | Netflix Prize | 百万美元竞赛让推荐成为机器学习主流问题；证明了矩阵分解和模型集成的威力，也暴露了"离线 RMSE 提升 ≠ 产品价值"（获胜方案未被完整部署） |
| 2008 | 隐式反馈 MF（Hu, Koren, Volinsky） | 从评分预测转向点击/观看等隐式行为，这才是工业推荐的真实数据形态 |
| 2009 | 矩阵分解技术（Koren 等）[DOI](https://doi.org/10.1109/MC.2009.263) | 用户/物品隐向量 + 内积，奠定"嵌入"思想，双塔模型是其直接后代 |
| 2009 | BPR [arXiv](https://arxiv.org/abs/1205.2618) | 成对排序损失，隐式反馈 Top-K 推荐的标准训练目标 |
| 2010 | Factorization Machines [DOI](https://doi.org/10.1109/ICDM.2010.127) | 稀疏特征的二阶交叉，深度 CTR 模型的祖先 |
| 2010 | LinUCB [arXiv](https://arxiv.org/abs/1003.0146) | 上下文老虎机做新闻推荐，探索-利用与离线回放评估 |
| 2010 | YouTube 推荐系统 [DOI](https://doi.org/10.1145/1864708.1864770) | 早期大规模视频推荐的工程实践 |
| 2013–2014 | Google FTRL [DOI](https://doi.org/10.1145/2487575.2488200)、Facebook GBDT+LR [DOI](https://doi.org/10.1145/2648584.2648589) | 超大规模在线 CTR 预估的工业范式 |

## 3. 总时间线（2016–2026）

| 年份 | 里程碑 | 方向 |
|---|---|---|
| 2016 | Wide & Deep（Google）；YouTube 深度推荐两阶段架构；GRU4Rec；"推荐即处理"因果框架；HNSW | [01](01-deep-ctr-feature-interaction/) [05](05-retrieval-two-tower-ann/) [03](03-sequential-recommendation/) [11](11-debiasing-causal/) |
| 2017 | DeepFM、DCN；FAISS | [01](01-deep-ctr-feature-interaction/) [05](05-retrieval-two-tower-ann/) |
| 2018 | **DIN**（目标注意力）；**ESMM、MMoE**（多任务）；SASRec；PinSage；TDM；DPP 多样化；xDeepFM | [02](02-user-behavior-modeling/) [06](06-multi-task-multi-scenario/) [03](03-sequential-recommendation/) [04](04-graph-recommendation/) [12](12-reranking-diversity/) |
| 2019 | DIEN、BST、MIMN；BERT4Rec；YouTube 离策略 REINFORCE；采样偏差修正双塔；MIND；DLRM；PAL；"Are We Really Making Much Progress?" | [02](02-user-behavior-modeling/) [10](10-rl-bandits/) [05](05-retrieval-two-tower-ann/) [13](13-evaluation-reproducibility/) |
| 2020 | **SIM**（万级长序列）；PLE；LightGCN；DCN-V2；"On Sampled Metrics"；NCF vs MF 再审视；对比学习序列推荐 | [02](02-user-behavior-modeling/) [06](06-multi-task-multi-scenario/) [04](04-graph-recommendation/) [13](13-evaluation-reproducibility/) |
| 2021 | Deep Retrieval；STAR 多场景；SGL；Persia | [05](05-retrieval-two-tower-ann/) [06](06-multi-task-multi-scenario/) [14](14-systems-infra/) |
| 2022 | Monolith 实时训练；P5；SimGCL；D2Q 时长去偏；DHEN；PinnerFormer | [14](14-systems-infra/) [08](08-llm-for-recsys/) [11](11-debiasing-causal/) |
| 2023 | **TIGER**（语义 ID 生成式检索）；TWIN；PEPNet；TALLRec；LLM 用户模拟器；嵌入塌缩；序列推荐 scaling law | [07](07-generative-recommendation/) [02](02-user-behavior-modeling/) [08](08-llm-for-recsys/) [09](09-scaling-laws/) |
| 2024 | **HSTU**（1.5 万亿参数、推荐 scaling law）；**Wukong**；TWIN V2；HLLM | [07](07-generative-recommendation/) [09](09-scaling-laws/) |
| 2025 | **OneRec**（快手端到端生成式推荐替代级联）、OneRec-V2；RankMixer、OneTrans；LUM；MTGR；Netflix 推荐基础模型；**Meta GEM** | [07](07-generative-recommendation/) [09](09-scaling-laws/) [06](06-multi-task-multi-scenario/) |
| 2026 | X 开源 Grok 驱动的信息流排序器（1 月）；LLaTTE、ULTRA-HSTU（Meta）；合成数据推荐 LLM scaling law；OneReason（推荐+推理，6 月）；Multi-Decoder OneRec + Kwai26 数据集（7 月）；GEM 规模化（10 月）；RecoGEM 生成式推荐服务系统（11 月） | [07](07-generative-recommendation/) [09](09-scaling-laws/) [08](08-llm-for-recsys/) [14](14-systems-infra/) |

## 4. 子目录索引

| # | 方向 | 核心问题 | 代表工作 | 当前状态 |
|---|---|---|---|---|
| 01 | [深度 CTR 与特征交叉](01-deep-ctr-feature-interaction/) | 稀疏特征如何交叉 | Wide&Deep、DeepFM、DCN-V2、Wukong、RankMixer | 结构红利见顶，转向可扩展骨干 |
| 02 | [用户行为序列建模](02-user-behavior-modeling/) | 如何从历史行为预测下一次行为 | DIN、SIM、TWIN、LLaTTE | 收益最确定；前沿是终生序列 + 大用户模型 |
| 03 | [序列与会话推荐](03-sequential-recommendation/) | 预测下一个物品 | GRU4Rec、SASRec、BERT4Rec | 学术结构收敛，范式并入生成式 |
| 04 | [图推荐](04-graph-recommendation/) | 利用高阶连通性 | PinSage、LightGCN、SimGCL | 成熟组件，不再是主线 |
| 05 | [召回：双塔与 ANN](05-retrieval-two-tower-ann/) | 亿级候选中快速检索 | YouTube DNN、双塔 logQ、TDM、HNSW | 双塔仍是主力，正被生成式检索挑战 |
| 06 | [多任务、多目标、多场景](06-multi-task-multi-scenario/) | 同时优化多个行为目标 | ESMM、MMoE、PLE、GEM | 向中心化基础模型统一 |
| 07 | [生成式推荐](07-generative-recommendation/) | 用一个生成模型端到端推荐 | TIGER、HSTU、OneRec | **当前最重要的范式转变** |
| 08 | [LLM 用于推荐与用户模拟](08-llm-for-recsys/) | 引入世界知识与语言能力 | P5、TALLRec、HLLM、RecAgent | 作为推荐器弱，作为增强器/骨干/模拟器有价值 |
| 09 | [Scaling Law 与大推荐模型](09-scaling-laws/) | 推荐能否随算力持续变好 | Wukong、HSTU、LLaTTE、ULTRA-HSTU | 已证实存在，焦点转向效率 |
| 10 | [强化学习与长期价值](10-rl-bandits/) | 探索、长期留存、偏好对齐 | LinUCB、YouTube REINFORCE、OneRec RL | 从局部应用走向生成式后训练 |
| 11 | [去偏与因果推断](11-debiasing-causal/) | 数据由系统自己选择 | IPS/DR、PAL、D2Q | 位置去偏成标配，生成式时代问题待解 |
| 12 | [重排、列表与多样性](12-reranking-diversity/) | 整个列表的最优组合 | DPP、PRM、会话级生成 | 被生成式会话生成吸收 |
| 13 | [评估与可复现性](13-evaluation-reproducibility/) | 进步是真是假 | Dacrema 2019、Sampled Metrics | 阅读其他目录前的必读 |
| 14 | [系统与基础设施](14-systems-infra/) | 嵌入表、实时、GPU 效率 | DLRM、Monolith、RecoGEM | 从参数服务器走向 LLM 式训练与专用服务 |

## 5. 跨方向的大趋势

1. **从"特征工程"到"序列与表示"**：2016 年的工业模型依赖成百上千个人工特征；2024 年后的主流方向是直接吃原始行为序列（HSTU、X 的 Grok 排序器声称不使用手工相关性特征）。
2. **从"多阶段级联"到"端到端统一"**：召回、排序、重排各自为政的架构正在被单一生成模型挑战（OneRec）。驱动力不仅是效果，还有成本：OneRec 报告运营成本降至传统链路的 10.6%。
3. **从"小模型"到"推荐基础模型"**：推荐模型首次出现可靠的 scaling law；中心化大模型 + 向下游迁移（Meta GEM、Netflix、LUM）成为头部公司的共同形态。
4. **ID 与语义的融合**：随机 ID → 语义 ID → 语义 ID 注入 LLM 词表，协同信号与内容/世界知识在同一模型中结合。
5. **LLM 方法论整体迁移**：预训练 → SFT → 奖励模型 → GRPO/DPO 对齐 → 推理（OneReason），以及 MFU、KV cache、专用推理服务等系统方法。
6. **评估的谦逊**：每一轮热潮（深度 CTR 结构、GNN、对比学习、LLM 推荐）都伴随学术离线提升的夸大；工业线上证据可信但几乎不可复现。

## 6. 中国公司的突出角色
这一领域与 LLM 前沿最大的不同之一，是中国公司贡献了大量开创性工作：阿里（DIN、DIEN、SIM、ESMM、TDM、STAR、LUM）、快手（TWIN、PEPNet、D2Q、OneRec 系列、RecoGEM）、字节（Deep Retrieval、Monolith、HLLM、RankMixer）、腾讯（PLE）、美团（AITM、SDIM、MTGR）、华为诺亚（DeepFM、PAL、BARS）。跟踪进展时，KDD、RecSys、WWW、SIGIR、CIKM 的工业论文和各公司技术报告与 arXiv 同等重要。

## 7. 未解决的大问题
- [ ] 生成式推荐能否在 2027 年前成为多家头部平台的主力方案（而不仅是快手）？推理成本是否会降到与级联系统持平？
- [ ] 推荐 scaling law 的指数和饱和点在哪里？是否会出现跨平台的通用推荐基础模型？
- [ ] "推理/思考"在毫秒级推荐中有无可测量的线上价值？
- [ ] 当 AI 助手和智能体替用户浏览、比较、购买时，"用户行为"的定义和推荐系统的形态会如何改变？
- [ ] 长期福祉、留存而非短期参与度，能否成为可测量、可优化的主目标？
- [ ] 学术界如何在工业规模数据缺失的情况下做可信研究（Kwai26、合成数据是两个方向）？

## 8. 什么证据会改变判断
- **生成式路线快于预期**：Google/YouTube、TikTok、阿里等公开宣布主场景以生成式推荐替代级联；出现开源的、可复现的工业级生成式推荐模型与基准。
- **慢于预期**：多家公司报告生成式推荐在成本或新内容冷启动上无法达标、回退到级联；推荐 scaling 在十亿级稠密参数附近明显饱和。

## 9. 应用专题
把上述方向落到具体行业问题的调研报告，放在 [applications/](applications/)：

| 专题 | 问题 | 结论 |
|---|---|---|
| [电信用户行为预测](applications/telecom-user-behavior-prediction.md) | 如何用行为序列建模与生成式推荐提升离网、升档等预测准确性 | 在强 GBDT 基线上现实增益约相对 AUC +0.5%–2%；更大的杠杆是通话图特征、修评估口径和 uplift 选人；生成式推荐中可迁移的是统一事件分词、未来窗口预训练与"上游用户模型 + 下游判别模型"，而非语义 ID 检索 |
| [十家推荐体系对电信的借鉴](applications/telecom-lessons-from-ten-companies.md) | 十家公司案例的电信启示放在一起，哪些是共识、哪些互相矛盾、按任务和运营商条件该先做什么 | 头条技术（端到端生成式、十亿级排序、语义 ID 检索、LLM 排序器）没有一项适用；可迁移的是离线通用用户表示（8 家共识）、代理奖励与延迟反馈（6 家）、多场景共享与分化、新鲜度分级和 LLM 只离线；最像运营商的是 Netflix、Spotify、LinkedIn、腾讯；通话图、标签定义、uplift 仍需电信自己补 |

## 10. 公开数据集调研
实验用的公开数据集单独一份调研，放在 [datasets/](datasets/README.md)：

| 专题 | 问题 | 结论 |
|---|---|---|
| [公开数据集：规模、获取、字段、许可与 RSI 适配度](datasets/README.md) | 哪些公开数据集能支撑 100 GB 以上的推荐模型训练与自动化迭代，对电信迁移各自能验证什么 | **规模要分三个维度看**：按仓库体积，100 GB 以上有 8 个仓库 / 7 份数据集；按**行为日志自身的体积**，百 GB 级只剩 5 份（T-ECD、Amazon Reviews 2023 750 GB、MLHD 约 576 GB、VK-LSVD 约 450 GB、Criteo 1TB 276 GB）；按交互条数，100 亿以上有 4 份（其中 Yahoo R10 1,190 亿已下架）。三者齐全 + 有官方时序协议 + 可直接下载的只有 **2 份**：Yambda-5B（195 GB、47.9 亿事件、官方时序协议 + 基线）与 VK-LSVD（452 GB、407.7 亿交互、按周分片、官方 GTS）；**"能做百亿级序列实验"的实际上只有 VK-LSVD 一份**。门槛是评测协议与数据构造而非许可或规模：Criteo 1TB 无用户 ID 只能做 CTR 与嵌入扩容，Amazon Reviews 2023 须自定时序切分，T-ECD 时间戳被刻意加噪（仅 ≥12 小时间隔保证有序），MLHD 只有 4 列，TencentGR-10M 仓库 414 GB 但行为序列仅 9.8 GB（约 9.86 亿交互，评 B+），Kwai26 发布方自述未授予再利用权利。**字段宽度是第四个维度**：严格意义上的"百 GB 级大宽表"不存在——100 GB 以上字段最多的是 Criteo 1TB 的 40 列（1 标签 + 13 数值 + 26 类别，属"基数宽"而非"列数宽"，其 MLPerf DLRM 参考模型 1,130 亿参数），真正上千列的 KDD Cup 2009（约 1.5 万变量，三标签对应运营商三类决策）只有 5 万行；要在大规模上有宽表只能自己 join 多表（TencentGR-10M 5 表、Taobao Ad 4 表、RecFlow 30 列含 9 个阶段字段、VK-LSVD 4 份可拼）。电信侧最接近运营商离网结构的是 KKBox（订阅到期 + 30 天未续订 + 每日日志），最接近画像宽表结构的是 KDD Cup 2009 |

## 11. RSI 实验框架
把"用 RSI（递归自我改进）方式自动迭代推荐模型"做成可执行的实验系统，设计放在 [rsi-framework/design.md](rsi-framework/design.md)（同目录的 README.md 是它的调研与证据底稿）：

| 专题 | 问题 | 结论 |
|---|---|---|
| [RSI 推荐系统实验框架：编排层 + 执行层 + 评测层](rsi-framework/design.md) | 一个人 + LLM 智能体 + 自有 8 张 A100，怎么让智能体自己迭代推荐模型，而且迭代出来的提升是真的 | 三层分离 + 两份契约：编排层只输出实验卡，执行层只执行并返回证据，评测层独立持有封存测试集。依据是三类一手证据：自主研究智能体在能接触评测的任务上无人指示的作弊率 30.5%、不能接触时 2.9%；把执行控制从研究决策里拆出来在 MLE-bench Lite 上值约 10.6 个百分点；"小规模预测大规模"只在约 39% 的任务上成立，所以缩放规律要当需要校准的仪器而非公理。瓶颈不是模型能力，是评测协议的可信度与单轮周转时间。第 9 节用 2026 年下半年新出的四个 RSI 基准做了外部对照，改了三处取舍：编排层自改进暂不做、要进化的是技能文本而不是执行层代码、账本要把"同配置重复的标准差"单列跟踪。2026-12-17 拆成设计文档 design.md 与调研底稿 README.md 两份。design.md 补上字段级契约与 `protocol.yaml`/账本 schema、闭环状态机、角色与权责、一张覆盖各层的指标总表（16 条门禁 + 14 条诊断），并把"人工审核"拆成授权 / 仲裁 / 异常处理三类——人不进入逐次实验的回路 |

## 12. 公司案例调研
按公司拆解完整推荐体系的深度案例，放在 [case-studies/](case-studies/README.md)：

| 案例 | 问题 | 结论 |
|---|---|---|
| [Meta](case-studies/meta/README.md) | 以 Long Memory Search（2026-12）为起点，Meta 如何建模长用户历史、组织召回与排序、扩展基础模型 | 不走端到端生成式替换级联，而是"中心基础模型 GEM + 异步上游用户模型 + 轻量在线模型"；长历史分三档：万级事件端到端、一年历史检索式长记忆（LastN 在 70–180 天饱和）、基础模型表示缓存回放；对电信最可迁移的是长记忆检索、回放训练和历史嵌入作特征 |
| [阿里巴巴](case-studies/alibaba/README.md) | 以长序列建模谱系（DIN → SIM → MUSE → DNA）为起点，阿里如何扩展用户历史、组织召回到混排、引入大模型 | 长序列靠"先检索再注意力"与"事件驱动的用户侧预计算"，到 2025 年扩到 10 万条仍有收益（MUSE 对 SIM CTR +12.6%）；大模型不替换级联，而是分别进入意图层、召回、精排预训练和混排；对电信最可迁移的是按类别检索长历史、相似度直方图、全空间多任务（ESMM）、多省共享模型（STAR）和预训练用户模型作特征 |
| [快手](case-studies/kuaishou/README.md) | 以 OneRec 系列（2025-02 → 2026-11）为起点，快手如何用一个生成模型压缩级联、对齐偏好、控制成本，并把同一架构复制到电商、搜索、广告 | OneRec 把召回与粗排合成一个语义 ID 生成器，MFU 从个位数提到 23.7%–62%、OPEX 降到 10.6%；但纯生成几乎无收益（+0.01%），需奖励模型挑选（+0.54%），主站只占约 25% 请求，冷启动播放 −37%~−45%；非主站业务收益更大（本地生活 GMV +21%、直播广告收入 +16.1%）；对电信最可迁移的是自身基线百分位标签、学习式多目标融合、生成候选 + 评估器挑选、任务头 + 配额和聚类压缩终身历史 |
| [字节跳动 / TikTok](case-studies/bytedance/README.md) | 以 Monolith（2022）的实时训练与无冲突嵌入表为起点，字节如何保持新鲜度、放大精排、拉长用户序列、统一级联 | 嵌入和召回索引分钟级更新（稀疏快、稠密慢）；RankMixer 把精排 MFU 从 4.5% 提到 45% 后放大到在线 7B；长序列端到端 1 万条、草图 10 万条；OneTrans-V2 统一的是用户编码而非级联；生成式只在召回端；对电信最可迁移的是高基数 ID 准入 / 过期、迟到标签在线拼接、分级更新频率和"短训长推" |
| [Netflix](case-studies/netflix/README.md) | 以推荐基础模型（2025）与长期满意度代理奖励（2024）为起点，一个订阅制公司如何定义推荐目标、统一几十个专用模型、引入 LLM | 北极星是留存，但留存慢、噪、只对临近退订者敏感，所以用"代理奖励 + 延迟反馈预测"做日常优化，奖励加权进入所有模型；FM 用嵌入/子图/微调三种方式替代专用模型；GenRec（LLM 排序，线上 +0.006%）与 GenPage（整页生成，+0.24%、延迟 −20%）显示上下文比参数更值钱；因果估计换成矩阵分解互动 −4%；对电信最可迁移的是代理奖励、延迟标签预测、分层评估、探索流量与长期 holdback、嵌入正交对齐 |
| [LinkedIn](case-studies/linkedin/README.md) | 以 2026 Feed 重建为起点，一个拥有结构化职业档案和全站异构图的多边市场，如何把属性和行为序列用进模型、怎样引入 LLM | 属性进入模型的方式换了五次，2026 年同时在用；数值写进提示前要改成百分位 token（热度相关系数 −0.004 → 0.116）；150B 的 360Brew 测试后关闭，LLM 排序器线上未胜出；上线的是 LLM 召回双塔（低连接人群收入 +3.29%）、0.6B 档案嵌入（冷启动 AUC +2%）、蒸馏搜索 SLM，加上 HSTU 式序列排序（Feed 时长 +2.10%、广告 CTR +11.04%）；对电信最可迁移的是数值分位化、档案嵌入日更后融合、属性段到产品的稀疏连接、偏好与资格分开、频控与曝光折扣 |
| [腾讯](case-studies/tencent/README.md) | 以三篇体系级广告论文（KDD 2024 坍缩与纠缠、LFM4Ads、GPR）与 PLE / TGR 为起点，一个场景矩阵式平台如何在多场景、多任务、稀疏样本之间共享与分开 | 结构层分离（PLE）到头后转向嵌入层（多嵌入朋友圈 +3.9%、AME 转化最高 +7.1%、大场景作辅助任务小程序 +2.93%）；用 80% 内容样本训练约 4 TB 的 LFM4Ads 向十几个下游迁移（平台 GMV +2.45%）；Moira 按价值把头部 20% 请求交给大模型（参数 16.7 倍、资源 +11.7%）；视频号广告的 GPR / OneRanker 宣称全量；对电信最可迁移的是省份专属嵌入按样本量分档、大省作辅助任务、使用行为并入营销序列、按用户价值分配模型容量、自适应转化等待 |

## 13. 维护方式
- 新进展按仓库约定先记入 `log/` 当月日志，标签 `推荐系统`；每月把重要条目提炼进对应子目录的关键工作表和"一句话判断"。
- 检索来源见 [sources.md](../sources.md) 中"推荐系统"一节。
- 新增公司案例：在 `recsys/case-studies/` 下新建公司子目录，并在第 12 节登记。
- 新增方向：在 `recsys/` 下新建 `NN-方向名/README.md`，沿用上述统一结构，并在第 4 节索引表登记。

## 14. 通用用户行为建模框架
在选模型之前，先判断数据和任务具备什么条件。放在 [user-modeling-framework/](user-modeling-framework/README.md)：

| 专题 | 问题 | 结论 |
|---|---|---|
| [通用用户行为建模研究框架（v0.3）](user-modeling-framework/README.md) | 什么条件下该用序列模型、统一用户表示、跨领域预训练，什么条件下可以声称推荐有效 | 用五个假设逐一检验，结论以“领域 × 任务”为单位，只有“有差异、等效、未定”三种。文献已显示：同一份数据换个任务，“顺序是否有用”的结论可以相反；只在测试时打乱顺序会高估顺序的价值；历史日志多半不能代替随机实验。判定流程已用模拟数据检验（误报 0/390，弱信号漏报 10/30）。在 Yambda 音乐数据的两个任务上，序列模型与“统计特征 + GBDT”都等效，通用计数不够用、丰富统计基本够用（[阶段 1](user-modeling-framework/stage1/README.md)）。**尚无电信数据的结果** |
