# User Behavior Sequence Modeling: Industrial Lineage, Long/Lifelong Sequences, Universal User Representations, and Transfer to Telecom Behavior Prediction

Scope note: primary sources were arXiv abstract/HTML pages, ar5iv renders, the authors' PDFs, and company tech blogs. arxiv.org rate-limited parallel fetches, so some numbers come from ar5iv renders of the same papers, which hold the same text. Anything I could not confirm from a primary source is marked **[UNVERIFIED]**. Where I give a percentage that I computed from table values, I say so.

Telecom context used in the "Transfer" notes: few "items" (plans, VAS products, top-up denominations); heterogeneous, high-frequency events (CDR calls/SMS, data sessions, app usage, top-ups, billing, complaints, care contacts); many tabular features; batch daily/weekly scoring rather than millisecond serving; labels such as churn, plan up/downgrade, VAS subscription, top-up and complaint.

---

## Q1. Lineage and core ideas (DIN → DIEN → DSIN → BST → MIMN → SIM → ETA → SDIM → TWIN → TWIN V2 → 2024–2026 long-sequence work), with numbers and evidence on length scaling

### Takeaway
The industrial lineage moved through four stages: (a) target attention over about 50–200 recent behaviors (DIN, DIEN, DSIN, BST); (b) memory or offline-precomputed user state for about 1,000 behaviors (MIMN); (c) two-stage "search then attend" over 10^4–10^6 lifelong behaviors (SIM, ETA, SDIM, TWIN, TWIN V2, Tencent); and (d) since 2025, end-to-end transformer/HSTU-style models over 2k–100k tokens with explicit power-law scaling claims (HSTU, LONGER, LLaTTE, ULTRA-HSTU, SequenceO1). Each extension of length produced online gains of roughly 1–8% on CTR/engagement/GMV. Gains follow a log-like or power-law curve in length and compute, and they come mostly from heavy users.

### Cited Findings

