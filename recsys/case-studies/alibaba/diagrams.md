# 阿里巴巴推荐系统图解（Mermaid）

> 最后更新：2026-12-08 · 属于 [阿里巴巴推荐系统案例](README.md)。本文只画图，每张图下面用几句话说明怎么读；数字和来源见 [正文](README.md)、[技术发展全景](evolution.md)、[生成式推荐](generative-recommendation.md) 和 [sources.md](sources.md)。
>
> **注意**：阿里没有公开完整的系统架构图。这里的图是根据其论文、官方技术文章和媒体报道**拼合重建**的示意图，组件之间的连接关系是按公开描述推断的，不代表阿里内部的真实部署拓扑。不同业务（阿里妈妈广告、淘宝首猜、淘宝搜索、AliExpress、闪购）的链路各不相同，图中以淘宝首猜和阿里妈妈展示广告为主。

## 目录

1. [一次推荐请求的完整流程](#1-一次推荐请求的完整流程)
2. [离线、近线、在线三层架构](#2-离线近线在线三层架构)
3. [关键组件的输入与输出](#3-关键组件的输入与输出)
4. [召回层：多路召回并存](#4-召回层多路召回并存)
5. [精排层：从特征到最终分数](#5-精排层从特征到最终分数)
6. [长序列建模谱系](#6-长序列建模谱系)
7. [SIM：两阶段检索](#7-sim两阶段检索)
8. [MIMN 与 UIC：事件驱动的用户状态](#8-mimn-与-uic事件驱动的用户状态)
9. [MUSE：多模态检索十万级历史](#9-muse多模态检索十万级历史)
10. [LUM：预训练、条件查询、注入](#10-lum预训练条件查询注入)
11. [RecGPT：LLM 意图层](#11-recgptllm-意图层)
12. [ESMM：全空间多任务](#12-esmm全空间多任务)
13. [STAR：多场景星形拓扑](#13-star多场景星形拓扑)
14. [混排：生成器与评估器](#14-混排生成器与评估器)
15. [技术演进路线](#15-技术演进路线)
16. [迁移到电信：按类别检索长历史](#16-迁移到电信按类别检索长历史)

---

## 1. 一次推荐请求的完整流程

```mermaid
flowchart TD
    U["用户打开淘宝首页<br/>猜你喜欢 产生一次请求"] --> Q["请求上下文<br/>用户 ID、场景、时间、设备"]

    Q --> R["召回 Retrieval<br/>从亿级商品与千万级广告中<br/>多路召回，选出数千个候选"]
    R --> P["粗排 Pre-ranking<br/>COLD 等轻量深度模型<br/>数千 → 数百"]
    P --> L["精排 Ranking<br/>目标注意力 + 长序列检索<br/>多任务预测点击、加购、购买"]
    L --> M["重排与混排<br/>自然商品、内容、直播、广告<br/>生成器产出多条候选列表"]
    M --> EV["列表级评估器<br/>选出最终曝光列表<br/>广告按 GSP 计价"]
    EV --> S["展示给用户<br/>附 LLM 生成的推荐理由"]

    S --> FB["用户行为日志<br/>曝光、点击、加购、收藏、购买"]
    FB --> T["训练与特征更新<br/>增量训练、用户状态更新、索引重建"]
    T -.->|"新模型 / 新索引"| R
    T -.-> P
    T -.-> L

    UM[("预先算好的用户侧结果<br/>UIC 用户状态、LUM 用户表示、<br/>RecGPT 兴趣标签与记忆、URM 召回结果")] -.->|"在线只读，不在请求路径上计算"| R
    UM -.-> L
    UM -.-> M
```

**怎么读**：实线是一次请求在毫秒级时间内走过的路径；虚线是提前准备好的东西。阿里从 2019 年的 UIC 到 2026 年的 RecGPT-V3 记忆中枢，所有大模型都放在虚线一侧。与 Meta 相比多了一层"生成器 + 评估器"的混排，因为一屏里要同时安排商品、内容、直播和广告。

---

## 2. 离线、近线、在线三层架构

```mermaid
flowchart LR
    subgraph OFF["离线：小时到周级"]
        direction TB
        PT["生成式预训练<br/>LUM 用户模型、GPSD 稀疏嵌入"]
        LLM["LLM 意图推理<br/>RecGPT 兴趣标签，两周刷新<br/>推荐理由查找表"]
        MM["多模态嵌入<br/>SCL 图文嵌入（MUSE 用）"]
        IDX["索引构建<br/>语义 ID、HNSW、用户行为树 UBT"]
    end

    subgraph NEAR["近线：秒到分钟级，事件触发"]
        direction TB
        UIC["用户状态更新<br/>UIC：行为到达即更新"]
        URM["URM 异步推理<br/>用户有活动时生成召回结果"]
        MEM["RecGPT-V3 记忆中枢<br/>增量更新用户记忆"]
        STR["MetaStrategy 0.8B<br/>上下文变化时刷新策略"]
        TBG["TBGRecall 结果缓存"]
    end

    subgraph ON["在线：毫秒级，请求触发"]
        direction TB
        RET["多路召回"]
        PRE["粗排"]
        RANK["精排<br/>SIM / MUSE 检索 + 目标注意力"]
        MIX["混排生成器 + 评估器"]
    end

    PT --> RANK
    LLM --> RET
    MM --> RANK
    IDX --> RET
    UIC --> RANK
    URM --> RET
    MEM --> RET
    STR --> MIX
    TBG --> RET
    RET --> PRE --> RANK --> MIX
```

**怎么读**：阿里的近线层比 Meta 更厚。Meta 主要靠离线的上游用户模型和 FM 表示缓存，阿里则有大量"用户一有行为就更新"的组件（UIC、URM、记忆中枢）。这是电商场景的特点：一次加购或搜索会立刻改变用户意图，等到下一次离线刷新就晚了。

---

## 3. 关键组件的输入与输出

```mermaid
flowchart LR
    subgraph IN["输入"]
        B["用户行为序列<br/>点击、加购、收藏、购买<br/>最长 10 万条"]
        C["候选物品<br/>ID、类目、店铺、价格、图文"]
        X["上下文<br/>场景、搜索词、时间"]
        P["用户画像<br/>人口属性、会员等级"]
    end

    subgraph COMP["组件"]
        GSU["GSU 检索单元<br/>输出：与候选相关的 top-K 行为"]
        ESU["ESU 精确注意力<br/>输出：针对候选的用户兴趣向量"]
        LUMQ["LUM 条件查询<br/>输出：场景相关的用户表示"]
        RG["RecGPT<br/>输出：自然语言兴趣标签"]
        MT["多任务头<br/>输出：pCTR、pCVR、pCTCVR"]
    end

    B --> GSU
    C --> GSU
    GSU --> ESU
    C --> ESU
    B --> LUMQ
    X --> LUMQ
    B --> RG
    P --> RG
    ESU --> MT
    LUMQ --> MT
    C --> MT
    X --> MT
    P --> MT
    MT --> OUT["精排分数<br/>价值 = f(pCTR, pCVR, 出价, 业务权重)"]
```

**怎么读**：长序列不是直接进精排，而是先经过 GSU 按候选检索出几十条相关行为，再由 ESU 做注意力。LUM 的输出和 ESU 的输出并列作为精排的特征，这就是 LUM "注入"而不是"替换"的含义。

---

## 4. 召回层：多路召回并存

```mermaid
flowchart TD
    REQ["请求"] --> C1 & C2 & C3 & C4 & C5 & C6 & C7

    C1["协同过滤 / I2I<br/>EGES 图嵌入"]
    C2["树索引召回<br/>TDM / JTM"]
    C3["多兴趣向量召回<br/>MIND"]
    C4["LLM 召回<br/>URM（广告，异步）"]
    C5["生成式召回<br/>TBGRecall（首猜，近线）"]
    C6["LLM 标签召回<br/>RecGPT 兴趣标签 → 商品"]
    C7["高分未曝光回收<br/>URED（30 天窗口，O(1) 查表）"]

    C1 & C2 & C3 & C4 & C5 & C6 & C7 --> MERGE["合并去重<br/>数千个候选"]
    MERGE --> PRE["粗排"]

    subgraph SEARCH["搜索场景另有"]
        TS["TSGR 生成式检索<br/>Qwen2.5-0.5B 生成语义 ID<br/>价值排序模块兼做粗排"]
    end
    TS -->|"top-1,500 跳过粗排"| RANK["精排"]
    PRE --> RANK
```

**怎么读**：2025–2026 年的所有大模型召回（URM、TBGRecall、RecGPT、URED）都是**新增一路**，与 2018–2019 年的经典召回并存。只有搜索场景的 TSGR 跳过了粗排，这是阿里公开资料中生成式方法第一次"吃掉"一个漏斗阶段。

---

## 5. 精排层：从特征到最终分数

```mermaid
flowchart TD
    subgraph FEAT["特征"]
        F1["稀疏 ID 嵌入<br/>用户、商品、店铺、类目"]
        F2["长序列<br/>GSU 检索 → ESU 目标注意力"]
        F3["短序列<br/>DIN 目标注意力 / DIEN 兴趣演化"]
        F4["特征共作用<br/>CAN"]
        F5["多模态相似度<br/>MUSE SimTier 直方图"]
        F6["大用户模型表示<br/>LUM"]
    end

    F1 & F2 & F3 & F4 & F5 & F6 --> SHARE["共享底层<br/>STAR：中心参数 × 场景参数"]

    SHARE --> T1["CTR 塔"]
    SHARE --> T2["CVR 塔"]
    T1 --> CTR["pCTR"]
    T2 --> CVR["pCVR"]
    CTR --> CTCVR["pCTCVR = pCTR × pCVR<br/>ESMM 全空间监督"]
    CVR --> CTCVR

    CTR & CTCVR --> SCORE["排序分<br/>广告：pCTR × 出价<br/>自然：GMV 或成交导向的加权"]
```

**怎么读**：这是把 2017–2025 年阿里妈妈公开工作拼在一起的"概念精排"，真实模型不会同时包含所有模块。核心是三层：用户历史怎么进来（DIN / SIM / MUSE / LUM）、多场景怎么共享（STAR）、多目标怎么建模（ESMM）。AE 的 SORT 则把这一整块换成了一个全量 Transformer。

---

## 6. 长序列建模谱系

```mermaid
flowchart LR
    DIN["DIN 2017<br/>目标注意力<br/>几十条"] --> DIEN["DIEN 2018<br/>兴趣演化 + 辅助损失"]
    DIEN --> MIMN["MIMN + UIC 2019<br/>事件驱动用户状态<br/>1,000 条"]
    MIMN --> SIM["SIM 2019-2020<br/>GSU + ESU 两阶段<br/>54,000 条"]
    SIM --> ETA["ETA 2021<br/>SimHash 端到端检索"]
    SIM --> MUSE["MUSE 2025<br/>冻结多模态嵌入检索<br/>100,000 条"]
    ETA --> MUSE
    MIMN --> LUM["LUM 2025<br/>生成式预训练<br/>大用户模型"]
    SIM --> ULIM["ULIM 2025<br/>类目级召回<br/>两年历史"]
    MUSE --> DNA["DNA 2026<br/>序列随层演化<br/>请求级共享"]
    LUM --> V3["RecGPT-V3 2026<br/>LLM 记忆中枢"]

    SIM -.->|"同一范式"| TWIN["快手 TWIN 2023<br/>检索与注意力一致"]
    SIM -.->|"同一范式"| MEM["Meta Memento 2026<br/>周块检索"]
```

**怎么读**：主干分两支。上支是"检索"（SIM → ETA → MUSE → DNA），回答"从长历史中取什么"；下支是"预计算"（MIMN → LUM → RecGPT-V3），回答"用户侧的重计算放在哪里"。虚线表示其他公司在同一范式下的工作。

---

## 7. SIM：两阶段检索

```mermaid
flowchart TD
    H[("用户全部历史<br/>最长 54,000 条行为")] --> GSU

    subgraph GSU["阶段 1：通用检索单元 GSU"]
        direction TB
        HARD["Hard search<br/>取与候选同类目的行为<br/>（已部署）"]
        SOFT["Soft search<br/>嵌入最大内积检索<br/>（离线略好，未部署）"]
    end

    UBT[("用户行为树 UBT<br/>用户 → 类目 → 行为")] --> HARD
    CAND["候选广告<br/>类目 c"] --> HARD
    CAND --> SOFT

    GSU --> SUB["相关子序列<br/>几百条"]
    SUB --> ESU["阶段 2：精确检索单元 ESU<br/>带时间信息的多头目标注意力"]
    CAND --> ESU
    ESU --> V["长期兴趣向量"]
    V --> CTR["CTR 模型"]
```

**怎么读**：Hard search 在服务时只是一次键值读取（用户 ID + 类目 → 行为列表），所以能扩到五万多条。这一点对电信最有启发：只要事件有"类别"字段，就能用同样的方式把相关老历史取出来。

---

## 8. MIMN 与 UIC：事件驱动的用户状态

```mermaid
sequenceDiagram
    participant U as 用户
    participant LOG as 行为日志
    participant UIC as 用户兴趣中心 UIC
    participant RS as 排序服务
    U->>LOG: 点击、购买等行为事件
    LOG->>UIC: 事件流
    UIC->>UIC: 用 MIMN 更新该用户的记忆状态（异步）
    U->>RS: 打开页面，产生广告请求
    RS->>UIC: 读取最新用户状态
    UIC-->>RS: 记忆向量（不需要读全历史）
    RS-->>U: 排好序的广告
```

**怎么读**：关键在于两条时间线分开了。用户状态在**行为发生时**更新，排序请求只做一次读取。这让长度 1,000 的序列从 200ms 降到 19ms。URM 的异步推理、RecGPT-V3 的记忆中枢都是同一个模式。

---

## 9. MUSE：多模态检索十万级历史

```mermaid
flowchart TD
    H[("用户历史<br/>最长 100,000 条")] --> EMB["冻结的 SCL 多模态嵌入<br/>图文对比学习得到"]
    CAND["候选广告"] --> EMBC["候选的 SCL 嵌入"]

    EMB --> COS["余弦相似度<br/>候选 vs 每条历史"]
    EMBC --> COS

    COS --> TOPK["GSU：取 top-50 行为"]
    COS --> HIST["SimTier<br/>全部相似度分档成直方图"]

    TOPK --> SATA["SA-TA<br/>ID 目标注意力 + 多模态相似度"]
    CAND --> SATA

    HIST --> CAT["拼接"]
    SATA --> CAT
    CAT --> CTR["CTR 模型"]

    PREF["行为与嵌入预取<br/>与召回阶段异步并行"] -.-> EMB
```

**怎么读**：MUSE 的两路输出分别回答"最相关的 50 条行为说明了什么"（SA-TA）和"全部 10 万条历史整体有多像这个候选"（SimTier）。后者是一个直方图，不需要注意力，可以直接作为表格特征使用。

---

## 10. LUM：预训练、条件查询、注入

```mermaid
flowchart LR
    subgraph S1["步骤 1：知识构建（离线）"]
        SEQ["行为序列<br/>[条件 token, 物品 token] × N"] --> PRE["Transformer 生成式预训练<br/>预测给定条件下的下一个物品<br/>InfoNCE，19M–7B"]
    end

    subgraph S2["步骤 2：知识查询（与召回、粗排并行）"]
        CTX["当前条件<br/>场景 ID、搜索词、类目"] --> QRY["条件生成<br/>按用户 KV 缓存，分组查询加速 78%"]
        PRE --> QRY
    end

    subgraph S3["步骤 3：知识利用（精排）"]
        QRY --> F1["直接作为特征"]
        QRY --> F2["与候选做相似度匹配"]
        F1 & F2 --> DLRM["现有判别式 CTR 模型"]
    end
```

**怎么读**：LUM 的生成式模型从不直接给候选打分。它只负责"理解用户"，并在每个请求时按条件（场景、搜索词）给出一个有针对性的用户表示，打分仍由原来的 CTR 模型完成。

---

## 11. RecGPT：LLM 意图层

```mermaid
flowchart TD
    subgraph OFFLINE["离线 / 近线"]
        B["用户行为<br/>多年消费记录"] --> UI["LLM_UI 兴趣挖掘<br/>TBStars-MoE-42B-A3.5B"]
        UI --> INT["每人约 16 个自然语言兴趣<br/>两周刷新"]
        INT --> IT["LLM_IT 物品标签预测"]
        IT --> TAG["兴趣对应的物品标签"]
        INT --> RE["LLM_RE 推荐理由<br/>Qwen3-14B"]
        RE --> TBL[("兴趣-物品-理由 查找表")]
    end

    subgraph ONLINE["在线"]
        TAG --> RET["用户-物品-标签 召回"]
        RET --> RANK["现有排序"]
        RANK --> SHOW["展示商品"]
        TBL --> SHOW
    end

    subgraph V3["V3 的改变"]
        MH["记忆中枢<br/>增量更新用户记忆<br/>用户建模计算 −55.8%"]
        HY["文本标签 + 语义 ID 混合推理<br/>直接进入物品空间"]
        LAT["潜在意图推理<br/>输出 token −200 倍"]
    end
    MH -.->|"替代每次重读全历史"| UI
    HY -.->|"替代标签→物品映射"| RET
```

**怎么读**：V1 中 LLM 不参与在线打分，它只在离线写出"这个用户想要什么"，在线部分仍是检索和排序。V3 用记忆中枢和语义 ID 把这条链路缩短，同时把服务资源降了一半。

---

## 12. ESMM：全空间多任务

```mermaid
flowchart LR
    X["全部曝光样本<br/>特征 x"] --> EMB["共享嵌入层"]
    EMB --> CTRT["CTR 塔"]
    EMB --> CVRT["CVR 塔"]
    CTRT --> PCTR["pCTR<br/>标签：是否点击"]
    CVRT --> PCVR["pCVR<br/>无直接监督"]
    PCTR --> MUL(("×"))
    PCVR --> MUL
    MUL --> PCTCVR["pCTCVR<br/>标签：是否点击且购买"]

    NOTE["传统做法：CVR 只在点击样本上训练<br/>却在全部曝光上预测 → 样本选择偏差"] -.-> CVRT
```

**怎么读**：CVR 本身没有标签，它是从"点击"和"点击且购买"两个都有全量标签的任务中间接学出来的。迁移到电信营销："触达 → 接通 → 办理"可以用同样的结构，避免办理模型只在接通样本上训练。

---

## 13. STAR：多场景星形拓扑

```mermaid
flowchart TD
    IN["样本 + 场景标识"] --> PN["分场景归一化<br/>Partitioned Normalization"]
    PN --> STARL["星形全连接层<br/>W_场景 = W_共享 ⊙ W_专属"]

    subgraph PARAM["参数"]
        WS["共享中心参数 W_共享<br/>所有场景共同训练"]
        W1["场景 1 专属"]
        W2["场景 2 专属"]
        WN["场景 N 专属"]
    end

    WS --> STARL
    W1 & W2 & WN --> STARL

    IN --> AUX["辅助网络<br/>直接输入场景标识"]
    STARL --> SUM(("+"))
    AUX --> SUM
    SUM --> OUT["该场景的 pCTR"]
```

**怎么读**：每个场景的实际参数 = 共享参数与专属参数逐元素相乘。大场景的数据塑造共享部分，小场景只需学一组轻量的调制参数。电信的 31 个省公司正是这种结构。

---

## 14. 混排：生成器与评估器

```mermaid
flowchart TD
    CANDS["请求级候选<br/>约一千个：商品、内容、直播、广告"] --> G1 & G2 & G3 & G4

    G1["生产生成器<br/>规则 + 多目标加权"]
    G2["UGR 生成器<br/>自回归生成混排列表<br/>广告去偏 + 当前广告价值"]
    G3["MetaStrategy 生成器<br/>LLM 策略包 → 校验 → 编译"]
    G4["其他生成器"]

    STRAT[("近线策略缓存<br/>0.8B 学生模型")] --> G3

    G1 & G2 & G3 & G4 --> LISTS["多条候选列表"]
    LISTS --> EV["列表级评估器<br/>预测整条列表的价值"]
    EV --> FINAL["最终曝光列表"]
    FINAL --> GSP["广告按 GSP 计价<br/>分配规则不变"]
```

**怎么读**：生成式方法只是多个生成器之一，由评估器决定谁的列表被采用。MetaStrategy 的生成器赢得了 27.93% 的评估。这种结构让新方法可以逐步上量，出问题时评估器自然会选回生产策略。

---

## 15. 技术演进路线

```mermaid
timeline
    title 阿里推荐系统关键节点
    2012-2016 : MLR 分片线性
    2017 : DIN 目标注意力 : Image Matters
    2018 : ESMM 全空间多任务 : TDM 树召回 : EGES : DIEN
    2019 : MIMN + UIC : MIND : PRM 重排 : COLD 粗排 : SIM 上线
    2020 : CAN : STAR 上线
    2021 : ETA 端到端检索
    2022-2023 : ESCM2 : AIGB 生成式出价
    2025 : LUM : URM : GPSD : RecGPT 全量 : TBGRecall : MUSE 10 万条
    2026 : SORT 全量 Transformer : RecGPT-V3 : TSGR : UGR 混排 : DNA
```

**怎么读**：2017–2020 年是阿里定义范式的四年（DIN、ESMM、MIMN、SIM、STAR），2021–2024 年公开工作较少，2025 年起大模型相关工作集中出现。

---

## 16. 迁移到电信：按类别检索长历史

```mermaid
flowchart TD
    EV[("电信事件仓库<br/>按 用户 → 类别 → 事件 存储<br/>保留 24 个月")] --> RET

    TASK["预测任务<br/>例：宽带离网"] --> CAT["相关类别集合<br/>宽带故障、宽带投诉、测速、<br/>续约、上门维修、竞对查询"]
    CAT --> RET["SIM hard 风格检索<br/>每类取最近 K 条"]

    RET --> AGG["聚合特征<br/>次数、间隔、最近一次距今、趋势"]

    WK[("每周用户嵌入<br/>104 周")] --> SIMT["SimTier 风格<br/>当前 4 周 vs 历史每周<br/>相似度直方图"]

    BASE["现有特征<br/>近 3 个月聚合、ARPU、在网时长"] --> GBDT
    AGG --> GBDT["现有 GBDT 模型"]
    SIMT --> GBDT
    GBDT --> OUT["离网概率<br/>按 Top 十分位 lift 评估"]
```

**怎么读**：这是正文第 14.3 节最小实验的示意。左侧把阿里 SIM 的"按类目检索"换成"按事件类别检索"，右侧把 MUSE 的 SimTier 换成"周嵌入相似度直方图"，两者都只产出表格特征，不需要改动现有 GBDT 生产链路。
