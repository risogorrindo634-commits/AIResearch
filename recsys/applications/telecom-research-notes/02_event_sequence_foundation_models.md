# 事件序列 / 交易基础模型（金融、支付等非内容领域）调研，以及对电信用户行为数据的借鉴

> 调研日期：2026-12-03。所有数字均来自下方链接的一手来源（arXiv 论文正文、公司工程博客、官方新闻稿）。厂商自报、未经同行评审的数字单独标注为【厂商自报】。注意：arXiv 正文中的不少数字都是相对提升，绝对值被隐去（Revolut、Visa、Nubank 均如此）。

---

## Q1. 学术方法谱系：CoLES / pytorch-lifestream / CMLM / MLEM / NPPR / LLM4ES / TabBERT / UniTTab / FATA-Trans / TPP（+LLM）/ 基准（EBES、MBD 等）

### Takeaway
俄罗斯学术群体（Sber AI Lab、Skoltech）主导了"银行交易事件序列自监督表示"这条线：CoLES 对比学习 → CMLM / MLEM 混合生成+对比 → LLM4ES 把序列转成文本后微调 LLM，并配有 EBES、MBD 两个 KDD 2025 基准。这些基准的共同结论很"冷"：在大多数真实交易数据上，GRU + 监督学习就很强，手工聚合特征加 MLP 或 GBDT 一般只落后约 5% 以内；自监督预训练（CoLES）只在"刻画已观测序列本身"的目标（年龄、性别）上明显有效，在"预测未来事件"的目标上没有显著提升。

### Cited Findings

