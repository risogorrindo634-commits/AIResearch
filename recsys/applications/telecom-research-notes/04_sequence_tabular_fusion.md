# Fusing sequential behaviour with tabular features for telecom user-level prediction: tabular DL vs GBDT, tabular foundation models, fusion architectures, graph features, interpretability

Scope: telecom operator. Tabular data: billing, ARPU, tenure, contract, device, demographics, network QoE KPIs. Sequences: calls, SMS, data, app usage, top-ups, complaints. Research date: 2026-12-03. All numbers below come from primary sources (arXiv/HTML/PDF) fetched during this session unless flagged. A third-party leaderboard mirror (codesota) is flagged where used.

---

## Q1. GBDT vs deep tabular learning: what is the 2025–2026 consensus?

### Takeaway
The evidence moved in stages. In 2021–2022, GBDT clearly won. In 2023, McElfresh found the "NN vs GBDT" debate overemphasised, with CatBoost still best on average. In 2024–25, tuned and ensembled MLP-family models (RealMLP, TabM, MLP-PLR) reached GBDT parity, and on TabArena they edged ahead only when post-hoc ensembling is used. By 2026, tabular foundation models top IID leaderboards up to roughly 100K–1M rows. On data with temporal shift, grouped structure or large size (the telecom situation), tuned GBDTs and MLPs with numeric embeddings are still the strongest or tied. For a 10M+ subscriber base with time-based splits, GBDT remains the default backbone. MLP-PLR/TabM is a viable second model and is required if the sequence encoder is trained end-to-end.

