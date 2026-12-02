# 深度 CTR 模型与特征交叉

> 最后更新：2026-12-02 · 一句话判断：2016–2020 年"设计更好的显式交叉结构"是主线，2021 年后边际收益明显递减（公开基准上多数结构差距很小）；2024 年起重心转向"可扩展的交叉骨干"（Wukong、RankMixer、HSTU/Kunlun 一类），问题从"怎么交叉"变成"怎么让排序模型像大模型一样随算力变好"。

## 1. 要解决的问题
点击率（CTR）/ 转化率（CVR）预估是广告、信息流、电商排序阶段的核心。输入是海量稀疏类别特征（用户 ID、物品 ID、上下文、交叉统计），难点在于：
- **特征交叉**：用户行为往往取决于特征组合（"年轻用户 × 晚上 × 游戏类"），而组合数量爆炸。
- **稀疏与记忆/泛化**：既要记住高频组合，又要泛化到没见过的组合。
- **线上约束**：毫秒级延迟、每秒数十万次打分、模型每天甚至实时更新。

## 2. 开创性前史（2016 年前，简述）
| 年份 | 工作 | 意义 |
|---|---|---|
| 2010 | Factorization Machines（Rendle）[DOI](https://doi.org/10.1109/ICDM.2010.127) | 用隐向量内积建模二阶交叉，解决稀疏组合无法学习的问题，后来几乎所有深度 CTR 模型都继承了它的"嵌入 + 交叉"思想 |
| 2013 | Google 广告 CTR（FTRL-Proximal）[DOI](https://doi.org/10.1145/2487575.2488200) | 超大规模在线逻辑回归的工程范式：稀疏、在线学习、按坐标学习率 |
| 2014 | Facebook GBDT + LR [DOI](https://doi.org/10.1145/2648584.2648589) | 用树模型自动构造交叉特征，再喂给线性模型；"自动特征工程"的早期工业答案 |
| 2016 | FFM（Field-aware FM）[DOI](https://doi.org/10.1145/2959100.2959134) | 按字段区分隐向量，Kaggle CTR 比赛冠军方案 |

## 3. 关键工作（2016 年起）

| 年份 | 工作 | 机构 | 核心想法 | 意义 |
|---|---|---|---|---|
| 2016 | Wide & Deep [arXiv](https://arxiv.org/abs/1606.07792) | Google（Play 商店） | 线性"宽"部分负责记忆，DNN"深"部分负责泛化，联合训练 | 深度学习进入工业排序的标志性工作，确立"嵌入层 + MLP"基本骨架 |
| 2016 | FNN [arXiv](https://arxiv.org/abs/1601.02376)、PNN [arXiv](https://arxiv.org/abs/1611.00144) | UCL、上海交大 | 用 FM 预训练嵌入 / 在嵌入后加内积、外积层 | 最早系统探索"显式交叉层 + DNN" |
| 2017 | DeepFM [arXiv](https://arxiv.org/abs/1703.04247) | 华为诺亚 | 用 FM 替代 Wide 部分，与 DNN 共享嵌入，无需人工交叉特征 | 工业界最广泛使用的基线之一 |
| 2017 | DCN（Deep & Cross）[arXiv](https://arxiv.org/abs/1708.05123) | Google | Cross 层显式构造有界阶数的多项式交叉，参数量线性 | "显式高阶交叉"路线的起点 |
| 2017 | NFM [arXiv](https://arxiv.org/abs/1708.05027)、AFM [arXiv](https://arxiv.org/abs/1708.04617) | 新加坡国立大学 | 双线性池化 / 注意力加权交叉 | 把注意力引入特征交叉 |
| 2018 | xDeepFM（CIN）[arXiv](https://arxiv.org/abs/1803.05170) | 微软、中科大 | 向量级（vector-wise）显式高阶交叉 | 显式交叉的代表性结构 |
| 2019 | AutoInt [arXiv](https://arxiv.org/abs/1810.11921) | 北大、Mila | 多头自注意力做特征交叉 | Transformer 进入特征交叉 |
| 2019 | FiBiNET [arXiv](https://arxiv.org/abs/1905.09433) | 新浪微博 | SENet 学习特征重要性 + 双线性交叉 | 特征重要性建模 |
| 2019 | DLRM [arXiv](https://arxiv.org/abs/1906.00091) | Meta | 嵌入 + 两两点积交叉 + MLP 的开源参考模型与并行方案 | 成为工业与硬件基准（MLPerf 推荐赛道） |
| 2020 | DCN-V2 [arXiv](https://arxiv.org/abs/2008.13535) | Google | 矩阵版 Cross 层 + 低秩混合专家 | Google 多个生产系统采用；"简单而强"的工业结构 |
| 2020 | BARS / FuxiCTR 开放基准 [arXiv](https://arxiv.org/abs/2009.05794) | 华为诺亚 | 统一调参后重测 20+ 模型 | 发现很多"新结构"在充分调参后差距很小，见 [13-评估与可复现性](../13-evaluation-reproducibility/) |
| 2021 | MaskNet [arXiv](https://arxiv.org/abs/2102.07619) | 新浪微博 | 实例引导的乘性掩码（instance-guided mask） | 乘性交互重新受到重视 |
| 2022 | DHEN [arXiv](https://arxiv.org/abs/2203.11014) | Meta | 把多种交叉模块堆叠成层次化集成 | 承认"没有单一最优交叉"，转向组合与堆叠 |
| 2023 | PEPNet [arXiv](https://arxiv.org/abs/2302.01115) | 快手 | 用个性化先验信号生成门控参数，调节嵌入与 DNN | 参数个性化，多场景、多任务统一 |
| 2023 | FinalMLP [arXiv](https://arxiv.org/abs/2304.00902) | 华为诺亚 | 两个带特征选择的 MLP 流 + 双线性融合 | 证明精心设计的 MLP 即可达到 SOTA，再次说明结构红利见顶 |
| 2024 | Wukong [arXiv](https://arxiv.org/abs/2403.02545) | Meta | 堆叠因子分解机（FM block）作为可扩展交叉骨干 | 首次在推荐排序模型上展示跨两个数量级的 scaling law，见 [09-scaling-laws](../09-scaling-laws/) |
| 2025 | RankMixer [arXiv](https://arxiv.org/abs/2507.15551) | 字节跳动（抖音） | 面向 GPU 的 token mixing + 逐 token FFN/MoE，替代异构手工交叉模块 | 把排序模型 MFU 提到大模型量级、参数扩到十亿级，强调"硬件友好"本身就是创新 |
| 2025 | OneTrans [arXiv](https://arxiv.org/abs/2510.26104) | 字节跳动、南洋理工大学 | 一个因果 Transformer 把序列特征和非序列特征当作同一个 token 流处理；序列 token 共享参数、非序列 token 各自独立参数；金字塔式逐层裁剪序列 token，跨请求复用用户侧 KV cache | 交叉与序列两条线合流；线上 A/B 人均 GMV +5.68% |

## 4. 思想脉络
1. **从人工交叉到自动交叉**：GBDT+LR → FM → Wide&Deep → DeepFM，目标是去掉人工特征工程。
2. **显式 vs 隐式**：DCN/xDeepFM 认为 MLP 学不好乘性交互，需要显式结构；Rendle 等人 2020 年的复现（见 13）表明 MLP 学点积确实困难，但工业结果上二者常常组合使用。
3. **结构红利见顶**：2020 年后多个独立基准显示新结构相对 DCN-V2 / DeepFM 的提升普遍在千分之几 AUC 量级，研究开始转向特征、数据、多任务和规模。
4. **转向可扩展骨干**：2024 年后的问题是"增加算力是否持续带来收益"。Wukong、RankMixer 以及 Meta GEM 的 Kunlun 结构都把"GPU 利用率、可堆叠、可扩展"作为一等设计目标。

## 5. 争论与局限
- 公开数据集（Criteo、Avazu）已基本饱和，论文间 0.1% 级 AUC 差异难以说明工业价值。
- 离线 AUC 与线上收益的关系不稳定，很多结构只在发表机构的数据上有效。
- 显式交叉结构往往算子碎片化，GPU 利用率低，这是 2024 年后被替换的主要原因之一。

## 6. 开放问题
- [ ] 排序模型能否完全去掉手工交叉特征和统计特征（X 2026 年开源的 Grok 排序器声称已不依赖手工相关性特征，见 [07](../07-generative-recommendation/)）？
- [ ] 交叉结构与序列结构是否会被一个统一 Transformer 完全吸收？
- [ ] 稀疏 ID 嵌入是否会被语义 ID / 内容表示部分替代？

## 7. 相关目录
[02-用户行为建模](../02-user-behavior-modeling/) · [09-scaling-laws](../09-scaling-laws/) · [14-系统与基础设施](../14-systems-infra/)
