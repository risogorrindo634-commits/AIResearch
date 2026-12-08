# Pinterest 推荐系统图解（Mermaid）

> 最后更新：2026-12-08 · 属于 [Pinterest 推荐系统案例](README.md)。本文只画图，每张图下面用几句话说明怎么读；数字和来源见 [正文](README.md)、[技术发展全景](evolution.md)、[生成式推荐](generative-recommendation.md) 和 [sources.md](sources.md)。
>
> **注意**：Pinterest 没有公开完整的系统架构图。这里的图是根据其论文、工程博客和财报**拼合重建**的示意图，组件之间的连接关系是按公开描述推断的，不代表 Pinterest 内部的真实部署拓扑。图中以 Homefeed 为主线，广告链路单独画一张。

## 目录

1. [一次 Homefeed 请求的完整流程](#1-一次-homefeed-请求的完整流程)
2. [离线、近线、在线三层架构](#2-离线近线在线三层架构)
3. [关键组件的输入与输出](#3-关键组件的输入与输出)
4. [嵌入家族谱系](#4-嵌入家族谱系)
5. [召回层：多路候选源](#5-召回层多路候选源)
6. [精排层：小在线模型 + 大表示](#6-精排层小在线模型--大表示)
7. [用户历史的分档处理](#7-用户历史的分档处理)
8. [PinnerFormer：训练与日批推理](#8-pinnerformer训练与日批推理)
9. [TransAct V2：终身序列按候选取近邻](#9-transact-v2终身序列按候选取近邻)
10. [PinFM：预训练、微调与 DCAT](#10-pinfm预训练微调与-dcat)
11. [PinRec：结果条件的多步生成式召回](#11-pinrec结果条件的多步生成式召回)
12. [UniPinRec：召回与预排序共享 KV 缓存](#12-unipinrec召回与预排序共享-kv-缓存)
13. [PinEqualizer：新内容的全漏斗](#13-pinequalizer新内容的全漏斗)
14. [广告链路](#14-广告链路)
15. [技术演进路线](#15-技术演进路线)
16. [映射到电信用户行为预测](#16-映射到电信用户行为预测)

---

## 1. 一次 Homefeed 请求的完整流程

```mermaid
flowchart TD
    U["用户打开 App 首页<br/>产生一次 Homefeed 请求"] --> Q["请求上下文<br/>用户 ID、时间、设备、国家"]

    Q --> R["召回 Candidate Generation<br/>20 多路候选源并行<br/>从数十亿 Pin 中各取数百个"]
    R --> L1["轻量排序 L1<br/>双塔 / 统一轻量打分<br/>数千 → 数百"]
    L1 --> L2["精排 L2<br/>多任务 DCNv2 + TransAct V2 + PinFM 模块<br/>预测转存、点击、特写、隐藏等概率"]
    L2 --> UT["效用层<br/>多目标加权 + 探索奖励 + 生命周期权重"]
    UT --> BL["混排 Blending<br/>SSD 多样性 + 软间隔 + 广告插入"]
    BL --> S["展示给用户"]

    S --> FB["行为日志<br/>转存、点击、特写、隐藏、时长"]
    FB --> SEQ[("用户序列数据服务<br/>实时 + 批量统一定义")]
    FB --> T["训练<br/>精排每周重训、嵌入每天刷新"]
    T -.->|"新模型 / 新嵌入 / 新索引"| R
    T -.-> L2

    EMB[("日批产出的嵌入<br/>PinnerFormer 用户嵌入、OmniSage、PinCLIP、PinSage")] -.->|"在线读取"| R
    EMB -.-> L2
    SEQ -.->|"实时 100 条 + 终身约 1 万条"| L2
```

**怎么读**：实线是一次请求走过的路径；虚线是离线准备好的东西。Pinterest 的特点是虚线部分特别"重"：大部分模型容量在日批产出的嵌入里，在线精排本身很小。

---

## 2. 离线、近线、在线三层架构

```mermaid
flowchart LR
    subgraph OFF["离线：天级，不受延迟约束"]
        direction TB
        G["图与内容表示训练<br/>OmniSage、PinCLIP、OmniSearchSage"]
        UFM["用户序列基础模型预训练<br/>PinFM（两年、1.6 万条）"]
        PF["用户嵌入日批推理<br/>PinnerFormer（只算活跃用户）"]
        GR["生成式召回模型训练<br/>PinRec / UniPinRec"]
        RK["精排训练<br/>每周重训，多轮训练 ID 表"]
    end

    subgraph NEAR["近线：存储与索引"]
        direction TB
        FS[("特征库<br/>用户嵌入、Pin 嵌入")]
        ANN[("向量索引<br/>Manas HNSW、Faiss IVF-HNSW、SPANN")]
        IDT[("大 ID 嵌入表<br/>int4，放 CPU 主机")]
        US[("用户序列存储<br/>实时 RocksDB + 每日 Spark 批")]
    end

    subgraph ON["在线：毫秒级"]
        direction TB
        CG["多路召回"]
        L1R["L1 轻量排序（GPU）"]
        L2R["L2 精排（GPU）"]
        MIX["效用与 SSD 混排"]
        CG --> L1R --> L2R --> MIX
    end

    G --> FS
    G --> ANN
    PF --> FS
    UFM --> RK
    GR --> CG
    RK --> L2R
    FS --> CG
    FS --> L2R
    ANN --> CG
    IDT --> L2R
    US --> L2R
    US --> CG
```

**怎么读**：离线训练的产物进入近线存储，在线只做读取和轻量计算。PinFM 不直接产出特征，而是作为模块随精排一起微调（离线 → 精排训练）。

---

## 3. 关键组件的输入与输出

```mermaid
flowchart LR
    subgraph IN["输入"]
        I1["Pin-画板图<br/>用户、查询、Pin、画板"]
        I2["图像与文本"]
        I3["用户行为序列<br/>时间、行为类型、场景、Pin"]
        I4["请求上下文"]
    end

    subgraph M["组件"]
        OS["OmniSage"]
        PC["PinCLIP"]
        PNF["PinnerFormer"]
        PFM["PinFM"]
        TA["TransAct V2"]
        PR["PinRec"]
        RK["精排 DCNv2"]
    end

    subgraph OUT["输出"]
        O1["Pin / 查询 / 用户嵌入"]
        O2["256 维多模态 Pin 嵌入"]
        O3["256 维用户嵌入（每日）"]
        O4["可微调的序列表示"]
        O5["序列表示（每请求）"]
        O6["若干个查询嵌入 → 候选"]
        O7["多行为概率"]
    end

    I1 --> OS --> O1
    I2 --> OS
    I2 --> PC --> O2
    I1 --> PC
    I3 --> PNF --> O3
    I3 --> PFM --> O4
    I3 --> TA --> O5
    I3 --> PR --> O6
    O1 --> PR
    O1 --> RK
    O2 --> RK
    O3 --> RK
    O4 --> RK
    O5 --> RK
    I4 --> RK
    RK --> O7
```

| 组件 | 输入 | 输出 | 更新频率 | 用在哪 |
|---|---|---|---|---|
| PinSage / OmniSage | 异构图 + 内容 + 序列 | 实体嵌入 | 日批 | 召回、排序特征、PinRec 输入 |
| PinCLIP | 图像、文本、画板邻居 | 256 维 Pin 嵌入 | 新 Pin 入库时 | 召回、排序、冷启动 |
| PinnerFormer | 最近 256 次互动 | 256 维用户嵌入 | 日批（活跃用户） | 召回、排序、广告 |
| PinFM | 两年行为（≤1.6 万条） | 序列模块权重 | 预训练离线，随精排微调 | Homefeed、相关 Pin 精排 |
| TransAct V2 | 实时 + 终身 + 曝光序列，候选 Pin | 序列表示 | 每请求 | Homefeed 精排 |
| PinRec | 终身行为（OmniSage 嵌入） | 若干查询嵌入 | 每请求 | 全站召回 |
| 精排 | 以上全部 + 上下文 + 大 ID 表 | 转存、点击、隐藏等概率 | 每请求 | 效用层 |

---

## 4. 嵌入家族谱系

```mermaid
flowchart LR
    VS["视觉搜索 2015"] --> UVE["UVE 统一视觉嵌入 2019"] --> PCLIP["PinCLIP 2026<br/>图文 + 画板邻居"]
    PIX["Pixie 图游走 2017"] --> PS["PinSage 2018<br/>GNN，30 亿节点"] --> OMS["OmniSage 2025<br/>图 + 内容 + 序列"]
    SS["SearchSage"] --> OSS["OmniSearchSage 2024<br/>查询、Pin、商品共享空间"]
    PS --> PNS["PinnerSage 2020<br/>聚类多兴趣"]
    PNS --> PNF["PinnerFormer 2021<br/>日批单一嵌入"]
    PNF --> PFM["PinFM 2025<br/>可微调序列基础模型"]
    PS --> TA["TransAct 2023<br/>实时序列"] --> TA2["TransAct V2 2025<br/>终身序列"]
    OMS --> PR["PinRec 2025<br/>生成式召回"]
    OSS --> PR
    PR --> UPR["UniPinRec 2026<br/>召回 + 预排序"]
    PCLIP --> UPR
    OMS --> UIC["兴趣簇 UIC 2026"]
```

**怎么读**：四条家族线（视觉、图、查询、用户）在 2025–2026 年汇入 PinRec / UniPinRec。PinSage 是枢纽：PinnerSage 的聚类、TransAct 的序列 token 都用它的嵌入。

---

## 5. 召回层：多路候选源

```mermaid
flowchart TD
    REQ["Homefeed 请求"] --> C1["图游走<br/>Pixie 系"]
    REQ --> C2["学习式双塔<br/>用户塔 + Manas HNSW"]
    REQ --> C3["多嵌入召回<br/>可微聚类 + 关注话题条件召回"]
    REQ --> C4["兴趣簇条件召回<br/>UIC-conditioned CLR"]
    REQ --> C5["生成式召回<br/>PinRec：多个结果条件查询嵌入"]
    REQ --> C6["探索语料<br/>PinEqualizer 新内容"]
    REQ --> C7["内容近邻<br/>PinCLIP / OmniSage"]

    C1 --> MG["合并、去重、预算分配"]
    C2 --> MG
    C3 --> MG
    C4 --> MG
    C5 --> MG
    C6 --> MG
    C7 --> MG
    MG --> L1["L1 轻量排序"]
```

**怎么读**：2024 年 Homefeed 有 20 多个候选生成器，这里只画公开资料中出现过的几类。2026 年的方向是用 PinRec、MESH、UniPinRec 等统一模型替代其中一部分。

---

## 6. 精排层：小在线模型 + 大表示

```mermaid
flowchart TD
    subgraph FEAT["输入特征"]
        F1["候选 Pin 特征<br/>PinSage、OmniSage、PinCLIP 嵌入"]
        F2["用户嵌入<br/>PinnerFormer（日批）"]
        F3["大 ID 嵌入表<br/>用户 ID、Pin ID（int4，CPU）"]
        F4["上下文与计数特征"]
    end

    subgraph SEQM["序列模块"]
        S1["TransAct V2<br/>2 层、单头、64 维<br/>实时 + 终身近邻 + 曝光近邻"]
        S2["PinFM 模块<br/>预训练解码器，1/10 学习率微调"]
    end

    F1 --> S1
    F1 --> S2
    F1 --> X["DCNv2 交叉层"]
    F2 --> X
    F3 --> X
    F4 --> X
    S1 --> X
    S2 --> X
    X --> H1["转存头"]
    X --> H2["点击头"]
    X --> H3["特写头"]
    X --> H4["隐藏头"]
    S1 -.->|"辅助损失"| NAL["Next Action Loss<br/>权重 0.01"]
```

**怎么读**：候选 Pin 的嵌入同时进入序列模块（early fusion：拼到每个历史行为上）和交叉层。TransAct V2 与 PinFM 在生产中如何组合，公开资料未说明，这里画成并列【待核实】。

---

## 7. 用户历史的分档处理

```mermaid
flowchart LR
    H["用户两年行为<br/>约 1–1.6 万条"] --> A["最近 100 条<br/>实时序列（TransAct）"]
    H --> B["最近 256 条<br/>PinnerFormer 日批嵌入"]
    H --> C["两年全部显式行为<br/>按候选取 top-K 近邻（TransAct V2）"]
    H --> D["两年 ≤1.6 万条<br/>PinFM 预训练语料"]
    H --> E["最近 500 次互动<br/>聚类成兴趣簇 UIC"]
    H --> F["90 天行为<br/>PinnerSage 聚类（旧）"]

    A --> RK["精排"]
    C --> RK
    D --> RK
    B --> RK
    B --> CG["召回"]
    E --> CG
    E --> RK
    F --> CG
```

**怎么读**：同一份历史被切成多种"视图"，按更新频率和成本分配给召回和精排。只有实时序列和按候选的近邻检索在请求时计算，其余都是离线产物。

---

## 8. PinnerFormer：训练与日批推理

```mermaid
flowchart TD
    subgraph TRAIN["训练"]
        SQ["最近 256 次互动<br/>PinSage 嵌入 + 行为类型 + 场景 + 时长 + 时间编码"] --> TF["因果 Transformer<br/>PreNorm、8 头"]
        TF --> MLP["MLP + L2 归一化<br/>256 维用户嵌入"]
        MLP --> LOSS["dense all-action loss<br/>随机位置预测未来 28 天内<br/>任意一个正向行为"]
        NEG["负例：批内 + 随机<br/>logQ 修正"] --> LOSS
    end

    subgraph BATCH["每日批量推理"]
        ACT["过去一天有互动的用户"] --> INF["重算用户嵌入"]
        OLD[("前一天的嵌入")] --> MER["合并：新的覆盖旧的<br/>缺失则沿用旧的"]
        INF --> MER --> FST[("特征库")]
        PINS["全部 Pin"] --> PE["Pin 塔重算"] --> HNSW[("HNSW 索引")]
    end

    TRAIN -.->|"模型权重"| BATCH
```

**怎么读**：两个设计让日批可行。一是训练目标看未来 28 天，嵌入对当天的变化不敏感；二是只为活跃用户重算，成本与活跃用户数成正比。

---

## 9. TransAct V2：终身序列按候选取近邻

```mermaid
flowchart LR
    C["候选 Pin<br/>PinSage 嵌入"] --> NN1
    C --> NN2
    C --> NN3

    LL[("终身序列 LL<br/>两年显式行为，约 1 万条<br/>32 维 int8 嵌入")] --> NN1["top-K 近邻"]
    RT[("实时序列 RT<br/>约 100 条")] --> RECENT["最近 r 条<br/>原样保留"]
    RT --> NN2["其余 RT 的 top-K 近邻"]
    IMP[("曝光序列")] --> NN3["top-K 近邻"]

    NN1 --> CAT["拼接<br/>总长 192"]
    RECENT --> CAT
    NN2 --> CAT
    NN3 --> CAT
    CAT --> EF["early fusion<br/>每个 token 拼上候选嵌入"]
    EF --> TR["Transformer<br/>2 层、1 头、64 维"]
    TR --> POOL["线性 + 最大池化"] --> DCN["DCNv2 多任务头"]
    TR --> NAL["Next Action Loss"]
```

**怎么读**：两年历史在请求时整体取到 GPU 上，但每个候选只看与它最相似的几十条。训练日志只保存近邻结果，所以存储与历史长度无关。

---

## 10. PinFM：预训练、微调与 DCAT

```mermaid
flowchart TD
    subgraph PRE["预训练（离线）"]
        D["两年用户行为，≤1.6 万条<br/>切成几百条一段"] --> TOK["事件 token<br/>时间 + 行为类型 + 场景 + 物品 ID"]
        TOK --> EMB["物品嵌入 256 维<br/>8 张 8000 万 × 32 子表拼接"]
        EMB --> DEC["GPT-2 式解码器<br/>因果注意力"]
        DEC --> L1["下一 token 损失"]
        DEC --> L2["未来窗口多 token 损失"]
        DEC --> L3["从下游长度 L_d 预测未来"]
    end

    subgraph FT["微调（在排序模型内）"]
        RS["实时序列 + 候选物品<br/>候选拼到末尾"] --> MOD["PinFM 模块<br/>学习率 1/10"]
        MOD --> RANK["现有 DCN 式排序模型"]
        CS["冷启动处理<br/>10% 随机候选 ID、新物品 dropout"] --> MOD
    end

    subgraph SERVE["服务"]
        DCAT["DCAT：用户序列只算一次<br/>KV 缓存给约 1000 个候选复用"]
        Q4["嵌入表 int4，放 CPU 主机"]
    end

    PRE -.->|"权重初始化"| FT
    FT -.-> SERVE
```

**怎么读**：PinFM 的参数主要在 ID 嵌入表里，骨干并不大。DCAT 解决的是"候选拼到序列末尾"带来的重复计算：同一用户的历史部分只算一次。

---

## 11. PinRec：结果条件的多步生成式召回

```mermaid
flowchart TD
    H["用户终身行为<br/>OmniSage / OmniSearchSage 嵌入<br/>+ 场景 + 时间编码"] --> DEC["解码器<br/>12 层、768 维，约 1 亿参数"]
    DEC --> OC{"结果条件头"}
    OC --> E1["转存条件嵌入"]
    OC --> E2["点击条件嵌入"]
    OC --> E3["外链点击条件嵌入"]
    E1 --> SAMP["抽一个回填序列<br/>时间偏移 10 秒"]
    SAMP -->|"重复最多 16 步"| DEC
    E1 --> POOL["嵌入池<br/>余弦 > 0.9 合并，预算相加"]
    E2 --> POOL
    E3 --> POOL
    POOL --> ANN["Faiss IVF-HNSW<br/>每个嵌入按预算取近邻"]
    ANN --> CANDS["候选 Pin / 查询 / 商品"]
```

**怎么读**：生成的是向量，不是 ID。多步生成让后面的嵌入覆盖前面没覆盖到的兴趣，相关 Pin 场景 16 步比 1 步召回高 71%。

---

## 12. UniPinRec：召回与预排序共享 KV 缓存

```mermaid
flowchart LR
    subgraph INPUT["输入"]
        HIS["历史位置<br/>物品嵌入 ‖ 动作多热（20% 遮蔽）"]
        CAND["候选位置<br/>物品嵌入 ‖ 动作全遮蔽"]
    end

    HIS --> PREF["解码器前向<br/>历史部分"]
    PREF --> KV[("GPU KV 内存池<br/>CUDA IPC 共享")]

    subgraph RET["召回进程"]
        AR["自回归解码"] --> FA["CPU Faiss 检索<br/>同时取回候选嵌入"]
    end

    subgraph RNK["排序进程"]
        INC["只对候选做增量前向"] --> HEADS["点击 / 转存 / 隐藏 BCE 头"]
    end

    KV --> AR
    KV --> INC
    FA --> CAND
    CAND --> INC
    HEADS --> DOWN["下游 L2 精排<br/>TransAct V2 + DCNv2（保留）"]
```

**怎么读**：历史只算一次，召回和排序两个进程读同一份 KV 缓存。注意最后一步：UniPinRec 的打分进入的是下游精排，而不是直接展示。

---

## 13. PinEqualizer：新内容的全漏斗

```mermaid
flowchart TD
    NEW["新 Pin 入库"] --> CORP["探索语料<br/>按置信上界进出"]
    NEW --> CF["纯内容表示<br/>PinCLIP、语义 ID"]

    CORP --> R1["探索倒排索引"]
    CORP --> R2["偏向未探索 Pin 的加权图游走"]
    CF --> R3["嵌入召回 + 去偏查询塔"]

    R1 --> RANK["排序<br/>特征去偏、互动特征 dropout、按内容类型校准"]
    R2 --> RANK
    R3 --> RANK
    CF --> RANK

    RANK --> UTIL["效用层<br/>启发式 UCB → Neural Linear UCB 探索奖励"]
    UTIL --> SHOW["展示"]
    SHOW --> GRAD{"28 天内毕业？"}
    GRAD -->|"是"| MAIN["进入常规语料"]
    GRAD -->|"否"| RETIRE["退出探索语料"]

    HOLD["长期新内容保留组<br/>北极星指标"] -.->|"衡量"| SHOW
```

**怎么读**：冷启动在语料、召回、排序、效用、度量五层同时处理；北极星是长期保留组，而不是单次 A/B。

---

## 14. 广告链路

```mermaid
flowchart TD
    subgraph UP["上游表示（离线，日更）"]
        DERM["DERM 用户与 Pin 实体嵌入<br/>滑动平均刷新，前一天权重 0.8"]
        KG["站内-站外知识图嵌入<br/>TransRA"]
        CL["用户-Pin 对比学习嵌入表"]
        SEQ["站外行为序列用户嵌入<br/>每日批量"]
    end

    subgraph CGA["广告召回"]
        T1["行为序列双塔<br/>10 亿以上物品"]
        T2["上下文序列双塔<br/>历史离线 + 上下文在线"]
        T3["购物转化双塔"]
        T4["PinRec 零样本"]
    end

    subgraph RKA["广告排序"]
        LW["GPU 轻量排序<br/>MMoE-DCN 双塔"]
        EM["统一参与度模型<br/>Homefeed + 搜索，分场景塔与校准<br/>ML-DCN 交叉"]
    end

    SEQ --> T1
    DERM --> T1
    DERM --> EM
    KG --> EM
    CL --> EM
    T1 --> LW
    T2 --> LW
    T3 --> LW
    T4 --> LW
    LW --> EM
    EM --> AUC["出价与竞价<br/>Performance+、ROAS 出价"]
```

**怎么读**：广告侧同样是"上游日更表示 + 下游召回排序复用"。站外转化数据（广告主回传）是广告独有的信号源。

---

## 15. 技术演进路线

```mermaid
flowchart LR
    G1["2015-2017<br/>视觉与图游走<br/>视觉搜索、Pixie"] --> G2["2018-2020<br/>GNN 与多兴趣<br/>PinSage、UVE、PinnerSage"]
    G2 --> G3["2021-2023<br/>批量序列用户表示 + GPU<br/>PinnerFormer、TransAct"]
    G3 --> G4["2024-2025<br/>统一表示与终身序列<br/>OmniSage、PinRec、TransAct V2、PinFM"]
    G4 --> G5["2026<br/>基础模型与生成式统一<br/>PinRec 全站、UniPinRec、PinCLIP、MESH"]
```

**怎么读**：每一代都没有丢掉上一代的资产，而是把它变成下一代的输入。详见 [evolution.md](evolution.md)。

---

## 16. 映射到电信用户行为预测

```mermaid
flowchart TD
    subgraph PIN["Pinterest 做法"]
        P1["PinnerFormer<br/>未来 28 天目标 + 日批 + 只算活跃用户"]
        P2["TransAct<br/>实时短序列 + 批量嵌入混合"]
        P3["TransAct V2<br/>按候选从终身序列取近邻"]
        P4["PinFM / 多面嵌入表<br/>预训练后微调；6 个月过期"]
        P5["嵌入版本同步 / 滑动平均刷新"]
        P6["PinEqualizer<br/>长期保留组"]
    end

    subgraph TEL["电信对应"]
        T1["用户编码器<br/>未来 28/56 天事件多标签预训练<br/>周批，只算有新事件的用户"]
        T2["周批嵌入 + 最近 7 天高价值事件<br/>（投诉、携转查询、竞对通话）"]
        T3["按任务或营销方案向量<br/>从两年历史检索关键事件"]
        T4["高价值任务上微调<br/>季度重训，监控嵌入版本间隔"]
        T5["下游 GBDT 记录嵌入版本<br/>保留 N 个版本，Procrustes 对齐"]
        T6["挽留活动保留随机对照组<br/>长期留存作北极星"]
    end

    P1 --> T1
    P2 --> T2
    P3 --> T3
    P4 --> T4
    P5 --> T5
    P6 --> T6
    T1 --> GBDT["现有离网 / 升档 GBDT<br/>嵌入与 out-of-fold 概率作为列"]
    T2 --> GBDT
    T3 --> GBDT
    T4 --> GBDT
    T5 --> GBDT
```

**怎么读**：左边是 Pinterest 已在生产验证的做法，右边是电信的对应改造，最终都汇入现有 GBDT，不改生产主链路。详见 [正文第 13 节](README.md#13-对电信用户行为预测的启示)。
