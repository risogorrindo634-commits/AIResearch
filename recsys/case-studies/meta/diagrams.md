# Meta 推荐系统图解（Mermaid）

> 最后更新：2026-12-08 · 属于 [Meta 推荐系统案例](README.md)。本文只画图，每张图下面用几句话说明怎么读；数字和来源见 [正文](README.md)、[技术发展全景](evolution.md)、[生成式推荐](generative-recommendation.md) 和 [sources.md](sources.md)。
>
> **注意**：Meta 没有公开完整的系统架构图。这里的图是根据其论文、工程博客和财报**拼合重建**的示意图，组件之间的连接关系是按公开描述推断的，不代表 Meta 内部的真实部署拓扑。自然内容推荐的公开细节远少于广告，图中以广告链路为主。

## 目录

1. [一次推荐请求的完整流程](#1-一次推荐请求的完整流程)
2. [离线、近线、在线三层架构](#2-离线近线在线三层架构)
3. [关键组件的输入与输出](#3-关键组件的输入与输出)
4. [召回层：多路召回并存](#4-召回层多路召回并存)
5. [排序层：从特征到最终分数](#5-排序层从特征到最终分数)
6. [用户历史的分档处理](#6-用户历史的分档处理)
7. [长记忆检索（Memento）](#7-长记忆检索memento)
8. [两阶段用户模型（LLaTTE）](#8-两阶段用户模型llatte)
9. [中心基础模型 GEM 与知识迁移](#9-中心基础模型-gem-与知识迁移)
10. [HSTU：生成式训练与在线打分](#10-hstu生成式训练与在线打分)
11. [语义分词（GenRecs Tokenization）](#11-语义分词genrecs-tokenization)
12. [训练数据闭环](#12-训练数据闭环)
13. [技术演进路线](#13-技术演进路线)

---

## 1. 一次推荐请求的完整流程

```mermaid
flowchart TD
    U["用户打开 Feed / Reels / Explore<br/>产生一次请求"] --> Q["请求上下文<br/>用户 ID、版位、时间、设备"]

    Q --> R["召回 Retrieval<br/>从数十亿内容 / 千万到亿级广告中<br/>选出数百到数千个候选"]
    R --> E["粗排 Early-stage Ranking<br/>轻量模型，数千 → 约 100"]
    E --> L["精排 Late-stage Ranking<br/>多任务模型预测点击、点赞、分享、<br/>观看、转化、隐藏等概率"]
    L --> V["价值模型 Value Model<br/>按正负权重把多个概率合成一个分数<br/>（广告侧再结合出价）"]
    V --> RR["重排与规则<br/>多样性、同作者打散、完整性降权"]
    RR --> S["展示给用户"]

    S --> FB["用户行为日志<br/>点击、观看时长、转化、问卷"]
    FB --> T["训练与特征更新<br/>持续在线训练、用户嵌入刷新、索引重建"]
    T -.->|"新模型 / 新嵌入 / 新索引"| R
    T -.-> E
    T -.-> L

    UM[("预先算好的用户表示<br/>LLaTTE 用户嵌入、FM 表示缓存、<br/>Memento 长记忆")] -.->|"在线读取，不在延迟路径上计算"| R
    UM -.-> L
```

**怎么读**：实线是一次请求在毫秒级时间内走过的路径，漏斗逐层缩小候选；虚线是不在请求路径上、提前准备好的东西。Meta 2024–2026 年的大部分工作，都是把重计算从实线挪到虚线上。

---

## 2. 离线、近线、在线三层架构

```mermaid
flowchart LR
    subgraph OFF["离线：小时到天级，不受延迟约束"]
        direction TB
        GEMT["GEM 中心基础模型训练<br/>数千张 GPU，持续训练"]
        UMT["上游用户模型<br/>LLaTTE / SUM"]
        TOK["语义分词器<br/>GenRecs Tokenization"]
        LLM["LLM 内容理解<br/>Muse 等多模态模型"]
        IDX["长记忆索引构建<br/>Memento 周块 + 量化"]
    end

    subgraph NEAR["近线：异步预计算与缓存"]
        direction TB
        UE[("用户嵌入缓存")]
        FMC[("FM 表示缓存<br/>LoopFM 历史表示、<br/>Solaris 投机预计算")]
        VI[("历史向量索引<br/>VectorDP")]
        AE[("广告 / 内容嵌入与语义 token")]
        KV[("用户历史 KV 存储")]
    end

    subgraph ON["在线：O(100ms) 内完成"]
        direction TB
        AND["召回<br/>Andromeda / 生成式检索 / 双塔"]
        ESR["粗排"]
        LSR["精排<br/>Adaptive Ranking / 垂直模型"]
        VM["价值模型与重排"]
        AND --> ESR --> LSR --> VM
    end

    UMT --> UE
    GEMT --> FMC
    GEMT -->|"知识蒸馏 / 表示迁移"| LSR
    TOK --> AE
    LLM --> AE
    IDX --> VI

    UE --> LSR
    FMC --> LSR
    VI -->|"按请求检索相关历史"| LSR
    AE --> AND
    KV --> LSR
    UE --> AND
```

**怎么读**：越往左越"重"、越慢、越不受延迟约束；越往右越"轻"、越快。中间的存储层是两边的接口。GEM 这样的万亿参数模型从不直接在线推理，而是通过蒸馏、缓存表示、预计算三条路影响在线模型。

---

## 3. 关键组件的输入与输出

```mermaid
flowchart LR
    subgraph IN["输入数据"]
        I1["用户事件流<br/>浏览、点击、点赞、分享、<br/>观看时长、转化、购买"]
        I2["非序列特征<br/>年龄、地区、设备、<br/>广告格式、创意表示"]
        I3["内容与广告本身<br/>文本、图片、视频、音频"]
        I4["请求上下文<br/>版位、时间、广告主定向"]
        I5["问卷反馈<br/>兴趣匹配 1–5 分"]
    end

    subgraph COMP["关键组件"]
        C1["事件模型 EBF"]
        C2["上游用户模型 LLaTTE"]
        C3["多模态内容理解 + 语义分词"]
        C4["召回 Andromeda"]
        C5["精排 GEM 迁移出的垂直模型"]
        C6["UTIS 对齐层"]
        C7["价值模型"]
    end

    subgraph OUT["输出"]
        O1["事件嵌入序列"]
        O2["用户嵌入（与广告无关，可复用）"]
        O3["内容嵌入、语义 token"]
        O4["数千个候选"]
        O5["每个候选的多任务概率<br/>pCTR、pCVR、p点赞……"]
        O6["满意度概率"]
        O7["最终排序列表"]
    end

    I1 --> C1 --> O1
    O1 --> C2 --> O2
    I3 --> C3 --> O3
    O2 --> C4
    O3 --> C4
    I4 --> C4 --> O4
    O4 --> C5
    O1 --> C5
    I2 --> C5
    O2 --> C5
    C5 --> O5
    O5 --> C6
    I5 -->|"训练标签"| C6
    C6 --> O6
    O5 --> C7
    O6 --> C7
    C7 --> O7
```

同一信息的表格版：

| 组件 | 输入 | 输出 | 在哪里算 |
|---|---|---|---|
| 事件模型（EBF） | 每个事件的类型、属性、时间戳 | 每个事件一个嵌入 | 训练与在线 |
| 上游用户模型（LLaTTE / SUM） | 数千条事件嵌入 | 用户嵌入（不依赖具体广告） | 离线异步，按用户缓存 |
| 内容理解 + 语义分词 | 文本、图片、视频；互动信号 | 内容嵌入；离散语义 token | 离线 |
| 召回（Andromeda） | 用户嵌入与序列特征、广告嵌入、定向规则 | 数千个候选广告 | 在线，GPU |
| 精排（垂直模型 / Adaptive Ranking） | 候选、用户序列、非序列特征、缓存的用户嵌入和 FM 表示、长记忆检索结果 | 每个候选的多任务概率 | 在线 |
| 中心基础模型（GEM） | 全平台数据 | 不直接服务；产出蒸馏信号与中间表示 | 离线 |
| 长记忆（Memento） | 当前用户嵌入、当前广告嵌入、历史周块索引 | 若干条相关且多样的历史嵌入 | 在线检索 10ms 内；索引离线建 |
| UTIS 对齐层 | 精排的多任务概率；问卷标签 | 用户满意度概率 | 在线（与精排并行） |
| 价值模型 | 多任务概率、满意度、出价 | 单一排序分数 | 在线 |

---

## 4. 召回层：多路召回并存

```mermaid
flowchart TD
    REQ["请求：用户 + 上下文"] --> FAN{"多路召回并行"}

    FAN --> A1["Andromeda 第二代（广告）<br/>检索 MoE：多个专家用户塔<br/>+ 注意力门控路由<br/>对所有符合条件的广告全量打分"]
    FAN --> A2["生成式检索（自然内容 / 广告）<br/>语义 token 自回归生成候选"]
    FAN --> A3["层次索引检索 HSNN<br/>索引与模型联合训练"]
    FAN --> A4["双塔 + ANN<br/>LLM 编码器双塔"]
    FAN --> A5["LLM 语义图扩展<br/>按广告属性关联扩展"]

    A1 --> M["合并、去重"]
    A2 --> M
    A3 --> M
    A4 --> M
    A5 --> M
    M --> OUT["数百到数千个候选<br/>交给排序"]

    subgraph GPU["Andromeda 单 GPU 服务器内的流水线"]
        direction LR
        G1["定向规则索引匹配"] --> G2["融合内核：<br/>取嵌入 → 交互 → 打分<br/>中间结果留在寄存器 / 共享内存"] --> G3["Top-K 选择"]
    end
    A1 -.-> GPU
```

**怎么读**：Meta 的召回不是一条路，而是多种方法各占一路，由下游排序统一裁决。2026 年的 Andromeda 把"索引匹配、打分、Top-K"放进同一台 GPU 服务器，取消了 ANN 近似，每台服务器每秒处理 10 亿多个广告。

---

## 5. 排序层：从特征到最终分数

```mermaid
flowchart TD
    subgraph FEAT["输入"]
        SEQ["序列特征<br/>用户事件序列（数千条）"]
        NSEQ["非序列特征<br/>用户属性、广告属性、上下文"]
        EXT["外部表示<br/>用户嵌入、FM 历史表示、<br/>长记忆检索结果"]
    end

    subgraph KUN["Kunlun 层（重复堆叠 N 层）"]
        ATT["长程注意力<br/>块注意力 / 滑动窗口"]
        SUM2["摘要组件<br/>从序列提取关键信息"]
        CROSS["MoE 式交叉<br/>序列 × 非序列特征"]
        SKIP["CompSkip<br/>部分层跳过序列模块"]
        ATT --> SUM2 --> CROSS
        SKIP -.-> ATT
    end

    SEQ --> ATT
    NSEQ --> CROSS
    EXT --> CROSS

    CROSS --> HEADS["多任务输出头"]
    HEADS --> P1["pCTR"]
    HEADS --> P2["pCVR"]
    HEADS --> P3["p点赞 / p分享 / p观看"]
    HEADS --> P4["p隐藏 / p不感兴趣"]

    P1 --> VM["价值模型<br/>正向行为正权重、负向行为负权重；<br/>广告侧结合出价"]
    P2 --> VM
    P3 --> VM
    P4 --> VM
    UT["UTIS 满意度预测"] --> VM
    VM --> SCORE["最终分数 → 排序 → 重排"]
```

**怎么读**：这是 GEM 第二代架构 Kunlun 的简化示意，在线垂直模型的结构与它同源但更小。序列特征和非序列特征各走一条路，在每层通过交叉模块融合；输出是多个行为的概率，最后由价值模型合成一个分数。

---

## 6. 用户历史的分档处理

```mermaid
flowchart LR
    H["用户的完整历史<br/>可达一年、十万条以上事件"] --> SPLIT{"按长度和成本分档"}

    SPLIT -->|"最近数千到一万多条"| T1["端到端长序列 Transformer<br/>ULTRA-HSTU 16k、GEM 序列模块<br/>在线或近线计算"]
    SPLIT -->|"数千条，离线可算"| T2["异步上游用户模型<br/>LLaTTE / SUM<br/>结果按用户缓存"]
    SPLIT -->|"约 70–365 天，量太大"| T3["检索式长记忆<br/>Memento：按周切块、量化、<br/>按请求检索相关的几块"]
    SPLIT -->|"基础模型的历史中间表示"| T4["表示回放<br/>LoopFM：缓存 FM 在过去事件上的激活<br/>Solaris：投机预计算"]

    T1 --> RANK["精排模型"]
    T2 --> RANK
    T3 --> RANK
    T4 --> RANK

    H -.->|"训练侧"| TR["版本化延迟物化<br/>历史只存一份，训练时按时间边界重建<br/>序列 4K → 64K"]
    TR -.-> T1
```

**怎么读**：没有一种方法能便宜地处理全部历史，所以 Meta 分档：越近、越短的历史越"精细"地处理，越远、越长的历史越"粗略"但越省算力。

---

## 7. 长记忆检索（Memento）

### 7.1 索引构建（离线）

```mermaid
flowchart LR
    D["每天：约 40 个数据源"] --> E1["生成当日用户嵌入<br/>64–256 维"]
    E1 --> W["连续 7 天合成一个周块"]
    W --> QZ["NormInt8 量化<br/>每用户存储 701K → 50K 浮点数"]
    QZ --> VDB[("向量索引 VectorDP<br/>K-Means 聚类 + 分片<br/>保留约 180–365 天")]

    TRD["历史训练样本"] --> E2["双塔模型嵌入<br/>按小时切块"]
    E2 --> VDB2[("训练样本索引")]
```

### 7.2 两种用法

```mermaid
sequenceDiagram
    participant Req as 广告请求
    participant Q as 查询构造
    participant IDX as 历史周块索引
    participant MMR as MMR 选择
    participant RK as 排序模型（Ember 融合）

    Req->>Q: 当前用户嵌入 + 当前广告嵌入
    Q->>IDX: 向量近邻检索
    IDX-->>MMR: 候选历史周块
    Note over MMR: 分数 = 与当前用户相似 + 与当前广告相似<br/>− 与已选条目的冗余
    MMR-->>RK: 相关且多样的若干历史嵌入
    Note over RK: Ember-Affine：用历史上下文<br/>逐维缩放、平移当前用户嵌入
    RK-->>Req: 打分结果（检索全程 10ms 内）
```

```mermaid
flowchart LR
    subgraph P1["第一遍：常规训练"]
        A["按时间从旧到新<br/>滚动窗口数据（30–40 天）"] --> M1["模型"]
    end
    subgraph P2["第二遍：回放训练（数据 Memento）"]
        R1["从训练样本索引<br/>用 MMR 检索 25% 历史样本"] --> MIX["与新数据混合"]
        RST["重置稀疏嵌入表<br/>并放大学习率"] --> M2["模型"]
        MIX --> M2
    end
    M1 --> RST
    M2 --> OUT["上线模型<br/>对半年前的模式不再遗忘"]
```

**怎么读**：表示 Memento 在推理时把老历史当特征取回来；数据 Memento 在训练时把老样本取回来"复习"。两者共用同一套检索基础设施。

---

## 8. 两阶段用户模型（LLaTTE）

```mermaid
sequenceDiagram
    participant Log as 用户事件日志
    participant Up as 阶段 1：离线上游用户模型<br/>深层 Transformer，数千条事件
    participant Cache as 用户嵌入缓存
    participant On as 阶段 2：在线排序模型<br/>轻量，满足延迟
    participant Ad as 候选广告

    Log->>Up: 长用户历史（异步、批量）
    Note over Up: 只用用户侧特征，<br/>不看广告和上下文，<br/>所以嵌入可被所有广告复用
    Up->>Cache: 按用户写入嵌入
    Ad->>On: 每次请求的数千个候选
    Cache->>On: 读取该用户的嵌入
    Note over On: 嵌入 + 新鲜信号 + 广告特征<br/>目标感知注意力
    On-->>Ad: 每个候选的 pCTR / pCVR
```

**怎么读**：重计算（长序列 Transformer）每个用户只做一次、在后台做；在线模型只负责"把用户嵌入和具体广告结合起来"。离线模型可以无限做大而不增加在线成本。

---

## 9. 中心基础模型 GEM 与知识迁移

```mermaid
flowchart TD
    DATA["全平台数据<br/>Facebook、Instagram、商务消息<br/>所有版位与优化目标"] -->|"虚拟数据混合，不物理合并"| GEM

    subgraph GEM["GEM 中心基础模型（离线，万亿级稀疏参数 + 数十亿稠密参数）"]
        SH["共享专家<br/>跨域通用表示"]
        DS["领域专家<br/>各版位特有模式"]
    end

    GEM -->|"直接迁移"| VM1["垂直模型 1<br/>例：Instagram Reels 转化"]
    GEM -->|"分层迁移"| DFM["领域基础模型"]
    DFM --> VM2["垂直模型 2"]
    DFM --> VM3["垂直模型 … 数百个"]

    subgraph HOW["迁移方式"]
        KD["知识蒸馏<br/>教师给软标签"]
        SA["Student Adapter<br/>用新鲜真实标签纠正过时教师"]
        LF["LoopFM<br/>缓存 FM 中间表示作为序列特征"]
        SO["Solaris<br/>投机预计算用户-广告表示"]
    end

    KD -.-> VM1
    SA -.-> VM1
    LF -.-> VM1
    SO -.-> VM1
    VM1 --> SERVE["在线服务"]
    VM2 --> SERVE
    VM3 --> SERVE
```

**怎么读**：GEM 本身不上线。它像一个"老师"，通过四种方式把能力传给几百个在线"学生"模型：给软标签（蒸馏）、纠正过时信号（Student Adapter）、提供中间表示（LoopFM）、提前算好结果（Solaris）。

---

## 10. HSTU：生成式训练与在线打分

### 10.1 输入序列的构造

```mermaid
flowchart LR
    subgraph RAW["原 DLRM 特征"]
        F1["互动物品序列"]
        F2["慢变类别特征<br/>人口属性、关注的创作者"]
        F3["数值计数特征<br/>某主题 CTR、各类计数"]
    end
    F1 -->|"作为主序列"| SEQ["统一时间序列<br/>Φ₀, a₀, Φ₁, a₁, Φ₂, a₂ …<br/>Φ = 物品，a = 动作"]
    F2 -->|"每段只保留最早一条，<br/>按时间插入"| SEQ
    F3 -->|"删除<br/>由序列模型自己学"| X["✗"]
```

### 10.2 同一条序列上的两个任务

```mermaid
flowchart TD
    S["Φ₀ → a₀ → Φ₁ → a₁ → … → Φᵢ → aᵢ → Φᵢ₊₁"] --> H["HSTU 编码器<br/>逐点 SiLU 注意力 + 相对位置与时间偏置<br/>（不用 softmax）"]
    H --> RET["召回任务<br/>在每个位置预测下一个物品 Φᵢ₊₁<br/>（只在正反馈位置计损失）"]
    H --> RNK["排序任务<br/>在物品位置 Φᵢ₊₁ 上<br/>预测动作 aᵢ₊₁ 的多任务概率"]
    T["生成式训练<br/>每个用户只前向一次，<br/>所有位置同时产生损失"] -.-> H
```

### 10.3 在线排序：M-FALCON

```mermaid
sequenceDiagram
    participant Hist as 用户历史
    participant Enc as HSTU 编码器
    participant KV as KV cache
    participant MB as 候选微批（每批 b 个）

    Hist->>Enc: 编码一次
    Enc->>KV: 存下历史的 K、V
    loop 对 m 个候选分成 m/b 个微批
        MB->>Enc: b 个候选并行接在历史后面
        KV-->>Enc: 复用历史 K、V
        Note over Enc: 注意力掩码：候选只看历史，<br/>候选之间互相看不见
        Enc-->>MB: b 个候选的动作概率
    end
```

**怎么读**：HSTU 的"生成式"体现在训练（像 GPT 一样预测下一个 token），在线排序时仍是给已有候选打分，只是用 KV cache 和微批让它足够快。

---

## 11. 语义分词（GenRecs Tokenization）

```mermaid
flowchart LR
    ITEM["物品<br/>广告、商品、主页、像素"] --> ENC["编码<br/>多模态模型嵌入文本与图片<br/>+ 互动信号"]
    ENC --> DEC["分解<br/>拆成若干独立子空间"]
    DEC --> QZ["量化<br/>每个子空间查码本"]
    QZ --> TOK["离散 token 序列<br/>例：[t₁₂, t₈₀₃, t₄₅]<br/>相似物品共享 token"]

    TOK --> USE1["排序：替代随机 ID 嵌入<br/>新广告继承旧广告的知识"]
    TOK --> USE2["召回：生成式检索的词表"]
    TOK --> USE3["研究：推理式重排 GR2"]

    QUAL["分词器质量指标<br/>簇纯度、分布均衡度、码本利用率"] -.->|"与下游 CTR 精度强相关，<br/>不必训完整模型即可评估"| QZ
```

---

## 12. 训练数据闭环

```mermaid
flowchart LR
    SERVE["在线服务"] --> LOG["曝光与行为日志"]
    LOG --> UIH[("用户历史不可变存储<br/>只存一份")]
    LOG --> LBL["标签<br/>点击、转化、问卷"]

    UIH -->|"按样本时间点截断重建序列<br/>防止未来信息泄漏"| MAT["版本化延迟物化"]
    LBL --> MAT
    MAT --> TRAIN["持续在线训练<br/>GEM / 垂直模型"]

    TRAIN -->|"第二遍回放"| REPLAY["数据 Memento<br/>检索老样本防遗忘"]
    REPLAY --> TRAIN

    TRAIN --> EVAL["离线评估<br/>NE、校准"]
    EVAL --> AB["线上 A/B"]
    AB -->|"上线"| SERVE

    SMT["标准模型模板 SMT<br/>+ 排序工程智能体 REA"] -.->|"批量提出和验证改进"| TRAIN
```

---

## 13. 技术演进路线

```mermaid
flowchart LR
    G1["2014<br/>特征时代<br/>GBDT + LR<br/>NE 指标"] --> G2["2016–2021<br/>嵌入表时代<br/>DLRM、EBR、FAISS<br/>CPU → GPU"]
    G2 --> G3["2022–2023<br/>共享表示时代<br/>SUM、DHEN、Lattice<br/>未关联内容推荐"]
    G3 --> G4["2024<br/>序列化与生成式训练<br/>HSTU、Wukong、EBF<br/>InterFormer、Andromeda"]
    G4 --> G5["2025<br/>中心基础模型<br/>GEM、Lattice 论文<br/>Adaptive Ranking"]
    G5 --> G6["2026<br/>LLM 化、长记忆、效率<br/>Kunlun、LLaTTE、ULTRA-HSTU<br/>Memento、生成式检索、REA"]
```

```mermaid
flowchart TD
    subgraph INPUT["主线一：输入表示"]
        direction LR
        a1["人工计数特征"] --> a2["稀疏 ID 嵌入"] --> a3["事件序列 EBF"] --> a4["语义 token + LLM 语义特征"]
    end
    subgraph USER["主线二：用户表示"]
        direction LR
        b1["每个模型自己学"] --> b2["SUM 共享"] --> b3["GEM 中心模型"] --> b4["LLaTTE 异步 + LoopFM 回放"]
    end
    subgraph HIST["主线三：历史长度"]
        direction LR
        c1["聚合计数"] --> c2["数千条"] --> c3["16k–64k"] --> c4["一年检索式长记忆"]
    end
    subgraph RETR["主线四：召回"]
        direction LR
        d1["双塔 + FAISS"] --> d2["MoL / HSNN"] --> d3["Andromeda 全量打分"] --> d4["生成式检索"]
    end
```

**怎么读**：第一张是六代演进，第二张挑了四条最关键的技术主线，每条都从"人设计"走向"模型学"、从"在线算"走向"预先算"。完整的十条主线见 [evolution.md 第 7 节](evolution.md#7-十条技术主线横向总结)。
