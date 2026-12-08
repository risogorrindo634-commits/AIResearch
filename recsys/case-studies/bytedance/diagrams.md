# 字节跳动 / TikTok 推荐系统图解（Mermaid）

> 最后更新：2026-12-08 · 属于 [字节跳动 / TikTok 推荐系统案例](README.md)。本文只画图，每张图下面用几句话说明怎么读；数字和来源见 [正文](README.md)、[技术发展全景](evolution.md)、[生成式推荐](generative-recommendation.md) 和 [sources.md](sources.md)。
>
> **注意**：字节没有公开完整的系统架构图。Monolith 的数据流（图 2–5）是按论文描述画的；其余各图是根据论文和官方说明**拼合重建**的示意图，组件之间的连接关系是按公开描述推断的，不代表字节内部的真实部署拓扑。主线以抖音信息流为例，广告和电商的工作在相应图中标出。

## 目录

1. [一次抖音信息流请求的完整流程](#1-一次抖音信息流请求的完整流程)
2. [Monolith 在线训练架构](#2-monolith-在线训练架构)
3. [无冲突嵌入表：布谷鸟哈希、准入与过期](#3-无冲突嵌入表布谷鸟哈希准入与过期)
4. [参数同步：稀疏分钟级、稠密天级](#4-参数同步稀疏分钟级稠密天级)
5. [一条行为从发生到影响推荐的时序](#5-一条行为从发生到影响推荐的时序)
6. [排序骨干的演进](#6-排序骨干的演进)
7. [RankMixer 的一个块](#7-rankmixer-的一个块)
8. [长序列三代：LONGER、STCA、SequenceO1](#8-长序列三代longerstcasequenceo1)
9. [SequenceO1：两个时间尺度与草图缓存](#9-sequenceo1两个时间尺度与草图缓存)
10. [OneTrans-V2：一个模型、三个阶段](#10-onetrans-v2一个模型三个阶段)
11. [GEAR：生成式广告召回作为新增一路](#11-gear生成式广告召回作为新增一路)
12. [Next-User Retrieval：给物品生成下一个用户](#12-next-user-retrieval给物品生成下一个用户)
13. [技术演进路线](#13-技术演进路线)
14. [五家公司的路线对比](#14-五家公司的路线对比)
15. [映射到电信用户行为预测](#15-映射到电信用户行为预测)

---

## 1. 一次抖音信息流请求的完整流程

```mermaid
flowchart TD
    U["用户上滑<br/>产生一次信息流请求"] --> Q["请求上下文<br/>用户 ID、时间、设备、地区"]

    Q --> R["召回<br/>流式 VQ 索引、双塔、协同过滤、多兴趣<br/>Next-User 冷启动通道"]
    R --> F["过滤<br/>去重、已看过、违规内容"]
    F --> PR["粗排<br/>轻量模型 数千 → 数百"]
    PR --> RK["精排<br/>RankMixer / MixFormer 稠密骨干<br/>+ STCA 1 万条 + SequenceO1 草图 10 万条<br/>预估完播、划走、点赞、评论、分享、关注等"]
    RK --> V["价值融合<br/>各行为概率 × 价值权重 求和<br/>含探索维度、长期价值"]
    V --> D["多样性与规则<br/>相似度检查打散、小众兴趣扶持<br/>地区作者、未成年人规则"]
    D --> S["展示给用户"]

    S --> LOG["行为日志<br/>看完、划走、点赞、评论、分享"]
    LOG --> RT["实时数据流<br/>Kafka + Flink 拼接"]
    RT --> TR["在线训练"]
    TR -.->|"嵌入分钟级"| RK
    TR -.->|"索引实时分簇"| R
    TR -.->|"稠密参数较慢"| RK
```

**怎么读**：实线是一次请求的路径，虚线是训练对线上的更新。字节的特点是虚线"很快"：嵌入和召回索引都随数据流分钟级变化，这是 Monolith 带来的底座。召回到精排各层用哪个模型是按论文拼合的。

---

## 2. Monolith 在线训练架构

```mermaid
flowchart LR
    subgraph SERVE["线上服务"]
        REQ["推荐请求"] --> SW["服务 Worker"]
        SW <--> SPS[("服务 PS<br/>嵌入 + 稠密参数")]
    end

    SW -->|"请求时的特征"| KF[("Kafka<br/>特征队列")]
    USER["用户行为<br/>点击、点赞、转化"] --> KA[("Kafka<br/>行为队列")]

    subgraph JOIN["在线拼接"]
        KF --> FJ["Flink Joiner<br/>按请求键配对"]
        KA --> FJ
        FJ <--> CACHE[("内存缓存 +<br/>磁盘 KV<br/>等待迟到行为")]
        FJ --> NS["负采样"]
    end

    NS --> KT[("Kafka<br/>训练样本")]
    NS --> HDFS[("HDFS<br/>样本归档")]

    subgraph TRAIN["训练"]
        KT --> OT["在线训练 Worker"]
        HDFS --> BT["批训练 Worker<br/>历史数据过一遍"]
        OT <--> TPS[("训练 PS<br/>无冲突嵌入表")]
        BT <--> TPS
    end

    TPS -->|"稀疏：分钟级<br/>只推被更新的 ID"| SPS
    TPS -->|"稠密：天级<br/>低峰时段"| SPS
    TPS -->|"每天一次快照"| SNAP[("快照")]
```

**怎么读**：左边是线上，右边是训练。特征和行为分两条 Kafka 队列，由 Flink 按请求键拼成样本；迟到的行为（比如广告转化）让特征在缓存或磁盘里等待。训练 PS 往服务 PS 推参数时，稀疏和稠密走两条频率不同的通道。负采样带来的偏差在服务时用 log odds 校正（图中未画）。

---

## 3. 无冲突嵌入表：布谷鸟哈希、准入与过期

```mermaid
flowchart TD
    ID["新出现的 ID<br/>例如一个新视频"] --> CNT{"出现次数<br/>≥ 准入阈值？"}
    CNT -->|"否"| SKIP["不分配嵌入<br/>可叠加概率过滤器"]
    CNT -->|"是"| H0["用 h0 放入表 T0"]
    H0 --> OCC{"位置被占？"}
    OCC -->|"否"| DONE["插入完成"]
    OCC -->|"是"| KICK["把原占位者踢出<br/>用 h1 放入表 T1"]
    KICK --> OCC2{"T1 位置被占？"}
    OCC2 -->|"否"| DONE
    OCC2 -->|"是，继续互踢"| CYC{"出现环？"}
    CYC -->|"否"| KICK
    CYC -->|"是"| RH["整体重哈希"]

    DONE --> LIVE["参与训练和服务<br/>查找最坏 O(1)"]
    LIVE --> EXP{"超过过期时间<br/>未出现？"}
    EXP -->|"是"| DEL["删除该 ID 的嵌入"]
    EXP -->|"否"| LIVE
```

**怎么读**：上半部分是布谷鸟哈希的插入流程，保证不同 ID 不会共用一行嵌入；准入和过期这两个判断把表的大小控制住。三者缺一不可：只做无冲突，表会无限增长。

---

## 4. 参数同步：稀疏分钟级、稠密天级

```mermaid
flowchart LR
    subgraph T["训练 PS"]
        SP["稀疏嵌入<br/>数十亿 ID"]
        DP["稠密网络<br/>MLP、交叉层"]
        TK["被更新 key 集合<br/>本周期碰过的 ID"]
        SP --> TK
    end

    subgraph S["服务 PS"]
        SS["稀疏嵌入"]
        SD["稠密网络"]
    end

    TK -->|"每几分钟<br/>约 10 万 ID × 1024 维 ≈ 400 MB"| SS
    DP -->|"每天一次<br/>午夜低峰"| SD

    SS --> NOTE["稠密参数比嵌入旧<br/>论文称无明显损失"]
    SD --> NOTE
```

**怎么读**：嵌入负责"追热点"，所以要快；稠密网络学的是相对稳定的交互模式，可以慢。只推"被碰过的 ID"让分钟级同步的带宽可控。

---

## 5. 一条行为从发生到影响推荐的时序

```mermaid
sequenceDiagram
    participant User as 用户
    participant Srv as 线上服务
    participant Kfk as Kafka
    participant Flk as Flink 拼接
    participant Trn as 在线训练
    participant TPS as 训练 PS
    participant SPS as 服务 PS

    User->>Srv: 请求信息流
    Srv->>Kfk: 写入请求时特征
    Srv-->>User: 返回视频
    User->>Kfk: 看完 / 点赞（秒级后）
    Kfk->>Flk: 特征 + 行为
    Flk->>Flk: 按请求键配对，负采样
    Flk->>Trn: 训练样本
    Trn->>TPS: 更新嵌入和梯度
    TPS->>SPS: 分钟级推送被更新的嵌入
    User->>Srv: 下一次请求
    Srv->>SPS: 读取已更新的嵌入
    Srv-->>User: 推荐已反映刚才的行为
```

**怎么读**：从用户看完一条视频，到这个信号影响下一批推荐，路径上没有任何"天级"的环节。这是抖音"越刷越懂你"体感背后的工程基础。

---

## 6. 排序骨干的演进

```mermaid
flowchart LR
    A["DLRM + DCN 等<br/>手工交叉模块<br/>约 16M 稠密参数<br/>MFU 4.47%"] -->|"2025-07"| B["RankMixer<br/>token mixing + 逐 token FFN<br/>1.1B，MFU 44.57%<br/>延迟不变"]
    B -->|"2026-02"| C["TokenMixer-Large<br/>还原 + 残差 + 稀疏 MoE + FP8<br/>在线 7B，MFU 最高 60%"]
    B -->|"2026-02"| D["UG-Sep<br/>用户侧 token 跨候选复用<br/>延迟最多 -20%"]
    B -->|"2026-02"| E["MixFormer<br/>序列建模 + 稠密交叉合一<br/>UI 解耦计算 -36%"]
    B -->|"2026"| F["MSN<br/>记忆式稀疏激活<br/>总参数 1.19B，激活不变"]
    B -->|"2025-10"| G["OneTrans<br/>序列 + 表格特征一个 Transformer"]
    G -->|"2026-09"| H["OneTrans-V2<br/>召回 + 粗排 + 精排一个模型"]
```

**怎么读**：RankMixer 是枢纽，之后的工作分成四个方向：继续放大（TokenMixer-Large）、降推理成本（UG-Sep）、合并序列和稠密（MixFormer）、稀疏扩容（MSN）。OneTrans 一支来自电商团队，走得最远，把三个阶段也合并了。

---

## 7. RankMixer 的一个块

```mermaid
flowchart TD
    IN["几百个特征"] --> G["按语义分组、拼接<br/>切成 T 个 token，各投影到 D 维"]
    G --> TM["多头 token mixing<br/>每个 token 切 H 个头<br/>第 h 个头跨 token 拼接<br/>无参数，H = T"]
    TM --> A1["残差 + LayerNorm"]
    A1 --> PF["逐 token FFN<br/>每个 token 独立参数<br/>可换成稀疏 MoE"]
    PF --> A2["残差 + LayerNorm"]
    A2 --> NEXT["下一个块<br/>1B 版本：T = 32，D = 1536，2 层"]
    NEXT --> POOL["平均池化"]
    POOL --> HEADS["多任务头<br/>Finish、Skip、Like 等"]
```

**怎么读**：token mixing 负责"不同特征组之间交换信息"，逐 token FFN 负责"每组特征内部的变换"。两者都是规则的矩阵运算，所以 GPU 利用率高。

---

## 8. 长序列三代：LONGER、STCA、SequenceO1

```mermaid
flowchart TB
    subgraph L1["LONGER 2025：约 1 万条"]
        LS["用户序列 1 万"] --> LM["token merge<br/>每 K 个合一 + 组内小 Transformer"]
        LG["全局 token<br/>目标物品、UID、CLS"] --> LA
        LM --> LA["首层交叉因果注意力<br/>后续自注意力"]
        LA --> LO["序列表示 → 精排"]
    end

    subgraph L2["STCA 2025：1 万条，O(L)"]
        SS["用户序列 1 万"] --> SC["目标对历史的<br/>堆叠交叉注意力"]
        ST["候选物品"] --> SC
        SC --> SO["序列表示 → 精排"]
        SB["训练平均 2k<br/>推理 1 万"] -.-> SC
    end

    subgraph L3["SequenceO1 2026：10 万条"]
        OS["最近 1 万条"] --> OC1["STCA"]
        OL["全部 10 万条"] --> SK["草图注意力<br/>压成约 1K × 128"]
        SK --> OC2["STCA"]
        OC1 --> FU["融合 → 精排"]
        OC2 --> FU
    end

    L1 --> L2 --> L3
```

**怎么读**：三代都是端到端（序列模块和精排一起训练），区别在于如何压低成本：LONGER 合并 token，STCA 去掉历史内部的自注意力，SequenceO1 把超长历史压成可缓存的草图。三者都不再依赖 TWIN 式的两阶段检索。

---

## 9. SequenceO1：两个时间尺度与草图缓存

```mermaid
flowchart LR
    REQ["请求<br/>用户 u"] --> HIT{"草图缓存命中？<br/>键：用户、模型版本、<br/>时间戳、配置"}
    HIT -->|"命中"| SKC["读取缓存草图<br/>不读取原始 10 万条"]
    HIT -->|"未命中"| RAW["读取 10 万条历史"]
    RAW --> SA["草图注意力<br/>可学习原型吸收全部历史"]
    SA --> STORE[("写入草图缓存")]
    SA --> SKC

    REQ --> RECENT["最近 1 万条"]
    RECENT --> STCA1["STCA：候选 × 近期历史"]
    SKC --> STCA2["STCA：候选 × 草图"]
    STCA1 --> FUSE["轻量融合"]
    STCA2 --> FUSE
    FUSE --> RANK["精排预估"]
```

**怎么读**：近期历史每次都精细计算，捕捉快变化；长期历史压成草图后缓存复用，命中时成本与历史长度无关。这就是"两个时间尺度"：快的部分实时、慢的部分缓存。

---

## 10. OneTrans-V2：一个模型、三个阶段

```mermaid
flowchart TD
    SEQ["用户行为序列"] --> ENC["共享用户上下文<br/>每请求只编码一次<br/>KV 缓存"]

    ENC --> RET["召回任务 DCGR<br/>决策前缀 → 三层语义 ID 束搜索"]
    RET -->|"候选"| PRE["粗排任务<br/>追加候选 token"]
    ENC --> PRE
    PRE -->|"更少的候选"| FIN["精排任务<br/>追加候选 token"]
    ENC --> FIN
    FIN --> OUT["展示"]

    FIN -.->|"同一训练步内蒸馏"| PRE
    MASK["阶段可见性掩码<br/>阶段 token 只读上下文<br/>彼此隔离"] -.-> RET
    MASK -.-> PRE
    MASK -.-> FIN
```

**怎么读**：三个阶段仍按级联顺序执行、候选逐级变少，但它们是同一个 Transformer 的三个任务，共用一份用户编码。这是"统一编码"而不是"取消级联"。

---

## 11. GEAR：生成式广告召回作为新增一路

```mermaid
flowchart LR
    U["用户上下文"] --> GEN["生成器<br/>自回归生成三层语义 ID<br/>码本 2048 / 512 / 128"]
    GEN --> BS["KV 缓存束搜索"]
    BS --> RR["重排头<br/>多走一步解码<br/>区分同码广告"]
    RR --> C1["GEAR 候选"]

    U --> DENSE["现有稠密召回<br/>多路"]
    DENSE --> C2["稠密候选"]

    C1 --> MERGE["合并候选"]
    C2 --> MERGE
    MERGE --> RANKAD["广告粗排 / 精排"]

    TOK["分词器<br/>正交 BasisVQ + 前缀感知 RQ<br/>与生成器联合训练"] -.->|"分钟级刷新索引"| GEN
```

**怎么读**：GEAR 没有替换任何东西，只是在现有多路稠密召回旁边加了一路；分词器、生成器、重排头联合训练，索引分钟级刷新以跟上新广告。

---

## 12. Next-User Retrieval：给物品生成下一个用户

```mermaid
flowchart LR
    ITEM["冷启动视频<br/>物品特征"] --> PFX["前缀提示嵌入"]
    U1["最近点赞 / 评论它的<br/>用户 1 … n"] --> SEQ["用户序列"]
    PFX --> TF["因果 Transformer<br/>+ CLS"]
    SEQ --> TF
    TF --> NU["生成：下一个用户嵌入"]
    NU --> ANN["HNSW 匹配<br/>真实用户嵌入"]
    ANN --> PUSH["把该视频加入<br/>匹配用户的候选"]
```

**怎么读**：方向与普通召回相反，从物品出发找用户。对没有互动历史的新视频，这比等待用户侧召回把它"碰到"快得多。

---

## 13. 技术演进路线

```mermaid
timeline
    title 字节跳动推荐技术演进
    2012-2016 : 今日头条算法分发 : 大规模特征工程与标签
    2016-2021 : 抖音与 TikTok : 完播与时长为核心的多目标价值模型 : Deep Retrieval
    2022-2024 : Monolith 无冲突嵌入表与分钟级在线训练 : BytePlus 对外 : HLLM
    2025 : RankMixer 1B : LONGER 与 STCA 万级序列 : 流式 VQ 召回 : OneTrans : Next-User
    2026 : TokenMixer-Large 7B : MixFormer 与 UG-Sep : SequenceO1 十万级 : OneTrans-V2 : GEAR : TikTok 美国版重训
```

---

## 14. 五家公司的路线对比

```mermaid
flowchart TB
    Q["共同问题：<br/>级联效率低、用户历史长、模型难放大"]

    Q --> BD["字节<br/>保留级联，替换骨干<br/>RankMixer → TokenMixer-Large<br/>端到端长序列 + 草图<br/>统一编码 OneTrans-V2<br/>生成式只在召回"]
    Q --> KS["快手<br/>推倒重来<br/>OneRec 生成器合并召回与粗排<br/>奖励模型挑选 + RL 对齐"]
    Q --> MT["Meta<br/>保留级联<br/>中心基础模型 GEM + 知识迁移<br/>异步上游用户模型 + 检索式长记忆"]
    Q --> AL["阿里<br/>保留级联<br/>检索式长序列 SIM → MUSE<br/>大模型多点嵌入"]
    Q --> PT["Pinterest<br/>保留级联<br/>日批嵌入家族 + 小在线模型<br/>生成式召回用稠密嵌入"]

    BD -.->|"新鲜度：分钟级"| FR["新鲜度光谱"]
    PT -.->|"新鲜度：日批为主"| FR
```

**怎么读**：五家面对相同的问题，只有快手选择了"一个生成模型替换级联"。在新鲜度上，字节和 Pinterest 处在两端，选择取决于物品和兴趣变化的速度。

---

## 15. 映射到电信用户行为预测

```mermaid
flowchart LR
    subgraph BYTE["字节的做法"]
        B1["无冲突嵌入 + 准入 + 过期"]
        B2["Flink 拼接迟到标签"]
        B3["稀疏分钟级 / 稠密天级"]
        B4["负采样 + log odds 校正"]
        B5["STCA 短训长推"]
        B6["SequenceO1 草图缓存"]
        B7["Next-User 反向生成"]
    end

    subgraph TEL["电信的对应"]
        T1["小区、App、终端、活动 ID<br/>新增与下线频繁"]
        T2["营销转化延迟数小时到数天<br/>流失标签延迟数十天"]
        T3["嵌入小时 / 日增量<br/>任务头按周重训"]
        T4["流失、携转等稀有事件<br/>下采样后校正为概率"]
        T5["训练 30 天窗口<br/>推理 180 天窗口"]
        T6["长期用户表示日批缓存<br/>近期事件实时"]
        T7["新套餐、新权益<br/>找首批之后的购买者"]
    end

    B1 --> T1
    B2 --> T2
    B3 --> T3
    B4 --> T4
    B5 --> T5
    B6 --> T6
    B7 --> T7

    T3 --> DEC{"按任务的新鲜度收益曲线决定<br/>流失：日批或周批<br/>流量包购买、推送点击：小时级"}
```

**怎么读**：左边是字节的七个做法，右边是在电信里的对应。最后一个判断框是第 13 节的核心建议：不是所有任务都要实时，用"更新间隔 vs 增益"曲线逐个任务决定。
