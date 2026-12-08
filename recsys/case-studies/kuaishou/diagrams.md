# 快手推荐系统图解（Mermaid）

> 最后更新：2026-12-08 · 属于 [快手推荐系统案例](README.md)。本文只画图，每张图下面用几句话说明怎么读；数字和来源见 [正文](README.md)、[技术发展全景](evolution.md)、[生成式推荐](generative-recommendation.md) 和 [sources.md](sources.md)。
>
> **注意**：快手没有公开完整的系统架构图。这里的图是根据其论文、财报和媒体报道**拼合重建**的示意图，组件之间的连接关系是按公开描述推断的，不代表快手内部的真实部署拓扑。主站、极速版、Kwai、电商、广告的链路各不相同，图中以主站短视频推荐为主。

## 目录

1. [级联与 OneRec：一次请求怎么走](#1-级联与-onerec一次请求怎么走)
2. [离线、近线、在线三层架构](#2-离线近线在线三层架构)
3. [语义分词：视频怎么变成 3 个 token](#3-语义分词视频怎么变成-3-个-token)
4. [编码器-解码器与懒惰解码器](#4-编码器-解码器与懒惰解码器)
5. [训练三段：预训练、在线 SFT、强化学习](#5-训练三段预训练在线-sft强化学习)
6. [奖励系统](#6-奖励系统)
7. [Think-Ahead：离线推理、在线补完](#7-think-ahead离线推理在线补完)
8. [Multi-Decoder：配额束搜索](#8-multi-decoder配额束搜索)
9. [RecoGEM：生成式推荐服务](#9-recogem生成式推荐服务)
10. [TWIN 与 TWIN V2：长历史](#10-twin-与-twin-v2长历史)
11. [MARM：缓存注意力结果](#11-marm缓存注意力结果)
12. [One 系列扩张路线](#12-one-系列扩张路线)
13. [三条路线：快手、Meta、阿里](#13-三条路线快手meta阿里)
14. [技术演进路线](#14-技术演进路线)
15. [迁移到电信：生成候选 + 评估器挑选](#15-迁移到电信生成候选--评估器挑选)

---

## 1. 级联与 OneRec：一次请求怎么走

```mermaid
flowchart TB
    U["用户请求<br/>画像 + 行为历史"]

    subgraph CASCADE["传统级联（约 75% 主站请求）"]
        direction TB
        R1["多路召回<br/>Swing / GNN / ComiRec / KuaiFormer …<br/>→ 数千"]
        R2["粗排<br/>→ 数百"]
        R3["精排<br/>TWIN / TWIN V2 + MARM + PEPNet<br/>→ 数十"]
        R4["重排<br/>GoalRank"]
        R1 --> R2 --> R3 --> R4
    end

    subgraph ONEREC["OneRec 路径（约 25% 主站请求，含降级流量）"]
        direction TB
        G1["OneRec 生成器<br/>束搜索生成 512 个视频的语义 ID"]
        G2["奖励模型挑选<br/>P-Score（SIM 结构多任务模型）"]
        G1 --> G2
    end

    U --> R1
    U --> G1
    R4 --> OUT["一屏视频"]
    G2 --> OUT
```

**怎么读**：OneRec 没有替换全部流量。技术报告写明它承担主场景约 25% 的请求（包括降级的缓存流量），而且线上收益来自"生成 + 奖励模型挑选"，纯生成停留时长只有 +0.01%。图中两条路径的流量比例是按技术报告推断的，2026 年没有更新的公开数字。

---

## 2. 离线、近线、在线三层架构

```mermaid
flowchart LR
    subgraph OFF["离线"]
        O1["多模态大模型编码视频<br/>miniCPM-V-8B"]
        O2["RQ-Kmeans 量化<br/>3 × 8,192 语义 ID"]
        O3["终身历史聚类<br/>TWIN V2 每两周"]
        O4["Think 推理<br/>8B 模型生成候选前缀"]
        O1 --> O2
    end

    subgraph NEAR["近线 / 流式"]
        N1["实时曝光与反馈流<br/>每天约 180 亿样本"]
        N2["在线 SFT + RL<br/>每 1,000 步同步参数"]
        N3["MARM 注意力缓存更新"]
        N1 --> N2
        N1 --> N3
    end

    subgraph ON["在线"]
        S1["上下文处理器<br/>画像 + 短期 + 正反馈 + 终身"]
        S2["OneRec 解码器<br/>束宽 512"]
        S3["奖励模型挑选"]
        S1 --> S2 --> S3
    end

    O2 --> S2
    O3 --> S1
    O4 --> S2
    N2 --> S2
    N3 --> S1
```

**怎么读**：OneRec 的在线部分很薄，昂贵的工作（多模态编码、量化、聚类、LLM 推理）都在离线完成，模型参数通过实时流持续更新。这与 Meta、阿里"把用户侧计算挪出请求路径"的原则一致。

---

## 3. 语义分词：视频怎么变成 3 个 token

```mermaid
flowchart LR
    V["视频<br/>标题 / 标签 / ASR / OCR<br/>封面 + 5 帧"]
    M["miniCPM-V-8B<br/>1,280 个 token"]
    Q["QFormer<br/>压成 4 个 token"]
    C["对比学习<br/>Swing 共同点击对<br/>+ 标题重建损失"]
    RQ["RQ-Kmeans 残差量化"]
    T1["第 1 层：8,192 码<br/>粗类"]
    T2["第 2 层：8,192 码"]
    T3["第 3 层：8,192 码<br/>细类"]

    V --> M --> Q --> C --> RQ
    RQ --> T1 --> T2 --> T3
```

**怎么读**：关键一步是"对比学习"：只靠内容相似，画面相近但受众不同的视频会被编到一起；加入共同点击对后，语义 ID 才同时反映内容和行为。这一步来自 2024 年的 QARM。

---

## 4. 编码器-解码器与懒惰解码器

```mermaid
flowchart TB
    subgraph V1["OneRec V1（2025-06）"]
        direction TB
        A1["用户上下文<br/>四路输入"] --> A2["编码器<br/>完整自注意力 + MoE"]
        A2 --> A3["解码器<br/>交叉注意力读编码结果"]
        A3 --> A4["生成 3 个语义 token"]
    end

    subgraph V2["OneRec-V2（2025-08）"]
        direction TB
        B1["用户上下文<br/>长度 3,000"] --> B2["上下文处理器<br/>拼接 + RMSNorm<br/>一组跨层共享的 K/V"]
        B2 --> B3["懒惰解码器<br/>只用交叉注意力 + GQA + MoE"]
        B3 --> B4["生成 3 个语义 token"]
    end
```

**怎么读**：V2 删掉了编码器，上下文只被处理成一组各层共享的 K/V。计算量 −94%，同预算下参数可以大 16 倍。KV 跨层共享 18 组与 1 组的 loss 完全相同，说明推荐上下文的逐层表示几乎是冗余的。

---

## 5. 训练三段：预训练、在线 SFT、强化学习

```mermaid
flowchart LR
    P["预训练<br/>曝光日志上的<br/>下一个 token 预测"]
    S["在线 SFT<br/>拒绝采样：保留播放时长前 50%"]
    R["强化学习<br/>1% 用户；每请求 512 个样本"]
    RM["奖励<br/>V1：P-Score 奖励模型<br/>V2：时长分桶百分位"]
    SYNC["参数同步到推理服务<br/>每 1,000 步"]

    P --> S
    S <--> R
    RM --> R
    S --> SYNC
    R --> SYNC
```

**怎么读**：SFT 和 RL 在实时数据流上交替进行，因此技术报告去掉了 RL 中的 KL 项（SFT 已经把模型拉在数据分布附近）。RL 算法从 DPO 演进到 ECPO、GBPO、GRPO，见 [生成式推荐专章第 5 节](generative-recommendation.md#5-训练三段式)。

---

## 6. 奖励系统

```mermaid
flowchart TB
    GEN["生成结果<br/>512 个候选视频"]

    subgraph REWARDS["奖励"]
        direction TB
        RP["P-Score<br/>多目标融合偏好分"]
        RD["时长分桶百分位（V2）<br/>相对用户自身历史"]
        RF["格式奖励<br/>只给合法语义 ID 正优势"]
        RI["产业奖励<br/>爆款超比例时打折"]
    end

    GEN --> RP
    GEN --> RD
    GEN --> RF
    GEN --> RI
    RP --> ADV["组内归一化优势"]
    RD --> ADV
    RF --> ADV
    RI --> ADV
    ADV --> UPD["策略更新<br/>ECPO / GBPO"]
```

**怎么读**：四类奖励分别解决"多目标怎么融合""长短视频不可比""RL 生成非法 ID""生态过度集中"。格式奖励的出现说明 RL 会把概率挤向少数 token，RL 后合法 ID 比例一度跌破 50%。

---

## 7. Think-Ahead：离线推理、在线补完

```mermaid
sequenceDiagram
    participant TH as 离线 OneRec-Think（8B）
    participant CA as 分布式缓存
    participant RTM as 在线实时 OneRec
    participant USR as 用户请求

    TH->>TH: 为每个用户采样多条推理路径
    TH->>TH: 每条路径束搜索前 2 个语义 token
    TH->>CA: 写入候选前缀集合
    USR->>RTM: 请求
    RTM->>CA: 读取该用户的前缀集合
    RTM->>RTM: 在前缀约束下生成第 3 个 token
    RTM-->>USR: 推荐结果
```

**怎么读**：8B LLM 太慢，不能在线跑，于是把"想"放到离线、"做"留给在线小模型。这与阿里 RecGPT 离线刷新兴趣标签、OneSearch-V2 离线生成关键词思维链是同一种工程模式。线上收益 +0.159%。

---

## 8. Multi-Decoder：配额束搜索

```mermaid
flowchart LR
    CTX["共享用户上下文<br/>每请求编码一次"]
    GD["通用解码器<br/>完整参数"]

    subgraph EXP["目标专家（LoRA 秩 32）"]
        direction TB
        E1["长播专家<br/>配额 86"]
        E2["点赞专家<br/>配额 85"]
        E3["观看时长专家<br/>配额 85"]
    end

    CTX --> GD
    GD --> E1
    E1 -->|"屏蔽已占用前缀"| E2
    E2 -->|"屏蔽已占用前缀"| E3
    E3 -->|"屏蔽已占用前缀"| FILL["通用解码器补位<br/>配额 256"]
    FILL --> OUT["512 个候选"]
```

**怎么读**：多目标的权衡从"融合公式的权重"变成"每个目标能拿多少坑位"。后跑的专家不能生成已被占用的语义 ID 前缀，避免重复。Kwai 线上使用时长 +0.37%、7 日留存 +0.19%。

---

## 9. RecoGEM：生成式推荐服务

```mermaid
flowchart TB
    REQ["请求<br/>搜索 / 广告 / 推荐<br/>约 4 亿日活"]

    subgraph RT["运行时"]
        RT1["候选状态转移"]
        RT2["在线参数热更新"]
    end

    subgraph ENG["执行引擎"]
        E1["行分块注意力<br/>64 行一个 tile"]
        E2["按步预编译<br/>每步形状可预测"]
        E3["两阶段 radix top-K"]
    end

    REQ --> RT1
    RT1 --> E1 --> E2 --> E3
    RT2 --> E1
    E3 --> RES["结果<br/>集群峰值 6 万 QPS<br/>平均 MFU 55.3%"]
```

**怎么读**：生成式推荐的负载是"短序列、大量候选、形状可预测、频繁更新"，与 LLM 推理相反，所以通用 LLM 推理引擎不合适。RecoGEM 在一个平台上服务 10 多个生成式模型家族。

---

## 10. TWIN 与 TWIN V2：长历史

```mermaid
flowchart TB
    subgraph TWIN["TWIN（2023）"]
        direction LR
        H1["最近 1 万条行为<br/>约 3–4 个月"] --> G1["CP-GSU<br/>与目标注意力同一度量"]
        G1 --> T1["top-100 行为"] --> A1["目标注意力"]
    end

    subgraph TWIN2["TWIN V2（2024）"]
        direction LR
        H2["全生命周期<br/>上限 10 万条"] --> C2["按完播率分 5 组<br/>组内层次聚类<br/>簇最大 20 条"]
        C2 --> S2["约 1 万个簇"] --> G2["GSU"] --> T2["top-100 簇"] --> A2["簇感知目标注意力"]
    end
```

**怎么读**：TWIN 解决"检索与注意力不一致"，TWIN V2 解决"只能看几个月"。V2 的单位从"条"变成"簇"，序列压到约 10%。两者在生产中并存，OneRec 的终身通路也沿用了聚类压缩。

---

## 11. MARM：缓存注意力结果

```mermaid
flowchart LR
    NEW["新请求<br/>新增行为"]
    subgraph CACHE["缓存（约 60TB）"]
        L1["第 1 层注意力输出"]
        L2["第 2 层注意力输出"]
        L3["第 3 层注意力输出"]
        L4["第 4 层注意力输出"]
    end
    NEW --> INC["只对新增部分<br/>计算注意力"]
    L1 --> INC
    L2 --> INC
    L3 --> INC
    L4 --> INC
    INC --> OUT["FLOPs<br/>105 亿 → 2.38 亿"]
    INC -->|"写回"| CACHE
```

**怎么读**：用存储换算力。快手的判断是推荐的瓶颈在 FLOPs 而不在参数，这一判断后来延续到 OneRec 以 MFU 为核心指标。

---

## 12. One 系列扩张路线

```mermaid
flowchart LR
    QARM["QARM<br/>2024-03<br/>多模态语义 ID"]
    ONEREC["OneRec<br/>2025<br/>主站 / 极速版"]

    QARM --> ONEREC

    ONEREC --> LOC["OneLoc<br/>本地生活<br/>GMV +21%"]
    ONEREC --> SUG["OneSug<br/>搜索联想<br/>订单 +2.04%"]
    ONEREC --> SEARCH["OneSearch<br/>商城搜索<br/>订单 +3.22%"]
    ONEREC --> MALL["OneMall<br/>电商推荐<br/>GMV +4.9% ~ +14.7%"]
    ONEREC --> AD["GR4AD<br/>广告<br/>收入最高 +4.2%"]
    AD --> TAGR["TAGR<br/>直播电商广告<br/>收入 +16.1%"]
    SEARCH --> S2["OneSearch-V2<br/>GMV +3.45%"]
    ONEREC --> KWAI["Multi-Decoder<br/>Kwai<br/>7 日留存 +0.19%"]
```

**怎么读**：快手复制的是一个**架构模式**（语义 ID + 用户上下文 + 自回归生成 + 偏好对齐），不是一个模型。每个业务都按自己的约束改了分词（地理、关键词、广告、直播间）和奖励（距离、GMV、收入）。

---

## 13. 三条路线：快手、Meta、阿里

```mermaid
flowchart TB
    subgraph KS["快手：替换"]
        direction LR
        K1["生成器<br/>召回 + 粗排合一"] --> K2["奖励模型挑选"]
    end

    subgraph META["Meta：保留"]
        direction LR
        M1["召回"] --> M2["排序"]
        M0["中心基础模型 GEM<br/>+ 上游用户模型"] -.->|"知识迁移 / 表示"| M2
    end

    subgraph ALI["阿里：嵌入"]
        direction LR
        A0["LLM 意图层"] -.-> A1["召回<br/>+ 生成式一路"]
        A1 --> A2["精排<br/>生成式预训练注入"]
        A2 --> A3["生成式混排"]
    end
```

**怎么读**：三家对"大模型怎么进推荐"的回答不同，但最后都保留了一道判别式挑选。2026 年三条路线在向中间收敛：Meta 的召回大量来自生成式检索，阿里 TSGR 合并了召回与粗排，快手保留了奖励模型和长序列精排。

---

## 14. 技术演进路线

```mermaid
timeline
    title 快手推荐关键技术（2021–2026）
    2021 : Persia 百万亿参数训练 : POSO 冷启动
    2022 : D2Q 时长去混淆 : KuaiRec / KuaiRand 数据集
    2023 : TWIN 一致性检索 : PEPNet : RLUR 留存 RL
    2024 : QARM 语义 ID : KuaiFormer 召回 : TWIN V2 : MARM 缓存 : HoME
    2025 : OneRec V1 / 技术报告 / V2 : OneSug / OneLoc / OneSearch : GoalRank : OneRec-Think
    2026 : OneMall / GR4AD / TAGR : OneSearch-V2 : OneReason : Multi-Decoder + Kwai26 : RecoGEM
```

**怎么读**：2024 年是分水岭：语义 ID、长历史压缩、缓存都在这一年就绪，2025 年 OneRec 才能在一年内从论文走到多个业务全量。

---

## 15. 迁移到电信：生成候选 + 评估器挑选

```mermaid
flowchart LR
    U["用户事件序列<br/>xDR / 账单 / 客服<br/>按类型聚类压缩"]
    ENC["共享用户编码器"]

    subgraph HEADS["每个任务一个轻量头"]
        H1["流失"]
        H2["升档"]
        H3["宽带融合"]
        H4["换机"]
    end

    U --> ENC
    ENC --> H1
    ENC --> H2
    ENC --> H3
    ENC --> H4

    H1 --> GEN["候选生成<br/>方案 × 渠道 × 时机<br/>K = 10 ~ 20"]
    H2 --> GEN
    H3 --> GEN
    H4 --> GEN

    GEN --> EVAL["评估器<br/>学习式多目标融合<br/>（接受率 × 净收入 × 留存）"]
    EVAL --> RULE["合规剔除 + 任务配额<br/>+ 新品冷启动配额"]
    RULE --> ACT["触达"]
    ACT -->|"相对自身基线的<br/>百分位标签"| U
```

**怎么读**：电信不需要生成式召回，但需要快手 OneRec 周边的几件事：聚类压缩长历史（TWIN V2）、共享编码 + 任务头（Multi-Decoder）、学习式融合替代人工权重（P-Score）、"生成候选 + 评估器挑选"、合规约束进挑选层（格式 / 产业奖励）、冷启动配额，以及以用户自身基线定义标签（V2 百分位奖励）。见 [README 第 13 节](README.md#13-对电信用户行为预测的启示)。
