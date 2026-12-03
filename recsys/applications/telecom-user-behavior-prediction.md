# 应用专题：用用户行为序列建模与生成式推荐提升电信用户行为预测准确性

> 最后更新：2026-12-03 · 适用对象：电信运营商的用户行为预测系统（离网/流失、套餐升降档、增值业务订购、充值、投诉等）
>
> **一句话判断**：对电信场景，收益最确定的路径不是"换一个更大的模型"，而是 **把原始行为事件序列作为一等输入**（而不只是月度汇总特征），用自监督方式预训练一个用户序列编码器，再与现有表格特征融合。生成式推荐里真正能迁移的是它的 **"统一分词 + 下一事件预测预训练 + 规模化"** 方法论，而不是语义 ID 检索、整会话生成这些为海量物品库设计的部件。

本文建立在 [02-用户行为序列建模](../02-user-behavior-modeling/)、[07-生成式推荐](../07-generative-recommendation/)、[09-Scaling Law](../09-scaling-laws/) 的基础上，只讨论"哪些能迁移到电信、怎么迁移"。证据分级沿用 [13-评估与可复现性](../13-evaluation-reproducibility/)：**工业线上 A/B > 工业离线 > 学术离线**；单一或二手来源标注【待核实】。

---

## 0. 结论摘要（给决策者）

| # | 建议 | 预期收益 | 成本/风险 | 证据强度 |
|---|---|---|---|---|
| 1 | **先修评估**：滚动时间窗、out-of-time 测试、按业务价值的指标（Top 十分位 lift、EMPC），排查标签泄漏 | 让后续每一步的提升可信 | 低 | 强（多篇工作一致） |
| 2 | **序列编码器 + 现有 GBDT 的"后融合"**：用 GRU/Transformer 吃原始事件序列，输出概率或嵌入作为 GBDT 的新特征 | 在已有强表格基线上通常仍有增益；金融流失场景 lift 提升约 26% | 中低；不动现有生产链路 | 中强（Mena 2019；CoLES 工业部署；nuFormer 后融合 +0.97% 相对 AUC） |
| 3 | **自监督预训练用户编码器**（下一事件预测或对比学习），一个编码器服务流失、升档、营销响应等多个任务 | 多任务共享、标签稀少的任务受益最大 | 中；需要 GPU 训练与特征平台改造 | 中强（Nubank、Stripe、CoLES 均为金融行业生产部署） |
| 4 | **联合融合**：序列 Transformer 与表格深度网络（DCNv2 等）端到端训练 | 在后融合之上再增益；nuFormer 联合融合 +1.25% 相对 AUC，线上长期流失相对降低 4.4% | 中高；需放弃纯 GBDT 作为最终模型 | 中（单一公司自报） |
| 5 | **加入社交/通话图特征** | SyriaTel：统计特征 AUC 0.84 → 加入图特征 0.933 | 中；图构建成本 | 中（单一运营商，离线） |
| 6 | **LLM 骨干的生成式用户大模型**（GTS-LUM 式） | 离线大幅领先 HSTU/HLLM，但只在 OTT 推荐任务上验证 | 高；1B 级模型、200 张 NPU 训练、推理成本未解决 | 弱（单篇、离线、无线上结果） |
| 7 | **从"预测谁会走"转向"预测谁能被挽留"（uplift）** | 预测准确率不等于挽留收益 | 中；需要随机对照的营销数据 | 中（学术 + 业界共识，见第 6 节） |

**推荐路线**：按 1 → 2 → 3 → 4 的顺序推进，5 可与 2 并行；6 作为 2027 年的观察项，不建议现在投入。

---

## 1. 电信场景的特点，以及它们如何决定技术选型