**CoLES 与 pytorch-lifestream（Sber AI Lab）**
- CoLES（Babaev, Ovsov, Kireev, Ivanova, Gusev, Nazarov, Tuzhilin；Sber AI Lab，Tuzhilin 在 NYU）发表于 SIGMOD 2022。方法：
  - 从同一用户序列中随机切出有重叠的子序列（random slices）作为正样本对。
  - 损失为基于欧氏距离的 margin contrastive loss；编码器用 GRU。
  - 论文报告 LSTM 与 GRU 相近，Transformer 更差。
  - random slices 优于随机采样和不相交切分，hard negative mining 略优于随机负样本。
  — [CoLES ar5iv](https://ar5iv.arxiv.org/html/2002.08232)；[dblp SIGMOD 2022](https://dblp.dagstuhl.de/rec/conf/sigmod/BabaevOKIGNT22.html)
- CoLES 使用的数据集：
  - Age group：4,400 万笔交易 / 5 万人。
  - Churn：100 万笔 / 1 万客户。
  - Retail：4,580 万次购买 / 40 万客户。
  - Scoring：4.43 亿笔 / 147 万人，违约率 2.76%。
  - 嵌入接 LightGBM 后"与手工特征持平、有时更好"；在 Scoring 上 CoLES、CPC、RTD 均优于手工特征基线。
  — [CoLES ar5iv](https://ar5iv.arxiv.org/html/2002.08232)
- 【论文摘要中的生产声明，未给细节】CoLES 嵌入在"一家大型欧洲金融服务公司"显著改进了现有模型，带来"每年数亿美元量级"的财务收益。 — [CoLES ar5iv](https://ar5iv.arxiv.org/html/2002.08232)
- pytorch-lifestream（ptls）是 Sber 开源的事件序列嵌入库（GitHub dllllb/pytorch-lifestream，PyPI pytorch-lifestream），有 IJCAI 2025 的论文 "PyTorch-Lifestream: Learning Embeddings on Discrete Event Sequences"。 — [GitHub](https://github.com/dllllb/pytorch-lifestream)；[IJCAI 2025](https://www.ijcai.org/proceedings/2025/1272)

**CMLM（Skoltech）**
- 论文 "Uniting contrastive and generative learning for event sequences models"（Yugay, Zaytsev；Skoltech；arXiv 2408.09995，预印本）。
  - CMLM：在潜空间里对被遮蔽事件做对比式预测。
  - 损失为 L = L_CoLES + λ·L_CMLM；编码器是 MCC 嵌入（24 维）加金额，接单层 LSTM。
  — [arXiv 2408.09995](https://arxiv.org/html/2408.09995v3)
- Rosbank Churn 数据集（49 万笔交易 / 5 千条序列）上的 ROC-AUC：
  - 全局任务：CoLES 0.770；CMLM+CoLES 0.784。
  - DataFusion（VTB）churn：CoLES 0.726 → 0.736。
  - Gender：混合模型 0.853，略低于 CoLES 的 0.856，说明并非全面占优。
  - 结论：λ 在全局表示和局部表示之间做权衡。
  — [arXiv 2408.09995](https://arxiv.org/html/2408.09995v3)

**MLEM（Skoltech + Sberbank）**
- 做法：把对比式（CoLES，预训练后冻结）与生成式（GRU 编码器 + Transformer 解码器重建）当作两种"模态"，用 SigLIP 式损失对齐。
- 微调结果：
  - ABank ROC-AUC：MLEM 0.790，生成式 0.788，CoLES 0.729。
  - PhysioNet：CoLES 0.815 最好，MLEM 0.780。
- 训练成本：ABank 上 MLEM 47 GPU 小时，CoLES 28 GPU 小时。
- 作者结论："neither CoLES nor generative consistently wins"。
— [MLEM arXiv 2401.15935](https://arxiv.org/html/2401.15935v4)

**NPPR**
- 在 LLM4ES 的对比表中，NPPR 作为基线出现：Rosbank 0.845±0.003，Age 0.642±0.001。我没有单独核实 NPPR 原论文。 — [LLM4ES](https://arxiv.org/html/2508.05688v2)

**LLM4ES（Sber AI Lab，CIKM 2025）**
- 方法：
  - 把事件序列序列化为文本表格，MCC 等编码替换为文字描述。
  - 用 Llama-3.1-8B-Instruct 改写成 JSON、Markdown、HTML、YAML 等多种格式（"text enrichment"）。
  - 以 Llama-3.2-3B 做全参数 next-token 微调。
  - 嵌入取最后 8 层隐状态的均值池化，再接 LightGBM。
  — [LLM4ES arXiv 2508.05688](https://arxiv.org/html/2508.05688v2)
- ROC-AUC 结果：

| 数据集 | LLM4ES | CoLES | 说明 |
|---|---|---|---|
| Rosbank churn | 0.851 | 0.841 | |
| Age | 0.659 | 0.644 | |
| Gender | 0.875 | 0.882 | LLM4ES 输给 CoLES |
| Gender（CoLES+LLM4ES 集成） | 0.892 | — | |

  — [LLM4ES](https://arxiv.org/html/2508.05688v2)
- 消融：
  - 全参数微调优于 LoRA：0.849 vs 0.830。
  - 低数据场景差距最大（每类 1 个样本时 0.820 vs CoLES 0.712）；全量数据时只有 0.850 vs 0.841。
  - 定位上更像 CoLES 的补充，而不是替代。
  — [LLM4ES](https://arxiv.org/html/2508.05688v2)
- 相关工作（只看到检索标题，未逐一核实）：ESQA（Event Sequences Question Answering，arXiv 2407.12833）、LATTE（交易与文本嵌入对齐，arXiv 2508.10021）。 — [ESQA](https://arxiv.org/html/2407.12833v2)；[LATTE](https://arxiv.org/html/2508.10021v4)

**TabBERT / UniTTab / FATA-Trans（表格序列 Transformer）**
- TabBERT（IBM 提出的层级 field→row Transformer）与 IBM TabFormer 合成信用卡数据集（约 2,440 万笔，欺诈率约 0.12%）是这一方向的基准起点。
  - TabBERT 的细节来自 UniTTab 和 NVIDIA 的转述，我未直接抓取原文（Padhi et al.）。
  — [UniTTab](https://arxiv.org/html/2302.06375v4)；[NVIDIA blog](https://developer.nvidia.com/blog/build-your-own-transaction-foundation-model-for-financial-intelligence/)
- UniTTab（Luetto 等；Prometeia + Univ. Modena / Padova；arXiv 2302.06375）方法：
  - 数值字段用 NeRF 式 Fourier 频率编码（L=8），再接线性层。
  - 数值目标量化成 bin，并做 Neighborhood Label Smoothing，从而用统一的 masked-token 交叉熵替代回归/分类混合损失。
  - 时间戳拆成年、月、日、时等独立字段。
  - 支持多种 row type（异构事件），这一点与电信多事件源最相关。
  — [UniTTab](https://arxiv.org/html/2302.06375v4)
- UniTTab 结果：
  - 私有 RBAT churn 数据 F1：UniTTab 0.604，TabBERT 0.526，XGBoost 0.485。
  - PKDD'99 贷款违约 F1：0.673 vs TabBERT 0.620。
  - 小数据且不预训练时 XGBoost 最强；预训练之后 UniTTab 才占优。
  - 消融中单项最大的收益来自"频率数值编码 + 伪标签交叉熵"。
  — [UniTTab](https://arxiv.org/html/2302.06375v4)
- FATA-Trans（Zhang 等，ACM DOI 10.1145/3583780.3614879，应为 CIKM 2023；作者与 Visa Research 团队重叠，但页面未明示机构）：
  - 静态字段与动态字段分别用两个 field transformer，避免把静态字段复制到每一行。
  - 用 field-type embedding 区分两类字段。
  - 用 time-aware position embedding 同时编码行的顺序和时间间隔。
  — [FATA-Trans](https://arxiv.org/abs/2310.13818)

**时间点过程（TPP）与 TPP+LLM**
- Neural Hawkes（NHP）、SAHP、THP 是经典的神经 TPP 基线。
- Language-TPP（Alibaba Cloud 等，arXiv 2502.07139）：
  - 把 32 位浮点时间间隔拆成 4 个 byte token（向 Qwen2.5 词表新增 256 个特殊 token），骨干为 Qwen2.5-0.5B。1.5B 版本反而更差。
  - 指标（RMSE / ACC）：Retweet 18.1/59.7，基线 21.8–25.3 / 54.0–58.5；Taobao RMSE 0.21，基线 0.34–0.55。
  - 把 byte token 换成字符串 token 后，Retweet RMSE 从 18.1 升到 21.8。
  — [Language-TPP](https://arxiv.org/html/2502.07139v1)
- TPP-LLM（Liu & Quan，Georgia Tech，arXiv 2410.02062）：事件类型用文本描述经 LLM 嵌入，加正弦时间编码，LoRA 微调。我抓到的页面不含具体数字。 — [TPP-LLM](https://arxiv.org/html/2410.02062v2)
- SOHET（Booking.com，ICML 2026 Workshop on Foundation Models for Structured Data，arXiv 2606.21356）：
  - 事件编码：每个事件一个稠密向量 = 时间差的 piecewise-linear 嵌入 + 事件类型嵌入 + 按事件类型分别建的 FT-Transformer 字段编码。
  - 骨干：ModernBERT。
  - 预训练目标：下一事件类型 + log 时间差回归 + 对未来 M=10 个事件的 JEPA 式对比。
  - 欺诈 AP：监督 0.452 → 预训练后 0.464（+2.6%），收敛快约 2.4 倍。
  - 在 EBES 的 8 个数据集中 6 个持平或超过已发表最优。
  - 模型 79M 参数，基线 5–11M，因此收益来源没有被隔离。
  — [SOHET](https://arxiv.org/pdf/2606.21356)

**基准：EBES（KDD 2025，Skoltech）**
- 规模：10 个数据集（含 MBD、Age、Retail、Taobao、BPI17、MIMIC-III、PhysioNet 等），9 种方法，每对模型×数据集做 210 次 Optuna 搜索、20 个种子，并做显著性检验。 — [EBES](https://arxiv.org/html/2410.03399v2)
- 结论：
  - 排名前三的方法都基于 GRU；Transformer 和 Mamba 次之。MBD 上 GRU 0.827，Transformer 0.821。
  - CoLES 只在"目标刻画已观测序列"的数据集（Age、Retail、Pendulum）上有提升，在"目标关乎未来事件"的数据集（MBD、Taobao、BPI17、PhysioNet2012、MIMIC-III）上无显著提升。
  - MLEM 在任何数据集上都没有同时胜过 GRU 和 CoLES。
  - MLP（聚合特征）在多数真实数据集上与最优方法相差约 5% 以内。
  — [EBES](https://arxiv.org/html/2410.03399v2)
- 顺序和时间的作用：
  - 真实事件序列对打乱顺序不敏感，例如 CoLES 在 Retail 上打乱后只降 1.57%。
  - 去掉时间特征后，Taobao 降 3.85%，MBD 降 0.89%，Retail、BPI17 不受影响。
  — [EBES](https://arxiv.org/html/2410.03399v2)

**基准：MBD Multimodal Banking Dataset（Sber AI Lab，KDD 2025）**
- 规模：约 219 万企业客户，约 9.48 亿笔交易，11.2 亿条地理事件，508 万条客服对话。 — [MBD](https://arxiv.org/html/2409.17587v2)
- 下月 4 类产品购买的 mean ROC-AUC：

| 方法 | 仅交易 | 晚融合（三模态） |
|---|---|---|
| Supervised RNN | 0.819 | 0.824 |
| TabGPT | 0.802 | 0.808 |
| 聚合特征 | 0.783 | — |
| CoLES | 0.773 | 0.783 |
| TabBERT | 0.762 | — |

  - 加入其他模态只带来约 1–1.5% 的增益；单独使用地理流或对话接近随机。
  - 作者将"监督方法不弱于无监督方法"归因于该数据集样本大、标签多。
  — [MBD](https://arxiv.org/html/2409.17587v2)
- "How to Model Human Actions Distribution with Event Sequence Data"（Surkov, Osin, Burnaev, Shvetsov）：
  - 银行数据"静态性"很高：MBD 全序列打乱后困惑度只上升 1.02 倍，而 Taobao 上升 13 倍。
  - "Repeat"（重复历史）这一朴素基线在电商数据上是最强的非 oracle 方法。
  - 对下一期多事件预测，显式预测类别分布的 GRU-Dist 效果最好（MBD Matched-F1 0.856）。
  — [arXiv 2510.05856](https://arxiv.org/pdf/2510.05856)

### Inferences
- 在电信场景下，这条学术线最值得借鉴的是"可复现的强基线组合"：GRU 监督模型、CoLES 嵌入加 GBDT、聚合特征加 GBDT。任何电信基础模型都应先与这三者在 out-of-time 切分上对比，才能证明价值。
- 流失、换套餐、欠费都属于"预测未来事件"类目标。按 EBES 的证据，单纯用 CoLES 类自监督嵌入大概率提升有限。人口属性推断（年龄、性别、家庭）属于"刻画已观测序列"类目标，更可能从自监督中获益。
- 电信的 CDR、上网会话序列可能也是高"静态性"数据（以周期性和习惯为主）。顺序信息的价值需要用打乱顺序的消融来实测，不能默认存在。

### Gaps
- NPPR 原论文和 TabBERT 原文没有直接抓取核实，只有二手引用。
- EHR 方向（如 BEHRT、Med-BERT、MOTOR 等）本次未覆盖，建议由其他调研分支补充。
- CoLES 原文的具体数值表没有读到，只拿到定性结论。

---

## Q2. 工业界交易基础模型：哪些有论文、哪些只是新闻稿，具体数字

### Takeaway
2025–2026 年出现了一批有 arXiv 论文的工业交易基础模型：Nubank nuFormer、Revolut PRAGMA（与 NVIDIA 合作）、Visa TransactionGPT 和 TREASURE、JPMorgan Large Payments Model、Ant International Antom 3-in-1（含完整在线 A/B）、Ant Group 的 Found 和 BYB。Stripe、Mastercard、Featurespace TallierLTM、Plaid 目前主要是博客或新闻稿声明。报告的增益量级大致是：AUC 的相对提升在 0.4%–12% 之间；PR-AUC / AP 这类面向少数类的指标常有几十到上百个百分点的相对提升；生产业务指标（损失率、流失）约改善 4%–38%。

### Cited Findings

**Nubank nuFormer【arXiv 论文 + 工程博客】**
- 论文 "Your Spending Needs Attention: Modeling Financial Habits with Transformers"，arXiv 2507.23267（2025-07-31，作者均来自 Nubank，未经同行评审）。 — [arXiv 2507.23267](https://arxiv.org/html/2507.23267v1)
- 模型与训练设置：
  - GPT 式因果解码器，约 24M 和 330M 两个规模（24 层、16 头，隐藏维 256 / 1024）。
  - 不用位置编码（NoPE），使用 FlashAttention。
  - 上下文 2048 token，消融了 512 / 1024 / 2048。
  - 目标为 CLM，不用 MLM。
  - Nubank 数据体量为 O(1000 亿) 笔交易、1 亿以上会员；joint fusion 训练使用 2.03 亿行。
  — [arXiv 2507.23267](https://arxiv.org/html/2507.23267v1)
- 下游任务是产品推荐 / 激活预测：触达后是否激活使用产品，标签约 6 个月后观测。相对 LightGBM 的测试 AUC：

| 方法 | 相对 AUC |
|---|---|
| 晚融合 | +0.97% |
| nuFormer（序列 Transformer + DCNv2 + PLR 数值嵌入的端到端 joint fusion） | +1.25% |

  - 论文称这一提升约等于一次成功模型上线通常增益的 3 倍；原文渲染为 "33x"，疑似排版错误。
  — [arXiv 2507.23267](https://arxiv.org/html/2507.23267v1)
- 规模和上下文的影响：
  - 330M 模型的 AUC 增益为 0.5177，24M 为 0.3123（论文 Table 3 的绝对 AUC 增益单位未说明）。
  - 更长的上下文、更多的微调数据都有帮助，且大模型获益更多（只有图，没有数字）。
  — [arXiv 2507.23267](https://arxiv.org/html/2507.23267v1)
- **生产效果：** joint fusion 模型上线后，用于降低长期流失，相对基线降低流失 4.4%（采用产品 6 个月后测得）。 — [arXiv 2507.23267](https://arxiv.org/html/2507.23267v1)
- 博客系列（building.nu.com）：
  - 系列共三篇："Understanding Our Customers' Finances Through Foundation Models"、"Defining an Interface Between Transaction Data and Foundation Models"、以及关于 fine-tuning / joint fusion 的第三篇。
  - 博客中 4 个推荐基准上无监督嵌入的平均提升：Model 3 SM +3.93 点，Model 3 LG（参数×4）+7.2 点，微调后 +9 点。
  - 内部标准是 1–1.25 点的提升就足以发布新模型。
  — [Nubank blog](https://building.nu.com/defining-an-interface-between-transaction-data-and-foundation-models/)

**Revolut PRAGMA【arXiv 论文 + NVIDIA 案例】**
- 论文 "PRAGMA: Revolut Foundation Model"，arXiv 2604.08649（v2 为 2026-08），作者来自 Revolut 与 NVIDIA。 — [arXiv 2604.08649](https://arxiv.org/html/2604.08649)
- 数据与模型：
  - 预训练数据：2,600 万用户，111 个国家，240 亿事件，2,070 亿 token，时间跨度 25 个月。
  - 编码器-only，分 Profile / Event / History 三个编码器。
  - 规模：10M（S）、100M（M）、1B（L）。
  - 训练算力：S 约 2 天 / 16×H100；M、L 约 2 周，L 用 32×H100；优化器 Muon + AdamW。
  — [arXiv 2604.08649](https://arxiv.org/html/2604.08649)
- 相对任务专用基线的提升（S / M / L）：

| 任务 | 指标 | S | M | L |
|---|---|---|---|---|
| 信用评分（12 个月违约） | PR-AUC | +70.3% | +98.0% | +130.2% |
| 信用评分 | ROC-AUC | +6.2% | +10.1% | +12.4% |
| 沟通触达 | PR-AUC | +76.6% | +76.7% | +79.4% |
| 周期交易 | F1 | ≈+5–6%，基本持平 | | |
| LTV | ROC-AUC | −0.8% | +0.9% | +2.6% |

  - AML 任务上 F-0.5 为 −47.1%，作者认为这是单用户编码器的局限。
  — [arXiv 2604.08649](https://arxiv.org/html/2604.08649)；[philippdubach 解读](https://philippdubach.com/posts/inside-pragma-revoluts-foundation-model-for-banking/index.md)
- 适配方式：
  - LoRA（rank 8，可训练参数约 2–4%）明显优于冻结嵌入加线性探针，例如产品推荐 mAP 提升 57–68%。
  - 以 M 为例，预训练后 LoRA 相对从头训练：触达 PR-AUC +18.6%，信用 PR-AUC +13.0%，推荐 mAP +10.3%；周期交易和 LTV 只提升 0.3–0.6%。
  — [arXiv 2604.08649](https://arxiv.org/html/2604.08649)
- 【厂商案例，Revolut 内部基准】NVIDIA 案例（2026-06-08）：
  - 部署：PRAGMA-S 用于实时欺诈筛查（亚秒级）。
  - 相对旧生产模型：欺诈召回 +64.7%，精确率 +16.7%，信用违约预测"2.3 倍"，推荐相关性 +41%，模型开发提速 3–5 倍。
  - 流失、LTV、异常检测列为未来计划，尚未部署。
  — [NVIDIA Revolut case study](https://www.nvidia.com/en-gb/case-studies/revolut/)

**Visa【两篇 arXiv】**
- TransactionGPT（Visa Research，arXiv 2511.08939，2025-11）：
  - 3D-Transformer：时间维解码器 + 元数据编码器 + 表格特征 Transformer。
  - 时间拆为 time_gap、month、year、day_of_week、day_of_month 五个字段。
  - 训练数据为"数十亿笔交易"。
  - 在一个业务关键指标上相对生产模型提升 22%；称在准确率和训练、推理速度上优于微调 LLM，但没有给出数字。
  - 未明确说明已部署。
  — [arXiv 2511.08939](https://arxiv.org/html/2511.08939v1)
- TREASURE（Yeh 等，Visa，arXiv 2511.19693，v3 为 2026-04）：
  - 训练数据：60 亿笔交易，1.5 亿以上商户。
  - 解码器；高基数类别用 InfoNCE，并通过 shared negative sampling 每批提供 1,024 个负样本。
  - 异常行为检测相对现有生产系统提升 111%。
  - 商户嵌入用于推荐，相对监督推荐模型的嵌入提升 104%。
  — [TREASURE](https://www.alphaxiv.org/abs/2511.19693)
- Visa 已于 2024-12 完成对 Featurespace 的收购。 — [Visa IR](https://investor.visa.com/news/news-details/2024/Visa-Completes-Acquisition-of-Featurespace/default.aspx)

**JPMorgan Large Payments Model【arXiv 2611.15814，2026-11】**
- 两个变体：
  - Independent：单笔交易内做字段级双向注意力，历史以聚合特征形式输入。
  - Sequence：每笔交易压缩为 M 个潜通道，并在交易之间做因果注意力。
- 数据：预训练最多 4,000 亿 token。
- 字段编码：
  - 数值：先做分位数缩放，再并行走 raw、Fourier、piecewise-linear 三个分支。
  - 类别：带 unseen / missing / N/A 特殊 token。
  - 高基数 ID：非均匀分区嵌入。
- 结果：
  - 欺诈 AP 约 +60%；有历史时 Sequence 变体再提升 20 个百分点以上。
  - Network Response macro-F1 提升 80% 以上；ACH 召回约 +27%。
  - LoRA 只需 670K 可训练参数。
- 生产：每天处理数百万笔交易，99% 请求在 60ms 内完成。
- 我抓到的部分截断在实验节之前，scaling 的具体数字未读到。
— [arXiv 2611.15814](https://arxiv.org/html/2611.15814v1)

**Ant International：Antom 3-in-1 Transformer【arXiv 2611.25403，2026-11，含在线 A/B】**
- 结构：序列 + 表格 + 图三类编码器，通过任务条件融合（MoE）组合。总参数约 7B（6.92B），每个任务路由激活约 1.74B。
- 序列预训练目标是 prefix-future contrast：历史前缀与其未来活动的摘要互为正样本。
- 迁移与标签效率：
  - 跨业务迁移相对从头训练，目标业务指标提升 34.5%，AUROC +0.0518。
  - 只用 25% 标签就超过全量标签从头训练。
- IBM TabFormer 基准：AP 0.3829，PRAGMA 为 0.3412。
- 在线 A/B（2026-06-08 至 10-14，覆盖约 30% 流量）：
  - 相对 XGB-Online：损失率 −37.88%，拒付率 −37.74%。
  - 相对 SAINT 式模型：损失率 −24.07%。
- 延迟（A10 GPU）：均值 46.66ms，P99 80.16ms。
— [arXiv 2611.25403](https://arxiv.org/html/2611.25403v1)

**Ant Group / Alipay 用户建模**
- Found（WWW'25 Companion，"Transferable and Forecastable User Targeting Foundation Model"）：
  - 约 5 亿 user-text 对。
  - 行为序列以 InfoNCE 做"预测未来窗口"式训练（7 周历史 → 2 周未来），表格部分用 MLM 30% + RTD。
  - 自 2024 年起部署在 Alipay 人群圈选平台。
  - 线上 CTR：二手车卖车意向人群 +30%，视频观看人群 +13.2%。
  — [arXiv 2412.12468](https://arxiv.org/pdf/2412.12468)
- BYB（Bootstrapping Your Behavior，Ant Group 等，arXiv 2506.11053）：
  - 不再逐个预测下一行为，而是预测"未来时间窗口所有行为的摘要嵌入"，用 EMA 教师网络。
  - 冻结时比次优预训练基线平均高 3.9%；预训练吞吐高约 99%。
  - Alipay 两个逾期风险任务线上 KS 分别 +2.7% 和 +7.1%。
  - 下一行为预测（NBP）在 Tmall 上表现很差。
  — [arXiv 2506.11053](https://arxiv.org/pdf/2506.11053)

**Stripe【博客 / 新闻稿，无论文】**
- 官方新闻稿（Sessions 2025）称：
  - 在"数百亿（tens of billions）笔交易"上训练。
  - 对大商户卡测试攻击的检测率"几乎一夜之间"提升 64%。
  — [Stripe newsroom](https://stripe.com/en-cn/newsroom/news/sessions-2025)
- 另一说法：工程师在 X 上称该指标从 59% 提升到 97%，转载于博客。
  - 59→97 的相对提升为 64%，与官方口径一致。
  - 该模型为自监督 Transformer，为每笔交易生成稠密嵌入。
  — [转载博客](https://ashyadav.micro.blog/2025/05/08/stripes-foundation-model-for-payments.html)；[AIM](https://analyticsindiamag.com/global-tech/how-stripe-used-ai-to-boost-fraud-detection-from-59-97-overnight/)
- 【未核实】Stripe 的模型规模、tokenization、目标函数均未公开。

**Mastercard LTM【只有宣传文章】**
- Mastercard 宣传文章（Steve Flinter，2026-09-17）：
  - "large tabular model"在"数十亿匿名交易"上训练。
  - 文中承认"few — if any — LTMs in production today"，没有给出任何量化结果。
  — [Mastercard](https://www.mastercard.com/global/en/news-and-trends/stories/2026/large-tabular-models-LTM-explained.html)

**Featurespace TallierLTM【新闻稿】**
- 2023-10 发布。
- 【厂商自报】在 5:1 误报比下，欺诈金额检测"最高提升 71%"；以 embedding API 形式提供（"behavioral bar code"）。
- 新闻稿称有一篇论文被 ACM ICAIF 2023 接收，但我未核实具体论文。
— [FF News](https://ffnews.com/news/featurespace-launches-tallierltm-the-first-large-transaction-model-using-generative-ai-for-the-financial-services-and-payments-industry)；[PYMNTS](https://www.pymnts.com/fraud-prevention/2023/featurespace-unveils-ai-large-transaction-model-to-combat-fraud/)

**Plaid【博客】**
- 2026-06-25 博客，序列基础模型：
  - 联合训练 CPC、Replaced Token Detection、Temporal Contrastive 三个目标。
  - 【测试阶段，非全量】ACH 风险：在 1% 动作率下，阻止的退单金额多 26.5%。
  - 信贷：在 70% 批准率下，违约风险降低 13.6%。
  - 未公开模型规模和数据量。
— [Plaid blog](https://plaid.com/blog/sequential-foundation-model/)

**NVIDIA 参考实现**
- 约 29M 参数的 Llama 式解码器，在 IBM TabFormer 上从头预训练。
- 自定义 tokenizer：每笔交易约 12 个 token，词表 6,251；对比 GPT-2 BPE 每笔约 39 个 token。
- 结果：
  - 只用嵌入时 ROC-AUC 0.8775，低于 XGBoost 原始特征的 0.9885。
  - 嵌入与原始特征合并后，AUC 0.9925（+0.41%），AP 从 0.1238 提升到 0.1755（+41.8%）。
— [NVIDIA blog](https://developer.nvidia.com/blog/build-your-own-transaction-foundation-model-for-financial-intelligence/)

**Sber（EventGPT 等）**
- EventGPT（Burakov，arXiv 2611.03302，无机构、无会议）：
  - 在 MBD-mini 上做层级 next-event 预训练，模型 22.9M 参数。
  - 冻结嵌入得分 0.786，不如 114 个工程特征 + CatBoost（0.816）；两者排序平均融合后为 0.824。
  - 下月无交易流失：EventGPT 0.935，低于 token 计数特征（0.955）和工程特征（0.956）。
— [arXiv 2611.03302](https://arxiv.org/pdf/2611.03302)

### Inferences
- **证据等级排序**：
  1. 有在线 A/B 和延迟数据：Antom、Nubank（流失 −4.4%）、Found / BYB（线上 CTR 和 KS）。
  2. 有论文但只给相对离线指标：PRAGMA、TREASURE、TransactionGPT、LPM。
  3. 只有新闻稿：Stripe、TallierLTM、Mastercard、Plaid。
- **工业界的共同做法**有三点：
  - 基础模型输出与传统表格特征融合（joint fusion、late fusion、嵌入拼接）。
  - 用 LoRA 或轻量头做适配。
  - 小模型做实时打分（PRAGMA-S 10M、Antom 47ms），大模型做离线高价值任务。

### Gaps
- Capital One、PayPal、WeBank、Alfa-Bank、Sber 内部的生产型交易基础模型，本次没有找到一手论文或带数字的公开材料。
- Stripe、Mastercard 的模型细节（规模、目标）未公开。
- TallierLTM 对应的 ICAIF 论文未核实。

---

## Q3. 数值 + 类别 + 文本 + 时间字段的事件如何 tokenization

### Takeaway
目前形成了两大流派，各有成功案例：
- **字段级离散 token 序列（LLM 式）**：数值分桶、日期拆成 token、文本用 BPE。Nubank、PRAGMA、EventGPT、NVIDIA 属于这一派。
- **每个事件一个稠密向量（层级式）**：先用 field transformer 或 MLP 把字段编码成行向量，再在事件序列上建模。TabBERT、UniTTab、FATA-Trans、TREASURE、TransactionGPT、LPM、SOHET、CoLES 属于这一派。

共识做法包括：数值用分位数分桶（约 21 个桶），或 PLR / Fourier 周期编码；时间同时编码 log 时间间隔和日历周期；纯文本序列化最浪费 token；层级（先事件内、后事件间）结构效率更高。

### Cited Findings
- **Nubank：** 金额符号 2 个 token + 金额 21 个分桶 + 月 / 日 / 星期 token + 描述 BPE，每笔交易约 14 个 token。博客明确比较了三种方案：
  - 交易 ID 查表：ID 空间巨大，存在冷启动问题。
  - 纯文本序列化：token 太多。
  - 选定的"特殊 token + BPE"折中方案。
  — [arXiv 2507.23267](https://arxiv.org/html/2507.23267v1)；[Nubank blog](https://building.nu.com/defining-an-interface-between-transaction-data-and-foundation-models/)
- **PRAGMA：**
  - 每个字段拆成 key token + value token + 时间坐标；约 60 个 key，约 2.8 万个 value token。
  - 数值用学习得到的百分位分桶，并为 0 单设一桶。
  - 低基数文本当作类别，高基数文本用 BPE。
  - 时间：自上一事件以来秒数的 soft log + 小时、星期、月中日的周期编码。
  - 每个事件截断到 24 个 token，每个用户最多保留 6,500 个事件。
  — [arXiv 2604.08649](https://arxiv.org/html/2604.08649)
- **EventGPT：**
  - 金额分 21 个分位桶；时间间隔按 ⌊8 ln(1+Δs/8)⌋ 分为 141 个桶。
  - 词表 12,828，每个事件约 8 个 token。
  - 层级结构（事件编码器 → 历史解码器 → token 解码器）比扁平 GPT 快约 2.5 倍。
  — [arXiv 2611.03302](https://arxiv.org/pdf/2611.03302)
- **NVIDIA：** 领域 tokenizer 每笔约 12 个 token，GPT-2 BPE 约 39 个；4K 上下文能装下约 315 笔交易，而 BPE 只能装约 102 笔。 — [NVIDIA blog](https://developer.nvidia.com/blog/build-your-own-transaction-foundation-model-for-financial-intelligence/)
- **数值嵌入：**
  - Gorishniy 等（Yandex，NeurIPS 2022）"On Embeddings for Numerical Features in Tabular Deep Learning"提出 piecewise-linear 与 periodic（PLR）数值嵌入。
  - Nubank 的 DCNv2 + PLR 是论文中唯一超过 LightGBM 的纯表格 DNN（+0.06%），加 L2 后 +0.08%。
  — [NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/9e9f0ffc3d836836ca96cbf8fe14b105-Abstract.html)；[arXiv 2507.23267](https://arxiv.org/html/2507.23267v1)
- **UniTTab：** Fourier 数值编码 + 把数值目标分桶后用交叉熵，是消融中最大的单项收益。时间戳拆成独立字段，持续有帮助。 — [UniTTab](https://arxiv.org/html/2302.06375v4)
- **LPM（JPMorgan）：** 数值字段并行使用 raw、Fourier、piecewise-linear 三种编码；类别字段显式设置 unseen / missing / N/A 三种特殊 token；高基数 ID 用非均匀分区嵌入。 — [arXiv 2611.15814](https://arxiv.org/html/2611.15814v1)
- **TREASURE / TransactionGPT：**
  - 数值先取 log 再接线性层，类别用嵌入表。
  - 高基数商户输出用 InfoNCE + 共享负样本。
  - 时间拆为 5 个字段。
  — [TREASURE](https://www.alphaxiv.org/abs/2511.19693)；[TransactionGPT](https://arxiv.org/html/2511.08939v1)
- **SOHET：** 不建 token 词表，每个事件一个向量；按事件类型分别用 FT-Transformer 编码其字段（天然适配"多种事件 schema"），时间差用 PLE 编码。 — [SOHET](https://arxiv.org/pdf/2606.21356)
- **LLM 路线中的时间编码：**
  - Language-TPP 用 byte token 编码时间：每个时间值 4 个 token，默认 tokenizer 需要 11 个；byte 编码的精度也优于字符串编码。
  - LLM4ES 把类别编码替换为自然语言描述，并用多种文本格式增强。
  — [Language-TPP](https://arxiv.org/html/2502.07139v1)；[LLM4ES](https://arxiv.org/html/2508.05688v2)
- **只保留事件类型的影响：** 在 Sber Age 数据上，只用事件类型比用全部 token 低 24.94%（Matched-F1）。说明金额等字段很关键，不能只保留事件类型。 — [arXiv 2510.05856](https://arxiv.org/pdf/2510.05856)

### Inferences
- **电信异构事件**（通话 / 短信、数据会话、App 使用、充值、账单、套餐变更、投诉）的 schema 差异很大。比较合适的方案是"PRAGMA 式 key-value-时间三元组"或"SOHET / UniTTab 式按事件类型分别编码字段"，两者都原生支持多种 row type。
- **字段编码建议：**
  - 金额、流量、时长：分位数分桶（约 20 桶）+ 0 值单独一桶，或使用 PLR。
  - 小区 / 基站 ID、App ID、对端号码等高基数 ID：哈希或分区嵌入，配合 InfoNCE 输出。
  - 投诉文本、套餐名：BPE，或用冻结的文本编码器。
  - 时间：log 时间间隔 + 小时 / 星期 / 月中日周期。月中日对账单日、充值周期尤其重要。
- **控制序列长度：** CDR 和数据会话事件量可能比银行交易高 1–2 个数量级。应把高频事件聚合成时间窗口 token（GTS-LUM 用 15 分钟槽，BYB 按日池化），或采用层级结构，否则上下文会爆炸。

### Gaps
- 我没有找到对"字段级 token"与"每事件一个向量"在同一数据上做大规模受控对比的公开研究，现有对比都夹杂了模型规模差异。

---

## Q4. 自监督预训练何时优于纯监督；scaling（参数、上下文、数据）

### Takeaway
预训练的收益高度依赖条件。

明显有效的情形：
- 标签稀缺或低数据（LLM4ES 单样本时 0.820 vs 0.712；Antom 只用 25% 标签就超过全量从头训练）。
- 少数类指标（PR-AUC、AP）。
- 跨任务、跨业务复用。
- 与原始表格特征融合使用。

收益有限或为负的情形：
- 标签充足、目标是"未来事件"的任务（EBES、MBD 的结论）。
- 冻结嵌入单独使用（NVIDIA、EventGPT 的嵌入都不如原始特征或工程特征）。
- 周期性 / LTV 类任务（PRAGMA 只有 +0.3–0.6%）。

关于 scaling：参数从 10M 到 1B 对信用、PR-AUC 类任务呈单调收益；对其他任务很快饱和。行为数据的最优"数据/参数比"远低于文本，并且存在过拟合拐点。

### Cited Findings
- **EBES：** CoLES 对"未来事件"类目标无显著提升；模型排名随数据规模变化，小子集方差更大。 — [EBES](https://arxiv.org/html/2410.03399v2)
- **MBD：** 监督 RNN（0.819）优于 CoLES（0.773）和 TabBERT（0.762），作者归因于数据量大、标签多。 — [MBD](https://arxiv.org/html/2409.17587v2)
- **PRAGMA：**
  - 规模收益：信用 PR-AUC 从 S 的 +70.3%、M 的 +98.0% 到 L 的 +130.2%，单调上升。
  - 饱和或非单调：触达 ROC-AUC 不单调（+19.6% / +17.4% / +20.4%）；周期交易持平；作者称 S 在交易类和 LTV 类任务上已有竞争力。
  - 预训练 + LoRA 相对从头训练：信用 +13%，触达 +18.6%，LTV 只有 +0.3–0.4%。
  — [arXiv 2604.08649](https://arxiv.org/html/2604.08649)
- **Nubank：**
  - 330M 优于 24M。
  - 更长上下文（512 → 2048）和更多微调数据（5M → 100M 行）都有帮助，且大模型获益更多。
  - 博客中参数×4 带来 +7.2 点（小模型为 +3.93 点）。
  — [arXiv 2507.23267](https://arxiv.org/html/2507.23267v1)；[Nubank blog](https://building.nu.com/defining-an-interface-between-transaction-data-and-foundation-models/)
- **EventGPT（MBD-mini，小规模）：**
  - 上下文从 2,048 扩到 8,192 没有提升（0.774 → 0.772）。
  - 宽度 384 → 1024（22.9M → 139.7M）只从 0.786 提升到 0.791（单种子）。
  - 只用交易预训练反而优于多模态预训练（0.793 vs 0.774）。
  — [arXiv 2611.03302](https://arxiv.org/pdf/2611.03302)
- **BehaveGPT（清华 + 荣耀，手机行为日志）：**
  - 拟合的 scaling law 为 L(N,D)=C_N·N^−0.51 + C_D·D^−0.23 + L₀。
  - 最优数据/参数比约为 5，远低于 Llama2 的约 70–100。
  - 超过某个规模后会过拟合、性能骤降。
  - 数据约 5,000 万条时 GPT-2 式模型更好；约 6 亿条时行为模型反超。
  — [BehaveGPT](https://arxiv.org/pdf/2505.17631)
- **"Scaling Laws for Behavioral Foundation Models over User Event Sequences"（Brüel Gabrielsson，arXiv 2606.05257）：**
  - 约 600 次运行，覆盖 10^15–10^19 FLOPs。
  - 计算最优配置下，事件嵌入器只占约 2% 参数。
  - 低算力时比文本更偏重数据，随算力增大逐渐接近 Chinchilla。
  - 评估指标本身会改变最优配方。
  - 未给出明确的幂指数。
  — [arXiv 2606.05257](https://arxiv.org/abs/2606.05257)
- **TREASURE：** 做了参数 scaling 研究，并外推到约 1 万亿笔交易（我拿到的页面只有图，没有数字）。 — [TREASURE](https://www.alphaxiv.org/abs/2511.19693)
- **嵌入与融合：**
  - NVIDIA：只用嵌入时 AUC 0.8775，低于基线的 0.9885；合并后 0.9925。
  - Nubank：joint fusion（+1.25%）优于 late fusion（+0.97%）。
  - LLM4ES：与 CoLES 集成最好。
  — [NVIDIA](https://developer.nvidia.com/blog/build-your-own-transaction-foundation-model-for-financial-intelligence/)；[Nubank](https://arxiv.org/html/2507.23267v1)；[LLM4ES](https://arxiv.org/html/2508.05688v2)
- **目标函数的选择：**
  - BYB 发现逐个预测下一行为（NBP）低效且效果差，改为预测未来窗口的摘要后更好。
  - Found 采用"预测未来窗口"的对比学习。
  - Antom 采用 prefix-future contrast。
  - 三者都指向同一结论：对行为序列来说，"预测未来一段时间的汇总"优于"逐 token 预测"。
  — [BYB](https://arxiv.org/pdf/2506.11053)；[Found](https://arxiv.org/pdf/2412.12468)；[Antom](https://arxiv.org/html/2611.25403v1)
- **全参数与 LoRA：**
  - LLM4ES 中全参数微调优于 LoRA（0.849 vs 0.830）。
  - PRAGMA 中 LoRA 远优于冻结探针。
  — [LLM4ES](https://arxiv.org/html/2508.05688v2)；[PRAGMA](https://arxiv.org/html/2604.08649)

### Inferences
- **数据量对比：** 电信运营商通常有数千万到上亿用户、每人每天数十至数百条事件，数据量与 Revolut（2,070 亿 token）、Nubank（O(1000 亿) 笔交易）同级甚至更大。因此有条件训练 100M–1B 级别的模型。但证据显示，模型变大的收益集中在"信用类、少数类"任务上。
- **对流失、套餐升降档这类任务的预期：** 这类任务标签充足，较现实的收益是 AUC +1% 级，加上业务指标几个百分点（参考 Nubank：AUC +1.25%、流失 −4.4%）。不应预期出现 PR-AUC 翻倍那种"新闻稿级"的数字。
- **推荐方案：** 采用"预测未来窗口摘要"类目标（BYB、Found、CPC），并与原始特征做 joint fusion。

### Gaps
- 尚无公开研究在同一数据上系统地给出交易/行为序列的参数 × 数据 × 上下文三维 scaling 幂律，只有 BehaveGPT 的单一拟合，以及 arXiv 2606.05257 的定性结论。
- JPMorgan LPM 与 TREASURE 的 scaling 数值未能读到。

---

## Q5. 在电信 / 移动运营商数据上的直接应用

### Takeaway
直接把"事件序列基础模型"用在运营商数据上的公开工作很少：
- 最直接的是华为 GTS-LUM（LLM + 电信行为序列，用于 OTT 业务推荐）。
- 荣耀 + 清华的 BehaveGPT 用的是手机终端行为日志，不是运营商数据。
- 电信流失方向的最新证据仍以表格模型为主（TabPFN 对比调参 GBDT）。

我没有找到运营商公开发表、在 CDR 序列上做自监督预训练并报告流失或信用生产 A/B 的论文。

### Cited Findings
- **GTS-LUM（Huawei GTS，Xi'an；arXiv 2504.06511）：**
  - 数据：通话、数据使用、业务交互日志；训练集 193,799 用户，平均序列长 4,832，跨度 3 个月；未披露是哪家运营商。
  - 时间处理：每天切成 15 分钟槽，同槽行为共享时间 ID，并附语义描述（工作日/周末、早高峰/深夜等）。
  - 行为语义：用 BGE-M3 文本嵌入 + 谱聚类生成层级语义 ID。
  - 多模态：表格（位置、终端、套餐）由 TableGPT2 编码，共现图由 Node2Vec 编码，再经 Q-former 融合。
  - 骨干与训练：TinyLlama-1.1B 解码器保持冻结；使用 200 张 Ascend 910B2。
  - 任务与结果：只评估了 OTT 业务推荐，R@5 为 4.94%，HLLM-1B 为 3.89%，HSTU-1B 为 2.09%。去掉时间戳处理后 R@5 降到 2.02。
  - 局限：流失、套餐升降档只是写在动机里，没有评估；没有生产部署。论文内两个"相对 HLLM 提升"的数字自相矛盾（31.38% vs 57.93%）。
  — [GTS-LUM](https://arxiv.org/pdf/2504.06511)
- **BehaveGPT（清华 + 荣耀）：**
  - 数据：81,102 名用户 3 个月手机使用日志（114 种事件、39 类行为）。
  - 输入：每条记录由 星期 / 时段 / 位置 / 事件 四个 ID 嵌入拼接而成。
  - 训练：DRO 式 next-behavior 预训练。
  - 结果：在下一行为、新行为、长期生成、跨域迁移上均优于基线；给出了 scaling law（见 Q4）。
  - 论文内数据规模的表述存在矛盾。
  — [BehaveGPT](https://arxiv.org/pdf/2505.17631)
- **电信流失 + 表格基础模型（Polas，arXiv 2611.12942）：**
  - 数据集：Cell2Cell、Orange KDD Cup 2009、伊朗运营商等。
  - TabPFN-3.5 的 AUC 略优于调参后的 LightGBM（Cell2Cell 0.702 vs 0.685；Orange 0.748 vs 0.734）。
  - 期望利润：在 Cell2Cell（+1.9%）和伊朗数据（+7.6%）上显著更高。
  - 注意：TabPFN-3.5 权重不可商用。
  — [arXiv 2611.12942](https://arxiv.org/pdf/2611.12942)
- **金融数据上的 churn 类任务：**
  - Rosbank churn（CoLES 0.841 / LLM4ES 0.851）。
  - VTB DataFusion churn（CMLM+CoLES 0.736）。
  - UniTTab 私有 RBAT churn（F1 0.604 vs XGBoost 0.485）。
  - Nubank 在线流失 −4.4%。
  — [LLM4ES](https://arxiv.org/html/2508.05688v2)；[CMLM](https://arxiv.org/html/2408.09995v3)；[UniTTab](https://arxiv.org/html/2302.06375v4)；[Nubank](https://arxiv.org/html/2507.23267v1)
- **非银行场景的近似迁移：** BYB 在 Alipay App 行为上预测 Active-30d、Login-90d、Unbind-30/90d，这些与电信"活跃 / 流失 / 销户"高度同构。 — [BYB](https://arxiv.org/pdf/2506.11053)

### Inferences
- 电信领域的公开空白很大。最可借鉴的直接参照是 GTS-LUM（时间分槽 + 语义 ID）和 BYB（以 App 活跃、解绑作为下游任务）。流失的工程化证据目前只能从银行、金融科技类比得来（Nubank、Rosbank、VTB）。
- **设计要点汇总（供报告撰写者综合使用）：**
  1. **事件 schema：** 每条事件统一表示为 key-value-时间三元组（PRAGMA）。CDR 中对端号码、基站做哈希嵌入，App 用 ID 嵌入；数值（时长、流量、金额）用分位数分桶加 0 值桶；投诉和工单文本用 BPE 或冻结的文本编码器。
  2. **静态画像与动态事件分开：** 套餐、终端、合约期放 Profile 编码器（参考 FATA-Trans 和 PRAGMA；PRAGMA 去掉 Profile 后信用 PR-AUC −31.8%）。
  3. **按天或按小时窗口聚合高频事件**（GTS-LUM 15 分钟槽，BYB 日池化），采用层级"事件内 → 事件间"结构（EventGPT、LPM），以控制上下文长度。
  4. **预训练目标：** 以"预测未来窗口摘要 / 前缀-未来对比"（BYB、Found、Antom）为主，CoLES 式全局对比为辅。不建议只用逐 token 的 NBP。
  5. **适配与基线：** 用 LoRA 适配 + 与现有 GBDT 特征做 joint fusion；用 out-of-time 切分做评估；基线至少包括 GBDT 聚合特征、监督 GRU、CoLES。
  6. **模型分层：** 实时场景（反欺诈、SIM 卡劫持、异常充值）用 10M 级模型；离线流失、信用、交叉销售用 100M–1B 级模型。
  7. **合理预期：** 流失、propensity 类任务的 AUC 预期提升在 +0.5–2% 量级；PR-AUC 和小样本任务可能有大幅相对提升。
- **数据量的潜在风险：** 电信数据可能也具有很强的"周期 / 静态"性质，应先做打乱顺序和去掉时间的消融（EBES 方法）来确认是否值得上序列模型。

### Gaps
- 没有找到中国移动、Vodafone、Telefónica、Orange、SK Telecom、Verizon 等运营商关于用户事件序列自监督或基础模型的一手论文或带数字的工程博客。这可能是公开信息缺失，而非实践缺失，建议其他分支专门检索运营商 AI 报告。
- GTS-LUM 的发表会议、实际部署情况未知。
- 没有找到基于 CDR 的信用评分（alternative credit scoring）与序列基础模型结合的公开研究。本分支未覆盖，建议另查。