**Stage (a): target attention on short sequences**
- **DIN** (Deep Interest Network, Alibaba; KDD 2018; arXiv [1706.06978](https://arxiv.org/abs/1706.06978)). Idea: a local activation unit (attention conditioned on the candidate ad) pools the user's history, replacing a fixed-length sum-pooled vector. Trained on an Alibaba production dataset with >2 billion samples. Deployment results: **CTR +10.0%, RPM +3.8%** in online A/B in Alibaba display ads. — [alphaXiv abs page of 1706.06978](https://alphaxiv.org/abs/1706.06978)
- **DIEN** (Deep Interest Evolution Network, Alibaba; AAAI 2019; arXiv [1809.03672](https://arxiv.org/abs/1809.03672)). Idea: a GRU interest extractor with an auxiliary next-behavior loss, plus AUGRU (attention-gated GRU) to model how interest evolves relative to the target. Abstract: **"20.7% improvement on CTR"** in Taobao display advertising. — [alphaXiv abs 1809.03672](https://alphaxiv.org/abs/1809.03672). Venue (AAAI 2019) comes from the AAAI OJS listing in search results; the OJS page itself was bot-blocked. — [AAAI OJS](https://ojs.aaai.org/index.php/AAAI/article/view/4545)
- **DSIN** (Deep Session Interest Network, Alibaba; IJCAI 2019; arXiv [1905.06482](https://arxiv.org/abs/1905.06482)). Splits the sequence into **sessions at gaps >30 min**. Within each session it uses self-attention with bias encoding (session, position and unit). A Bi-LSTM then models how session interests evolve, followed by target-activated attention. Logs keep each user's recent **200** behaviors. Data: an advertising dataset (~26M records, 1M users, 8 days) and a recommender dataset (~6B logs, 100M users). — [ar5iv 1905.06482](https://ar5iv.arxiv.org/html/1905.06482); [IJCAI proceedings](https://www.ijcai.org/proceedings/2019/319). Offline AUC deltas vs DIN/DIEN were not in the text I retrieved **[UNVERIFIED numbers]**.
- **BST** (Behavior Sequence Transformer, Alibaba; DLP-KDD workshop at KDD 2019; arXiv [1905.06874](https://arxiv.org/abs/1905.06874)). One transformer layer over the last **20** clicked items plus the target. "Position" is defined as a **time difference**, pos(v_i) = t(v_t) − t(v_i), which is an early form of time-aware encoding. Offline AUC: WDL 0.7734, WDL(+Seq) 0.7846, DIN 0.7866, **BST b=1 0.7894**, b=2 0.7885, b=3 0.7823 (deeper was worse). Online CTR vs WDL: WDL(+Seq) +3.03%, DIN +4.55%, **BST +7.57%**. Average latency: 13 ms (WDL) vs 20 ms (BST). — [ar5iv 1905.06874](https://ar5iv.labs.arxiv.org/html/1905.06874)

**Stage (b): memory / precomputed user state**
- **MIMN** (Practice on Long Sequential User Behavior Modeling for CTR Prediction, Alibaba; KDD 2019; arXiv [1905.09248](https://arxiv.org/abs/1905.09248)). Co-designs the system and the algorithm. A **User Interest Center (UIC)** server updates the user's memory-network state incrementally on each behavior event, not at request time. The memory network uses NTM-style memory plus memory induction. Sequences are truncated to **1,000** behaviors over 60 days; earlier production models handled 50–150. Length evidence: a basic Embedding&MLP model with length **1,000 gains +0.6% AUC over length 100**, and the authors call +0.3% AUC significant for their business. UIC cut DIEN latency at length 1,000 from **200 ms to 19 ms** at 500 QPS, and storage from **6 TB to 2.7 TB**. Storage grows linearly with length, about 1 TB per 150 behaviors. — [ar5iv 1905.09248](https://ar5iv.labs.arxiv.org/html/1905.09248). The SIM abstract says MIMN handles up to 1,000 and loses precision at 10× longer. — [arXiv 2006.05639](https://arxiv.org/abs/2006.05639). MIMN's own online CTR/RPM gains were in the untruncated tail of the page I could not read **[UNVERIFIED]**.

**Stage (c): two-stage retrieval over lifelong sequences**
- **SIM** (Search-based Interest Model, Alibaba; CIKM 2020; arXiv [2006.05639](https://arxiv.org/abs/2006.05639)). A General Search Unit (GSU) does a hard search by category or a soft search by embedding inner product to pick relevant behaviors from the lifelong sequence. An Exact Search Unit (ESU) then applies target attention to them. Handles up to **54,000** behaviors, "54x" the previous state of the art. Online in Alibaba display ads since 2019: **CTR +7.1%, RPM +4.4%**. — [arXiv abs 2006.05639](https://arxiv.org/abs/2006.05639)
- **ETA** (Efficient Long Sequential User Data Modeling for CTR Prediction / "End-to-end Target Attention", arXiv [2209.12212](https://arxiv.org/abs/2209.12212); authors Qiwei Chen et al. Affiliation (Alibaba) and venue were not on the abs page I read **[affiliation/venue UNVERIFIED]**). Replaces the separate GSU with SimHash/LSH so retrieval is end-to-end with the main model. Abstract: **CTR +1.8% and GMV +3.1%** over state-of-the-art two-stage methods; the system serves hundreds of millions of users and billions of items. — [arXiv abs 2209.12212](https://arxiv.org/abs/2209.12212)
- **SDIM** (Sampling Is All You Need on Modeling Long-Term User Behaviors for CTR Prediction, arXiv [2205.10249](https://arxiv.org/abs/2205.10249); authors Yue Cao et al.). Hashes the candidate and the history with multiple random SimHash functions and gathers same-bucket behaviors. This approximates target attention without a separate retrieval stage. The abstract gives no numbers ("sizable times faster"). — [arXiv abs 2205.10249v2](https://arxiv.org/abs/2205.10249v2). Affiliation (Meituan), venue (CIKM 2022) and online gains are from memory and secondary listings **[UNVERIFIED]**.
- **TWIN** (TWo-stage Interest Network, Kuaishou; KDD 2023; arXiv [2302.02352](https://arxiv.org/abs/2302.02352)). Identifies **GSU–ESU inconsistency** as the main weakness of SIM-style two-stage models: on a demo dataset, only **40 of GSU's top-100 matched the oracle's top-100**. Fixes it with Consistency-Preserved GSU (CP-GSU), which uses the same target-attention scoring as ESU. To make that cheap, it splits behavior features into **inherent item features**, whose projections are cached, and **user–item cross features** (timestamp, play time, page position), each compressed into a scalar attention bias. Effect: attention extended from ~10^2 behaviors to **10^4–10^5**; GSU keeps the top **100** for ESU; **99.3% reduction** in the compute bottleneck; serves **346M DAU**. — [arXiv abs](https://arxiv.org/abs/2302.02352); [ar5iv 2302.02352](https://ar5iv.labs.arxiv.org/html/2302.02352). Per-scenario online watch-time gains were not in the retrieved text **[UNVERIFIED]**.
- **TWIN V2** (Kuaishou; CIKM 2024; arXiv [2407.16357](https://arxiv.org/abs/2407.16357)). Life-cycle sequences reach **~10^6** behaviors, while TWIN's GSU took only the most recent 10,000 (about 3–4 months). Uses divide and conquer: offline, it splits items into **M=5 groups by play-completion ratio**, then runs hierarchical k-means (|V|^0.3 clusters per step, stopping below γ=20 items). Each cluster becomes a "virtual item" (numeric features averaged; categorical features taken from the item nearest the centroid). This compresses length about **10×** (T̂ ≈ T/10). Online, GSU retrieves the **top 100 clusters**, and ESU applies cluster-aware target attention. Highly active users (~12% of users) account for ~60% of usage duration. Serves ~400M DAU. — [ar5iv 2407.16357](https://ar5iv.labs.arxiv.org/html/2407.16357); [arXiv abs](https://arxiv.org/abs/2407.16357). Exact offline GAUC and online watch-time deltas were not retrieved **[UNVERIFIED]**.
- **Tencent Advertising** (Practice on Long Behavior Sequence Modeling in Tencent Advertising; arXiv [2510.21714](https://arxiv.org/abs/2510.21714); Tencent; venue not stated). Unified commercial trajectories of **tens of thousands** of behaviors, extended from months to years, merging ad scenarios, action types and content domains because ad behavior is sparse. Components: hierarchical hard search (category levels, then action type and scenario, then recency); DARE (separate embeddings for attention and representation); stratified sampling for matching; DSI-TIN (side features split across TINs); target-decoupled temporal encoding; Stacked TIN. Overall online **GMV +4.22% (WeChat Channels) and +1.96% (WeChat Moments)**. Components: hierarchical hard search vs SIM-style category search +1.73%; DARE +1.47% pCTR; target-decoupled temporal encoding +0.79% pCVR; 4-layer STIN +1.01% pCTR. On Amazon data, stacking depth gave AUC 0.8736 → 0.8767 (2 layers) → 0.8778 (3 layers), and 4 layers overfit. Lessons: "temporal decay is stronger over time intervals than over relative positions"; returns diminish beyond ~3 attention layers; systems work delivered 3–5× training/inference speedups. — [arXiv html 2510.21714](https://arxiv.org/html/2510.21714v1)

**Stage (d): end-to-end long-sequence transformers and scaling laws (2024–2026)**
- **HSTU / Generative Recommenders** (Actions Speak Louder than Words, Meta; ICML 2024; arXiv [2402.17152](https://arxiv.org/abs/2402.17152)). **1.5 trillion** parameters (mostly embeddings). Pointwise (non-softmax) attention with relative attention bias over **position and time**. Speed is **5.3×–15.2×** that of FlashAttention2 Transformers at length **8,192**. Offline NDCG up to **+65.8%** on public and synthetic data. Online A/B **+12.4%**. Quality follows a power law in training compute across 3 orders of magnitude, whereas DLRMs saturate. — [ar5iv 2402.17152](https://ar5iv.labs.arxiv.org/html/2402.17152); [PMLR](https://proceedings.mlr.press/v235/zhai24a.html)
- **LONGER** (Scaling Up Long Sequence Modeling in Industrial Recommenders, ByteDance; RecSys 2025; arXiv [2505.04421](https://arxiv.org/abs/2505.04421)). End-to-end up to **10,000**-length sequences. Uses global tokens (target, CLS, UID) to counter the attention sink, token merge (K=8 → ~250 tokens) with InnerTrans, and hybrid attention: one cross-attention layer whose queries are global tokens plus the recent k behaviors, then self-attention layers. A KV cache over the user sequence cuts the throughput hit from −40% to −6.8%. Offline AUC vs base 0.83968: **LONGER +1.57%** (0.85290); Transformer +1.36%; HSTU +1.22%; DIN +1.21%; DIN (recent 50) +0.87%; TWIN +0.60%; SumPooling +0.28%. **Scaling**: AUC rises with sequence length following a power law; sampling **40%** of the sequence keeps **>95%** of the gain at ~50% of the FLOPs. Hidden width follows a power law with R²=0.987, and FLOPs one with R²=0.967. Online Douyin Ads ADSS: +1.063% (live), **+2.097% (short video)**, +1.816% (mall). Douyin e-commerce: **Order/U +7.92%, GMV/U +6.54%** (live), +4.61% / +5.28% (short video). Deployed in >10 ByteDance scenarios. — [arXiv html 2505.04421](https://arxiv.org/html/2505.04421)
- **SequenceO1** (End-to-End Ultra-Long (100K) Sequence Modeling in Recommendation with Low-Rank Caching, ByteDance; arXiv [2609.08443](https://arxiv.org/abs/2609.08443), Sep 2026; venue unclear). Up to **100K** interactions. Sketch Attention compresses the history with 1K learnable prototypes into a target-agnostic sketch, and stacked target-to-history cross attention runs over the recent **10K** suffix plus the sketch. Uses low-rank caching of user representations. Offline: SA +1.07% Finish-AUC over the STCA(512) base. The sketch keeps ~83% of the estimated gain from directly scaling STCA (+1.29%, which is estimated, not measured at 100K). Online, replacing lifelong TWIN V2: **Douyin Finish +2.33%, Douyin Lite +3.49%**. FLOP reductions are modeled, not measured: 49.9× (training) and 63.9× (serving). — [alphaXiv 2609.08443](https://www.alphaxiv.org/abs/2609.08443). I read an alphaXiv render, not arXiv directly **[partially verified]**.
- **LLaTTE** (Scaling Laws for Multi-Stage Sequence Modeling in Large-Scale Ads Recommendation, Meta AI; arXiv [2601.20083](https://arxiv.org/abs/2601.20083), Jan 2026). Production histories hold **500–5,000** actions. Scaling sweeps use T ∈ {200…1600}, extending to 5,000. The online ranker uses a ~400-event horizon per source. Findings: log-linear scaling with compute, with **sequence length having the steepest slope per unit compute**. **Semantic content features are a prerequisite for scaling**: without them, going from 1 to 4 layers changed NE by only +0.06% to −0.01%, while with LLaMA content embeddings 4 layers reach −0.118% NE. Width must reach ~d=256 before depth helps. The upstream model uses >45× the online sequence FLOPs, and ~50% of upstream gains transfer downstream. Production: **−0.25% NE** and a **+4.3% conversion** uplift on FB Feed/Reels. — [arXiv html 2601.20083](https://arxiv.org/html/2601.20083v1); [Meta Engineering blog, Aug 2026](https://engineering.fb.com/2026/08/05/ml-applications/from-user-sequences-to-scaling-laws-a-multi-stage-architecture-for-metas-ads-ranking/) (blog not fetched).
- **ULTRA-HSTU** (Bending the Scaling Law Curve in Large-Scale Recommendation Systems; arXiv [2602.16986](https://arxiv.org/abs/2602.16986), Feb 2026). The abstract claims **>5× faster training scaling and 21× faster inference scaling** vs conventional models, and **4%–8% consumption/engagement** improvements in production serving "billions of users daily". The abs page lists no affiliation; Meta is inferred from the HSTU lineage **[affiliation UNVERIFIED]**. — [arXiv abs 2602.16986](https://arxiv.org/abs/2602.16986)
- **Yandex** (Long-History User Transformers for Real-Time Ad Ranking; arXiv [2607.14331](https://arxiv.org/abs/2607.14331)). An offline encoder over **8,192** events plus a runtime encoder over 100–200 recent events. A full 8k transformer (an upper bound, not deployable) gives **+16.2% ΔNLL**; the split design with 100 runtime events gives +11.7% (~72% of the ceiling). Online Search Ads: **clicks +2.87%, revenue +2.26%**. — [arXiv pdf 2607.14331](https://arxiv.org/pdf/2607.14331)
- Other 2025–2026 lifelong-sequence papers I found but did not read: VQL (vector-quantization attention for ultra-long behavior, [2508.17125](https://arxiv.org/abs/2508.17125)); Deep Multiple Quantization Network ([2508.20865](https://arxiv.org/abs/2508.20865)); Meituan Waimai context-based fast strategy for long sequences ([2403.12566](https://arxiv.org/abs/2403.12566)); Versioned Late Materialization for ultra-long sequence training ([2604.24806](https://arxiv.org/abs/2604.24806)). — search results only **[contents UNVERIFIED]**

### Inferences
- **Length scaling is real but log-like and concentrated in heavy users.** The evidence: MIMN's 100 → 1,000 gave +0.6% AUC; LONGER's power-law curve, where 40% of tokens keep 95% of the gain; LLaTTE's finding that length has the steepest slope per unit compute but needs semantic features; SequenceO1 recovers ~83% of the gain with compression. Most of the benefit comes in the first 10^3–10^4 events, and compression (clustering, merging, sketches, sampling) keeps most of it.
- **The two-stage → end-to-end shift is driven by serving latency.** Telecom batch scoring removes the main reason for GSU/ESU retrieval. At daily or weekly cadence, an operator can run full attention or a compressed end-to-end encoder over the whole history, as in the Yandex and LLaTTE offline upstream encoders.
- **Telecom transfer, by method:**
  - **DIN/target attention** is weak in telecom because there are few candidate "items". Attention conditioned on the target task instead (e.g., a churn query token, or a "plan X" query for upgrade propensity) transfers well.
  - **DSIN's session splitting** maps naturally to telecom: data sessions, calling bursts, and app sessions bounded by gaps.
  - **BST's time-delta position** fits irregular CDR timing directly.
  - **MIMN's UIC** (incrementally updated user state) is the closest analogue to a streaming feature store for an operator. It would help if near-real-time churn or complaint triggers are needed.
  - **SIM/TWIN-style retrieval** is mostly unnecessary. One exception: retrieving past events relevant to the target, e.g., all prior complaint or billing-dispute events when predicting a complaint, is a cheap hard search, the analogue of SIM's hard search by category.
  - **TWIN V2's clustering into "virtual items"** is a good template for compressing millions of CDR rows into per-pattern aggregates (e.g., clusters of call/data behaviors).
  - **LONGER's token merge and the global/CLS token** are directly usable.

### Gaps
- I could not retrieve exact online numbers for MIMN, TWIN or TWIN V2, offline numbers for DSIN, or SDIM's numbers and affiliation from primary text.
- No paper gives a clean gain-vs-length curve for non-content, low-cardinality event streams like telecom CDRs. All curves are from content/ads feeds with millions of items.
- I did not verify other 2025–2026 lifelong-sequence work from Kuaishou (e.g., OneRec, MARM) or Meituan (MTGR); it was not fetched.

---

## Q2. Universal / pre-trained user representation models: objectives and downstream evidence

### Takeaway
Three patterns dominate:
1. An **upstream user encoder** trained on a **future-window or next-event objective** produces embeddings that many downstream models consume (PinnerFormer, Meta SUM, LLaTTE upstream, Netflix FM, Alibaba LUM, Yandex).
2. **Contrastive self-supervision** on event sequences, used in fintech and payments (CoLES/Sber, Ant).
3. **Causal-LM "transaction foundation models"** fused with tabular models (Nubank nuFormer).

Downstream evidence is consistently positive: roughly +0.04% to +0.35% NE across many ads tasks, +1–10% online engagement/CTR, and +1.25% AUC with **−4.4% churn** in a bank. Batch (daily) embeddings keep most of the real-time gain. The fintech results are the closest analogues to telecom.

### Cited Findings
- **PinnerFormer** (Pinterest; KDD 2022; arXiv [2205.04507](https://arxiv.org/abs/2205.04507)).
  - **Dense all-action loss**: predicts *all* positive engagements in a **28-day future window**, not just the next action. Training on 28 days beat training on 14 days even when evaluated on a 14-day window.
  - Max sequence **256** actions. Recall rose until length ~32, then returns diminished.
  - **256-d** embedding; gains flattened beyond 128-d.
  - **Daily vs realtime** (Recall@10): once per window 0.229, daily 0.243, realtime 0.264. Going from realtime to inference-once drops recall by 8.3% under the all-action objective vs **13.9% under next-action (SASRec)** training, so future-window training makes embeddings more robust to staleness. The team chose daily batch.
  - Mixed negatives with sample-probability correction were best; random negatives alone collapsed the model.
  - Online: Homefeed **repins +7.5%, time spent +1%, DAU +0.4%**. As an ads feature: CTR +7.1% (Related Pins), +7.3% (Search), **+10.0% (Homefeed)**.
  - Timestamp features and PinSage content embeddings contributed most.
  - — [Stanford PDF](https://ai.stanford.edu/~jure/pubs/pinnerformer-kdd22.pdf)
- **TransAct V2** (Pinterest; arXiv [2506.02267](https://arxiv.org/abs/2506.02267), 2025). Lifelong sequence **~10^4** (capped at the 90th percentile of two years of history) plus a real-time sequence of ~10^2 (tuned length 192). Nearest-neighbor selection uses the candidate's PinSage embedding. Adds an auxiliary **Next Action Loss** (sampled softmax, weight 0.01, impression negatives). Offline HIT@3 repin: TransAct v1 +7.74% → **V2 +13.31%**. Online vs v1: **repins +6.35%, hides −12.80%, time spent +1.41%**. Serving: a fused single-kernel transformer is 6.6× faster than PyTorch, and p99 latency improved 250×. — [arXiv html 2506.02267](https://arxiv.org/html/2506.02267v1). TransAct v1 (KDD 2023, [2306.00248](https://arxiv.org/abs/2306.00248)) combined a realtime transformer with batch PinnerFormer embeddings; I did not fetch its own numbers **[UNVERIFIED]**.
- **Meta SUM** (Scaling User Modeling: Large-scale Online User Representations for Ads Personalization in Meta; WWW 2024 Companion; arXiv [2311.09544](https://arxiv.org/abs/2311.09544)). An upstream DLRM-style user tower (~600 sparse + ~1,000 dense user features, 160 GB) emits **2 embeddings of 96-d** that **hundreds of downstream ads models** consume. NE gains of 0.04%–0.35% across 12 downstream tasks; online **+2.67%** total ads metric; avoided a 15.3% serving-capacity increase. **Staleness** (NE diff vs no SUM): frozen 1 month −0.034%; **offline batch, 1-day staleness −0.094%**; online async −0.126%; real-time −0.141%. Batch keeps about 2/3 of the real-time gain and async about 90%. Retraining causes embedding drift (cosine similarity 0.87 between snapshots). Averaging the last 2 cached embeddings with the current one raises it to 0.97, and eval NE goes from −0.014% to −0.127%. — [ar5iv 2311.09544](https://ar5iv.labs.arxiv.org/html/2311.09544)
- **Meta LLaTTE** (see Q1). Upstream async encoder triggered by high-value events, with a fixed **2048-d** bottleneck; ~50% transfer ratio from upstream to downstream gains. — [arXiv html 2601.20083](https://arxiv.org/html/2601.20083v1)
- **Netflix Foundation Model** (Netflix Tech Blog, Mar 2025). Interactions are merged into tokens in a BPE-like way. Each token combines action attributes (time, duration, device) with item metadata. Uses absolute + relative time and separates request-time from post-action features. **Autoregressive next-token prediction + multi-token prediction (next n)** + auxiliary targets (e.g., genre), with interactions **weighted by importance** (a trailer view counts less than a full movie). Sparse attention gives a context of several hundred events, with sliding-window sampling during training. Embeddings are computed in batch and stored. An orthogonal low-rank transform keeps the embedding space stable across retrains. Scaling laws hold for data and model size; no absolute A/B numbers are published. — [Netflix Tech Blog](https://netflixtechblog.medium.com/foundation-model-for-personalized-recommendation-1a0bd8e02d39), via [ZenML summary](https://www.zenml.io/llmops-database/foundation-model-for-personalized-recommendation-at-scale.md) (the original Medium post was not fetched directly **[secondary]**)
- **Alibaba LUM** (Unlocking Scaling Law in Industrial Recommendation Systems with a Three-step Paradigm based Large User Model; WSDM 2026; arXiv [2502.08309](https://arxiv.org/abs/2502.08309); Taobao sponsored search). Three steps: (1) generative pretraining via **"next-condition-item prediction"**, where each item is paired with a condition token (scenario, query) and trained with InfoNCE over in-batch negatives; (2) querying with conditions; (3) feeding outputs to DLRMs as features. Scales to **7B** parameters; industrial sequence length **4,096**; group querying gives a 78% inference speedup; "statistically significant" online gains, with exact CTR/RPM numbers not in the retrieved text **[UNVERIFIED]**. — [arXiv html 2502.08309v2](https://arxiv.org/html/2502.08309v2)
- **Nubank nuFormer** (Your Spending Needs Attention: Modeling Financial Habits with Transformers; arXiv [2507.23267](https://arxiv.org/abs/2507.23267), 2025). The closest analogue to telecom: heterogeneous transactions plus many tabular features.
  - **Tokenization**: amount sign (2 tokens) + amount bucket (21) + month/day/weekday tokens + BPE text of the description, about 14 tokens per transaction.
  - Causal GPT-style pretraining with NoPE; **24M and 330M** parameter models; context up to 2,048 tokens.
  - **Joint fusion** with **291 tabular features** via DCNv2+PLR numeric embeddings, fine-tuned with LoRA.
  - Task: product activation, with 6-month delayed labels and 203M training rows. Relative AUC vs LightGBM: late fusion +0.97%, **joint fusion +1.25%**. Tabular-only DNNs were ≈ LightGBM (−0.44% to +0.08%).
  - Larger models used longer context better. Adding a noisy data source **hurt** because it consumed context.
  - Production: **churn reduced 4.4%**.
  - — [arXiv html 2507.23267](https://arxiv.org/html/2507.23267v1); [Nubank engineering blog](https://building.nubank.com/how-nubank-uses-transformers-to-model-financial-habits-at-scale/)
- **CoLES** (Contrastive Learning for Event Sequences with Self-Supervision; Sber AI Lab; SIGMOD 2022; arXiv [2002.08232](https://arxiv.org/abs/2002.08232)). Positives are random sub-sequence slices of the same user; other users are negatives; the encoder is a GRU. Datasets include churn (1M card transactions, 10K clients), age (44M transactions), retail (45.8M purchases) and scoring (443M transactions, 1.47M persons). As LightGBM inputs, the embeddings perform "on par and sometimes even better than manually engineered features". CoLES beats NSP, SOP, RTD and CPC on 4 of 5 datasets. Commercial gains are "hundreds of millions of dollars yearly". The handcrafted churn baseline AUROC is 0.825. — [ar5iv 2002.08232](https://ar5iv.arxiv.org/html/2002.08232). A follow-up combines contrastive and generative objectives ([2408.09995](https://arxiv.org/abs/2408.09995); not read).
- **Ant Group "Densing Law"** (Towards a Densing Law for User Representation Learning at Billion-Scale Capacity; Ant Group + Zhejiang U.; arXiv [2608.23392](https://arxiv.org/abs/2608.23392), Aug 2026). Contrastive pretraining on Alipay behavior. **Raw-data gains flatten beyond ~60 days of history and ~0.03B users**, and going from **0.2B to 0.4B parameters gave almost no downstream gain**. The authors partly attribute this to repetitive user habits. Tokenized (semantic-ID) inputs pull ahead at long histories: PayBill AUC at 270 days was 73.96 raw vs 74.78 tokenized. — [alphaXiv 2608.23392](https://alphaxiv.org/abs/2608.23392v1) **[read via alphaXiv render]**
- **Earlier general-purpose representations**: Scaling Law for Recommendation Models: Towards General-purpose User Representations (NAVER CLUE; arXiv [2111.11294](https://arxiv.org/abs/2111.11294)). Found in search, not read **[UNVERIFIED content]**.

### Inferences
- **Recommended objective for telecom: future-window multi-label prediction.** Predict which event types or products occur in the next N days (top-up, VAS subscribe, complaint, plan change, roaming...), as in PinnerFormer's dense all-action loss. Combine it with contrastive slicing (CoLES) for label-free pretraining. Pure next-event prediction on high-frequency CDRs would be dominated by trivial "next call" tokens. Netflix-style importance weighting and BPE-like merging of repetitive events address this.
- **Batch scoring is well supported.** Meta SUM (batch keeps ~2/3 of real-time gain), PinnerFormer (daily is fine with future-window training) and Yandex (5-day lag costs only 0.38 pp, model age matters ~10× more) together justify daily or weekly batch embeddings for telecom. **Retraining cadence and embedding-space stability across retrains** (SUM's averaging, Netflix's orthogonal transform) matter more than freshness.
- **Fusion with tabular features is mandatory.** nuFormer shows sequence embeddings *add* to a strong 291-feature GBDT (+1.25% AUC), not replace it. CoLES shows embeddings fed into LightGBM match handcrafted features. A practical telecom path is a sequence embedding fed into the existing GBDT/DCN, or joint fusion.
- **Expect early saturation.** Ant's densing law (gains flatten at ~60 days and ~0.2B parameters) is probably more predictive for telecom than Meta/ByteDance trillion-parameter results. Telecom behavior is repetitive and low-cardinality like payments, so small encoders of 10M–300M parameters are likely enough.

### Gaps
- I did not find primary sources on **Tencent or Alipay "one model for all" general user models** beyond the Ant densing-law paper and Tencent's ads practice paper.
- Exact LUM online numbers were not retrieved.
- I did not fetch the original Netflix Medium post; details come via a secondary summary.

---

## Q3. Time handling: time-interval attention, temporal encodings, continuous-time models, Mamba/SSM and linear attention

### Takeaway
Explicit time-gap information helps consistently but modestly: about +2–3.5% relative NDCG on academic datasets, and +0.8% pCVR online at Tencent. Industrial teams report that **time intervals matter more than positions**. Mamba/SSMs mainly buy **efficiency** (~60–80% less memory and time) at roughly equal accuracy. They do not deliver accuracy breakthroughs, and SASRec stays competitive at 2k length.

### Cited Findings
- **TiSASRec** (Time Interval Aware Self-Attention for Sequential Recommendation; WSDM 2020; UCSD).
  - Intervals are divided by each user's minimum nonzero gap (**personalized scaling**), then clipped at k (256–2048 depending on dataset).
  - Separate relative-interval embeddings for keys and values, plus absolute position embeddings.
  - NDCG@10 gains over SASRec: MovieLens +3.3%, CDs +3.4%, Beauty +3.5%, Movies&TV +1.9%, Game +1.8%, Steam +1.7% (my computation from Table 5).
  - Relative-interval-only attention (TiSASRec-R) beat SASRec on only 3 of 6 datasets, so **intervals complement positions; they do not replace them**. Many identical timestamps break relative-only attention.
  - Personalized scaling was best on most datasets.
  - — [Author PDF](https://JiachengLi1995.github.io/files/wsdm20.pdf)
- **BST** encodes position as time since the click, pos = t_target − t_i. — [ar5iv 1905.06874](https://ar5iv.labs.arxiv.org/html/1905.06874)
- **HSTU** uses relative attention bias over both position and time buckets. — [ar5iv 2402.17152](https://ar5iv.labs.arxiv.org/html/2402.17152)
- **Netflix FM** uses absolute and relative timestamps. — [ZenML summary of Netflix blog](https://www.zenml.io/llmops-database/foundation-model-for-personalized-recommendation-at-scale.md)
- **PinnerFormer** ranked timestamp features among the most important. — [PinnerFormer PDF](https://ai.stanford.edu/~jure/pubs/pinnerformer-kdd22.pdf)
- **Tencent**: "temporal decay is stronger over time intervals than over relative positions"; target-decoupled temporal encoding gave **+0.79% pCVR** online. — [arXiv html 2510.21714](https://arxiv.org/html/2510.21714v1)
- **TWIN** folds the timestamp into user–item cross features, compressed into attention biases. — [ar5iv 2302.02352](https://ar5iv.labs.arxiv.org/html/2302.02352)
- **DSIN** sessionizes the sequence using 30-minute gaps. — [ar5iv 1905.06482](https://ar5iv.arxiv.org/html/1905.06482)
- **nuFormer** uses discrete month/day/weekday tokens with NoPE (no positional embedding). — [arXiv html 2507.23267](https://arxiv.org/html/2507.23267v1)
- **Mamba4Rec** (Texas A&M + SJTU; arXiv [2403.03900](https://arxiv.org/abs/2403.03900)).
  - On ML-1M (max length 200), NDCG@10 was **0.1822 vs SASRec 0.1687**.
  - On short Amazon datasets (avg length ~9), HR@10 was slightly *below* SASRec (Beauty 0.0812 vs 0.0847), with higher NDCG.
  - Efficiency on ML-1M: GPU memory **5.01 GB vs 14.98 GB**, training 56 s vs 131 s per epoch, inference 0.11 s vs 0.27 s.
  - — [arXiv html 2403.03900v2](https://arxiv.org/html/2403.03900v2)
- **RecMamba** (Uncovering Selective State Space Model's Capabilities in Lifelong Sequential Recommendation; Shandong U.; arXiv [2403.16371](https://arxiv.org/abs/2403.16371); workshop-style, venue unconfirmed).
  - At length **2k**, SASRec was *more accurate*: KuaiRand R@10 0.7857 vs 0.7652.
  - At **5k**, RecMamba was better on KuaiRand (0.7733 vs 0.7370) and about tied on LFM-1b.
  - Memory at 2k: 8.4 GB vs 37.9 GB, with ~70% less training time.
  - Both beat linear attention (LinRec) and GRU4Rec.
  - Inconsistency to note: the text says SASRec ran out of memory at 5k, but the table reports SASRec numbers at 5k.
  - — [arXiv html 2403.16371](https://arxiv.org/html/2403.16371v1)
- **Linear attention**: LinRec ([2411.01537](https://arxiv.org/abs/2411.01537)) underperformed SASRec and Mamba in the RecMamba comparison. — [arXiv html 2403.16371](https://arxiv.org/html/2403.16371v1)

### Inferences
- For telecom's irregular, bursty events, use **log-bucketed time-gap embeddings** (personalized or global), **calendar tokens** (hour, day of week, month-end/billing-cycle day), and **time-since-event features for the prediction date** (BST-style). These are cheap and well supported.
- Sessionization (DSIN) or merging bursts into tokens (Netflix BPE-style, LONGER token merge) is likely worth more than an exotic sequence backbone.
- Mamba/SSMs are attractive mainly as a **cost lever** for 10^4+ raw CDR events per user per quarter. In batch settings, however, compression plus a standard transformer is equally viable, and the accuracy evidence for SSMs over transformers is weak and comes from academic datasets.

### Gaps
- I found no rigorous industrial ablation isolating continuous-time models (neural Hawkes/TPP, ODE-RNN) against bucketed-time transformers for prediction tasks. Continuous-time models were not researched in depth.
- No industrial deployment of Mamba-based user models with published online numbers was found.
- Of the HSTU ablations on the time bias, I found only a synthetic-data comparison.

---

## Q4. Multi-behavior / heterogeneous action-type sequence modeling

### Takeaway
There are three industrial patterns for heterogeneous action types:
- **Interleave items and actions as separate tokens** (HSTU).
- **Pair each item with a condition/action token** (LUM).
- **Add an action-type embedding to each event** (MBHT, Tencent "action type" in hierarchical search, TWIN cross-feature biases).

Mixing action types and domains helps for sparse targets, but it can introduce noise: Tencent reported taxonomy gaps, and LLaTTE found that conversion-only sequences degrade performance while mixing in views helps.

### Cited Findings
- **HSTU**:
  - Merges all categorical features into one time series, with the main item sequence as the backbone.
  - Compresses slowly changing features (demographics, follows) by keeping only the first entry of each consecutive segment.
  - **Drops dense numeric counters**, expecting the model to recover them from long sequences.
  - Interleaves **(item, action)** token pairs, and ranking predicts the next action token.
  - — [ar5iv 2402.17152](https://ar5iv.labs.arxiv.org/html/2402.17152)
- **LUM**: alternating condition token / item token sequence, trained with next-condition-item prediction. — [arXiv html 2502.08309v2](https://arxiv.org/html/2502.08309v2)
- **MBHT** (Multi-Behavior Hypergraph-Enhanced Transformer; KDD 2022; HKU et al.).
  - Behavior types: page view, favorite, cart, purchase.
  - Each event representation = item embedding ⊕ position embedding ⊕ **behavior-type embedding**.
  - A multi-scale low-rank transformer captures short-term patterns; a hypergraph captures long-range cross-behavior dependencies.
  - Numbers were not in the retrieved text **[UNVERIFIED]**.
  - — [ar5iv 2207.05584](https://ar5iv.labs.arxiv.org/html/2207.05584)
- Other work not read: Multi-Behavior Generative Recommendation ([2405.16871](https://arxiv.org/abs/2405.16871)) and Hierarchical Behavior Modeling ([2511.03155](https://arxiv.org/abs/2511.03155)), found in search **[UNVERIFIED]**.
- **Tencent ads**: merges behaviors across ad scenarios, **action types** and content domains because ad actions are sparse; search hierarchy is category → action type/scenario → recency. Warns of noisy behavior types and taxonomy gaps. Decoupling side-info across separate TINs (DSI-TIN) gave +0.58% pCTR. — [arXiv html 2510.21714](https://arxiv.org/html/2510.21714v1)
- **LLaTTE**: "conversion-only sequences degrade performance because older events may not reflect current intent", which motivates mixing frequent views with conversions. — [arXiv html 2601.20083](https://arxiv.org/html/2601.20083v1)
- **TransAct V2**: separate lifelong, real-time and **impression** (negative) sequences, with the action type in each token; impression negatives improved the Next Action Loss. — [arXiv html 2506.02267](https://arxiv.org/html/2506.02267v1)
- **TWIN V2**: groups behaviors by play-completion ratio before clustering, so engagement intensity acts as a "behavior type". — [ar5iv 2407.16357](https://ar5iv.labs.arxiv.org/html/2407.16357)
- **nuFormer**: heterogeneous attributes (sign, amount bucket, date, text) become sub-tokens of each event; adding a lower-value data source hurt by consuming context. — [arXiv html 2507.23267](https://arxiv.org/html/2507.23267v1)
- **Netflix FM**: each token = action attributes + item metadata; importance weighting by action type and duration. — [ZenML summary](https://www.zenml.io/llmops-database/foundation-model-for-personalized-recommendation-at-scale.md)

### Inferences
- Telecom has **rich action types but few items**, the reverse of e-commerce. The natural tokenization is nuFormer- or Netflix-style. Each event token = event type (voice-out, voice-in, SMS, data session, app category, top-up, bill, payment, complaint, care call, plan change, VAS order) + **bucketed magnitudes** (duration, MB, amount) + time-gap bucket + context (cell/region type, roaming flag, device).
- HSTU's practice of compressing slowly changing attributes to change events fits telecom profile data well: plan, device and handset changes become sparse "change tokens".
- **Separate or decoupled streams per source** (Tencent's DSI-TIN, TransAct V2's separate sequences, LLaTTE's per-source horizons) are advisable. Rare but critical events (complaints, plan changes, port-out queries) should not be drowned by thousands of CDR tokens. A practical design is a dense CDR/usage stream summarized daily, plus a sparse "account events" stream kept at full resolution.

### Gaps
- No primary-source numbers on how much behavior-type tokens add (an ablation) in industrial settings.
- The academic multi-behavior papers (MBHT etc.) evaluate on e-commerce view/cart/buy only.

---

## Q5. Failure modes and criticisms: reproducibility, low-frequency domains, staleness

### Takeaway
1. Academic sequential-recommendation gains are fragile; BERT4Rec reproduced only with ~30× longer training.
2. Long-sequence models can **hurt low-activity users**, and their gains concentrate in heavy users.
3. Scaling needs semantic/content features and saturates quickly on repetitive behavior.
4. Async or batch embeddings lose some, but manageable, value. Model and checkpoint age and embedding-space drift across retrains are the bigger risks.

### Cited Findings
- **Reproducibility**: "A Systematic Review and Replicability Study of BERT4Rec" (Petrov & Macdonald, U. Glasgow; RecSys 2022; arXiv [2207.07483](https://arxiv.org/abs/2207.07483)). The original BERT4Rec code reproduces the reported results only when trained **up to 30× longer** than its default. The authors' reimplementation reproduces results on **3 of 4 datasets** and converges with up to 95% less training time. — [arXiv abs 2207.07483](https://arxiv.org/abs/2207.07483v1)
- **Hurting short-sequence users**: LAIN (Tsinghua / Huawei Noah's Ark et al.; AAAI 2026 per copyright notice; arXiv [2601.19142](https://arxiv.org/abs/2601.19142)).
  - Increasing max sequence length **improves AUC for users with more than 200 behaviors but degrades it for users with fewer than 100**.
  - Short-sequence users are **57% of users but only 14.3% of training samples**.
  - Causes cited: "attention polarization" and missing length signal.
  - Length-conditioning adds up to **+1.15% AUC** (TWIN on EBNeRD), and +1.08% AUC for short users.
  - Results are offline only.
  - — [arXiv html 2601.19142](https://arxiv.org/html/2601.19142v1)
- **Heavy-user concentration**: in TWIN V2, ~12% highly active users produce ~60% of usage. — [ar5iv 2407.16357](https://ar5iv.labs.arxiv.org/html/2407.16357)
- **Identity coverage**: Yandex gains were +18.2% for registered users vs +13.3% for device-level users. — [arXiv pdf 2607.14331](https://arxiv.org/pdf/2607.14331)
- **Scaling saturation / content-dependence**:
  - Ant: raw-data gains flatten beyond ~60 days of history and around 0.2B parameters. — [alphaXiv 2608.23392](https://alphaxiv.org/abs/2608.23392v1)
  - LLaTTE: depth scaling is ineffective without semantic content features. — [arXiv html 2601.20083](https://arxiv.org/html/2601.20083v1)
  - BST: 1 layer beat 2–3 layers. — [ar5iv 1905.06874](https://ar5iv.labs.arxiv.org/html/1905.06874)
  - Tencent: a 4-layer stack overfit on Amazon. — [arXiv html 2510.21714](https://arxiv.org/html/2510.21714v1)
- **Retrieval inconsistency**: in SIM-style two-stage models, GSU top-100 overlapped only 40/100 with the oracle. — [ar5iv 2302.02352](https://ar5iv.labs.arxiv.org/html/2302.02352)
- **Staleness of async/batch embeddings**:
  - Meta SUM: 1-day batch keeps ~2/3 of the real-time NE gain, async ~90%, a 1-month-frozen embedding only ~1/4. Retraining drift (0.87 cosine between snapshots) nearly erased eval gains until embeddings were averaged. — [ar5iv 2311.09544](https://ar5iv.labs.arxiv.org/html/2311.09544)
  - PinnerFormer: realtime → once-per-window costs 8.3% recall with future-window training vs 13.9% with next-action training. — [PinnerFormer PDF](https://ai.stanford.edu/~jure/pubs/pinnerformer-kdd22.pdf)
  - Yandex: a 5-day embedding lag costs 0.38 pp, while a 6-month-old checkpoint costs 3.40 pp, so retraining matters more than refresh. — [arXiv pdf 2607.14331](https://arxiv.org/pdf/2607.14331)
  - Netflix: embedding dimensions shift across retrains, which needs an orthogonal low-rank alignment. — [ZenML summary](https://www.zenml.io/llmops-database/foundation-model-for-personalized-recommendation-at-scale.md)
- **Benchmarks vs online**: the Mamba/RecMamba claims of "superiority" are stronger than their tables support (SASRec better at 2k). — [arXiv html 2403.16371](https://arxiv.org/html/2403.16371v1)
- **Tabular baselines are strong**: in nuFormer, tabular DNNs only matched LightGBM (−0.44% to +0.08%), and gains came from adding the sequence. — [arXiv html 2507.23267](https://arxiv.org/html/2507.23267v1)

### Inferences
- **Telecom implications:**
  - **Segment evaluation by activity level** (prepaid low-usage, IoT and secondary SIMs vs heavy users). Expect sequence-model gains to concentrate in active subscribers; add length or activity conditioning (LAIN-style) or fall back to tabular models for sparse users.
  - **Retrain regularly and align embedding spaces** (averaging or orthogonal alignment) if embeddings feed downstream GBDTs. Otherwise retrain-induced drift silently breaks consumer models.
  - **Benchmark against a tuned GBDT on existing features**, not a weak deep baseline. The realistic expectation from industry and fintech evidence is +0.5–1.5% relative AUC, with business impact such as nuFormer's −4.4% churn.
  - Telecom lacks rich item content. The LLaTTE and Ant findings suggest raw event IDs alone may saturate early, so semantic enrichment (app category embeddings, tariff descriptions, complaint text embeddings) may be necessary for scaling.

### Gaps
- No telecom-specific primary study compares lifelong-sequence or foundation-style user models against GBDT for churn or upgrade at operator scale. I saw only small academic churn papers in search results ([2309.14390](https://arxiv.org/abs/2309.14390), [1604.05377](https://arxiv.org/abs/1604.05377)), unread **[UNVERIFIED]**.
- I found no systematic study on data leakage or temporal-split evaluation pitfalls specific to user-model pretraining. This is a known concern but was not researched here.