| 特点 | 与互联网推荐的差异 | 对技术选型的含义 |
|---|---|---|
| **"物品"极少** | 套餐、增值业务、终端合约通常只有几十到几百个，而短视频/电商是亿级 | 语义 ID 检索、生成式召回、束搜索几乎没有用武之地；预测任务更像**分类/生存分析**而非 Top-K 检索 |
| **行为异构且高频** | 通话（CDR）、短信、流量会话、App/域名访问、基站切换、充值、缴费、客服通话、投诉工单、营业厅办理 | 需要把**不同类型的事件统一编码成 token**，这正是 HSTU、GTS-LUM、nuFormer 的核心手法 |
| **强时间结构** | 月账期、合约到期、周末/通勤节律、充值周期 | 时间编码是关键：GTS-LUM 的消融显示去掉时间处理 R@5 从 4.94 跌到 2.02 |
| **大量高价值表格特征** | 账单、ARPU、在网时长、合约状态、终端型号、实名信息、网络质量 KPI | GBDT 在表格上仍是强基线；**必须做融合**而非用序列模型替换 |
| **标签稀少、定义复杂** | 预付费用户"离网"是推断出来的（如连续 N 天无活动）；携号转网有明确事件 | 自监督预训练（不依赖标签）比纯监督更划算 |
| **社交网络效应** | 通话图天然存在，"朋友离网我也离网" | 图特征是电信独有的强信号 |
| **监管与隐私** | 通信内容与位置数据高度敏感 | 只用元数据和聚合信号；模型和嵌入的访问控制要与原始数据同级 |

---

## 2. 方向一：用户行为序列建模

### 2.1 来自推荐系统的可迁移思想

| 思想 | 代表工作（详见 [02](../02-user-behavior-modeling/)） | 在电信中如何用 |
|---|---|---|
| **候选感知（target attention）** | DIN | 预测"是否会订购某增值业务/升到某套餐"时，以**候选业务**为 query 对历史行为加权。对"是否离网"这类单一目标，用可学习的任务 query（类似 [CLS]）代替 |
| **先检索再注意力的长序列** | SIM、TWIN | 一年的 CDR + 流量会话可达数万到数十万条；可先按事件类型/相关性筛选，或先按小时/天聚合成"时间片 token"再建模 |
| **原始序列替代人工统计特征** | HSTU | 把"动作类型"（主叫、被叫、充值、投诉……）作为 token 的一部分，直接对序列建模，减少手工滚动统计 |
| **异步预计算用户表示** | MIMN、PinnerFormer、LUM、LLaTTE | 电信预测多为**天级/周级批量**，延迟约束远比推荐宽松，非常适合"离线大模型算用户嵌入 → 下游轻量模型"的形态 |
| **预测未来一段时间而非下一个行为** | PinnerFormer | 训练目标可以设为"未来 30 天会发生哪些事件类型"，比"下一条事件"更贴近流失/升档的时间尺度 |

### 2.2 更直接相关的证据：金融与电信的"事件序列"文献

推荐系统的主战场是内容/电商，而**银行交易序列**在数据形态上和电信几乎同构（异构事件、金额、时间、低频标签、强表格特征），是更好的参照系。

