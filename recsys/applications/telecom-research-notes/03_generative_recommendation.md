# Generative Recommendation and Recommendation Scaling Laws: What Transfers to Telecom User Behavior Prediction

Scope note: the telecom target is about 10M subscribers, tens to hundreds of "items" (plans and VAS products), rich heterogeneous event streams (CDR/xDR, recharge/top-up, app/data sessions, care/complaint contacts, billing), many tabular features, and mostly batch scoring for churn, plan up/downgrade, VAS subscription, top-up and complaint prediction.
Verification status: numbers marked [verified] were read from the primary arXiv abstract, HTML or PDF, or from the company engineering blog, during this session (2026-12-03). Numbers marked [secondary] come from alphaXiv overviews or an aggregator summary of a primary blog. Numbers marked [UNVERIFIED-memory] come from prior knowledge and were not re-checked in this session.

---

## Q1. Core works and their numbers (semantic IDs, HSTU, OneRec family, MTGR, LUM, GenRank, GEM, 360Brew, PLUM, PinRec, RankMixer/OneTrans, Netflix FM, RecoGEM, Multi-Decoder OneRec, 2026 work)

### Takeaway
"Generative recommendation" (GR) has split into two lines, and they matter differently for telecom.
- **Line 1: semantic-ID generative retrieval.** Examples are TIGER, PLUM, OneRec and OneReason. The model generates item codes autoregressively. This line exists because the item corpus has 10^7–10^9 items. Telecom has 10^1–10^2 items, so the item-side machinery is largely irrelevant.
- **Line 2: generative user-sequence modeling with large transformers.** Examples are HSTU, MTGR, LUM, GenRank, ARGUS, LLaTTE, GEM, the Netflix FM and OneTrans. This line pretrains a sequence model with next-event or next-action objectives, then feeds a discriminative ranker. Telecom can use it directly.
Across 2025–2026, the industrial gains that held up mostly came from line 2 deployed in a hybrid way.

### Cited Findings

