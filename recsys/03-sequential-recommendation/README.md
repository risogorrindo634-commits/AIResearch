# 序列推荐与会话推荐

> 最后更新：2026-12-02 · 一句话判断：学术界的序列推荐从 RNN（GRU4Rec）到自注意力（SASRec）基本定型，此后多年的"新结构"在严格评估下提升有限（甚至 SASRec 调好损失函数后仍是强基线）；真正的突破来自**范式转移**——把"预测下一个物品"变成"生成下一个语义 ID"（TIGER）和"大规模序列转导"（HSTU），这条线已并入 [07-生成式推荐](../07-generative-recommendation/)。

## 1. 要解决的问题
给定用户按时间排列的交互序列 `i₁, i₂, …, iₜ`，预测 `iₜ₊₁`。
- **会话推荐**：匿名用户、只有本次会话（电商、新闻），无长期画像。
- **序列推荐**：有用户 ID，序列跨会话。

与 [02](../02-user-behavior-modeling/) 的区别：这里通常是"对全物品库打分/检索"的下一物品预测，更接近召回和学术基准；02 是排序阶段"候选 × 历史"的打分。

## 2. 开创性前史
- 2010 FPMC（Rendle 等）：马尔可夫链 + 矩阵分解，用于下一篮推荐。
- 2015–2016 GRU4Rec（见下表）是深度序列推荐的起点。

## 3. 关键工作

| 年份 | 工作 | 机构 | 核心想法 | 意义 |
|---|---|---|---|---|
| 2016 | GRU4Rec [arXiv](https://arxiv.org/abs/1511.06939) | Gravity R&D、Telefonica | RNN 做会话推荐，会话并行 mini-batch、排序损失 | **开创性**：深度学习会话推荐的起点（ICLR 2016） |
| 2017 | NARM [arXiv](https://arxiv.org/abs/1711.04725) | 山东大学 | RNN + 注意力捕获当前会话主要意图 | 会话意图建模 |
| 2018 | Caser [arXiv](https://arxiv.org/abs/1809.07426) | 西蒙弗雷泽大学 | 把序列嵌入看成"图像"，用横竖卷积建模 | CNN 路线 |
| 2018 | SASRec [arXiv](https://arxiv.org/abs/1808.09781) | UCSD | 单向自注意力预测下一物品 | **至今最重要的学术基线**；GPT 式结构在推荐中的先驱 |
| 2019 | BERT4Rec [arXiv](https://arxiv.org/abs/1904.06690) | 阿里 | 双向 Transformer + 完形填空（masked item）训练 | 双向建模；后续复现显示与 SASRec 的差距主要来自训练设置 |
| 2019 | SR-GNN [arXiv](https://arxiv.org/abs/1811.00855) | 中科院自动化所 | 把会话构造成图，用 GNN 建模物品转移 | 图方法进入会话推荐，见 [04](../04-graph-recommendation/) |
| 2020 | S3-Rec [arXiv](https://arxiv.org/abs/2008.07873) | 人民大学 | 利用属性、子序列等的互信息最大化自监督预训练 | 自监督预训练 |
| 2020 | CL4SRec [arXiv](https://arxiv.org/abs/2010.14395) | 阿里 | 序列增强（裁剪、掩码、重排）+ 对比学习 | 对比学习浪潮（2020–2022） |
| 2023 | 大规模序列推荐 scaling law [arXiv](https://arxiv.org/abs/2311.11351) | 人民大学 | 把 SASRec 类模型扩到约 8 亿参数，观察到幂律 | 学术界最早的序列推荐 scaling 研究之一，见 [09](../09-scaling-laws/) |
| 2023 | TIGER [arXiv](https://arxiv.org/abs/2305.05065) | Google | 用 RQ-VAE 把物品编码成语义 ID，自回归生成下一物品的语义 ID | **开创性**：生成式检索进入推荐，详见 [07](../07-generative-recommendation/) |
| 2024 | HSTU [arXiv](https://arxiv.org/abs/2402.17152) | Meta | 序列转导统一召回和排序，万亿参数级、线上大幅提升 | 序列推荐从学术基线变成工业主干，详见 [07](../07-generative-recommendation/) |
| 2024 | HLLM [arXiv](https://arxiv.org/abs/2409.12740) | 字节跳动 | 物品 LLM 把文本编码为物品嵌入，用户 LLM 对嵌入序列建模 | 用预训练 LLM 权重做序列推荐的层次化方案，见 [08](../08-llm-for-recsys/) |

## 4. 思想脉络
1. **结构**：RNN → CNN → 自注意力，2018 年 SASRec 之后结构基本收敛。
2. **训练目标比结构更重要**：多项复现（见 [13](../13-evaluation-reproducibility/)）表明，SASRec 换成交叉熵全量 softmax（而非一个负样本的 BCE）后可以追平或超过 BERT4Rec 及许多后续模型。
3. **自监督/对比学习**（2020–2022）：大量论文报告提升，但多基于采样评估指标和小数据集，工业影响有限。
4. **范式转移**：从"打分"到"生成"（TIGER），从"小模型"到"可扩展序列模型"（HSTU、scaling law 研究）。

## 5. 争论与局限
- 常用基准（MovieLens、Amazon Beauty 等）规模小、序列短，且存在数据泄漏（按用户而非按时间切分）问题。
- 采样评估（1 正例 + 100 负例）会改变模型排序，见 [13](../13-evaluation-reproducibility/)。
- 学术模型很少考虑物品冷启动和物品库动态变化。

## 6. 开放问题
- [ ] 序列推荐的"预训练-微调"能否跨数据集迁移（ID 不通用，语义 ID 和文本是候选方案）？
- [ ] 会话推荐在有了 LLM 后是否会被对话式推荐取代？
- [ ] 学术界能否建立接近工业规模的公开序列基准？（快手 2026 年随 Multi-Decoder OneRec 发布的 Kwai26 数据集是一个尝试，见 [07](../07-generative-recommendation/)）

## 7. 相关目录
[02-用户行为建模](../02-user-behavior-modeling/) · [07-生成式推荐](../07-generative-recommendation/) · [13-评估与可复现性](../13-evaluation-reproducibility/)