| 年份 | 工作 | 机构 | 核心做法 | 关键结果 | 对电信的意义 |
|---|---|---|---|---|---|
| 2019 | Churn Prediction with Sequential Data and DNN [arXiv](https://arxiv.org/abs/1909.11114) | 学术界（Mena、De Caigny、Coussement、De Bock、Lessmann） | 36 个月 RFM 月度序列喂 LSTM，把 LSTM 的流失概率作为一个特征加进静态逻辑回归 | 欧洲金融机构数据：静态模型 AUC 0.746 / Top 十分位 lift 3.35 → 加 LSTM 概率后 0.775 / 4.21（lift 约 +26%）；再加人工聚合 RFM 特征对 lift 无额外帮助 | **最简单的后融合就有效**，且序列模型能替代大量人工滚动特征 |
| 2019 | SyriaTel 流失预测 [arXiv](https://arxiv.org/abs/1904.00690)（Journal of Big Data） | SyriaTel | 约 1000 万用户、9 个月 70TB 数据；统计特征 + 通话图 SNA 特征 + XGBoost | 统计特征 AUC 0.84，SNA 特征单独 0.753，合并 **0.933**；后续未干预数据上约 0.89 | 电信独有的**图特征增益巨大** |
| 2020 | TabBERT / TabFormer [arXiv](https://arxiv.org/abs/2011.01843) | IBM | 把每条交易（多字段表格行）编码为 token，层次化 BERT 预训练 | 合成信用卡交易与污染数据上的欺诈检测/预测 | 提出"**表格行组成的序列**"这一建模单元，正好对应 CDR 记录 |
| 2022 | CoLES [arXiv](https://arxiv.org/abs/2002.08232)（ACM SIGMOD 2022） | Sber AI Lab 等 | 同一用户的子序列互为正样本的对比学习，自监督得到用户嵌入 | 作者称嵌入在一家大型欧洲金融机构部署，"每年带来数亿美元收益"（自报） | **无需标签**即可学到用户表示；开源实现见 [pytorch-lifestream](https://github.com/dllllb/pytorch-lifestream)（[IJCAI 2025 论文](https://www.ijcai.org/proceedings/2025/1272)） |
| 2024 | CMLM + CoLES [arXiv](https://arxiv.org/abs/2408.09995) | Skoltech | 掩码事件在隐空间重建（局部）+ CoLES（全局）加权结合 | 四个公开交易数据集（含 Rosbank 流失）平均排名最好，但需调权重 | 对比与生成目标可以互补 |
| 2025 | EBES 事件序列基准 [arXiv](https://arxiv.org/abs/2410.03399)（KDD 2025） | Skoltech 等 | 10 个数据集统一评估 | **GRU 类模型整体最好**；聚合特征 + MLP 在多数真实数据集上与最优方法差距在 5% 以内；CoLES 预训练对"描述整段序列"的目标有效，对"预测未来事件"的目标帮助小；打乱顺序在多个真实数据集上影响不大 | 冷静剂：**序列模型的增益来自哪里因数据而异**，必须在自己的数据上做"打乱顺序/去掉时间"消融 |
| 2025-05 | Stripe 支付基础模型 [TechCrunch](https://techcrunch.com/2025/05/07/stripe-unveils-ai-foundation-model-for-payments-reveals-deeper-partnership-with-nvidia) | Stripe | 在数百亿笔交易上自监督训练 | 大商户的盗卡测试（card-testing）攻击检测率"几乎立刻"提升 64%（公司自报，无论文） | 行业级"交易基础模型"已进入生产 |
| 2025-07 | nuFormer [arXiv](https://arxiv.org/abs/2507.23267) | Nubank | 交易 → token（金额符号/分箱、月/日/星期特殊 token + 描述文本 BPE）；GPT 式下一 token 预训练；与 DCNv2 表格网络**联合融合**微调 | 相对 LightGBM 基线：后融合 +0.97% 相对 AUC，联合融合 **+1.25%**（作者称约为一次成功模型上线典型增益的 3 倍）；24M → 330M 参数、上下文 512 → 2048、数据 5M → 100M 行均持续增益；部署后长期流失相对降低 **4.4%**（采用产品后 6 个月测量） | **最接近电信需求的完整蓝图**：分词方式、融合方式、scaling 证据、流失场景线上结果都有 |
| 2025-04 | GTS-LUM [arXiv](https://arxiv.org/abs/2504.06511) | 华为 GTS | 见第 3.2 节 | 见第 3.2 节 | 目前唯一公开的**电信行为大模型**工作 |

### 2.3 电信事件的分词（tokenization）设计建议

综合 nuFormer、HSTU、GTS-LUM 的做法，一条电信事件可以编码为若干 token 或一个多字段嵌入的和：

| 字段 | 例子 | 编码方式 |
|---|---|---|
| 事件类型 | 主叫、被叫、短信、流量会话、App 类别、充值、缴费、套餐变更、客服来电、投诉、营业厅办理、携转查询 | 类别 token（几十到几百个） |
| 数值 | 通话时长、流量字节数、充值金额、账单金额 | 对数分箱（nuFormer 用 21 档 + 符号），或 periodic embedding |
| 对端/对象 | 对端号码是否异网、App/域名类别、业务编码 | 哈希或类别嵌入；**异网通话占比**是公认的强流失信号 |
| 时间 | 绝对时间、距上一事件间隔、星期、时段 | 月/日/星期特殊 token；GTS-LUM 用 15 分钟时间片 + 语义描述（工作日/周末、早高峰、深夜） |
| 位置/网络 | 基站、小区、网络制式、QoE 指标 | 区域级聚合（避免精细位置）；Nokia 贝尔实验室的研究发现 QoE 指数在流失特征重要性中排第二，聚合 RAN 计数器信号较弱 [arXiv](https://arxiv.org/abs/2606.04838) |

**序列太长怎么办**：原始 CDR 一年可能数万条。三种做法按成本递增：(a) 按天/小时把同类事件聚合成一个"时间片 token"（最实用，EBES 的结论也支持聚合不会损失太多）；(b) 只保留高信息事件（充值、变更、投诉、客服）原样，高频通话/流量做聚合；(c) SIM/TWIN 式按目标检索相关子序列。

### 2.4 训练目标

| 目标 | 适合 | 注意 |
|---|---|---|
| 下一事件/下一 token 预测（GPT 式） | 通用预训练，nuFormer、Stripe、HSTU 都用 | 对"预测未来"的下游任务最自然 |
| 未来窗口多标签预测（PinnerFormer 式） | 流失、升档、投诉的时间尺度是周/月 | 可直接作为多任务头 |
| 对比学习（CoLES） | 标签极少、需要"用户画像"类嵌入 | EBES 发现对"未来事件"类任务帮助有限 |
| 时间点过程（如 [Transformer Hawkes Process](https://arxiv.org/abs/2002.09291)，ICML 2020） | 需要预测"**何时**"发生（下次充值时间、合约到期前的行为） | 与生存分析结合可直接输出风险随时间的曲线 |

---

## 3. 方向二：生成式推荐

### 3.1 逐项评估：哪些能迁移

| 生成式推荐的组成部分 | 原本解决的问题 | 迁移到电信？ | 理由 |
|---|---|---|---|
| 语义 ID（RQ-VAE/RQ-Kmeans）用于**物品** | 亿级物品库无法逐一打分 | ✗ 基本不需要 | 套餐/业务只有几十到几百个，直接用类别 ID 或对每个候选打分即可 |
| 语义 ID 用于**行为/内容** | 让模型泛化到长尾 | ✓ 有条件 | 若有上万种 App/域名/业务编码，可像 GTS-LUM 那样聚类成层次化 ID，降低稀疏性 |
| 统一 token 化 + 自回归预训练 | 去掉手工特征，吃原始序列 | ✓✓ **核心价值** | 见第 2.3、2.4 节；nuFormer 是最直接的证据 |
| Scaling law | 加算力稳定涨效果 | ✓ 有证据但规模小 | nuFormer 在 24M → 330M 区间看到增益；电信数据量（千万用户 × 年级序列）足以支撑百 M 级模型；十亿级是否值得尚无证据 |
| 语义特征是 scaling 前提（LLaTTE） | 纯 ID 无法 scale | ✓ | 为业务编码、App 类别加入文本描述的嵌入，而不只用随机 ID |
| 整会话生成（OneRec） | 生成整条推荐列表 | ✗ | 电信营销一次推一个或几个业务，不需要列表生成 |
| 束搜索、生成式检索服务（RecoGEM） | 毫秒级大规模解码 | ✗ | 电信多为批量离线打分 |
| 奖励模型 + RL 对齐（OneRec GRPO） | 对齐长期价值 | △ 思想可借鉴 | 对应电信的"挽留收益"目标，但更务实的做法是 uplift 建模（第 6 节） |
| LLM 骨干（HLLM、X 的 Grok 排序器） | 引入世界知识 | △ 价值待证 | 电信行为的语义大多是结构化代码，LLM 的世界知识贡献可能有限；GTS-LUM 有离线正面证据 |

### 3.2 案例：GTS-LUM（华为 GTS，2025-04）

[arXiv:2504.06511](https://arxiv.org/abs/2504.06511) 是目前公开的唯一一篇面向电信的生成式"大用户模型"。

- **数据**：未具名运营商，训练约 19.4 万用户、测试约 1.9 万用户，3 个月，平均序列长度约 4,800，覆盖通话、流量和业务交互。
- **做法**：行为文本用 BGE-M3 嵌入后谱聚类成树，根到叶路径作为行为的语义 ID；行为共现图用 Node2Vec 编码；**套餐、终端等表格属性用 TableGPT2 编码**；三者通过 Q-Former 融合后输入 TinyLlama-1.1B；一天切成 15 分钟时间片并加入语义时间描述；**把目标行为放在序列开头**，让因果注意力中所有历史都能看到目标。
- **结果**：任务是 OTT 业务推荐（不是流失）。R@5 4.94%，HSTU-1B 为 2.09%，HLLM-1B 为 3.89%；去掉时间处理 R@5 跌到 2.02%；目标放开头比放末尾、不做目标感知都好（3.78% vs 3.43% vs 3.13%，2 万用户子集）。正文称比 HLLM-1B 高 31.38%，表格却写 57.93%，存在不一致。
- **局限**：没有在线结果；论文自己指出推理成本是后续工作；训练用了 200 张 64GB 昇腾 910B；**动机部分提到流失与套餐升降档，但没有报告这两个任务的结果**。

**对你的启示**：可以直接借鉴的是 (1) 15 分钟时间片 + 语义时间描述的时间编码；(2) 目标前置的目标感知方式；(3) 表格属性作为一种"模态"与序列融合的思路。1B 级 LLM 骨干本身目前性价比不明。

---

## 4. 序列特征与表格特征的融合

### 4.1 先承认一个事实：表格上 GBDT 仍然很强

- [Grinsztajn 等 2022](https://arxiv.org/abs/2207.08815)（NeurIPS 2022 Datasets & Benchmarks）：中等规模表格数据上树模型仍普遍优于深度模型。
- [FT-Transformer（Gorishniy 等 2021）](https://arxiv.org/abs/2106.11959)（NeurIPS 2021）：深度表格模型中最强的通用结构之一，但并未全面超过 GBDT。
- nuFormer 的消融：纯表格深度网络最好也只比 LightGBM 高 0.08% 相对 AUC。**增益来自序列表示，而不是用深度网络替换 GBDT。**
- [TabPFN（Nature 2025）](https://pubmed.ncbi.nlm.nih.gov/39780007/) 与 [TabPFN-2.5](https://arxiv.org/abs/2511.08667)：表格基础模型，设计上限约 5 万样本、2000 特征，并提供蒸馏为 MLP/树集成的工具。对千万用户的全量预测不适用，但适合**小样本任务**（新业务的早期订购预测、区域试点）。

### 4.2 融合方式阶梯

| 层级 | 做法 | 优点 | 缺点 | 代表证据 |
|---|---|---|---|---|
| L0 | 人工滚动统计特征（7/30/90 天通话次数、流量趋势等）+ GBDT | 现状，稳定可解释 | 特征工程成本高，难以捕捉顺序和细粒度模式 | 行业常规 |
| L1 | **序列模型输出概率 → 作为 GBDT 特征**（stacking，注意用 out-of-fold 预测） | 改动最小，不影响现有链路 | 序列模型只针对单一任务 | Mena 2019：lift +26% |
| L2 | **自监督序列嵌入 → 作为 GBDT/MLP 特征** | 一个嵌入服务多个任务 | 嵌入维度高时 GBDT 利用效率一般；嵌入版本管理 | CoLES 部署；nuFormer 后融合 +0.97% |
| L3 | **联合融合**：序列 Transformer + 表格深度网络（DCNv2、periodic embedding）端到端微调 | 增益最大；序列编码器会学到"表格特征没覆盖的东西" | 最终模型变成深度网络，失去 GBDT 的稳健与可解释 | nuFormer 联合融合 +1.25%，线上流失 -4.4% |
| L4 | **表格作为一种模态进入序列模型**（表格 token 或 Q-Former） | 统一架构 | 复杂度最高，证据最少 | GTS-LUM（离线） |

**额外信号：图**。SyriaTel 的结果（0.84 → 0.933 AUC）说明通话图特征（PageRank、度、异网邻居比例、邻居流失比例）在电信里可能比换模型结构更值钱，建议与 L1/L2 并行做。

---

## 5. 落地路线图

### 阶段 0（2–4 周）：把评估做对
- **时间切分**：滚动窗口构造样本（观察窗 → 间隔期 → 标签窗），训练/验证/测试按时间先后切分，再保留一段**未来时段**作 out-of-time 测试。参考 [KFUPM 的滚动窗口研究](https://arxiv.org/html/2606.06776)：其 LSTM 在同期测试集与 XGBoost 持平（AUC 0.940 vs 0.941），到未来时段却明显落后（0.830 vs 0.911）——**只看同期测试会高估序列模型**。
- **标签与泄漏**：预付费"离网"的判定窗口、携转事件的时间戳、销户流程中产生的事件（如销户前的客服来电）都可能泄漏标签。
- **业务指标**：除 AUC 外，报告 Top 1%/5%/10% 的 lift、精确率与召回，以及与挽留成本挂钩的 EMPC（Mena 2019 使用）。
- **消融工具**：EBES 式的"打乱顺序""去掉时间"测试，判断你的数据里顺序和时间到底有没有信息。

### 阶段 1（1–2 个月）：L1/L2 后融合
- 用 GRU（EBES 中最稳）或小型 Transformer，在原始事件序列上训练各目标任务，输出 out-of-fold 概率给现有 GBDT。
- 同步构建通话图特征。
- **成功标准**：out-of-time 测试上 Top 十分位 lift 显著提升，且在至少两个时间段上稳定。

### 阶段 2（2–4 个月）：自监督用户编码器
- 按第 2.3 节分词，训练 GPT 式下一事件预测（主）+ 未来窗口多标签预测（辅）的编码器，参数从 ~20M 起步，按 nuFormer 的经验验证 100M 级是否继续增益。
- 定期（日/周）批量产出用户嵌入，供流失、升档、增值业务订购、投诉预测等所有下游任务使用。
- 可直接参考的开源工具：[pytorch-lifestream](https://github.com/dllllb/pytorch-lifestream)（事件序列嵌入，含 CoLES 等方法）。

### 阶段 3（视阶段 2 结果）：L3 联合融合
- 在 1–2 个最重要的任务上（通常是高价值用户流失），用编码器 + DCNv2 端到端微调，LoRA 防止遗忘（nuFormer 做法）。
- 用 A/B 或分区域试点验证线上挽留效果，而不只是离线 AUC。

### 观察项（暂不投入）：LLM 骨干的生成式用户大模型
- 触发条件：出现电信场景的**线上**结果，或 GTS-LUM 类方法在流失/升档任务上公开有说服力的离线结果，或推理成本降到可每周全量刷新千万用户。

---

## 6. 风险与常见误区

1. **准确率 ≠ 挽留收益**。流失预测找出"最可能走的人"，但其中很多人无论如何都会走，也有人被营销触达后反而离开。Uplift 建模直接预测"干预带来的变化"，需要有随机对照的营销历史数据。参考：Devriendt 等的研究"Why you should stop predicting customer churn and start using uplift models"（Information Sciences，年份【待核实】，代码见 [VerbekeLab/predicting-customer-churn-vs-uplift-modeling](https://github.com/VerbekeLab/predicting-customer-churn-vs-uplift-modeling)）。建议：阶段 2 的用户嵌入同样可以作为 uplift 模型的输入。
2. **时间漂移**：套餐调整、节假日、竞争对手促销都会改变行为分布；序列模型比 GBDT 更容易对训练期的模式过拟合（见阶段 0 的 KFUPM 结果）。定期重训 + 监控嵌入分布。
3. **只在同期测试集上看提升**：几乎所有正面论文都只报告同期或单一时段结果；nuFormer 是少数报告了 out-of-time 稳定性的。
4. **隐私与合规**：不使用通信内容；位置做区域级聚合；用户嵌入本身可能可逆推敏感属性，访问控制应与原始数据同级。
5. **证据外推**：本文多数强证据来自**金融行业**（Nubank、Sber、Stripe）而非电信。数据形态相似，但电信的事件频率更高、序列更长、图结构更强，需要在自己的数据上验证。

---

## 7. 开放问题

- [ ] 电信事件序列的预训练模型，参数规模到多大仍有收益？nuFormer 在 330M 内持续增长，电信的序列更长、更密，拐点可能不同。
- [ ] 一个运营商内部的"通用用户编码器"能否同时服务流失、升档、反欺诈（诈骗电话识别）、网络体验投诉预测？
- [ ] 网络体验数据（QoE、RAN KPI）与行为序列如何联合建模：作为同一序列的事件，还是作为另一个模态？
- [ ] 跨运营商或跨省份的预训练模型能否迁移？联邦学习是否可行？
- [ ] LLM 骨干（GTS-LUM）带来的收益中，有多少来自 LLM 的世界知识，多少只是来自更好的时间编码与融合设计？

---

## 8. 参考文献（本轮核实）

除特别注明外，均已核对标题、作者/机构与摘要中的关键数字。

**电信专门**
- Shi 等，GTS-LUM: Reshaping User Behavior Modeling with LLMs in Telecommunications Industry，华为 GTS，2025-04。[arXiv:2504.06511](https://arxiv.org/abs/2504.06511)
- Ahmad, Jafar, Aljoumaa，Customer churn prediction in telecom using machine learning in big data platform，Journal of Big Data 6:28，2019（SyriaTel）。[arXiv:1904.00690](https://arxiv.org/abs/1904.00690)
- Mismar 等，From Network Experience to Subscriber Retention: An Explainable AI Framework for Mobile Operators，Nokia 贝尔实验室咨询，2026。[arXiv:2606.04838](https://arxiv.org/abs/2606.04838)

**事件/交易序列建模**
- Babaev 等，CoLES: Contrastive Learning for Event Sequences with Self-Supervision，SIGMOD 2022。[arXiv:2002.08232](https://arxiv.org/abs/2002.08232)
- Sakhno 等，PyTorch-Lifestream: Learning Embeddings on Discrete Event Sequences，IJCAI 2025。[论文](https://www.ijcai.org/proceedings/2025/1272) · [代码](https://github.com/dllllb/pytorch-lifestream)
- Yugay, Zaytsev，Uniting contrastive and generative learning for event sequences models，Skoltech，2024。[arXiv:2408.09995](https://arxiv.org/abs/2408.09995)
- Osin 等，EBES: Easy Benchmarking for Event Sequences，KDD 2025。[arXiv:2410.03399](https://arxiv.org/abs/2410.03399)
- Padhi 等，Tabular Transformers for Modeling Multivariate Time Series（TabBERT），IBM，2020。[arXiv:2011.01843](https://arxiv.org/abs/2011.01843)
- Braithwaite 等，Your Spending Needs Attention: Modeling Financial Habits with Transformers（nuFormer），Nubank，2025-07。[arXiv:2507.23267](https://arxiv.org/abs/2507.23267)
- Zuo 等，Transformer Hawkes Process，ICML 2020。[arXiv:2002.09291](https://arxiv.org/abs/2002.09291)
- Stripe 支付基础模型（新闻报道，无论文）。[TechCrunch 2025-05-07](https://techcrunch.com/2025/05/07/stripe-unveils-ai-foundation-model-for-payments-reveals-deeper-partnership-with-nvidia)

**流失建模方法**
- Mena 等，Churn Prediction with Sequential Data and Deep Neural Networks. A Comparative Analysis，2019（后发表于 Annals of Operations Research，[DOI](https://doi.org/10.1007/s10479-023-05259-9)）。[arXiv:1909.11114](https://arxiv.org/abs/1909.11114)
- Mufti 等，A Rolling-Window Framework for Churn Prediction and Behavioral Driver Identification，KFUPM，2026（洗车预约平台数据，非电信）。[arXiv:2606.06776](https://arxiv.org/abs/2606.06776)
- Devriendt 等，Why you should stop predicting customer churn and start using uplift models，Information Sciences【年份与卷期待核实】。[代码](https://github.com/VerbekeLab/predicting-customer-churn-vs-uplift-modeling)

**表格学习**
- Gorishniy 等，Revisiting Deep Learning Models for Tabular Data（FT-Transformer），NeurIPS 2021。[arXiv:2106.11959](https://arxiv.org/abs/2106.11959)
- Grinsztajn 等，Why do tree-based models still outperform deep learning on tabular data?，NeurIPS 2022。[arXiv:2207.08815](https://arxiv.org/abs/2207.08815)
- Hollmann 等，Accurate predictions on small data with a tabular foundation model（TabPFN v2），Nature 637，2025。[PubMed](https://pubmed.ncbi.nlm.nih.gov/39780007/)
- Prior Labs，TabPFN-2.5: Advancing the State of the Art in Tabular Foundation Models，2025-11。[arXiv:2511.08667](https://arxiv.org/abs/2511.08667)

**推荐系统主线**（已在本仓库其他目录核实，见 [02](../02-user-behavior-modeling/)、[07](../07-generative-recommendation/)、[09](../09-scaling-laws/)）：DIN、SIM、TWIN、PinnerFormer、HSTU、HLLM、LUM、LLaTTE、OneRec、RecoGEM。