**Semantic IDs (item tokenization)**
- **TIGER**, "Recommender Systems with Generative Retrieval" (Rajput et al.; Google, DeepMind and UW-Madison; NeurIPS 2023 poster).
  - It builds a "semantically meaningful tuple of codewords" per item with RQ-VAE over content embeddings, and adds an extra token to resolve collisions.
  - On Amazon Beauty, Recall@5 was 0.0454 vs 0.0387 for the best baseline (+17.31%). Recall@10 improved by only +0.15%.
  - It claims better retrieval for items with no interaction history.
  - Sources: [arXiv 2305.05065](https://arxiv.org/abs/2305.05065); [alphaXiv overview](https://www.alphaxiv.org/overview/2305.05065) [secondary].
  - [UNVERIFIED-memory] 3-level codebooks of 256 codes each, built on Sentence-T5 embeddings.
- **YouTube, "Better Generalization with Semantic IDs: A Case Study in Ranking"** (Singh, Vu, Mehta et al.; Google DeepMind and Google; RecSys 2024).
  - Randomly hashed video IDs in YouTube's multitask ranking model were replaced with RQ-VAE Semantic IDs, adapted through n-gram or SentencePiece (SPM) subwords.
  - Dense content embeddings alone performed *worse* than random hashing because of lost memorization. Unigram and bigram SIDs beat hashing only when watch history was an input.
  - SPM beat n-gram with larger tables, especially on new-item CTR AUC.
  - SIDs stayed stable when the RQ-VAE was retrained six months apart.
  - The baseline used about 10M hash buckets for hundreds of millions of videos. A 0.1% CTR AUC change counts as significant.
  - Source: [arXiv 2306.08121](https://arxiv.org/html/2306.08121v2) [verified].
- **LC-Rec** (Zheng et al., Renmin Univ. + WeChat, ICDE 2024; arXiv 2311.09049) [UNVERIFIED-memory].
  - It aligns LLM vocabulary with learned item indices built by RQ-VAE with uniform semantic mapping, using multiple alignment tasks.
  - In the 2026 reproducibility study it is one of the generative baselines ([arXiv 2603.29845](https://arxiv.org/html/2603.29845)).
- **RQ-Kmeans** (residual k-means) replaced RQ-VAE in Kuaishou's production line.
  - OneRec: 3 coarse-to-fine semantic IDs per video, from RQ-Kmeans over multimodal content ([OneRec Tech Report overview](https://www.alphaxiv.org/overview/2506.13695) [secondary]).
  - OneReason: 3-layer codebook with 8,192 codes per layer, via RQ-KMeans ([OneReason, arXiv 2606.06260](https://www.alphaxiv.org/audio/2606.06260) [secondary]).

**HSTU / Generative Recommenders**
- **HSTU**, "Actions Speak Louder than Words: Trillion-Parameter Sequential Transducers for Generative Recommendations" (Zhai et al., Meta, ICML 2024).
  - It beats baselines by up to 65.8% NDCG on synthetic and public data.
  - It runs 5.3x–15.2x faster than FlashAttention2 Transformers on 8192-length sequences.
  - The GR has 1.5 trillion parameters and gave +12.4% in online A/B tests.
  - Quality scales as a power law of training compute across three orders of magnitude, up to GPT-3/LLaMa-2 scale.
  - Source: [arXiv 2402.17152](https://arxiv.org/abs/2402.17152) [verified].
- **HSTU feature handling (relevant to telecom's heterogeneous features)** ([alphaXiv overview of 2402.17152](https://www.alphaxiv.org/overview/2402.17152) [secondary]):
  - The longest categorical history becomes the "main time series." Slow-changing categorical streams (e.g., demographics, followed creators) are compressed and merged into it.
  - Numerical features are *dropped*. The argument is that a target-aware sequential model can recover them from history as compute grows. This is a design rationale, not a proof.
  - For ranking, candidate items are interleaved with action tokens (target-aware).
  - Offline NE: E-Task 0.4845 vs 0.4982 for the production DLRM; C-Task 0.7645 vs 0.7842.
  - The interaction-only GR (no auxiliary features) scored 0.7903 on C-Task, *worse than the DLRM*. Side features still mattered.
  - Online: +12.4% (E-Task), +4.4% (C-Task).
  - M-FALCON lets a GR with 285x the DLRM's FLOPs still reach higher candidate-scoring throughput.
  - [UNVERIFIED-memory] The 1.50x/2.99x throughput figures, pointwise (softmax-free, SiLU) aggregated attention, relative attention bias, and Stochastic Length come from the full paper. They were not re-checked here because arXiv HTML was rate-limited.
- **Open-source code:** [meta-recsys/generative-recommenders](https://github.com/meta-recsys/generative-recommenders) hosts the HSTU code.

**Kuaishou OneRec family**
- **OneRec Technical Report** (arXiv 2506.13695) ([alphaXiv overview](https://www.alphaxiv.org/overview/2506.13695) [secondary]):
  - An end-to-end encoder-decoder replaces retrieval → pre-rank → rank.
  - The encoder takes static features, recent behavior, positive-feedback behavior, and a compressed lifelong history. An MoE decoder generates semantic IDs.
  - Rewards: P-Score (learned personalized fusion of engagement signals), ECPO (a modified GRPO), and a format reward.
  - Efficiency: MFU of 23.7% (training) and 28.8% (inference). OPEX is 10.6% of the traditional pipeline.
  - Online A/B (5%, one week): App Stay Time +0.54% (Kuaishou) and +1.24% (Lite); LT7 +0.05% and +0.08%.
  - Pure generation without reward-model selection gave only +0.01% and +0.06%.
  - Scope: about 25% of total QPS.
  - [UNVERIFIED-memory] Model sizes 0.015B–2.633B.
- **OneRec-V2 Technical Report** (arXiv 2508.20900) ([HTML v1](https://arxiv.org/html/2508.20900v1) [verified]):
  - In V1, context encoding took 97.66% of FLOPs at context length 512, and target decoding 2.34%.
  - The "lazy decoder-only" design removes the encoder and K/V projections in cross-attention. Total computation drops 94% and training resources drop 90%.
  - Dense models from 0.1B to 8B lower loss from 3.57 to 3.19. A 4B MoE (0.5B active) reaches 3.22. The authors say the trend "does not strictly adhere to scaling laws."
  - Duration-Aware Reward Shaping: play time is turned into a percentile within the user's own history for that duration bucket. The top 25% are positives, and explicit dislikes are negatives.
  - GBPO (Gradient-Bounded Policy Optimization) replaces ratio clipping.
  - A/B (5%, one week): App Stay Time +0.467% and +0.741%; LT7 +0.069% and +0.034%.
- **OneRec-Think** (arXiv 2510.11639) ([alphaXiv overview](https://www.alphaxiv.org/overview/2510.11639v1) [secondary]):
  - Method: itemic alignment, reasoning activation, then GRPO with a "Beam Candidate Reward Maximization" reward.
  - "Think-Ahead" deployment: reasoning and prefix items are generated offline and cached, and a light model finishes them online.
  - Online: App Stay Time +0.159%, Watch Time +0.169%, Follow +0.431%, Forward +0.758%.
- **OneReason Technical Report** (OneRec Team, Kuaishou; arXiv 2606.06260; June 2026) ([alphaXiv](https://www.alphaxiv.org/audio/2606.06260) [secondary]):
  - It admits that in OneRec-Think and OpenOneRec, "thinking mode did not outperform the non-thinking mode."
  - Fixes: perception grounding of item tokens, cognition-enhanced CoT in SFT (persona, interest expansion, transition inference), and specialize-then-unify RL (GRPO-style per domain with a multiplicative reward), merged by RFT and multi-teacher on-policy distillation.
  - A/B in Kuaishou advertising (fast-slow thinking): +10.33% impressions, +8.23% revenue.
- **Multi-Decoder OneRec** (arXiv 2607.26500; July 2026; authors include Ruiming Tang, Wenwu Ou) ([arXiv abstract](https://arxiv.org/abs/2607.26500) [verified]):
  - Architecture: shared user context and a General Decoder, plus one LoRA expert per objective.
  - Training routes:
    - Exposure next-token prediction (NTP) trains the shared base.
    - Target-filtered NTP trains the event experts.
    - KL-regularized policy optimization trains the watch-time expert.
  - At inference, route quotas split a 512-item budget, using Multi-Decoder Constrained Beam Search.
  - Kwai26 benchmark: 1.31B records and 25.03M items with SIDs.
  - Recall@512 rises 1.69%–5.62% over single-decoder OneRec.
  - Online: usage time +0.37%, Day-7 retained users +0.19%, sharing devices +0.19%, new-content cold start +2.09%.
- **RecoGEM: A Serving System for Production-Scale Generative Recommendation** (arXiv 2611.12296; Nov 2026) ([arXiv](https://arxiv.org/abs/2611.12296) [verified]):
  - Over 1,000 QPS per instance on "OneModel" workloads, 2.88x throughput over baselines, P99 latency under 35 ms.
  - More than 9 months in production, with more than 10 GR model families serving hundreds of millions of users.
  - Affiliations are not shown on the abstract page. The Kuaishou attribution is plausible from the "OneModel" naming but UNVERIFIED.
- **OpenOneRec** (arXiv 2512.24762) ([GitHub](https://github.com/Kuaishou-OneRec/OpenOneRec) [verified]):
  - Models: 1.7B and 8B on a Qwen3 backbone, in Standard and Pro versions.
  - Training data: about 33B tokens of open data (Standard), or about 130B tokens including a Kuaishou industrial corpus (Pro).
  - Code is Apache-2.0. Weights carry their own license.
  - RecIF-Bench: about 100M interactions from 200k users, 8 tasks.
  - OneRec-8B-Pro scores: Label Prediction AUC 0.6912; Recall@32 of 0.0369 (Short Video), 0.0964 (Ads), 0.0538 (Product).
  - It claims +26.8% Recall@10 on average in Amazon cross-domain tests.
  - The README says "code release and detailed usage... coming soon," so the pipeline is partly released.

**Meituan, Alibaba, Xiaohongshu, ByteDance (hybrid and ranking-side GR)**
- **MTGR** (Meituan, arXiv 2505.18654) ([abstract](https://arxiv.org/abs/2505.18654); [PDF v3](https://arxiv.org/pdf/2505.18654v3) [verified]):
  - It is HSTU-based but *keeps DLRM features, including user×item cross features*. Removing cross features erases MTGR-large's advantage over the DLRM.
  - Model sizes and compute:

    | Model | Layers | d_model | GFLOPs/example |
    |---|---|---|---|
    | small | 3 | 512 | 5.47 |
    | medium | 5 | 768 | 18.59 |
    | large | 15 | 768 | 55.76 |
    | DLRM baseline (UserTower-SIM) | – | – | 0.86 |

  - Large uses about 65x the DLRM's FLOPs.
  - Input sequences: long-term (max 1,000) and real-time (max 100).
  - Group-Layer Normalization handles heterogeneous token types. Dynamic masking prevents leakage.
  - User-level compression: one user representation is shared across all candidates in a time window or request.
  - CTCVR GAUC: +0.0154, +0.0182, +0.0288 (small, medium, large).
  - Online (2% traffic), PV_CTR: +1.04%, +2.29%, +1.90%. UV_CTCVR: +0.04%, +0.62%, +1.02%. The text quotes slightly different large-model figures (+1.22% conversion, +1.31% CTR), which is an internal inconsistency.
  - Training cost stays about the same as the DLRM; inference cost drops 12%.
  - The paper calls the gain "the largest in nearly two years."
- **LUM, "Unlocking Scaling Law in Industrial Recommendation Systems with a Three-step Paradigm based Large User Model"** (Alibaba, arXiv 2502.08309) ([HTML](https://arxiv.org/html/2502.08309) [verified]):
  - Step 1: generative pretraining on condition-token + item-token pairs ("next-condition-item," InfoNCE, sequence packing).
  - Step 2: knowledge querying with condition tokens (scenario, query, category).
  - Step 3: query outputs become features in a downstream DLRM.
  - Performance improves up to 7B parameters. Production uses about 0.3B with sequence length 4,096.
  - Scaling fits: R@10 = 0.0068·log(P) + 0.1741, and R@10 = 0.0147·log(L) + 0.2326. These are *logarithmic* fits, not power laws.
  - Offline: industrial AUC +0.0176. Adding LUM to different DLRMs gives AUC +0.0053 to +0.0176.
  - Online (Taobao sponsored search): CTR +2.9%, RPM +1.2%.
  - Training an end-to-end GR was 12x–98x slower than LUM Step 3.
  - Packing cut Step 1 time by 82%; group querying cut Step 2 time by 78%.
- **GenRank, "Towards Large-scale Generative Ranking"** (Xiaohongshu, arXiv 2505.04180) ([alphaXiv](https://www.alphaxiv.org/abs/2505.04180.md) [secondary]):
  - "Action-oriented" organization: items act as positional context and *actions are the generated tokens*. This halves sequence length, cutting attention cost 75% and linear projections 50%.
  - Training is +94.8% faster than HSTU. P99 latency is more than 25% better.
  - Online (15 days, 10% of users): time spent +0.3345%, reads +0.6325%, engagements +1.2474%, LT7 +0.1481%.
- **RankMixer** (ByteDance, arXiv 2507.15551) ([abstract](https://arxiv.org/abs/2507.15551) [verified]):
  - Scaled to 1B dense parameters, plus a Sparse-MoE variant: 100x the parameters at roughly the same latency.
  - MFU rose from 4.5% to 45%.
  - Online: active days +0.3%, app duration +1.08%.
  - This is not generative. It is a scaled discriminative feature-interaction ranker, and the most relevant scaling result for *tabular-heavy* inputs.
- **OneTrans** (arXiv 2510.26104; Zhang, Pei, Guo et al. with Aixin Sun) ([abstract](https://arxiv.org/abs/2510.26104) [verified]):
  - One tokenizer turns both sequential and non-sequential (tabular) features into a single token sequence.
  - Sequential tokens share parameters, while non-sequential tokens get token-specific parameters.
  - Causal attention plus cross-request KV caching.
  - Online: per-user GMV +5.68%.
  - The ByteDance affiliation is not shown on the abstract page [affiliation UNVERIFIED].

**Meta ads (2025–2026)**
- **Meta GEM** (Generative Ads Recommendation Model) ([Engineering at Meta, Nov 2025](https://engineering.fb.com/2025/11/10/ml-applications/metas-generative-ads-model-gem-the-central-brain-accelerating-ads-recommendation-ai-innovation/) [verified]):
  - Ad conversions +5% on Instagram and +3% on Facebook Feed in Q2 2025.
  - It is "4x more efficient at driving ad performance gains" per unit of data and compute than the original ranking models. Q3 architecture changes doubled the gain per unit of added data and compute.
  - Architecture: Wukong-style stackable factorization machines for non-sequence features; a pyramid-parallel sequence module over thousands of events; InterFormer, which alternates sequence layers with cross-feature layers.
  - Knowledge reaches hundreds of vertical models through distillation (a Student Adapter corrects stale teacher outputs), representation transfer and parameter sharing. This is "2x the effectiveness of standard knowledge distillation."
  - Training: 23x more effective training FLOPS, 1.43x MFU, 16x more GPUs.
  - A follow-up blog on GEM training efficiency was published Aug 2026 ([Engineering at Meta](https://engineering.fb.com/2026/08/03/ml-applications/training-gem-at-llm-scale-meta-ads-recommendation-foundation-model/)). Not read in detail.
- **LLaTTE: Scaling Laws for Multi-Stage Sequence Modeling in Large-Scale Ads Recommendation** (Meta, arXiv 2601.20083, Jan 2026) ([abstract](https://arxiv.org/abs/2601.20083) [verified]):
  - Sequence modeling shows power-law scaling.
  - *Semantic features are a prerequisite for scaling.*
  - Two-stage design: a heavy, long-context, asynchronous upstream user model plus a light downstream ranker. Upstream gains transfer predictably downstream.
  - Conversion +4.3% on Facebook Feed and Reels. Described as "the largest user model at Meta."
- **ULTRA-HSTU, "Bending the Scaling Law Curve in Large-Scale Recommendation Systems"** (arXiv 2602.16986, Feb 2026; authors overlap with Meta recsys) ([abstract](https://arxiv.org/abs/2602.16986) [verified]):
  - Model and system co-design: input-sequence design, sparse attention, topology.
  - Training scaling more than 5x faster, inference scaling 21x faster.
  - Online consumption and engagement +4% to +8%, serving billions of users daily.

**Other platforms**
- **LinkedIn 360Brew** (arXiv 2501.16450) ([abstract](https://arxiv.org/abs/2501.16450) [verified]):
  - A 150B decoder-only model with text task definitions and verbalized member behavior.
  - Covers more than 30 predictive tasks, "comparable to or exceeding" production offline, without task-specific fine-tuning.
  - The arXiv entry has been **withdrawn** (license issue). It was a pre-production research model, V1.0.
- **YouTube PLUM** (arXiv 2510.07784) ([abstract](https://arxiv.org/abs/2510.07784) [verified]):
  - Semantic IDs, continued pretraining of a pretrained LLM on domain data, then fine-tuning for generative retrieval.
  - "Substantial improvements" over a heavily optimized large-embedding-table production retrieval model. The abstract gives no numbers.
- **Pinterest PinRec** (arXiv 2504.10507) ([ar5iv](https://ar5iv.labs.arxiv.org/html/2504.10507) [verified, partial]):
  - *Outcome-conditioned generation*: learnable embeddings per action (repin, click), with a budget distribution over actions at inference.
  - *Windowed multi-token prediction*: all items engaged within a time window are targets.
  - Online metrics were not captured in the text read.
- **Netflix Foundation Model for Personalized Recommendation** ([Netflix Tech Blog, Mar 2025](https://netflixtechblog.medium.com/foundation-model-for-personalized-recommendation-1a0bd8e02d39), via [ZenML summary](https://www.zenml.io/llmops-database/foundation-model-for-personalized-recommendation-at-scale.md) [secondary]):
  - Data: hundreds of billions of interactions from over 300M users.
  - Tokenization: interactions are merged into tokens in a BPE-like way that keeps duration and type.
  - Model: sparse attention over a context of several hundred events, multi-token prediction, and auxiliary targets (genre, language).
  - Training: warm-start incremental training, and metadata/ID embedding mixing for cold start.
  - Three ways downstream teams consume it: predictor heads, batch-computed embeddings, or fine-tuning.
  - Scaling-law behavior is reported qualitatively. No A/B numbers.
- **ARGUS, "Scaling Recommender Transformers to One Billion Parameters"** (Yandex, KDD 2026, arXiv 2507.15994) ([PDF](https://arxiv.org/pdf/2507.15994) [verified]); details under Q2 and Q4.

**Other 2026 items found but not read in depth**
- WHALE (Wukong-HSTU unified model, [arXiv 2607.17017](https://arxiv.org/html/2607.17017)).
- "Generative Recommendation for Large-Scale Advertising" ([arXiv 2602.22732](https://arxiv.org/abs/2602.22732)).
- KUAISHOU Explorer LLM-Rec Challenge 2026 ([arXiv 2609.39828](https://arxiv.org/abs/2609.39828)).
- "Reward Guided Decoding for Generative Recommendation" ([arXiv 2607.25344](https://arxiv.org/pdf/2607.25344)).
- "Realizing Scaling Laws in Recommender Systems: A Foundation–Expert Paradigm" ([arXiv 2508.02929](https://arxiv.org/html/2508.02929)).

### Inferences
- Production gains from end-to-end item-generating systems are small in relative terms: OneRec +0.54% stay time, V2 +0.47%, Think +0.16%, Multi-Decoder +0.37%. Ranking-side or upstream user-model systems report gains of similar or larger size: GEM +3–5% conversions, LLaTTE +4.3%, LUM +2.9% CTR, MTGR up to +1–2%. Telecom does not need item generation, so the ranking-side, user-model and hybrid line is the relevant precedent.
- Even HSTU's own ablation showed that interaction-only modeling lost to the DLRM on one task. MTGR found that dropping cross features erases the gain. "Drop the features, only sequences" is therefore not supported for feature-rich domains, and telecom is extremely feature-rich.
- The most telecom-relevant 2026 ideas are:
  - Multi-Decoder OneRec's per-objective LoRA experts with route quotas, which map onto per-task heads (churn, upgrade, VAS).
  - PinRec's outcome conditioning, which maps onto generating "which action next" conditioned on objective.
  - GenRank's action-as-token formulation: with few items, the *action* is what you predict.

### Gaps
- Affiliations were not shown on several arXiv abstract pages: OneTrans (ByteDance per common attribution), RecoGEM (likely Kuaishou), ULTRA-HSTU (likely Meta). These are flagged UNVERIFIED.
- HSTU's M-FALCON throughput numbers, the TIGER codebook configuration, and OneRec model size ranges were not re-verified (arXiv rate limiting).
- PLUM and PinRec online metrics were not captured.
- Original OneRec (arXiv 2502.18965; DPO-based "Iterative Preference Alignment") was not re-fetched.
- I could not find a "Kuaishou RecoGEM" *model* paper. The only "RecoGEM" found is the serving-system paper (2611.12296). If the requester meant a different artifact, it was not located.

---

## Q2. Scaling laws in recommendation: what scales, where it saturates, and what model size ~10M users justifies

### Takeaway
Industrial evidence shows power-law or log-linear gains from *dense compute in sequence models*, *sequence length*, and *data*. The original Wukong and HSTU results showed that classic DLRM-style models stop improving with more compute, not that every model does. Gains are reported at 10^9-user scale and hundreds of billions of events. Several papers report weaker-than-LLM scaling:
- OneRec-V2: "does not strictly adhere."
- LUM: log fits.
- ARGUS: no formal fit, and HSTU no better than a transformer.
- The Meta synthetic-data paper: raw interaction data is too noisy for clean LLM scaling.
At about 10M users, the transferable evidence points to models in the roughly 10M–150M parameter range, used as an upstream user encoder. Billion-scale models are not supported.

### Cited Findings
- **Wukong** (Meta, ICML 2024; arXiv 2403.02545): scaling law "across two orders of magnitude in model complexity," holding "beyond 100 GFLOP/example," where prior approaches "fall short." — [arXiv 2403.02545](https://arxiv.org/abs/2403.02545) [verified]
- **HSTU:** power law in training compute across three orders of magnitude, up to GPT-3/LLaMa-2 compute. — [arXiv 2402.17152](https://arxiv.org/abs/2402.17152) [verified]
- **"Scaling Law of Large Sequential Recommendation Models"** (Zhang, Hou, Lu, Chen, Zhao, Wen — Renmin Univ. group; arXiv 2311.11351; RecSys 2024 per common citation, venue UNVERIFIED):
  - Pure item-ID sequences, models up to 0.8B.
  - Scaling holds "even in data-constrained scenarios," and the fitted curve predicts the loss of the two largest models.
  - Larger models help most on cold start, robustness and long-term preference.
  - Source: [arXiv 2311.11351](https://arxiv.org/abs/2311.11351) [verified]
- **"Scaling New Frontiers: Insights into Large Recommendation Models"** (Guo et al. with Ruiming Tang, Enhong Chen; arXiv 2412.00714): traditional networks "plateaued at tens of millions" of parameters while embedding tables reached tens of TB. — [arXiv 2412.00714](https://arxiv.org/abs/2412.00714) [verified]
- **LLaTTE** (Meta, 2026): power law in sequence modeling. **Semantic features are a prerequisite** for scaling with depth and length. Upstream → downstream transfer is predictable. — [arXiv 2601.20083](https://arxiv.org/abs/2601.20083) [verified]
- **ULTRA-HSTU** (2026): "bends" the curve through co-design (5x faster training scaling, 21x faster inference scaling). Efficiency, not only size, is the lever. — [arXiv 2602.16986](https://arxiv.org/abs/2602.16986) [verified]
- **Meta synthetic data, "Principled Synthetic Data Enables the First Scaling Laws for LLMs in Recommendation"** (Zhang, Zhang, Cheng et al.; arXiv 2602.07298):
  - Argues that raw interaction data is "noisy, biased, and incomplete," which kept LLM continued pretraining (CPT) from showing predictable scaling.
  - A curated synthetic curriculum gives power-law perplexity scaling.
  - SASRec trained on the synthetic data beats SASRec trained on real data: +130% recall@100.
  - Exponents and sizes were not on the abstract page.
  - Source: [arXiv 2602.07298](https://arxiv.org/abs/2602.07298) [verified]
- **OneRec-V2:** dense 0.1B→8B lowers loss 3.57→3.19. A 4B MoE (0.5B active) reaches 3.22, beating 2B dense. "Does not strictly adhere to scaling laws." — [arXiv 2508.20900](https://arxiv.org/html/2508.20900v1) [verified]
- **LUM:** gains continue to 7B, but with log fits, R@10 = 0.0068·log(P) + 0.1741 and 0.0147·log(L) + 0.2326. Sequence length has about 2x the log-slope of parameters. — [arXiv 2502.08309](https://arxiv.org/html/2502.08309) [verified]
- **MTGR:** smooth power-law gain with compute from 5.47 to 55.76 GFLOPs/example. CTR AUC goes from 0.7631 (small) to 0.7661 (large). Even the small model beats the strongest DLRM, and gains grow with more training data. — [arXiv 2505.18654v3](https://arxiv.org/pdf/2505.18654v3) [verified]
- **ARGUS** (Yandex Music, KDD 2026) — the closest data-scale analog with a GBDT downstream:
  - Data: tens of millions of users, more than 300B interactions over 1 year.
  - Model sizes: 3.2M → 1B.
  - Downstream "feature uplift" in the production GBDT: +1.35% (Mini) to +2.66% (Large).
  - Context length: feature uplift +1.01% (512), +2.32% (2048), +2.77% (8192).
  - Pretraining: +2.32% with it vs +1.17% without.
  - HSTU at 176M ≈ transformer at 126M (+2.34% vs +2.32%).
  - The deployed model was 126M. The 1B model was not taken online because of cost. No formal power-law fit.
  - Source: [arXiv 2507.15994](https://arxiv.org/pdf/2507.15994) [verified]
- **Sber, "A Foundation Model for Multimodal Event Sequences in Financial Applications"** (KDD 2026):
  - About 160B transaction + 30B clickstream + 20B communication events over 2 years.
  - Model sizes 2M, 8M and 42M. The **42M model was chosen for production** as a cost trade-off.
  - Source: [arXiv 2607.09955](https://arxiv.org/html/2607.09955) [verified]
- **RankMixer:** 1B dense ranker at the same latency, with MFU 4.5%→45%. Scaling a *tabular feature-interaction* model is feasible if hardware utilization is fixed. — [arXiv 2507.15551](https://arxiv.org/abs/2507.15551) [verified]

### Inferences
- **What scales, ordered by evidence strength for telecom:**
  1. *Sequence length and history coverage.* LUM gives it the larger log-slope; ARGUS gets +1.0%→+2.8% uplift from 512→8192. Telecom has long histories (years of tenure), so this is the most likely lever.
  2. *Pretraining on all events vs supervised-only.* ARGUS doubles the uplift with pretraining. Telecom has far more unlabeled events than churn labels.
  3. *Dense parameters.* Gains are real but log-like at moderate scale and costly beyond about 100M.
  4. *Data volume.* Gains rise with data (MTGR), but telecom data is fixed by subscriber count.
- **Rough sizing for 10M subscribers.** If daily-aggregated event tokens average about 20–50 per user per day over 1–2 years, the corpus is about 70B–1T tokens, comparable to ARGUS (300B) and Sber (210B). Those teams deployed 126M and 42M models. A justified range for an upstream telecom user encoder is therefore roughly **10M–150M parameters**, with 1B unjustified on cost.
- **Label scarcity tightens this further.** Churn positives are about 1–3% monthly per typical industry rates (an assumption, not sourced here), and complaints are rarer. Fine-tuned heads should be small, and gains will be bounded by the label budget (see WeCogno, Q3).
- Wukong and HSTU "DLRMs saturate" curves come from Meta-scale data, about 10^10–10^11 samples. At 10M users, the quality ceiling is likely set by feature and label quality, not model capacity. Running a scaling sweep (e.g., 3M/12M/50M/150M) on the operator's own data is cheap and should come before any architecture decision.

### Gaps
- No published scaling-law study exists for telecom or subscriber-event data. No exponents are available for 2602.07298 or LLaTTE (not on the abstract pages).
- No primary source gives a quantitative rule for "model size per user count" in recommendation. The sizing above is inference by analogy.

---

## Q3. "Generative" as user-behavior modeling: next-event generation, user world models and simulators, multi-behavior generation, churn and conversion

### Takeaway
The transferable core is *self-supervised next-event (next-action) prediction over a user's heterogeneous event stream*, followed by either (a) frozen or fine-tuned embeddings fed to discriminative heads, or (b) action- and outcome-conditioned generation. This approach has been applied directly to financial-services customers:
- Sber found +0.009 AUC offline and about +1% NPV online.
- WeCogno ran a careful paired evaluation. Gains over a strong LightGBM baseline were about 1–2 AUC points, shrank with more labels and richer tabular features, and frozen embeddings alone rarely helped.
LLM user simulators and world models are an active 2026 area but aimed at counterfactual slate evaluation and RL, not batch propensity scoring.

### Cited Findings
- **Sber multimodal event-sequence FM** (KDD 2026; Sber / Sber AI Lab):
  - Model: early fusion of transactions, clickstream and communications into one chronological stream, and a GPT-2-style causal transformer.
  - Next-event objective: cross-entropy on categorical attributes and MSE on numerical attributes. An intra-event attention encoder pools attributes per event.
  - Downstream: the frozen embedding goes through an MLP adapter, concatenated with engineered features in a tabular transformer.
  - Offline: average ROC AUC 0.792→0.801. Per task: 0.681→0.705, 0.732→0.742, 0.891→0.892, and 0.866→0.864 (a slight drop).
  - Online (6 products, about 10% treatment, 2 months) vs production GBDT: about +1% NPV.
  - Source: [arXiv 2607.09955](https://arxiv.org/html/2607.09955) [verified]
- **WeCogno paired, label-budgeted evaluation** (Relvas & di Bernardo; arXiv 2611.18914; authors sell the TBS method):
  - Setup: 27 methods compared with point-in-time window aggregates + LightGBM, across 4 datasets including **proprietary B2B churn**, 3 label budgets and 5 seeds. Sequence models are about 0.4M parameters.
  - Frozen self-supervised embeddings "rarely improve" the baseline.
  - A fine-tuned sequence network alone wins 10/21 cells.
  - The TBS ensemble (boosting with event-transition features + jointly fine-tuned pretrained sequence net) wins 19/21 (18 after FDR correction), with median +2.1 AUC points.
  - On proprietary data the gain is only +0.7 and +0.8 points, and the interval for the second includes zero.
  - Gains shrink with more labels and richer tabular baselines. Most of the gain comes from *combining* boosting with a fine-tuned sequence net, and less from pretraining.
  - Source: [arXiv 2611.18914](https://arxiv.org/html/2611.18914) [verified]
- **"Towards a Foundation Purchasing Model: Pretrained Generative Autoregression on Transaction Sequences"** (arXiv 2401.01641) is an earlier generative-autoregressive approach for transaction sequences. — [arXiv 2401.01641](https://arxiv.org/html/2401.01641) [found, not read in detail]
- **Telecom churn state of practice (2026), Nokia Bell Labs Consulting + Indonesian-operator consultants:**
  - Data: tens of millions of prepaid subscribers, about 800 features, more than 250TB.
  - Model: XGBoost + SHAP. Churn = 180 days with no top-up, 3-month horizon.
  - F1 decays from 0.82 (unseen past data) to 0.75 (next period) to 0.57 (second period).
  - Aggregated RAN counters were weak: no network feature in the top 10, and a network-only model had no useful operating point. The QoE index ranked second in importance.
  - Source: [arXiv 2606.04838](https://arxiv.org/pdf/2606.04838) [verified]
- **Multi-behavior generation patterns from recsys:**
  - GenRank: actions as the generated tokens, with items as positional context. — [alphaXiv 2505.04180](https://www.alphaxiv.org/abs/2505.04180.md) [secondary]
  - PinRec: action-conditioned generation with a budget across outcomes, plus windowed multi-token targets. — [ar5iv 2504.10507](https://ar5iv.labs.arxiv.org/html/2504.10507) [verified]
  - Netflix: multi-token prediction to avoid myopia, plus auxiliary targets. — [ZenML summary of Netflix blog](https://www.zenml.io/llmops-database/foundation-model-for-personalized-recommendation-at-scale.md) [secondary]
  - ARGUS: joint next-item + multi-task feedback prediction (skip, like, duration). — [arXiv 2507.15994](https://arxiv.org/pdf/2507.15994) [verified]
  - Multi-Decoder OneRec: per-objective LoRA experts on a shared decoder. — [arXiv 2607.26500](https://arxiv.org/abs/2607.26500) [verified]
- **User world models and simulators (2026):**
  - "Recommendation World Models for Future-State Control" (UA-TWM): estimates the consequences of alternative slates on future user state. Tested on MovieLens-25M, KuaiRand and KuaiSim. The abstract gives no magnitudes and does not mention retention. — [arXiv 2609.30711](https://arxiv.org/abs/2609.30711v1) [verified]
  - Other related work found but not read: "World Model-Guided RL via Counterfactual User Engagement Simulation" ([arXiv 2609.01067](https://arxiv.org/abs/2609.01067v1)), "Robust LLM-based User Simulation with Trained Latent-state Dynamics" ([arXiv 2612.02238](https://arxiv.org/html/2612.02238)), AlignUSER ([arXiv 2601.00930](https://arxiv.org/pdf/2601.00930)), a long-horizon cross-scenario behavior-trace benchmark for LLM simulation ([arXiv 2604.08362](https://arxiv.org/pdf/2604.08362)), and a preference-aligned simulator ([arXiv 2508.18142](https://arxiv.org/html/2508.18142)).
- **Meta synthetic data:** curated synthetic user-behavior data can beat raw logs for training sequential models (+130% recall@100 for SASRec). — [arXiv 2602.07298](https://arxiv.org/abs/2602.07298) [verified]

### Inferences
- **Recommended telecom formulation.** Use one chronological event stream per subscriber: recharge, plan change, VAS subscribe/unsubscribe, care contact or complaint, bill/payment, roaming, daily usage summaries, device change. Pretrain with next-event *type* prediction (categorical CE) plus *attribute* regression (amount, gap time; MSE or quantile), following Sber and ARGUS.
- **Churn, up/downgrade, VAS, top-up and complaint then become "which action next, within horizon H."** That is a GenRank or PinRec-style *action* prediction, not item generation.
- **Joint multi-task "generation" is straightforward.** Predict the distribution over the next K event types in a time window (Netflix/PinRec multi-token, windowed), or use per-task LoRA heads on a shared encoder (Multi-Decoder OneRec).
- **Expected lift should be calibrated to Sber and WeCogno, not to Meta or Kuaishou.** Expect roughly +0.5 to +2 AUC points over a strong GBDT with engineered window aggregates, and most of it only when the sequence model is *fine-tuned* and *ensembled* with GBDT. Frozen embeddings alone are a weak bet.
- **Survival and time-to-event heads.** Continuous-time generative models (gap-time regression) naturally produce hazard-like outputs. This aligns better with telecom's "when will they churn" than a binary label. (Inference; no telecom primary source found.)
- **World models and LLM simulators** are relevant for retention-offer *policy* evaluation (counterfactual "what if we offer X"). They are not mature for batch propensity scoring, and no telecom validation was found.

### Gaps
- No peer-reviewed paper was found that applies HSTU/OneRec-style generative models specifically to **telecom** churn, plan migration or VAS. The closest evidence is the financial-services work (Sber, WeCogno) and B2B churn (inside WeCogno's proprietary set).
- A "Multi-task Prediction System for Churn Rate and CLV Driven by Pre-training of Customer Behavior Sequence" ([ResearchGate](https://www.researchgate.net/publication/397508849_Multi-task_Prediction_System_for_Churn_Rate_and_CLV_Driven_by_Pre-training_of_Customer_Behavior_Sequence)) exists but was not read. Its venue and numbers are unverified.

---

## Q4. Hybrid generative + discriminative designs (closest pattern for tabular-heavy telecom)

### Takeaway
Every large 2025–2026 deployment that had rich tabular or cross features kept them, by one of four routes:
- MTGR keeps the DLRM features inside the generative ranker.
- LUM, LLaTTE, ARGUS, Sber and Netflix compute an upstream user representation and feed it to a discriminative ranker or GBDT.
- GEM distills or transfers into vertical models.
- OneTrans and RankMixer tokenize tabular features into a single transformer.
For telecom batch scoring, the **upstream pretrained user encoder → embedding and score features → GBDT/DLRM head per task** pattern (LUM, ARGUS, Sber) is the most direct transfer. MTGR or OneTrans single-model unification is the second step.

### Cited Findings
- **MTGR** keeps cross features. Without them its advantage disappears. It shares one user-side computation across candidates, and training cost stays about the same as the DLRM. — [arXiv 2505.18654v3](https://arxiv.org/pdf/2505.18654v3) [verified]
- **LUM:**
  - Step 3 injects generative query outputs into the DLRM as features, giving AUC +0.0053 to +0.0176 across DLRMs.
  - Logged LUM outputs feed DLRM training directly.
  - A cache keeps offline-computed interests as fallback.
  - Training an end-to-end GR was 12–98x slower.
  - Source: [arXiv 2502.08309](https://arxiv.org/html/2502.08309) [verified]
- **ARGUS:**
  - The fine-tuned encoder produces daily user embeddings, and their dot-product score becomes *one more feature in a GBDT with about 1,000 features*.
  - Online: +2.26% listening time, +6.37% like likelihood.
  - Standalone ranking with the transformer was *worse* than production (-4.78% to -7.49%), so the hybrid was necessary.
  - Source: [arXiv 2507.15994](https://arxiv.org/pdf/2507.15994) [verified]
- **LLaTTE:** async upstream user model plus light downstream model. "Minimal serving overhead," +4.3% conversions. — [arXiv 2601.20083](https://arxiv.org/abs/2601.20083) [verified]
- **Meta GEM:** foundation model → hundreds of vertical models via distillation with a Student Adapter, representation transfer and parameter sharing. "2x the effectiveness of standard knowledge distillation." — [Engineering at Meta](https://engineering.fb.com/2025/11/10/ml-applications/metas-generative-ads-model-gem-the-central-brain-accelerating-ads-recommendation-ai-innovation/) [verified]
- **Netflix FM:** batch-computed member embeddings, predictor heads, or fine-tuned subgraphs. An orthogonal low-rank transform keeps embedding spaces stable across retrains. — [ZenML summary](https://www.zenml.io/llmops-database/foundation-model-for-personalized-recommendation-at-scale.md) [secondary]
- **Sber:** frozen 42M sequence embedding + MLP adapter, concatenated with engineered features in a tabular transformer. — [arXiv 2607.09955](https://arxiv.org/html/2607.09955) [verified]
- **WeCogno:** the GBDT + fine-tuned sequence ensemble wins, and frozen embeddings alone rarely do. — [arXiv 2611.18914](https://arxiv.org/html/2611.18914) [verified]
- **OneTrans:** a unified tokenizer for sequential and non-sequential features. Non-sequential tokens get token-specific parameters, plus KV caching. GMV +5.68%. — [arXiv 2510.26104](https://arxiv.org/abs/2510.26104) [verified]
- **RankMixer:** a scaled tabular-feature interaction ranker at 1B parameters with MFU 4.5%→45%. — [arXiv 2507.15551](https://arxiv.org/abs/2507.15551) [verified]

### Inferences
- **Telecom reference architecture (inference):**
  - **(A)** Event-stream encoder (10M–150M parameters), pretrained on next-event type + attributes. Refreshed weekly, with monthly embeddings computed in batch, as Netflix and ARGUS do.
  - **(B)** Per-task heads: either GBDT on [existing ~hundreds of tabular features + encoder embedding + task-specific fine-tuned encoder score], or a OneTrans-style joint transformer where tabular features are non-sequential tokens with their own parameters.
  - **(C)** Evaluate the WeCogno way: paired, label-budgeted, point-in-time, against a GBDT baseline with strong window aggregates.
- **Batch scoring removes most of the serving engineering:** M-FALCON, KV caching, RecoGEM, beam search. Async/offline upstream encoders (LLaTTE, Netflix, ARGUS) are the natural fit.
- **Per-group normalization matters.** MTGR's GLN and OneTrans's token-specific parameters both address *heterogeneous token semantics*. Telecom's mix of event types (recharge amounts, call durations, care tickets) is a strong case for type-specific normalization or projection.

### Gaps
- No public head-to-head study exists on subscriber-level telecom data comparing "embedding-as-feature" with "single unified transformer."

---

## Q5. RL / preference alignment in generative rec and whether it maps to long-term value and retention

### Takeaway
RL is now standard in Kuaishou's GR line: OneRec uses DPO/IPA (V1) and ECPO; OneRec-V2 uses GBPO with duration-aware rewards; OneRec-Think and OneReason use GRPO; Multi-Decoder OneRec uses KL-regularized policy optimization for its watch-time expert. Rewards are mostly immediate engagement proxies. Measured retention (LT7 / Day-7) effects are tiny, about +0.03% to +0.19%. RL gains also depend on a reward model choosing among *many candidate items*, which telecom lacks. For telecom the transferable piece is **reward shaping and calibration ideas** (e.g., user-relative percentiles). Retention optimization is better done with uplift or causal methods over a small action set (offers) than with GRPO over generated sequences.

### Cited Findings
- **OneRec Tech Report:**
  - P-Score reward model, ECPO (modified GRPO) and format reward.
  - Stay time with reward-model selection: +0.54% / +1.24%.
  - Pure generation: +0.01% / +0.06%.
  - LT7: +0.05% / +0.08%.
  - Source: [alphaXiv overview of 2506.13695](https://www.alphaxiv.org/overview/2506.13695) [secondary]
- **OneRec-V2:**
  - Duration-aware reward shaping: per-user, per-duration-bucket play-time percentile, with the top 25% as positives and dislikes as negatives.
  - GBPO bounds negative-sample gradients.
  - LT7: +0.069% / +0.034%.
  - Source: [arXiv 2508.20900](https://arxiv.org/html/2508.20900v1) [verified]
- **OneRec-Think:** GRPO with "Beam Candidate Reward Maximization" (a denser reward). Stay time +0.159%. — [alphaXiv 2510.11639](https://www.alphaxiv.org/overview/2510.11639v1) [secondary]
- **OneReason:** GRPO-style per-domain RL with a multiplicative reward (accuracy × diversity × reasoning quality), then RFT and multi-teacher on-policy distillation. Ads revenue +8.23%. — [alphaXiv 2606.06260](https://www.alphaxiv.org/audio/2606.06260) [secondary]
- **Multi-Decoder OneRec:** a KL-regularized policy-optimization expert for watch time. Day-7 retained users +0.19%. — [arXiv 2607.26500](https://arxiv.org/abs/2607.26500) [verified]
- **Cold-start reproducibility study:** adding RL to SFT slightly *reduced* item cold-start Recall@10 (OneRec -4.4%, TIGER -6.5%). — [arXiv 2603.29845](https://arxiv.org/html/2603.29845) [verified]
- **World-model RL for engagement:** counterfactual user-engagement simulation ([arXiv 2609.01067](https://arxiv.org/abs/2609.01067v1)) and future-state control ([arXiv 2609.30711](https://arxiv.org/abs/2609.30711v1)). These are early-stage; the abstracts give no retention magnitudes.

### Inferences
- Telecom "actions" are retention offers, plan recommendations and VAS offers: a small discrete set where the outcome has a delay of weeks to months. Contextual bandits or uplift modeling with a pretrained user encoder as state map better than sequence-level GRPO.
- **Concrete transferable idea 1:** the V2 *user-relative percentile reward*. For example, define an "engaged top-up" relative to the subscriber's own historical top-up distribution. This normalizes heterogeneity across ARPU tiers.
- **Concrete transferable idea 2:** a DPO-style preference loss over accepted vs rejected offers. This could align a generative "next-action" model with business value (margin, retention).
- Long-term-value claims in recsys RL rest on LT7 changes of hundredths of a percent at billion-user scale. At 10M users such effects would be statistically undetectable in an A/B test. This is an inference from the effect sizes; a power analysis was not done.

### Gaps
- No published RL or DPO work on generative models targets telecom retention or CLV.
- Original OneRec V1 IPA/DPO details were not re-fetched.

---

## Q6. Criticisms, costs, reproducibility, open-source

### Takeaway
The main caveats are as follows:
- Gains at academic scale are fragile.
- Semantic-ID GR collapses on true item cold-start.
- Scaling is weaker than LLM-style scaling unless data is curated (Meta's synthetic-data paper).
- Standalone generative rankers can underperform feature-rich production stacks (ARGUS, HSTU's interaction-only ablation).
- Costs are high: 65x–285x DLRM FLOPs, and LUM measured a 12–98x training slowdown for end-to-end GR.
Open-source options: Meta's generative-recommenders (HSTU) and OpenOneRec (1.7B/8B, partly released).

### Cited Findings
- **Cold-start reproducibility** (Shandong, Leiden, Amsterdam, Baidu; arXiv 2603.29845):
  - Item cold-start Recall@10 collapses. TIGER on Toys drops 0.0712→0.0031, on MicroLens 0.0816→0.0043, on Steam 0.0803→0.0038. OneRec on Toys drops 0.0802→0.0043.
  - Scaling Flan-T5 from small to XL gives only "marginal" gains.
  - Text identifiers trade warm accuracy for cold.
  - The study itself has weaknesses: only 133 cold items on Toys, and some table inconsistencies.
  - Source: [arXiv 2603.29845](https://arxiv.org/html/2603.29845) [verified]
- **eSASRec** (RecSys 2025, arXiv 2508.06450) argues that a well-configured SASRec remains a strong baseline. — [ACM DL](https://dl.acm.org/doi/10.1145/3705328.3759317) [found; numbers not read]
- **ARGUS:** HSTU 176M ≈ vanilla transformer 126M. No clear HSTU advantage. — [arXiv 2507.15994](https://arxiv.org/pdf/2507.15994) [verified]
- **OneReason:** admits that earlier "thinking modes" (OneRec-Think, OpenOneRec) did not beat non-thinking. — [alphaXiv 2606.06260](https://www.alphaxiv.org/audio/2606.06260) [secondary]
- **Compute costs:**
  - MTGR: 65x DLRM FLOPs, but about the same training cost and 12% lower inference cost after engineering. — [arXiv 2505.18654v3](https://arxiv.org/pdf/2505.18654v3) [verified]
  - HSTU: GR with 285x DLRM FLOPs. — [alphaXiv 2402.17152](https://www.alphaxiv.org/overview/2402.17152) [secondary]
  - OneRec: OPEX at 10.6% of the cascaded pipeline. — [alphaXiv 2506.13695](https://www.alphaxiv.org/overview/2506.13695) [secondary]
  - OneRec-V2: 94% compute cut vs V1. — [arXiv 2508.20900](https://arxiv.org/html/2508.20900v1) [verified]
  - LUM: end-to-end GR training 12–98x slower. — [arXiv 2502.08309](https://arxiv.org/html/2502.08309) [verified]
  - ARGUS: the 1B model was not taken online because of cost. — [arXiv 2507.15994](https://arxiv.org/pdf/2507.15994) [verified]
- **360Brew** (150B) was withdrawn from arXiv, and its claims are offline only. — [arXiv 2501.16450](https://arxiv.org/abs/2501.16450) [verified]
- **MTGR** reports internally inconsistent online numbers (table vs text). — [arXiv 2505.18654v3](https://arxiv.org/pdf/2505.18654v3) [verified]
- **Open source:**
  - HSTU: [meta-recsys/generative-recommenders](https://github.com/meta-recsys/generative-recommenders).
  - OpenOneRec: code Apache-2.0, weights under a separate license, "coming soon" for parts of the pipeline. Models 1.7B/8B on Qwen3. — [GitHub](https://github.com/Kuaishou-OneRec/OpenOneRec) [verified]
  - Hugging Face model: [OpenOneRec/OneRec-1.7B](https://huggingface.co/OpenOneRec/OneRec-1.7B).

### Inferences
- **For telecom, the HSTU code is useful mostly as an efficient sequence encoder** (jagged tensors, long sequences). The item-retrieval components are unnecessary. OpenOneRec's LLM-backbone models are overkill for about 100 items and are tuned to short-video, ads and products.
- **Reporting:** publications cite the HSTU +12.4% and OneRec numbers, but the most decision-relevant numbers for a 10M-user operator are ARGUS (+1.35%→+2.66% feature uplift into GBDT), Sber (+0.009 AUC, +1% NPV) and WeCogno (+0.7 to +2.1 AUC points).

### Gaps
- No independent third-party replication of HSTU's industrial scaling claims was found. No open-source MTGR, LUM, LLaTTE or GEM code was found (not searched exhaustively).

---

## Q7. Component-by-component transferability to telecom (synthesis)

### Takeaway
Overall verdict:
- **Transfers well:** pretrained event-sequence user encoders, action-as-token formulation, long-context histories, hybrid embedding-into-GBDT/DLRM, heterogeneous-token normalization, multi-task heads, async/batch upstream computation.
- **Partially transfers:** scaling-law methodology (as a sweep, not an expectation), outcome conditioning, reward-shaping ideas, LLM/text features for care and complaint text.
- **Does not transfer:** semantic IDs / RQ-VAE / RQ-Kmeans, beam search and constrained decoding, M-FALCON and real-time serving systems, end-to-end replacement of cascades, trillion- or billion-parameter scale, sequence-level GRPO for engagement.

### Cited Findings
- Semantic IDs are justified by huge, churning catalogs: YouTube used about 10M hash buckets for hundreds of millions of videos, and Kwai26 has 25.03M items with SIDs. — [arXiv 2306.08121](https://arxiv.org/html/2306.08121v2); [arXiv 2607.26500](https://arxiv.org/abs/2607.26500) [verified]
- Action-as-token: GenRank cut attention cost 75%, with +0.33% time spent. — [alphaXiv 2505.04180](https://www.alphaxiv.org/abs/2505.04180.md) [secondary]
- Keeping cross features is essential (MTGR). — [arXiv 2505.18654v3](https://arxiv.org/pdf/2505.18654v3) [verified]
- "Semantic features are a prerequisite for scaling" (LLaTTE). — [arXiv 2601.20083](https://arxiv.org/abs/2601.20083) [verified]
- Context length 512→8192 lifts feature uplift +1.01%→+2.77% (ARGUS). — [arXiv 2507.15994](https://arxiv.org/pdf/2507.15994) [verified]
- Fine-tuned sequence net + GBDT beats GBDT 19/21; frozen embeddings rarely help (WeCogno). — [arXiv 2611.18914](https://arxiv.org/html/2611.18914) [verified]
- Telecom GBDT churn models decay over time (F1 0.82→0.75→0.57), and network counters are weak predictors. — [arXiv 2606.04838](https://arxiv.org/pdf/2606.04838) [verified]

### Inferences (component table)

| Component | Source works | Transfer to telecom | Rationale / adaptation |
|---|---|---|---|
| Semantic IDs (RQ-VAE, RQ-Kmeans, SPM n-grams) | TIGER, YouTube SID, OneRec, OneReason | **Low** | About 100 plans/VAS fit in a plain embedding table or one-hot. Possible niche: tokenizing *high-cardinality side entities* (app IDs from DPI, cell IDs, device models, merchant/partner IDs, URLs) where YouTube's hashing-vs-SID trade-off does apply. |
| Generative retrieval / beam search / constrained decoding | TIGER, PLUM, OneRec, Multi-Decoder OneRec | **None** | No retrieval stage is needed. All products can be scored exhaustively. |
| Next-event pretraining on unified event stream | HSTU, Sber FM, ARGUS, Netflix FM | **High** | This is the core. Tokens are typed events (recharge, plan change, VAS sub/unsub, complaint, bill, usage-day summary) with attributes. Use CE for type and MSE/quantile for amounts and time gaps. |
| Action-as-token / action prediction | GenRank, HSTU interleaving, PinRec | **High** | Tasks map naturally to "next action ∈ {churn, upgrade, downgrade, VAS-X, top-up, complaint} within horizon." |
| Multi-token / windowed targets | Netflix FM, PinRec | **High** | Predicting all events in the next 30/60/90 days matches batch-scoring horizons and gives multi-task outputs jointly. |
| Heterogeneous-token normalization | MTGR GLN, OneTrans token-specific params | **High** | Telecom events vary widely in semantics and scale. |
| Keep tabular/cross features (hybrid) | MTGR, LUM, ARGUS, GEM, Sber | **High (essential)** | Telecom's tabular features (tenure, contract, ARPU, device, credit, QoE index) carry most of the signal today. |
| Upstream user encoder → GBDT/DLRM features | LUM, LLaTTE, ARGUS, Netflix, Sber | **High** | Easiest to deploy with batch scoring. Fine-tune per task rather than using frozen embeddings (WeCogno). |
| Unified single transformer over seq + tabular | OneTrans, RankMixer, MTGR | **Medium** | A second step once a hybrid baseline exists. Needs good numeric-feature tokenization. |
| Long context (thousands of events, years) | LUM, ARGUS, GEM pyramid, Netflix sparse attention | **Medium-High** | Daily aggregation keeps length manageable (365–730 tokens/yr per stream). Raw CDR would need compression, as in OneRec's lifelong-history compression. |
| Scaling laws (Wukong, HSTU, LLaTTE, 2311.11351) | Meta, Kuaishou, RUC | **Medium (as methodology)** | Run small sweeps (3M→150M). Do not expect billion-scale benefits at 10M users. Corpus size is comparable to ARGUS/Sber, which deployed 126M/42M. |
| MoE / lazy decoder / M-FALCON / RecoGEM / KV caching | OneRec-V2, HSTU, RecoGEM, OneTrans | **Low** | These are online-latency optimizations. Batch scoring tolerates heavier compute. MoE could matter only for multi-region or multi-brand operators. |
| RL alignment (GRPO/ECPO/GBPO/DPO) | OneRec family | **Low-Medium** | Use reward-shaping ideas (user-relative percentiles) and DPO over offer accept/reject. Retention optimization should use uplift/causal or bandit methods over offers. |
| Reasoning / CoT / LLM backbones | OneRec-Think, OneReason, OpenOneRec, 360Brew, PLUM | **Low** (except text) | LLM value lies in *care/complaint transcripts, tickets, SMS keywords* as features, not in reasoning over about 100 items. |
| Synthetic data curricula | Meta 2602.07298 | **Medium (exploratory)** | Possibly useful for rare events (complaint, port-out) via augmentation, but unproven outside recsys. |
| User world models / simulators | UA-TWM, 2609.01067 | **Low-Medium (future)** | For offline evaluation of retention-offer policies, not for propensity scores. |

Expected-gain calibration (inference): over a strong GBDT with point-in-time window aggregates, expect about +0.5 to +2 AUC points from a hybrid pretrained-sequence approach, larger for low-label tasks (complaint, rare VAS) and smaller for churn if the existing feature set is already rich. Gains in the high single digits are not supported by evidence from comparable-scale, feature-rich domains.

### Gaps
- No primary telecom-specific generative or foundation-model deployment with published numbers was found. All telecom transfer claims are analog-based (finance: Sber, WeCogno; music: ARGUS) and should be validated with an internal paired, label-budgeted, point-in-time evaluation.
