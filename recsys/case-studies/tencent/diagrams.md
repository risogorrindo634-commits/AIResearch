# 腾讯推荐系统图解（Mermaid）

> 最后更新：2026-12-08 · 属于 [腾讯推荐系统案例](README.md)。本文只画图，每张图下面用几句话说明怎么读；数字和来源见 [正文](README.md)、[技术发展全景](evolution.md)、[生成式推荐](generative-recommendation.md) 和 [sources.md](sources.md)。
>
> **注意**：腾讯没有公开完整的系统架构图。这里的图是根据其论文和财报**拼合重建**的示意图，组件之间的连接关系是按公开描述推断的，不代表腾讯内部的真实部署拓扑。视频号自然内容推荐没有公开结构，图中不画。

## 目录

1. [场景矩阵：腾讯的推荐与广告版图](#1-场景矩阵腾讯的推荐与广告版图)
2. [一次视频号广告请求](#2-一次视频号广告请求)
3. [广告级联与任务分工](#3-广告级联与任务分工)
4. [PLE 与 CGC](#4-ple-与-cgc)
5. [多嵌入、STEM 与 AME](#5-多嵌入stem-与-ame)
6. [嵌入维度坍缩的机理](#6-嵌入维度坍缩的机理)
7. [跨域长序列：从内容借行为](#7-跨域长序列从内容借行为)
8. [LFM4Ads：三塔与三种迁移](#8-lfm4ads三塔与三种迁移)
9. [Moira：按价值路由](#9-moira按价值路由)
10. [RankUp 与 SIREN](#10-rankup-与-siren)
11. [LEADRE：混元生成广告](#11-leadre混元生成广告)
12. [GPR：结构与训练阶段](#12-gpr结构与训练阶段)
13. [OneRanker：生成与排序合一](#13-oneranker生成与排序合一)
14. [PCG 的 TGR 家族](#14-pcg-的-tgr-家族)
15. [技术演进路线](#15-技术演进路线)
16. [映射到电信用户行为预测](#16-映射到电信用户行为预测)

---

## 1. 场景矩阵：腾讯的推荐与广告版图

```mermaid
flowchart LR
    subgraph WX["微信"]
        M["朋友圈"]
        CH["视频号"]
        OA["公众号"]
        AP["小程序 / 小游戏 / 小店"]
        SS["搜一搜"]
    end
    subgraph PCG["PCG 内容平台"]
        NEWS["腾讯新闻"]
        VID["腾讯视频"]
        QB["QQ 浏览器"]
        NOV["阅读 / 网文"]
    end
    subgraph EXT["外部流量"]
        UNI["联盟"]
        DSP["DSP"]
    end

    ADS["腾讯广告<br/>上万个广告位<br/>100+ 转化类型"] --> M & CH & OA & AP & SS & NEWS & VID & UNI & DSP
    CONT["内容推荐<br/>（视频号自然流量公开很少）"] --> CH & NEWS & VID & QB & NOV

    LFM[("LFM4Ads<br/>上游广告基础模型")] -.-> ADS
```

**怎么读**：腾讯不是一条信息流，而是一个矩阵。广告横跨微信、PCG 和外部流量，每个格子的数据量差几十到几百倍。这张图是理解后面所有"共享与分开"设计的前提。

---

## 2. 一次视频号广告请求

```mermaid
flowchart TD
    U["用户刷视频号"] --> CTX["请求上下文<br/>用户属性、设备、时间、<br/>最近的视频观看与互动"]
    CTX --> TOK["四类 token<br/>U 用户 · O 有机内容 · E 环境 · I 广告"]
    TOK --> GPR["GPR / OneRanker 单模型<br/>HSTU 式解码器"]
    TRIE[("定向规则前缀树<br/>剪掉不可投放广告")] -.-> GPR
    GPR --> SID["生成广告语义 ID 路径<br/>多 token 预测，多条兴趣线"]
    SID --> RANK["同一模型内的排序头<br/>CTR · CVR · eCPM"]
    RANK --> AUC["出价与拍卖"]
    AUC --> SHOW["展示广告<br/>（视频号广告加载率约 4%–5%）"]
    SHOW --> FB["反馈：曝光、点击、转化<br/>转化延迟回传"]
    FB --> TR["训练：MTP 预训练 → 价值感知微调 → HEPO 强化学习"]
    TR -.-> GPR
    LFM[("LFM4Ads 表示<br/>（与 GPR 的关系未公开）")] -.-> RANK
```

**怎么读**：实线是请求路径，虚线是离线或推断的连接。GPR 之前，这条路径是召回 → 粗排 → 精排三个模型；GPR 之后是一个模型。LFM4Ads 与 GPR 的关系论文没有说，用虚线表示。广告加载率来自 Q1 2026 电话会的第三方转录。

---

## 3. 广告级联与任务分工

```mermaid
flowchart LR
    C["百万级广告候选"] --> R["召回<br/>双塔、目标解耦 SASRec、<br/>LEADRE 生成式一路、<br/>LFM4Ads 模型级召回"]
    R --> PR["粗排"]
    PR --> RK["精排"]
    subgraph RK2["精排的任务"]
        CTR["pCTR<br/>单塔"]
        CVR["pCVR<br/>浅层转化，多塔 + 门控"]
        DCVR["pDCVR<br/>深层转化"]
        LTV["pLTV<br/>长期价值"]
    end
    RK --> CTR & CVR & DCVR & LTV
    CTR & CVR & DCVR & LTV --> ECPM["eCPM = 出价 × pCTR × pCVR ..."]
    ECPM --> A["拍卖"]
```

**怎么读**：这是 2025 年以前（以及视频号以外的场景）的结构。100 多种转化类型被分到约 30 个塔。每个场景每个任务都有自己的模型，这正是后面嵌入分离和基础模型要解决的问题。

---

## 4. PLE 与 CGC

```mermaid
flowchart BT
    X["输入特征嵌入<br/>（所有专家共享）"] --> SE1["共享专家"]
    X --> AE1["任务 A 专属专家"]
    X --> BE1["任务 B 专属专家"]

    SE1 & AE1 --> GA1["A 的门"]
    SE1 & BE1 --> GB1["B 的门"]
    SE1 & AE1 & BE1 --> GS1["共享门"]

    GA1 --> AE2["第 2 层 A 专属专家"]
    GB1 --> BE2["第 2 层 B 专属专家"]
    GS1 --> SE2["第 2 层共享专家"]

    SE2 & AE2 --> GA2["A 的门"]
    SE2 & BE2 --> GB2["B 的门"]
    GA2 --> TA["塔 A：VCR 完播比"]
    GB2 --> TB["塔 B：VTR 有效观看"]
```

**怎么读**：CGC 是单层：每个任务的门只混合共享专家和自己的专家。PLE 把 CGC 堆叠多层，共享门混合所有专家并向上传递，共享和专属逐层分开。注意最底层的**输入嵌入是共享的**，这是第 5、6 张图要解决的问题。

---

## 5. 多嵌入、STEM 与 AME

```mermaid
flowchart TB
    F["一个特征（如广告 ID）"]

    subgraph ME["多嵌入"]
        E1["嵌入表 1"] --> X1["GwPFM 专家"]
        E2["嵌入表 2"] --> X2["IPNN 专家"]
        E3["嵌入表 3"] --> X3["DCN 专家"]
    end

    subgraph ST["STEM"]
        ES["共享嵌入"] --> SX["共享专家"]
        EA["任务 A 专属嵌入"] --> AX["A 专家"]
        EB["任务 B 专属嵌入"] --> BX["B 专家"]
        SX & AX & BX -->|"全部前向"| TAA["塔 A"]
        BX -.->|"对 A 的梯度停止"| TAA
    end

    subgraph AM["AME"]
        S16["16 维表"] --> SMALL["数据少的转化类型"]
        S32["32 维表"] --> MID["中等"]
        S64["64 维表"] --> BIG["数据多的转化类型"]
    end

    F --> ME
    F --> ST
    F --> AM
```

**怎么读**：三种做法都是"在嵌入层分开"。多嵌入让不同交互专家看到不同的嵌入（朋友圈 pCTR +3.9%）；STEM 给每个任务一张专属表，只用自己的梯度更新；AME 按数据量给不同大小的表（转化 GMV 最高 +7.1%）。STEM-AL 在此基础上加入其他场景的辅助任务（小程序 +2.93%）。

---

## 6. 嵌入维度坍缩的机理

```mermaid
flowchart LR
    G["低基数字段<br/>如性别（2–3 个取值）<br/>只需要几维"] --> INT["显式特征交互<br/>内积 / FM / DCN"]
    H["高基数字段<br/>如广告 ID（百万级）<br/>本应用满 64–192 维"] --> INT
    INT --> COL["高基数字段的嵌入<br/>被压进低维子空间"]
    COL --> NO["扩维度 64→192<br/>没有收益"]
    COL --> FIX1["多嵌入：多套表 + 各自的交互专家"]
    COL --> FIX2["交互前加字段对投影矩阵"]
    COL --> DIAG["诊断：信息丰度<br/>= 奇异值之和 / 最大奇异值"]
```

**怎么读**：这张图解释了为什么"加维度"在推荐模型里常常无效。对电信尤其重要：运营商的表格特征大量是低基数字段（省份、档位、品牌、合约状态）。

---

## 7. 跨域长序列：从内容借行为

```mermaid
flowchart TB
    subgraph SRC["行为来源"]
        A1["广告点击、转化<br/>（很少）"]
        A2["所有广告位的行为"]
        C1["内容观看、点赞、关注、评论<br/>（很多）"]
    end
    SRC --> ALIGN["按 SPU / 商品类目对齐<br/>合成一条统一轨迹"]
    ALIGN --> LONG["几百 → 几万条<br/>几个月 → 几年"]
    LONG --> GSU["检索阶段<br/>分层硬检索（三级类目 → 二级 → 一级 → 行为/场景 → 时间）<br/>DARE 软检索<br/>SIREN：语义 ID 倒排索引（成本 −90%）"]
    GSU --> ESU["建模阶段<br/>TIN：相对位置 + 时间间隔<br/>堆叠 4 层 TIN"]
    ESU --> OUT["pCTR / pCVR<br/>视频号 GMV +4.22%"]
```

**怎么读**：广告行为太少，所以把内容行为并进来，用商品类目把两边对齐。检索阶段决定从几万条里挑哪些，建模阶段决定怎么用。

---

## 8. LFM4Ads：三塔与三种迁移

```mermaid
flowchart TB
    subgraph UP["上游：LFM4Ads（约 4 TB，每天数百亿样本，80% 内容 + 20% 广告）"]
        UT["用户塔"] --> UR["用户表示 UR"]
        IT["物品塔"] --> IR["物品表示 IR<br/>帮冷启动"]
        MT["交叉塔<br/>FM + CrossNet + DNN"]
        MT --> CB["内容分支"]
        MT --> AB["广告分支"] --> CR["交叉表示 CR<br/>按时间 EMA 聚合到用户级 / 物品级"]
    end

    subgraph DOWN["下游：10+ 次上线"]
        FL["特征级<br/>适配器 + 哈达玛门控<br/>部署最广"]
        ML["模块级<br/>同构交互模块<br/>GMV +1.88%"]
        MDL["模型级<br/>适配器余弦相似度做独立召回<br/>视频号 CTR +1.83%"]
    end

    UR & IR & CR --> FL
    UR & IR & CR --> ML
    UR & IR --> MDL
    DOWN --> RES["平台 GMV +2.45%<br/>朋友圈 +2.16% · 视频号 +1.18%"]
```

**怎么读**：上游用丰富的内容样本训练一个大模型，下游按任务价值选择迁移深度。交叉表示是样本级的，必须先聚合才能复用。

---

## 9. Moira：按价值路由

```mermaid
flowchart LR
    REQ["请求<br/>来自上万个广告位之一"] --> V{"广告位价值<br/>= 近 30 天收入 / 请求数"}
    V -->|"头部 20% 请求<br/>（贡献 80% 以上收入）"| FULL["全量分支 100M"]
    V -->|"其余 80% 请求"| LITE["轻量分支 35M"]
    EMB[("共享嵌入表")] --> FULL & LITE
    SC["场景嵌入前缀 + 场景门控<br/>（MoMixer）"] --> FULL & LITE
    FULL --> R1["高价值 GMV +2.64%"]
    LITE --> R2["低价值 GMV +0.64%"]
    R1 & R2 --> T["整体 GMV +1.96%<br/>参数 16.7 倍，资源 +11.7%"]
```

**怎么读**：统一扩容的成本和收益不对称。Moira 只给值钱的流量用大模型，两个分支共享嵌入以保留知识迁移。

---

## 10. RankUp 与 SIREN

```mermaid
flowchart TB
    subgraph RU["RankUp：让 token 化骨干保持高秩"]
        SF["稀疏特征"] --> PERM["随机置换后切 token<br/>（而非按语义分组）"]
        PERM --> MEMB["多嵌入"]
        MEMB --> BB["2 层骨干<br/>每场景 10M → 100M"]
        GT["全局 token"] --> BB
        PT["预训练用户 × 物品嵌入<br/>逐元素相乘"] --> BB
        TT["任务 token"] --> BB
        BB --> RO["视频号 GMV +3.41%<br/>公众号 +4.81%"]
    end
    subgraph SI["SIREN：多模态终身序列"]
        IDE["ID 嵌入"] --> FU["目标条件 Transformer"]
        SEM["前缀编码语义 ID（RQ-VAE）"] --> FU
        SIM["目标感知相似度分桶"] --> FU
        FU --> SO["朋友圈 +2.28% · 公众号 +3.87% · 视频号 +1.61%<br/>冷启动用户收益约 3.6 倍"]
    end
```

**怎么读**：RankUp 解决"骨干加深后有效秩下降"，SIREN 解决"终身序列太贵、冷启动用户没信号"。两者都继续使用多嵌入或语义 ID，说明腾讯的嵌入层设计延续到了 Transformer 时代。

---

## 11. LEADRE：混元生成广告

```mermaid
flowchart LR
    P["提示词<br/>任务 token + 用户画像 + 长期兴趣摘要<br/>+ 广告域行为 + 内容域行为"] --> LLM["混元 1B<br/>每天微调"]
    AD["广告文本"] --> EMB["语言模型嵌入"] --> RQ["RQ-VAE"] --> SIDS[("广告语义 ID<br/>前缀树")]
    SIDS -.->|"约束束搜索"| LLM
    LLM --> GEN["生成的广告列表"]
    DPO["eCPM 偏好对 DPO"] -.-> LLM
    GEN --> NL[("近线写入用户特征库<br/>按 ARPU 分 25 组分配 GPU")]
    NL --> REC["召回一路<br/>视频号 GMV +1.57%"]
    NL --> FEAT["作为排序特征<br/>视频号再 +1.43%"]
```

**怎么读**：LLM 不在实时链路上。它近线生成，结果当作召回和特征使用；高价值用户优先拿到 GPU。

---

## 12. GPR：结构与训练阶段

```mermaid
flowchart TB
    subgraph IN["输入"]
        U["U-Token 用户"]
        O["O-Token 有机内容"]
        E["E-Token 环境"]
        I["I-Token 广告（RQ-Kmeans+ 语义 ID）"]
    end
    IN --> HSD["HSD 异构序列解码器<br/>HSTU 式模块、前缀双向注意力、<br/>按 token 类型的归一化与 FFN、递归混合、LLM 思考文本"]
    HSD --> PTD["PTD 渐进 token 解码器<br/>思考 → 精炼（扩散式）→ 生成语义码"]
    PTD --> HTE["HTE 分层评估器<br/>CTR · CVR · eCPM → final_value"]

    subgraph TRAIN["训练阶段"]
        S1["① MTP 预训练<br/>4 个头，一年数据"] --> S2["② 价值感知微调 VAFT<br/>转化 > 点击 > 曝光，按 eCPM 加权"]
        S2 --> S3["③ HEPO 强化学习<br/>模拟器 + 分层过程奖励 + PPO"]
        S3 --> S4["④ 预期请求预演 ARR"]
    end
    TRAIN -.-> HSD
    HTE -.->|"critic"| S3
```

**怎么读**：GPR 的"一个模型"内部仍有三段：序列编码、语义码生成、价值评估。评估器同时是强化学习的 critic，相当于把精排做进了生成模型。

---

## 13. OneRanker：生成与排序合一

```mermaid
flowchart LR
    T["GPR 的 token 流"] --> S1["第 1 步：生成<br/>HSTU + MTP<br/>多条语义 ID 路径"]
    S1 --> S2["第 2 步：多任务 / 目标感知<br/>任务 token（兴趣、价值）<br/>32 个伪物品 token<br/>先交叉注意力、再自注意力"]
    S2 --> S3["第 3 步：排序<br/>单层 R-Decoder + MLP<br/>BPR 损失，eCPM 标签"]
    S1 -.->|"K/V"| S3
    S2 -.->|"K/V"| S3
    S3 -.->|"分布一致性损失"| S1
    S3 --> OUT["20% 流量 GMV +0.78%<br/>之后 100%"]
```

**怎么读**：输入端，排序器直接读生成器的内部表示；输出端，排序器的分数分布反过来训练生成器。两个方向都打通，才算"合一"。

---

## 14. PCG 的 TGR 家族

```mermaid
flowchart TB
    TGR["TGR 框架（PCG：新闻、视频、网文）"] --> GR["TGR-GenRank"]
    TGR --> GC["TGR-GenRec"]
    TGR --> RS["TGR-Reason"]
    TGR --> EV["TGR-EvoDAG"]

    GR --> CC["CCFormer<br/>保留级联、保留多任务分数<br/>训练比 HSTU 快 2.21 倍<br/>视频 CTR +3.57%"]
    GC --> BA["BARGE 单物品<br/>CTR +0.60%"]
    GC --> HI["HiGR 整屏<br/>PCRQ-VAE + 分层解码 + ORPO<br/>观看时长 +1.22%"]
    RS --> RR["离线 LLM 推理<br/>推理增强语义 ID<br/>新用户转化 +13.09%"]
    EV --> AG["多智能体代码进化<br/>线上 CTR +0.40%"]
```

**怎么读**：PCG 比广告线保守：主力是保留级联的 CCFormer，整屏生成在 5% 流量，LLM 推理放在离线。

---

## 15. 技术演进路线

```mermaid
flowchart LR
    G1["2012–2016<br/>社交广告<br/>LR / FM、参数服务器"] --> G2["2017–2019<br/>GwPFM、RALM Lookalike"]
    G2 --> G3["2020–2022<br/>PLE：结构层分离"]
    G3 --> G4["2023–2024<br/>多嵌入、STEM、AME：嵌入层分离<br/>TIN、跨域长序列"]
    G4 --> G5["2024–2025<br/>LFM4Ads：上游统一<br/>LEADRE：混元召回"]
    G5 --> G6["2025–2026<br/>GPR、OneRanker：单模型<br/>RankUp、Moira：按价值扩容<br/>TGR：PCG 生成式"]
```

**怎么读**：主线是"共享与分开"的位置不断变化：先在结构层分，再在嵌入层分，然后在上游合，最后在单个高价值场景里把整条级联合起来，同时按价值分配容量。

---

## 16. 映射到电信用户行为预测

```mermaid
flowchart LR
    subgraph TX["腾讯"]
        T1["上万个广告位"]
        T2["100+ 转化类型"]
        T3["内容行为多、广告行为少"]
        T4["小场景样本少 20–数百倍"]
        T5["头部 20% 请求贡献 80% 收入"]
        T6["转化延迟回传"]
    end
    subgraph TEL["运营商"]
        E1["31 省 × 十几个渠道"]
        E2["流失、携转、升档、续约、融合"]
        E3["使用行为多、营销响应少"]
        E4["小省、外呼渠道样本少"]
        E5["高 ARPU / 政企用户价值高"]
        E6["营销响应几天、流失 1–3 个月"]
    end
    T1 -->|"场景前缀 + 省份专属嵌入（AME）"| E1
    T2 -->|"STEM：任务专属嵌入"| E2
    T3 -->|"使用行为并入营销序列"| E3
    T4 -->|"STEM-AL：大省作辅助任务"| E4
    T5 -->|"Moira：按价值分配模型容量"| E5
    T6 -->|"自适应等待窗口"| E6
```

**怎么读**：左右两边结构几乎一一对应。具体建议和最小实验见 [正文第 15 节](README.md#15-对电信用户行为预测的启示)。