### Cited Findings
**Classic evidence (GBDT wins)**
- Shwartz-Ziv & Armon (2021/22): 11 datasets; TabNet, NODE, DNF-Net and 1D-CNN each did best mainly on datasets from their own papers. Average relative degradation versus the per-dataset best: full ensemble 2.32%, XGBoost 3.4%, 1D-CNN 7.5%, TabNet 10.5%, DNF-Net 11.8%, NODE 14.2%. The ensemble of deep models plus XGBoost was best, and XGBoost needed far less tuning. — [arXiv 2106.03253](https://ar5iv.labs.arxiv.org/html/2106.03253)
- Grinsztajn et al. (NeurIPS 2022 D&B): 45 datasets in the medium regime (training sets capped at about 10K samples), with about 20,000 compute hours of HPO. Tree models (RF, GBT, XGBoost) beat MLP, ResNet, FT-Transformer and SAINT at every random-search budget. The paper gives three reasons: (1) NNs are biased toward overly smooth functions and fit irregular targets poorly; (2) MLPs are not robust to uninformative features; (3) rotation invariance is harmful. The authors suggest embedding layers help because they break rotation invariance. — [arXiv 2207.08815](https://ar5iv.labs.arxiv.org/html/2207.08815)
- McElfresh et al. (NeurIPS 2023 D&B): 19 algorithms (3 GBDT, 11 NN, 5 baselines), 176 OpenML classification datasets (32 to 1,025,009 rows), 538,650 trained models. On 98 datasets that every method finished, CatBoost has the best mean rank (5.50 in Table 1; the text says 5.06, which is an internal inconsistency) and TabPFN is 5.89. TabPFN ranks best on the 57 datasets with ≤1,250 rows (rank 4.88). Light HPO of a GBDT matters more than the choice between NN and GBDT for about one-third of datasets. GBDTs are "much better than NNs at handling skewed or heavy-tailed feature distributions", and also on larger datasets, high rows/feature ratios and class imbalance. — [arXiv 2305.02997](https://arxiv.org/html/2305.02997v4)

**Numerical-feature embeddings (the key enabler for DL)**
- Gorishniy et al. (NeurIPS 2022) propose piecewise-linear encoding (PLE, with quantile or target-tree bins) and periodic embeddings (sin/cos with trainable frequencies). PLR = ReLU∘Linear∘Periodic. With these embeddings, a plain MLP performs on par with attention models and closes much of the gap to GBDT on GBDT-friendly tasks (11 datasets, 9.9K–1.2M rows, 15 seeds). — [arXiv 2203.05556](https://ar5iv.labs.arxiv.org/html/2203.05556)
- TabM (Gorishniy et al., ICLR 2025): an MLP with BatchEnsemble-style parameter-efficient ensembling (k=32 implicit sub-MLPs sharing most weights) plus piecewise-linear embeddings. On 46 datasets (1.8K–723K training rows, median about 12K, including 8 TabReD time-split datasets) it is reported as the best tabular DL model and better than FT-Transformer. The authors call attention- and retrieval-based models less practical. — [arXiv 2410.24210](https://arxiv.org/html/2410.24210v3)

**Industrial and time-split evidence (most relevant to telecom)**
- TabReD (ICLR 2025): 8 industry-grade datasets with time-based splits (e.g. HomeCredit Default 381K of 1.5M rows and 696 features; Maps Routing 1,026 features; up to 10.6M rows in full). Average rank: MLP-PLR ensemble 2.4, XGBoost 2.9, LightGBM 3.1, CatBoost 3.4. Retrieval models degrade: TabR 6.0, ModernNCA 5.6. XGBoost's margin over MLPs shrinks under time splits compared with random splits, and random splits give overly optimistic estimates and can reorder methods. — [arXiv 2406.19380](https://arxiv.org/html/2406.19380v4)

**2025–2026 benchmarks**
- TabArena v0.1 (NeurIPS 2025 D&B): 51 datasets curated from 1,053 (500–250K training rows), 16 models. CatBoost ranks first under conventional tuning. With post-hoc ensembling of tuned configurations, TabM, LightGBM and RealMLP lead, and each would fall below CatBoost without it. The authors say deep learning "has caught up" only under larger time budgets with ensembling, and call GBDT vs DL a false dichotomy because ensembles across families beat both. TabPFNv2 leads on datasets with ≤10K rows and ≤500 features. — [TabArena paper](https://papers.neurips.cc/paper_files/paper/2025/file/1697e3fb412da11dc9488249f9e7bbc9-Paper-Datasets_and_Benchmarks_Track.pdf)
- TabArena v0.1.4 snapshot (2026-06-10, via a third-party mirror, so treat as secondary). Elo: AutoGluon 1.5 extreme 1695; TabPFN-3 1673; TabPFN-2.6 1624; RealTabPFN-2.5 (T+E) 1600; TabICLv2 1596; RealMLP (T+E) 1513; TabDPT 1459; TabM (T+E) 1447; LightGBM (T+E) 1433; CatBoost (T+E) 1417; ModernNCA 1390; XGBoost (T+E) 1375; LimiX 1361; EBM 1272; RF 1171; linear 962. The page notes that without post-hoc ensembling CatBoost beats the tuned NNs ranked above it. — [codesota mirror](https://www.codesota.com/tasks/tabular-ml)
- The TabPFN-3.5 report (Sept 2026, vendor-authored) gives a later TabArena Elo: TabPFN-3.5-Thinking 1910, TabPFN-3.5 1866, TabFM+ 1823; tuned and ensembled LightGBM 1404, CatBoost 1394, XGBoost 1352. TabArena now has 89 entries. These Elo values are on a different scale and snapshot from the codesota figures, so compare within a source only. — [arXiv 2609.17895](https://arxiv.org/pdf/2609.17895)
- BeyondArena / "Beyond IID" (NeurIPS 2026): 142 datasets and 11 models covering IID, temporal and grouped tasks. Open-source TFMs are competitive or best up to about 100K rows. Tree-based and DL models still dominate on grouped or large data. — [arXiv 2606.30410](https://arxiv.org/abs/2606.30410). The TabPFN-3.5 report concedes that on full BeyondArena, tuned and ensembled MLPs keep the best scores on grouped, temporal and large datasets. — [arXiv 2609.17895](https://arxiv.org/pdf/2609.17895)

### Inferences
- **Consensus at end of 2026.** (a) For datasets ≤100K rows under IID splits, TFMs (TabPFN-3/3.5, TabICLv2) are state of the art. (b) For large, time-shifted, grouped industrial data, GBDT (LightGBM/CatBoost) and MLP-PLR/TabM/RealMLP are roughly tied and best. (c) Cross-family ensembles beat any single family. Telecom churn and propensity on 10M+ subscribers with monthly time splits falls in regime (b).
- **Older architectures.** TabNet, SAINT, NODE and vanilla FT-Transformer are no longer reasonable first choices. They are beaten by MLP+embeddings (TabM/RealMLP) at lower cost. Retrieval models (TabR, ModernNCA) are risky under temporal drift, which matters for telecom because tariff changes, promotions and seasonality shift distributions.
- **Telecom features.** ARPU, data volume and top-up amounts are heavy-tailed, which favours GBDT per McElfresh. Any NN branch should use PLE/PLR embeddings or quantile transforms.

### Gaps
- I could not fetch RealMLP's (Holzmüller et al., NeurIPS 2024) or ModernNCA's own papers, or the TALENT benchmark paper, for exact numbers. TALENT figures (274/300 datasets) come only through the TabPFN-3.5 and TabICLv2 reports.
- I did not fetch the original FT-Transformer (Gorishniy 2021), SAINT or TabNet papers. Their standing is inferred from Grinsztajn, Shwartz-Ziv and TabM.
- I found no benchmark that is specifically telecom-churn and uses 10M+ rows with time splits.

---

## Q2. Tabular foundation models: capabilities, limits, and relevance for 10M+ rows

### Takeaway
TFMs advanced quickly from TabPFN v2 (≤10K rows) to TabPFN-2.5 (50K–100K), then TabPFN-3 (1M rows × 200 features), TabPFN-3.5 (1M rows × 6,000 features) and TabICLv2 (1M × 500 with offloading). On IID benchmarks they lead. For a 10M+ subscriber operator they are not a drop-in replacement, for four reasons: quadratic latency above about 128K context rows; licences that prohibit commercial or production use of open weights for TabPFN-2.5/3/3.5; weaker results on temporal, grouped or large data; and GPU cost. Realistic uses are distillation into an MLP or tree ensemble, small segments (e.g. enterprise/B2B accounts, new-product launches), fast baselining, and sub-sampled context. LLM-based tabular models (TabuLa-8B, TableGPT2) suit few-shot work and serialising tables into an LLM, not large-scale scoring.

### Cited Findings
- **TabPFN v2 (Nature, Jan 2025)**
  - Validated up to 10,000 samples, 500 features and 10 classes.
  - Pre-trained on about 130M synthetic datasets (about 2 weeks on 8 RTX 2080 Ti GPUs).
  - Default runtime is 2.8 s for classification and 4.8 s for regression. It beats baselines tuned for 4 hours, a claimed 5,140× speedup for classification and 3,000× for regression.
  - Normalised ROC AUC: TabPFN 0.939 default vs CatBoost 0.752 default; 0.952 vs 0.822 when both are tuned.
  - Limitations: inference is slower than CatBoost (0.2 s per sample on GPU vs 0.0002 s for CatBoost at 10K×10), memory grows linearly with data, and larger or non-smooth datasets may favour GBDT.
  - SHAP is supported.
  - — [Nature paper PDF](https://www.mimuw.edu.pl/~lukaskoz/teaching/dav/labs/lab_TabPFN/s41586-024-08328-6-1.pdf); [PubMed](https://pubmed.ncbi.nlm.nih.gov/39780007/)
- **TabPFN-2.5 (Nov 6, 2025)**
  - Designed for ≤50K rows and 2K features (20× the data cells of v2), with results reported up to 100K rows.
  - Default TabPFN-2.5 wins 100% of classification datasets ≤10K rows against default XGBoost, and about 87% (classification) and 85% (regression) up to 100K rows. On internal data ≤50K rows it beats LightGBM, XGBoost and CatBoost tuned for 1 hour.
  - A distillation engine converts it into a dataset-specific MLP or tree ensemble that preserves "most of its accuracy" at orders-of-magnitude lower latency (no exact numbers given).
  - The licence prohibits commercial or production use, including "internal commercial decisions", without an enterprise licence or API.
  - — [arXiv 2511.08667](https://arxiv.org/html/2511.08667v2)
- **TabPFN-3 (May 2026)**
  - About 53M parameters (vs about 11M for 2.5), trained on more than 8T tokens.
  - Benchmarked up to 1M rows × 200 features, 100K × 2,000, or 1K × 20,000. Fits 1M rows on one H100 using row-chunking.
  - Up to 20× faster than 2.5. Cached prediction takes about 0.1–3 ms per test point; fit-with-cache at 1M rows takes about 107 s; the KV cache is about 7 GiB per estimator at 1M rows (8 estimators by default).
  - KV caching makes SHAP up to 120× faster (1.08 s per row at 200K×500).
  - Reported to beat GBDT baselines tuned for 8 hours on datasets up to 1M rows × 200 features. TabPFN-3-Plus (Thinking) is said to beat all non-TabPFN models by more than 200 Elo (420 on the largest subset).
  - Distillation into an MLP or tree ensemble runs on CPU at sub-ms latency.
  - Weights are research and internal-evaluation only; Plus/Thinking are available via API or enterprise licence (SageMaker, Azure AI Foundry).
  - Related variants: TabPFN-TS-3 (time series) and TabPFN-REL (relational, SOTA on RelBench v1).
  - — [arXiv 2605.13986](https://arxiv.org/html/2605.13986v2)
- **TabPFN-3.5 (Sept 14, 2026)**
  - About 220M parameters (Fast variant about 84M). Supports 1M rows × 6,000 features.
  - Ranked first on 7 benchmarks: TabArena 1/89, TALENT 1/37 (average rank 2.95 vs TabPFN-3 4.48 and TabICLv2 5.35), BeyondArena 1/29, and others. Mean win rate is 78% against other TFMs and 89% against non-TFMs. TabArena win rate vs RealMLP is 96%; TALENT win rate vs CatBoost is 91%.
  - Up to 2× slower than TabPFN-3 on large training sets. Latency is quadratic in training rows above 128K.
  - Weights restrict commercial and production use.
  - Self-reported limitation: on BeyondArena, tuned and ensembled MLPs still win on grouped, temporal and large datasets.
  - — [arXiv 2609.17895](https://arxiv.org/pdf/2609.17895)
- **TabICLv2 (ICML 2026)**
  - About 28M parameters. Processes 1M rows × 500 features in under 450 s with disk offloading (<24 GB CPU, <50 GB GPU RAM).
  - Untuned, it beats RealTabPFN-2.5 (tuned, ensembled and real-data fine-tuned) on TabArena and TALENT. It is up to 10.6× faster than TabPFN-2.5 on GPU at 50K rows and 11.8× on CPU at 10K.
  - Pre-training cost is about 24.5 H100 GPU-days. Code (inference, pre-training, prior) is open.
  - Authors' caveat: "datasets with millions of samples remain challenging"; distribution-shift handling is left to future work.
  - — [arXiv 2602.11139](https://arxiv.org/html/2602.11139)
- **CARTE (ICML 2024)**: each row becomes a star graphlet, with column names and string entries embedded by a language model; pre-trained on YAGO3. Across 51 datasets and 42 baselines it consistently wins in small-n settings, especially tables with strings and transfer across loosely related tables. — [arXiv 2402.16785](https://arxiv.org/html/2402.16785v2)
- **TabuLa-8B (NeurIPS 2024)**: Llama-3-8B fully fine-tuned on the T4 corpus (about 4M tables, 2.1B rows, about 100B tokens; trained on about 8B). With 1–32 shots it beats XGBoost and TabPFN by 5–15 pp (abstract) or 5–20 pp (Section 5.4); 1-shot accuracy matches 16-shot XGBoost/TabPFN on UniPredict. Limits: 8,192-token context, wide tables do not fit, expensive to serve, and fairness concerns. — [arXiv 2406.12031](https://arxiv.org/html/2406.12031v2)
- **TableGPT2 in telecom**: the GTS-LUM telecom model (Huawei) uses TableGPT2 as the encoder for structured subscriber tables (plans, devices, location) before fusing them through a Q-Former. — [arXiv 2504.06511](https://arxiv.org/html/2504.06511v1)

### Inferences
- **Where TFMs fit for a 10M+ base.** (1) Sub-population models, such as B2B, enterprise, roaming and new 5G-plan users with ≤100K labels. (2) Rapid prototyping and feature-value screening. (3) Teacher-to-student distillation into a deployable MLP or GBDT. (4) Sub-sampling of context rows. Full-population daily scoring of 10M+ users with a 1M-row context is technically possible with TabPFN-3 caching (about 0.1–3 ms per row), but legal licensing and time-shift robustness are the binding constraints, not compute.
- **Licensing is a procurement issue.** An operator using TabPFN-2.5/3/3.5 open weights for production churn decisions would violate the licence. Budget for an enterprise licence or use TabICLv2, whose code is open; its weight licence was not verified in this session.
- **Sequences.** TFMs do not consume raw behavioural sequences. Sequence information must be pre-aggregated or embedded as columns, so they are a tabular-head option, not a fusion solution.

### Gaps
- I did not verify TabICLv2's weight licence. TabICL v1 is believed to be BSD-3, but that was not checked here.
- No independent (non-vendor) replication of TabPFN-3/3.5 at 1M rows on time-split industrial data was found.
- Exact latency and accuracy-retention numbers for TabPFN distillation are not published in the reports read.
- Mitra, LimiX and TabDPT papers were not fetched. Only their leaderboard Elo is known, from the secondary source.

---

## Q3. Fusion strategies for sequence + tabular: early, late, joint, stacking, feature-interaction networks, rows-as-tokens, Q-Former

### Takeaway
Reported gains rank roughly as follows: joint end-to-end fusion beats early fusion, which beats late fusion and stacking, which beats tabular-only. The absolute gains are small in AUC terms but economically large. Nubank's nuFormer reports +1.25% relative AUC over a 291-feature LightGBM baseline, compared with +0.97% for late fusion, and joint fusion beats early fusion by 0.51% on identical inputs. Out-of-fold (OOF) stacking of a sequence model's probability into a tabular model is the cheapest step with documented gains (Mena et al.: top-decile lift 3.96 to 4.21, +6% over aggregated-RFM features). Self-supervised sequence embeddings (CoLES) fed to LightGBM match hand-crafted aggregates. Rows-as-tokens transformers (TabBERT, UniTTab) beat XGBoost on tsfresh features in small or medium benchmarks. At recommender scale, DCNv2 is a weak interaction backbone compared with Wukong and RankMixer.

### Cited Findings
**Stacking / OOF sequence probability into a tabular model (late-ish fusion)**
- Mena, De Caigny, Coussement et al. (2019): a European financial-services churn task with 938 churners vs 384,733 non-churners (0.243%) and 36-month RFM sequences. An LSTM on RFM sequences produces out-of-fold probabilities that feed a logistic regression on static features (demographics, relationship, contact).
  - Static only: AUC 0.746, top-decile lift 3.350.
  - Static + aggregated RFM: 0.768 / 3.964.
  - Static + LSTM probability: 0.775 / 4.211; EMPC 0.012 vs 0.006.
  - Static + LSTM probability + aggregated RFM: AUC 0.779, lift 4.186.
  - LSTM alone: 0.741 / 4.101.
  - Lift is +25.7% over static-only and about 6% over aggregated RFM.
  - — [arXiv 1909.11114](https://arxiv.org/pdf/1909.11114)

**Self-supervised sequence embeddings as GBDT features (early fusion with a frozen encoder)**
- CoLES (Sber, SIGMOD 2022): contrastive self-supervised embeddings of event sequences fed into LightGBM perform "on par and sometimes even better than manually engineered features". On Churn (1M transactions, 10K clients), hand-crafted LightGBM has AUROC 0.825; the CoLES default configuration has 0.823 in cross-validation. On Age, accuracy is 0.631 hand-crafted vs 0.639 CoLES. Deployed at Sber with claimed "hundreds of millions of dollars yearly" gains. — [arXiv 2002.08232](https://ar5iv.arxiv.org/html/2002.08232)

**Joint end-to-end fusion (nuFormer, Nubank, 2025)**
- Encoder: a GPT-style decoder (24 layers, 24M or 330M parameters, NoPE, FlashAttention) pre-trained by next-token prediction on about 500B tokens.
- Tokenisation: each transaction becomes special tokens (amount sign, 21 amount buckets, month, day, weekday) plus BPE text, about 14 tokens per transaction versus about 55 for text-only serialisation.
- Fine-tuning: LoRA (r=64).
- Tabular branch: DCNv2 with PLR numerical embeddings (dim 8, 48 frequencies), categorical embeddings, a low-rank cross network and a [1024, 512, 256, 128] deep network. DCNv2+PLR alone is +0.08% over LightGBM.
- Fusion: the normalised transformer embedding is concatenated with the tabular embedding and passed to an MLP, trained end-to-end. GBDT cannot pass gradients back, which is why a neural tabular branch is used.
- Data and target: 203M training rows, 2M test rows; credit default (65+ days late at 6 months).
- Headline result: +1.25% relative AUC over the 291-feature LightGBM, vs +0.97% for late fusion (LightGBM or DCNv2). Described as about 3× a typical model-launch lift and stable over a 6-month out-of-time window.
- Other tasks: credit default market 2 +1.81% AUC; lending +2.23% AUC; income +7.54% F1; spend +6.85% R².
- Ablation (10M rows, 1,024 context), relative to joint fusion: tabular only −0.96%; transformer only −2.83%; early fusion −0.51%.
- Scaling: the 24M model is +0.37% and the 330M model +0.62% over baseline. Longer context and more data help, and larger models gain more.
- Feature pruning: 90% of the hand-crafted transaction features became redundant.
- Online and serving: deployed to more than 100M users with +32% on a long-term surrogate metric online. Daily batch inference takes about 5 h on 60 A100s.
- Data sources: adding a low-signal source (C) can hurt by crowding the context window.
- — [arXiv 2507.23267](https://arxiv.org/pdf/2507.23267)

**Rows-as-tokens (hierarchical tabular transformers)**
- UniTTab (MLJ 2025): a field transformer (1 layer) embeds each row and a 12-layer sequence transformer models the rows. Row-type-specific projections handle heterogeneous event types, e.g. 3 row types with 5/8/7 fields, analogous to call/SMS/data/top-up records. Numbers use sinusoidal encoding. Pre-training is masked-token with neighbourhood label smoothing.
- UniTTab results on bank churn (RBAT): F1 0.604 vs TabBERT 0.526, XGBoost 0.485 and CatBoost 0.483 (GBDTs use tsfresh features). Loan default (PKDD'99): 0.673 vs TabBERT 0.620 vs XGBoost 0.608. On tiny PKDD without pre-training, XGBoost wins.
- Caveats: static and demographic fields are not modelled separately, and GBDT baselines use generic tsfresh features, not expert aggregates.
- — [arXiv 2302.06375](https://arxiv.org/html/2302.06375v4)
- TabBERT (Padhi et al., 2021) is the hierarchical-BERT predecessor. — [arXiv 2011.01843](https://arxiv.org/pdf/2011.01843)

**Q-Former / LLM-based fusion in telecom (GTS-LUM, Huawei, 2025)**
- Data: 193,799 training users from an unnamed operator, average sequence length about 4,800 events over 3 months (calls, data, service interactions), plus characteristic tables and behaviour co-occurrence graphs.
- Encoders and fusion: tables are encoded with TableGPT2 and graphs with Node2Vec. Both feed a Q-Former whose learnable queries cross-attend to these business features and align them with semantic IDs (BGE-M3 plus spectral clustering). Each day is split into 15-minute time IDs. The target is placed at the front of the sequence ("target-aware"). TinyLlama-1.1B is the frozen decoder. Training ran on 200 Ascend 910B2 NPUs.
- Task and results: only OTT-service recommendation is reported (Recall/NDCG), not churn. GTS-LUM averages +107.86% over HSTU-1B and +31.38% over HLLM-1B (R@5 2.09 to 4.94).
- Ablations: removing the Q-Former drops R@5 from 4.94 to 4.34. Target placement gives R@5 3.78 (front) vs 3.43 (end) vs 3.13 (none).
- — [arXiv 2504.06511](https://arxiv.org/html/2504.06511v1)

**Feature-interaction networks that ingest sequence embeddings (recommender scale)**
- Wukong (Meta, ICML 2024): stacked factorisation-machine blocks. On public datasets the gains over DCNv2 and MaskNet are small (e.g. TaobaoAds AUC 0.6488 vs DCNv2 0.6457). On internal data (146B samples, 720 features) it scales across two orders of magnitude past 100 GFLOP/example (about 0.1% LogLoss per 4× compute). DCNv2 needs about 40× the compute to match, and DCNv2, AutoInt+ and MaskNet hit instability or memory limits. — [arXiv 2403.02545](https://arxiv.org/html/2403.02545v4)
- RankMixer (ByteDance, 2025): features are grouped into tokens, including a sequence-module embedding. Multi-head token mixing replaces attention, with per-token FFNs and sparse MoE. Offline AUC gain over an 8.7M-parameter DLRM-MLP: DCNv2 +0.13%, Wukong +0.29%, HiFormer +0.48%, RankMixer-100M +0.64%, RankMixer-1B +0.95%. Online on Douyin: active days +0.3%, duration +1.08%. MFU rose from 4.5% to 45%. — [arXiv 2507.15551](https://arxiv.org/html/2507.15551v3)

**Related finance foundation models (context only)**
- Revolut's PRAGMA (2026) is a banking foundation model in the same vein as nuFormer. It was not fetched, so no numbers are given. — [arXiv 2604.08649](https://arxiv.org/html/2604.08649)

### Inferences
**Recommended fusion ladder for a telecom operator**, in increasing cost and expected gain:
- **L0.** GBDT on hand-crafted windowed aggregates: 7/30/90-day counts, trends, ratios and recency for calls, SMS, data, app, top-up and complaints. This is the baseline.
- **L1.** Add OOF probabilities and/or a self-supervised sequence embedding (CoLES-style or a small transformer) as GBDT columns. Expect lift gains of a few percent (Mena: +6% top-decile lift over aggregate features).
- **L2.** Late fusion that blends a GBDT with a separate sequence model.
- **L3.** Joint fusion: a neural tabular branch (DCNv2/TabM/MLP with PLR embeddings) plus a sequence transformer, trained end-to-end (nuFormer pattern). Expect a further 0.3–0.5% relative AUC over late fusion and the ability to prune most hand-crafted sequence aggregates.
- **L4.** Pre-trained user foundation models with a Q-Former, or rows-as-tokens with an LLM (GTS-LUM, UniTTab), when there are many downstream tasks to amortise the cost.

**Other inferences**
- **Tokenisation.** For telecom event logs, nuFormer-style compact categorical tokenisation (event type, bucketed volume and duration, time-of-day and weekday, cell or app ID) is more context-efficient than text serialisation (about 4× in nuFormer). UniTTab-style row-type projections handle heterogeneous CDR, xDR, top-up and complaint schemas.
- **Choosing the interaction backbone.** For a few hundred tabular features, DCNv2 with PLR embeddings or TabM suffices (nuFormer DCNv2 ≈ LightGBM +0.08%). Wukong and RankMixer pay off only at recommender-scale data and compute.
- **Context budget.** Do not pile all event sources into the sequence window. nuFormer found a weak source hurts by crowding the context, so source selection or per-source encoders matter.

### Gaps
- No telecom-specific published joint-fusion churn result with exact AUC was found. GTS-LUM reports recommendation only.
- I did not find the CoLES "embeddings + hand-crafted combined" numbers in the fetched portion of the paper.
- EHR multimodal static+temporal fusion papers were not fetched in this session.
- PRAGMA (Revolut) numbers were not extracted.
- Exact AUCs for nuFormer scaling (context-length figures) appear only in plots.

---

## Q4. Graph and social-network features for churn, and how to fuse them with sequences

### Takeaway
Call-graph features are among the best-documented sources of lift in telecom churn. SyriaTel's production model went from AUC 84% (statistical features only) to 93.3% with SNA features added in XGBoost, on 10M customers and a 2.5B-edge CDR graph. Óskarsdóttir et al.'s 8-telco study recommends a non-relational learner enriched with network features: no collective inference, binary weights, undirected graph. Per-dataset gains in that study are uneven. GNN churn papers are mostly small (e.g. a 7,043-row IBM Telco thesis) and weak evidence. For fusion, the practical pattern is to compute graph features or embeddings (degree, PageRank, churned-neighbour share, Node2Vec/GraphSAGE) as tabular columns, as SyriaTel did, or as a token or query input to the fusion model, as GTS-LUM did with Node2Vec into its Q-Former.

### Cited Findings
- **SyriaTel (Ahmad, Jafar, Aljoumaa, J. Big Data 2019)**
  - Data: about 70 TB on HDFS, 9 months, about 10M customers, about 10,000 raw columns reduced to more than 2,000 features. The social graph from 4 months of CDR has about 15M nodes and more than 2.5B edges. Training sample: 5M customers (300K churners).
  - SNA features: in/out-degree, neighbour connectivity, weighted PageRank, weighted SenderRank, social power factor, betweenness, local clustering coefficient, and max Jaccard/cosine similarity to SyriaTel and to MTN (competitor) customers.
  - Model: XGBoost with 180 trees on Spark. AUC is 84% with statistical features only, 75.3% with SNA only, and 93.3% combined.
  - — [arXiv 1904.00690](https://arxiv.org/pdf/1904.00690)
- **Óskarsdóttir et al. (Expert Syst. Appl. 2017)**
  - Data: 8 CDR datasets from telcos worldwide, e.g. Belgium 1.41M customers at 4.4% churn, North America 1.57M at 0.71%, Europe 4.33M at 8.5%. Nodes are in-network customers only, with call edges optionally time-decayed by e^(−γt).
  - Methods: 24 relational-learner and collective-inference combinations.
  - Conclusion: the best setup is a non-relational learner plus network variables, no collective inference, binary weights, undirected.
  - Caveat: the fetched figure data shows mixed per-dataset changes when relational-learner scores are added to network features (logistic regression up to +0.33 AUC on BP1; random forest −0.18 on BC2). The study had no local (non-network) features, which the authors note as a limitation.
  - — [arXiv 2001.06701](https://arxiv.org/pdf/2001.06701)
- **GNN + XGBoost hybrid (NCI MSc, 2025)**: GraphSAGE produces 32-dimensional embeddings over a customer-attribute similarity graph (not a call graph) on the 7,043-row IBM Telco dataset, feeding XGBoost: AUC ≈ 0.936, F1 ≈ 0.863. The baseline is not given in the abstract. This is weak evidence: a toy dataset and a non-CDR graph. — [NORMA@NCI](https://norma.ncirl.ie/9871/)
- **Other graph-churn work** (not fetched): tcc2vec, RFM-informed representation learning on call graphs (Information Sciences 2019), and "Churn prediction methods based on mutual customer interdependence" (J. Comput. Sci. 2022). — [tcc2vec](https://www.sciencedirect.com/science/article/abs/pii/S0020025519301537); [ScienceDirect 2022](https://www.sciencedirect.com/science/article/abs/pii/S187775032200299X)
- **Graph fusion via Q-Former (GTS-LUM)**: Node2Vec embeddings of a behaviour co-occurrence graph enter the Q-Former alongside TableGPT2 table embeddings, cross-attended by learnable queries rather than concatenated. — [arXiv 2504.06511](https://arxiv.org/html/2504.06511v1)
- **TabPFN-REL**: an in-context relational (multi-table) model reported as SOTA on RelBench v1 and RelArena-α (vendor claim). — [arXiv 2605.13986](https://arxiv.org/html/2605.13986v2); [arXiv 2609.17895](https://arxiv.org/pdf/2609.17895)

### Inferences
- **Graph features to build first** for telecom: churned-neighbour share or count over the last N days (social contagion), weighted PageRank, degree split by on-net and off-net, share of calls to competitor numbers (SyriaTel's MTN similarity), and Node2Vec/GraphSAGE embeddings. Feed them to a GBDT (L1) or as an extra branch or token in joint fusion (L3).
- **Temporal graph features** (e.g. degree trend, loss of key contacts) can be added to the event sequence as periodic snapshots. This connects graph and sequence modelling without a full temporal GNN.
- **Label leakage.** Neighbour-churn features must use only churn events before the score date.

### Gaps
- No large-scale (≥1M users) published telecom GNN churn result with a call graph and exact lift over a GBDT plus SNA baseline was found.
- The Óskarsdóttir local+network combined numbers are not available, because the paper lacks local features.

---

## Q5. Interpretability of fused models for retention teams

### Takeaway
GBDT with SHAP remains the most operationally mature explanation stack. If sequence information enters as OOF probabilities or embedding columns (L1/L2), SHAP explains the tabular drivers but the sequence column is opaque. Joint fusion (L3/L4) needs gradient-based attribution such as integrated gradients over event tokens. Raw attention weights should not be presented as explanations. TFMs now support SHAP (TabPFN-3 makes SHAP up to 120× faster with KV caching). nuFormer reports no attribution method.

### Cited Findings
- TabPFN supports SHAP and is described as learning "simple, interpretable feature relationships". — [Nature 2025](https://www.mimuw.edu.pl/~lukaskoz/teaching/dav/labs/lab_TabPFN/s41586-024-08328-6-1.pdf)
- TabPFN-3: KV caching makes SHAP up to 120× faster (1.08 s per test row at 200K×500). — [arXiv 2605.13986](https://arxiv.org/html/2605.13986v2)
- nuFormer provides no explicit explainability method. Joint fusion made 90% of hand-crafted transaction features removable, which shrinks the explainable surface area. — [arXiv 2507.23267](https://arxiv.org/pdf/2507.23267)
- Jain & Wallace (NAACL 2019), "Attention is not Explanation": attention weights often do not correlate with gradient or leave-one-out importance, and very different attention distributions can yield the same prediction. — [arXiv 1902.10186](https://arxiv.org/pdf/1902.10186). Wiegreffe & Pinter ("Attention is not not Explanation") counter that this depends on the definition of explanation and the test. — [arXiv 1908.04626](https://arxiv.org/pdf/1908.04626)
- Gradient-based attribution for transformers continues to be developed (e.g. context-aware layer-wise integrated gradients, 2026). — [arXiv 2602.16608](https://arxiv.org/html/2602.16608v1)
- The PLE encoding is described as "interpretable" (bin-based), which helps relate the NN branch's numerical inputs to business thresholds. — [arXiv 2203.05556](https://ar5iv.labs.arxiv.org/html/2203.05556)

### Inferences
**Recommended explanation stack for retention**
1. The production scorer is a GBDT, or a fusion model with a GBDT shadow model, and it uses TreeSHAP for per-subscriber reason codes, e.g. "ARPU drop", "3 complaints in 30 days", "QoE drop-call rate". TreeSHAP is standard practice but its primary source was not fetched this session.
2. For sequence contributions, use integrated gradients or occlusion over event tokens or time buckets. Aggregate them to business-readable groups (complaints, top-up gaps, data-usage decline).
3. Keep a small set of hand-crafted sequence aggregates even in a joint-fusion model, purely for explanation and monitoring.
4. Do not present raw attention maps to retention agents.

### Gaps
- No primary source was found that evaluates explanation quality specifically for fused sequence+tabular churn models.
- The Lundberg TreeSHAP paper and the Sundararajan integrated-gradients paper were not fetched in this session.

---

## Q6. Practical recommendations synthesis (telecom, 10M+ subscribers)

### Takeaway
Build in stages. Start with a strong, time-split-validated GBDT on aggregates plus graph features. Add sequence embeddings and OOF sequence probabilities as columns. Then, if scale and MLOps maturity justify it, move to joint fusion: a transformer over tokenised CDR/xDR/top-up/complaint events plus DCNv2/TabM with PLR embeddings for static features, with the GBDT kept as a blended or shadow model. Use TFMs for small segments and as teachers, subject to licensing.

### Cited Findings
- **Joint fusion gain.** Joint > early > late > tabular-only, with gains of 0.5–1.25% relative AUC at 200M rows, and about 3× a typical model launch. — [nuFormer](https://arxiv.org/pdf/2507.23267)
- **Stacking gain.** OOF sequence probability stacking gives +6% top-decile lift over aggregate features. — [Mena 2019](https://arxiv.org/pdf/1909.11114)
- **Graph gain.** SNA features in XGBoost raised AUC from 84% to 93.3% on 10M subscribers. — [SyriaTel](https://arxiv.org/pdf/1904.00690)
- **Validation.** Time-split validation is mandatory. Random splits inflate estimates and reorder models, and retrieval models degrade under shift. — [TabReD](https://arxiv.org/html/2406.19380v4)
- **Cross-family ensembles** beat single families. — [TabArena](https://papers.neurips.cc/paper_files/paper/2025/file/1697e3fb412da11dc9488249f9e7bbc9-Paper-Datasets_and_Benchmarks_Track.pdf)
- **TFM limits.** TFMs lose ground on temporal, grouped and large data, and licences restrict production use. — [BeyondArena](https://arxiv.org/abs/2606.30410); [TabPFN-3.5](https://arxiv.org/pdf/2609.17895); [TabPFN-2.5](https://arxiv.org/html/2511.08667v2)

### Inferences
- **Compute expectation.** nuFormer-scale daily batch inference is about 5 h on 60 A100s for more than 100M users, so a 10–50M-subscriber operator should plan for roughly 5–30 A100s for daily scoring at a 330M-parameter encoder. This is extrapolated, not measured. A 24M-parameter encoder captured about 60% of the 330M model's gain (+0.37% vs +0.62%).
- **Multi-task amortisation.** Pre-train one subscriber-behaviour encoder (self-supervised, CoLES or next-event) and reuse it for churn, upsell, fraud and complaint propensity, as GTS-LUM and nuFormer do across tasks.

### Gaps
- No public telecom-specific cost/benefit study of joint fusion vs GBDT was found.
- The GPU figures above are extrapolations.
