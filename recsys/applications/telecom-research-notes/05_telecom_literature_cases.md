# Telecom-specific literature and industrial cases on subscriber behavior prediction (churn, upsell/plan migration, VAS, top-up, complaints, NBO)

Evidence labels used below: [PR] peer-reviewed journal/conference; [PP] arXiv/preprint (not peer reviewed); [V] vendor marketing/case study (unaudited); [OP] operator/press/trade media; [PAT] patent. Fetched 2026-12-03.

## Q1. Academic telecom churn work using sequences / deep learning / graphs / survival, and gains over tree/GBDT baselines

### Takeaway
The strongest real-operator evidence is old but consistent: raw temporal usage "images" fed to CNNs beat tree baselines on prepaid churn by roughly +2–4 AUC points (True Corp. 6M subs: 0.743 vs 0.665 CHAID; WiseAthena 133k subs: 0.879 vs 0.856 XGBoost), and call-graph features give the single biggest lift (SyriaTel: XGBoost AUC 84% → 93.3% after adding SNA features; Belgian telco GraphSAGE 0.794 vs 0.709 RF). Gains of deep sequence models over *tuned* GBDT are modest and not universal. A 2026 transformer study on (retail) churn found XGBoost/RF beat a time-series transformer, and a 2026 audit shows the popular public-benchmark "99% accuracy" results are mostly leakage.

### Cited Findings
**CNN / sequence models on real operator CDRs**
- [PP] Wangperawong et al. 2016 (True Corporation, Thailand): >6M prepaid customers, 80:20 split, churn rate 3.57%. Each customer is a 30-day × behavior-type "image" (data usage, top-up amount/frequency, voice calls/minutes, SMS). Churn = no activity in a 30-day window. Test AUC: SPSS CHAID 0.665; DL-1 CNN 0.706; DL-2 CNN (adds top-up count/amount) 0.743. A more complex model with "thousands of variables" reached 0.778 but is not described. Autoencoders trained on churners recover base patterns (top-up/voice/data variation, low voice usage among SIM-abandoners). — [arXiv 1604.05377](https://arxiv.org/pdf/1604.05377v1.pdf)
- [PP] Zaratiegui, Montoro, Castanedo 2015, "WiseNet" (WiseAthena, unnamed operator): 132,779 prepaid customers (Jan–Mar 2015), 102k/18k/37k split. Input is a 336×3 image: 28 days × 12 two-hour slots, with rows for outgoing calls, incoming calls and top-ups. Churn = no top-up in the next 28 days. Test AUC: WiseNet 0.8787, XGBoost 0.8561, GBM 0.8512, hand-feature-engineered model 0.8552, GLM 0.8228, RF 0.8169. Log-loss 0.427 vs 0.472 (XGB); Brier 0.138 vs 0.159. Top-decile lift 3.52. A second market without retraining reached AUC 0.8788. — [arXiv 1511.04906](https://arxiv.org/pdf/1511.04906)
- [Chinese preprint] 杨晨, 朱新宁, 胡铮 2019, 基于注意力机制的电信用户离网预测算法: CNN and RNN with location-guided attention on operator CDRs. The authors claim it beats traditional ML but the abstract gives no numbers. — [sinoxiv 4005489](https://sinoxiv.napstic.cn/article/4005489)
- [PP] Transfer-learning CNN plus GP-AdaBoost meta-classifier (TL-DeepE) on public data. Cell2Cell (40,000 balanced samples, 77 features): accuracy 68.16%, AUC 0.74. Orange KDD Cup 2009 (50,000, 230 features): accuracy 75.38%, AUC 0.83. Without transfer learning: AUC 0.64 and 0.66. — [arXiv 1901.06091](https://arxiv.org/pdf/1901.06091)
- [PP, not telecom: shows the method pattern] Mena et al. 2019, LSTM on 36-month RFM sequences (European financial services, 385k customers, 0.243% churn). Static LR AUC 0.746 / top-decile lift 3.350. Adding LSTM probability as a feature gave AUC 0.775 and lift 4.211 (+25.7%), and EMPC tripled (0.004 → 0.012). An LSTM alone had lower AUC (0.741) but higher lift. The paper's lesson is to use sequence models as feature generators alongside static models. — [arXiv 1909.11114](https://pdf.arxiv.org/pdf/1909.11114)
- [PP 2026, retail not telecom: a cautionary counter-example] ChurnNet, arXiv 2606.00169. A transformer time-series model (UniTS) vs XGBoost/RF on 4 non-contractual datasets (up to ~396k customers after filtering). Tree models won generally, e.g. IC1 1:1 ROC-AUC UniTS 0.80 vs XGB 0.87, LGSR 0.88 vs 0.98. UniTS collapsed on small data (IC2 accuracy 0.80 → 0.50 when downsampled). — [arXiv 2606.00169](https://arxiv.org/html/2606.00169)

**Graph / social-network churn**
- [PR] Dasgupta et al., EDBT 2008, "Social ties and their relevance to churn in mobile telecom networks": millions of subscribers, 4 months of call records, one operator. Spreading activation from known churners through call ties. Finding: churn probability rises with the number of friends who already churned. Results are given as lift curves; no numeric lift appears in the abstract. — [UMBC ebiquity](https://ebiquity.umbc.edu/paper/html/id/404/Social-ties-and-their-relevance-to-churn-in-mobile-telecom-networks); [dblp](https://dblp.dagstuhl.de/rec/conf/edbt/DasguptaSVCMNJ08.html); related IBM patent [US8194830](https://patents.google.com/patent/US8194830)
- [PR] Óskarsdóttir, Verbeke, Baesens et al. (Expert Systems with Applications 2017, arXiv 2001.06701), "Social Network Analytics for Churn Prediction in Telco": 8 CDR datasets from operators worldwide. Best configuration: a non-relational learner enriched with network features, no collective inference, binary weights, undirected network. Edge and weight definitions materially change results. — [arXiv 2001.06701](https://arxiv.org/abs/2001.06701); companion comparison of social-network classifiers [arXiv 2001.06700](https://ar5iv.labs.arxiv.org/html/2001.06700)
- [PR/PP] Óskarsdóttir, Cornette, Deseure, Baesens, "Inductive representation learning on feature rich complex networks for churn prediction in telco" (GraphSAGE): Belgian prepaid operator, >1M customers, 6 months of CDRs. Monthly graphs have ~737k–773k nodes and ~4.0–4.6M edges (calls ≥4s); monthly churn rate 15.7–20.6%. Test results: supervised GraphSAGE AUC 0.794, lift@5% 3.892, lift@0.5% 4.797; best local-feature RF AUC 0.709, lift@5% 3.796, lift@0.5% 4.407 (+0.085 AUC). Unsupervised GraphSAGE embeddings with a classifier scored only AUC 0.614. Node features matter: supervised AUC was 0.538 with no features and 0.764 with three. — [Southampton eprints PDF](https://eprints.soton.ac.uk/437099/1/graphSageChurn.pdf)
- [PR] Calzada-Infante, Óskarsdóttir, Baesens 2020, Expert Systems with Applications 160:113553: temporal centrality metrics (Time-Order Graph vs Aggregated Static Graph) on prepaid CDRs, with similarity forests. No numbers in the abstract. — [Southampton eprints](https://eprints.soton.ac.uk/445241/)
- [PR] Ahmad, Jafar, Aljoumaa 2019, Journal of Big Data (SyriaTel; arXiv 1904.00690): ~10M customers, 9 months, ~70 TB on HDFS, ~10,000 raw columns reduced to >2,000 features. Training used 5M prepaid customers (300k churners). Social graph: ~15M nodes, >2.5B edges, built with GraphFrames on a 12-node Hortonworks/Spark cluster. SNA features: in/out degree, weighted PageRank, Sender Rank, clustering coefficient, betweenness, similarity to SyriaTel vs MTN customers. AUC: XGBoost 84% with statistical features only, 75.3% with SNA only, 93.3% combined. GBM 82 → 90.89; RF 79.1 → 87.76; DT 76 → 83. Final evaluation on ~7.5M customers. — [arXiv 1904.00690](https://arxiv.org/pdf/1904.00690); [Springer](https://link.springer.com/article/10.1186/s40537-019-0191-6)
- [PP] Liao, Karsai, Sarraute et al. 2017: prepaid-vs-postpaid prediction from ego call networks via max-flow/min-cut graph labelling. ~87% accuracy, about +7 pp over attribute-only supervised models. Also infers the subscription type of other operators' customers. — [arXiv 1706.10172](https://arxiv.org/abs/1706.10172v1)
- [PP 2026] Dynamic-graph link prediction (TGN-SEAL) on Reality Mining call data (94 nodes, 87k temporal edges): mAP 0.945 vs 0.919 for TGN-id. This is tiny academic CDR data; I found no telecom-scale temporal-GNN churn result. — [arXiv 2602.14239](https://www.arxiv.org/pdf/2602.14239)

**Chinese operator churn (non-deep, real data)**
- [PR] Zhou et al. 2023, PLOS ONE, enterprise (政企) customer churn early warning at an unnamed Chinese operator: ~900k records, 35 features, 3 months, reduced to 14 features and 386,269 samples after SMOTE. RF-AdaBoost recall 0.93, precision 0.99, F1 0.96 vs RF 0.90/0.99/0.95 and BPNN 0.79/0.97/0.87. Because SMOTE was used, check for leakage before trusting these numbers (see the 2026 audit below). — [PMC10566699](https://pmc.ncbi.nlm.nih.gov/articles/PMC10566699/)

**Survival analysis**
- Survival and deep-survival approaches exist (e.g., [Springer JMA 2025](https://link.springer.com/article/10.1057/s41270-025-00450-2); [Databricks telco survival accelerator](https://databricks.com/blog/2021/02/24/solution-accelerator-telco-customer-churn-predictor.html)). I did not fetch them, so no verified numbers are given here.

### Inferences
- Across real-operator studies, the incremental value ranks roughly: social/graph features (+5 to +9 AUC points) > raw-sequence deep models over GBDT (+2 to +4 AUC points) > deep models over hand-engineered features on public tabular sets (≈0).
- Prepaid churn definitions are operational ("no top-up / no activity for N days"), so churn and top-up prediction are the same label family. Sequence models that see top-up events gain most; True Corp's DL-2 added top-up features and went from 0.706 to 0.743 AUC.
- The stacking pattern (sequence-model score as a feature for a GBDT/LR) is the robust deployment recipe. Mena et al. and the SyriaTel results both show complementary signals rather than replacement.

### Gaps
- No peer-reviewed telecom paper found with a modern transformer or sequential recommender (SASRec/BERT4Rec-type) on operator data vs a tuned LightGBM for churn. The newest real-operator DL churn numbers are from 2015–2019.
- Dasgupta 2008 numeric lift values were not available from the abstract page.
- Multi-task telecom models (joint churn, upsell, complaint) with published numbers were not found, apart from GTS-LUM's stated intent (Q2).

## Q2. Telecom-specific foundation / LLM user models, and operator AI case studies with numbers

### Takeaway
Huawei GTS-LUM (2025) is the only telecom "large user model" paper with numbers. It reports results only on OTT-service recommendation (Recall@5 4.94% vs 3.89% HLLM-1B), not on churn or upgrade, although churn, upgrade and campaign response are its motivating tasks. Its productized descendant ("Large User Intent Model" in Huawei's AI Marketing Brain) is a TM Forum Catalyst with China Mobile, Telkomsel and Mauritius Telecom, with no quantified results. The best-documented Chinese deployment number is China Mobile Henan with Huawei: 6M of 14.3M high-value customers flagged as downgrade risks and >1M data-package upgrades in 2025 (+39.6% YoY). China Mobile 九天, China Telecom 星辰 and China Unicom 元景 publicity contains no published churn/marketing model metrics. Western operator claims are mostly vendor case studies (e.g., Vodafone Ukraine/SAS: churn -30%).

### Cited Findings
**Huawei GTS-LUM [PP]**
- Liu Shi, Tianwu Zhou et al., Huawei GTS (Xi'an), arXiv 2504.06511 (Apr 2025). Data: an unnamed provincial operator (per 量子位 report); train 193,799 users, test 18,973 users; 3 months of daily behavior records (calls, data usage, service interactions); average sequence length ~4,800 events. — [arXiv html](https://arxiv.org/html/2504.06511v1); [量子位](https://www.qbitai.com/2025/04/271005.html)
- Architecture:
  - Multimodal encoders: Node2Vec on behavior co-occurrence graphs and TableGPT2 for tables.
  - Semantic IDs from BGE-M3 embeddings, spectral clustering into tree paths.
  - Time handling: 15-minute time-slot tokens with weekday and time-category labels, separated by [SEP].
  - A Q-former (BLIP-2 style plus 3 sequence-text tasks) maps embeddings into a frozen TinyLlama-1.1B.
  - Contrastive training with 1:512 positive:negative ratio and "target-aware" placement of the target at the sequence front.
  - Hardware: 200 × Ascend 910B2 (64 GB). — [arXiv html](https://arxiv.org/html/2504.06511v1)
- Results (OTT-service recommendation only):

  | Model | R@5 | R@10 | NDCG@10 |
  |---|---|---|---|
  | GTS-LUM | 4.94% | 6.15% | 4.95% |
  | HLLM-1B | 3.89% | 5.38% | 3.77% |
  | HLLM-0.5B | 2.75% | — | — |
  | HSTU-1B | 2.09% | — | 2.06% |

  - Average improvement +107.86% vs HSTU. The text claims +31.38% vs HLLM, which does not clearly reconcile with the table.
  - Ablations: removing timestamps drops R@5 from 4.94 to 2.02; removing the Q-former drops it to 4.34; target-at-front 3.78 vs target-at-end 3.43 vs no target 3.13 (20k-user subset).
  - No churn/upgrade results, no GBDT/SASRec baseline, no deployment metrics, and no significance test despite the "significant" claim. — [arXiv html](https://arxiv.org/html/2504.06511v1)
- [V/industry consortium] TM Forum Catalyst C25.5.887, "AI Marketing Brain in Telecoms". Champions: China Mobile, Telkomsel, Mauritius Telecom. Participants: Huawei, Inspur, Primforce.
  - The model is a "Large User Intent Model (LUM)", a Transformer over multi-domain sequences (network, billing, CRM), "pre-trained on over four months of unlabeled user sequences".
  - Scenarios: downgrade prediction, churn prevention, 5G migration, FMC bundling, prepaid→postpaid conversion.
  - Agents: Insight Agent, Offer Agent, and a Channel Agent that uses RL for channel selection.
  - No quantified results; the "78% 5G readiness" figure is illustrative. — [TM Forum](https://www.tmforum.org/catalysts/projects/C25.5.887/ai-marketing-brain-in-telecoms)

**Chinese operators [OP]**
- China Mobile Henan with Huawei (AI smart operations platform, partnership from 2025), per telecoms.com 2026:
  - Spring 2026: flagged ~6M of 14.3M high-value customers as underusing their plans and at risk of downgrade.
  - >10M targeted recommendations per month.
  - Data-package upgrades >1M in 2025 (+39.6% YoY).
  - Mid-to-high-end users: average monthly data +6.2 GB; ARPU +11 yuan.
  - ~3,500 customer labels combined into ~7,000 groups.
  - Global Pass (全球通) retention 98.7%; ranked 2nd among provinces on combined retention+upsell rate (first 4 months of 2026).
  - H1 2026 revenue +3%.
  - Third-party retailer commission tied to existing customers rose from 10% (2024) to >54% (2025). — [telecoms.com](https://www.telecoms.com/communications-service-provider/china-mobile-henan-finds-growth-in-mature-market)
- China Mobile 九天 publicity covers the 灵犀 agent (话费诊断 bill diagnosis, broadband install), ">80,000 数智员工 digital employees" with 营销服务 listed as an area, 1B mobile and 300M household customers, and a cluster of 2,304 servers / >18,000 accelerator cards. I found no published churn, 携转 or marketing-model metrics. — [Sohu/China Mobile](https://www.sohu.com/a/1018071712_120008564); [Sina 2026-01-03](https://news.sina.cn/sx/2026-01-03/detail-inheyxtw8498468.d.html); [C114 2025-07](https://m.c114.com.cn/w118-1293725.html)
- China Unicom 元景: its four GSMA "AI large-model benchmark cases 2025" are medical imaging QC, ship design (规范查询 +30% efficiency, modelling labour -40%, dev cycle -50%), the 12333 HR hotline and cultural tourism. None is about customer behavior or marketing. — [新华网 2026-03-13](https://www.news.cn/info/20260313/f0aca4a4dd814c529bc8df6e4e4a97cc/c.html)
- China Unicom R&D (peer-reviewed, Chinese journal): 贾琳, 刘海峰, 王新, 计算机应用 (Journal of Computer Applications) 2025. Package-selection prediction with K-means (5 user clusters) followed by per-cluster XGBoost; accuracy 92.8%, +0.176 to 0.217 over single regression models. Data scale not disclosed. — [JOCA](https://www.joca.cn/EN/abstract/abstract27705.shtml)
- China Telecom: the 星辰/Ctyun ITU "AI for Good" entry describes intelligent marketing service (recommendations, knowledge base, ASR+classification of service requests) with no numbers. — [ITU AI for Good 2025 p.317](https://www.itu.int/net/epub/TSB/2025-AI-for-Good-Innovate-for-Impact/files/basic-html/page317.html)

**Other operators**
- [V] Vodafone Ukraine / SAS (2019 page): ~20M customers (37% share), retention models on ~3,000 data points. Reported churn -30%, incremental revenue +2%, targeted communications 100 → 2,000 per month with the same staff, data processing from weeks to 1 day. — [SAS](https://www.sas.com/en_gb/customers/vodafone-ukraine.html)
- [V] Comviva MobiLytix: unnamed OpCo of a 115M-subscriber group, 2.5M prepaid + 0.45M postpaid, 6 months of data, 200+ attributes. Models cover churn (value- and bundle-based), next recharge date/value/denomination, add-on appetency, prepaid→postpaid conversion, portability prediction and an NBO engine. Reported: net incremental revenue +4%; model accuracy/precision/recall 85–94%. — [Comviva PDF](https://www.comviva.com/wp-content/uploads/2025/03/Data-Science-CaseStudy.pdf)
- [OP] NTT DOCOMO (90M+ subs) placed 3rd of 416 teams in RecSys Challenge 2025 (Universal Behavioral Profiles: e-commerce churn, product and category purchase prediction). Method: statistical purchase features plus three graph-based models; no numbers in the release. docomo Sense is its customer-intelligence engine. — [DOCOMO PR 2025-09-26](https://www.docomo.ne.jp/english/info/media_center/pr/2025/0926_00.html)
- [OP] Verizon: Q1 2025 postpaid phone net losses of 356k (vs 194k in Q1 2024) after price increases. It planned "AI-driven customer experiences" for H2 2025 and credited MyPlan personalization. No model metrics. — [CIO Dive](https://www.ciodive.com/news/verizon-ai-driven-experiences-customer-churn/746529/)
- [V] Ericsson Telco IT AI Apps list intelligent churn management, next best offer, similar-interest upsell and behavior clustering, with no quantified results. — [Ericsson](https://www.ericsson.com/en/portfolio/cloud-software-and-services/business-and-operations-support-systems/data-and-analytics/telco-it-ai-apps)
- [V] Flytxt (India) platform paper: reaches >500M subscribers, >1B recommendations/yr, 64 PB / 8.5T events. It covers ad allocation and content personalization; churn and top-up are mentioned but not evaluated. — [arXiv 1502.02215](https://arxiv.org/pdf/1502.02215)
- [V] GSMA Intelligence's Amdocs case study has no operator churn/NBA numbers; 42% of operators rank CX as the top network-transformation priority, up from 30%. — [GSMAi](https://www.gsmaintelligence.com/research/ai-to-better-understand-your-customers-a-case-study-of-amdocs)

### Inferences
- The published foundation-model work in telecom is at the "recommendation proxy task" stage. GTS-LUM proved that time tokenization (a 2.4× gain) and LLM alignment beat HSTU/HLLM on next-service prediction, but it has not shown churn or upgrade gains publicly. The TM Forum Catalyst suggests Huawei productized it toward downgrade, churn and 5G migration with China Mobile.
- Chinese operator practice that does have numbers is rule/label- and GBDT-driven 存量经营 (existing-customer management): 3,500 labels, downgrade-risk flagging, XGBoost package prediction. LLMs (九天/星辰/元景) are publicly applied to customer service, agents and industry use, not to propensity modelling.
- Vendor uplift claims (churn -30%, revenue +2–4%) lack control-group design disclosure and should be treated as upper bounds.

### Gaps
- I found no public SK Telecom, KT, Telefónica, Orange, AT&T, T-Mobile, Jio or Airtel case with quantified AI churn/NBA model metrics. Search returned only LLM customer-service items (e.g., SKT Telco LLM) and earnings commentary.
- I found no peer-reviewed follow-up to GTS-LUM through Dec 2026.
- TelecomGPT and similar telecom LLM papers (not fetched) focus on 3GPP/network knowledge, not subscriber behavior. MobiGPT (arXiv 2509.18166) appeared in search as a network-traffic foundation model.

## Q3. Upsell / plan migration, VAS propensity, top-up, complaint, 携号转网 prediction

### Takeaway
The literature here is thinner and mostly classical ML or MLPs with operator data: Altice Labs top-up NNs beat RF, a provincial operator's complaint model reached 92.8% accuracy and cut repeat complaints by 3.2%, and Unicom's package-choice XGBoost reached 92.8% accuracy. Number-portability (携号转网) prediction appears mainly in Chinese patents and XGBoost papers without disclosed metrics. The KDD Cup 2009 Orange benchmark remains the only public dataset with churn, appetency and upsell labels together.

### Cited Findings
- [V/whitepaper] Altice Labs (Portugal), NN-based top-up prediction:
  - Propensity to top up within 2/3/4 days: 58,472 train and 60,428 test entries, ~5% positive, 60 days of history aggregated to 58 features. A feedforward NN beat RF (500 trees) on F1 at all horizons (exact numbers only in figures).
  - Balance-before-top-up regression: NN beat GBT on hit ratio with MAE < €2.
  - LSTM is listed as future work, so the work is non-sequential. — [Altice Labs PDF](https://www.alticelabs.com/wp-content/uploads/2024/04/whitepaper_NN-based-predictive-analytics.pdf)
- [V] Comviva: "next recharge date / value / denomination" and "add-on appetency" models in production for a 2.95M-subscriber OpCo (see Q2); aggregate 85–94% accuracy. — [Comviva](https://www.comviva.com/wp-content/uploads/2025/03/Data-Science-CaseStudy.pdf)
- [PR, Chinese] 马晓亮, 刘颖, 高洁, 电信科学 Telecommunications Science 2024 vol. 40, pp. 48–58, complaint prediction with joint neural networks at a provincial operator:

  | Model | Factors | Accuracy |
  |---|---|---|
  | Logistic regression | 5 | 80.0% |
  | BP neural network | 81 | 90.6% |
  | Combined | — | 92.8% |

  In deployment, the repeat-complaint rate fell 3.2%. — [DOAJ](https://doaj.org/article/f2fe88a09eea47f88fdf4ab97e1e7b72)
- [PAT] CN111092762B (Shenzhen Broadtech/博瑞德, filed 2019-12-19), 携号转网 potential-user prediction:
  - 7 features selected via RF/XGBoost importance: complaint count, network faults in the resident cell, operator response time, webpage hijacking count, consumption, video stall count and buffering duration, campaign participation.
  - Model: 3-layer BP network (7-5-1) with periodic retraining. Claims to beat LR; no numbers.
  - Note the QoE-heavy feature set. — [Google Patents](https://patents.google.com/patent/CN111092762B/zh); related [CN113543117B](https://patents.google.com/patent/CN113543117B/en)
- [Chinese preprint] 黄婷婷 et al. 2020, high-value customer churn early warning with XGBoost under 携号转网, combined with a value model. Claims good accuracy in a production test environment; no numbers. — [sinoxiv 5199273](https://sinoxiv.napstic.cn/article/5199273)
- [PR, Chinese] Unicom package-selection prediction (K-means + XGBoost, 92.8% accuracy). — [JOCA 2025](https://www.joca.cn/EN/abstract/abstract27705.shtml). Also found by title only (not fetched): 基于XGBoost的5G终端换机品牌预测 — [napstic](https://search.napstic.cn/literature/periodical/010kjhcy202418035); 基于深度神经网络的多因素感知终端换机预测模型 (浙江大学学报 2021) — [ZJU journals](https://www.zjujournals.com/eng/article/2021/1008-973X/202101013/Table5.html)
- [PR] KDD Cup 2009 (Orange): ~50,000 training examples, 15,000 features in the large version (230 in the small one), with three tasks: churn, appetency (buy new products/services) and up-selling. Fewer than 10% positives. Ensembles of trees were most effective. — [Guyon et al., PMLR v7](https://proceedings.mlr.press/v7/guyon09.html)
- [OP] China Mobile Henan downgrade-risk flagging (6M/14.3M) and >1M upgrades in 2025 is the largest quantified plan-migration deployment found (see Q2). — [telecoms.com](https://www.telecoms.com/communications-service-provider/china-mobile-henan-finds-growth-in-mature-market)

### Inferences
- For top-up, the "no top-up in N days = churn" overlap means sequence-model evidence from Q1 (WiseNet, True Corp.) transfers directly.
- Complaint and 携转 models in China rely heavily on network-experience features (cell faults, video stalls, hijacking). This anticipates the QoE→churn link in Q4.

### Gaps
- I found no peer-reviewed deep or sequence model for VAS subscription propensity with operator data and numbers.
- I found no open paper with quantitative 5G 套餐迁移 (5G plan migration) prediction metrics on operator data; only titles (换机 device-replacement prediction) were found.
- The exact Altice F1 values are not in the text, only in figures.

## Q4. Network-experience (QoE) driven churn

### Takeaway
A 2026 arXiv study by Mismar et al. on tens of millions of prepaid subscribers at a "globally leading telco" (250 TB, ~800 features) found that a derived QoE index ranks 2nd in importance. Raw aggregated RAN counters carry less signal than commercial and experience indicators. The paper reports no AUC.

### Cited Findings
- [PP] Mismar, Saleh, Pasaribu, Syaifuddin, arXiv 2606.04838 (2026), "From Network Experience to Subscriber Retention: An Explainable AI Framework for Mobile Operators":
  - Data: tens of millions of prepaid subscribers, ~800 features, >250 TB of commercial, experience and network data. The operator is unnamed; the author is likely from Nokia (Mismar), but the page did not list affiliations.
  - Method: quantile-based feature densification for features of unequal granularity; a label-aware truncation diagnostic (dropping ~3% low-confidence subscribers lifts F1 to target but is explicitly "not achievable"); auto-generated English insights per feature.
  - Findings: aggregated RAN counters have less signal despite being more numerous; the QoE index ranks #2; churn risk rises as value falls; high-value segments suffer gradual value leakage (downgrade) rather than outright churn. — [arXiv abs](https://arxiv.org/abs/2606.04838)
- [V] Nokia's Bell Labs "experience prescriptions" / AVA and Care Analytics products position QoE→churn analytics (not fetched for numbers). — [Bell Labs](https://bell-labs.com/ai-and-analytics/experience-prescriptions); [Nokia customer insights](https://www.nokia.com/networks/bss-oss/customer-insights)
- [PAT] The 携转 patent CN111092762B uses resident-cell faults and video stall/buffering as 2 of 7 core features. — [Google Patents](https://patents.google.com/patent/CN111092762B/zh)

### Inferences
- The QoE signal is most useful once compressed into a subscriber-level experience index rather than raw cell KPIs. High-value customers' risk shows up as downgrade, which argues for modelling churn and downgrade jointly (as GTS-LUM and the Henan deployment target).

### Gaps
- No quantitative AUC or lift numbers were found for QoE-based churn models; Ericsson/Huawei SmartCare-type claims were not verified.

## Q5. Public telecom datasets for benchmarking and their limitations

### Takeaway
All common public telecom churn datasets are static tabular snapshots with no event sequences or call graphs:

| Dataset | Rows | Features | Origin |
|---|---|---|---|
| IBM Telco | 7,043 | 19 | fictional |
| Cell2Cell | ~51k–71k | 56–77 | real US carrier, 1990s/2000s |
| Orange KDD Cup 2009 | 50k | 230 / 15k | anonymized |
| Iranian | ~2.8–3.1k | 15 | real operator |

A 2026 audit shows the "99% accuracy" literature on IBM Telco is largely leakage. A 2026 comparison finds tabular foundation models (TabPFN-3.5) edge tuned GBDTs only on the real-operator datasets.

### Cited Findings
- [PP 2026] Roy, arXiv 2610.00118, "The Hidden Costs of 99% Accuracy":
  - IBM Telco: 7,043 rows (1,869 churners), described as a "fictional but plausibly parameterised" provider.
  - Data quality: 22 exact duplicates and 18 conflicting-label tuples (irreducible ceiling ≈99.74%). TotalCharges ≈ tenure×MonthlyCharges (R²=0.9991), which distorts SHAP.
  - Leakage: SMOTE before the train/test split inflates churn F1 by +13.11 pp (0.5744 → 0.7055), up to +30.23 pp for an MLP; 36.6% of synthetic points have a parent in the test fold. On an Iranian telecom dataset the inflation is +12.69 pp.
  - Cost-optimal threshold is 0.04–0.07 vs an F1-optimal 0.38. — [arXiv 2610.00118](https://arxiv.org/pdf/2610.00118)
- [PP 2026] Polas, arXiv 2611.12942, TabPFN/TabICL vs Optuna-tuned LightGBM/XGBoost/CatBoost on IBM Telco (7,003), Maven (6,589, fictional), Cell2Cell (51,047; 56 features; 28.8% churn), Iranian (2,836), Orange (50,000; 202 features; 7.3% churn).
  - ROC-AUC, TabPFN-3.5 vs LightGBM: Cell2Cell 0.702 vs 0.685; Orange 0.748 vs 0.734; Telco 0.850 vs 0.844.
  - Expected maximum profit: significant gains only on Cell2Cell (+1.9%) and Iranian (+7.6%); 6 of 20 comparisons significant, none favoring GBDT.
  - No difference on the fictional datasets. TabPFN weights are non-commercial licensed. — [arXiv 2611.12942](https://arxiv.org/pdf/2611.12942)
- [PP 2026, typical of public-dataset work] Gaddamwar, arXiv 2608.26151, on IBM Telco: LR, RF, XGB and LGBM are effectively tied (5-fold AUC 0.831–0.845). Business impact is projected, not measured. — [arXiv 2608.26151](https://arxiv.org/html/2608.26151)
- [PR 2025] Abdelhady & Mohamed, Scientific Reports 15 (2025): a UCI telecom set of 2,668 rows, accuracy 95.13%, AUC 0.89, churn recall 0.68. It has internal inconsistencies (FN 11 vs 25) and suspicious references. This illustrates the quality issues in this literature. — [PMC12705654](https://pmc.ncbi.nlm.nih.gov/articles/PMC12705654)
- Cell2Cell (Duke Teradata Center) and IBM Telco provenance pages: [TIB Cell2Cell](https://service.tib.eu/ldmservice/dataset/bibtex/cell2cell-dataset); [Mendeley IBM Telco](https://data.mendeley.com/datasets/phsxg9ssrf); [IBM community](https://community.ibm.com/community/user/businessanalytics/blogs/steven-macko/2019/07/11/telco-customer-churn-1113)
- Orange KDD Cup 2009: 50k examples, 15k (large) / 230 (small) anonymized features, three labels including up-selling and appetency. — [PMLR](https://proceedings.mlr.press/v7/guyon09.html)

### Inferences
- No public benchmark supports sequence, graph or foundation-model telecom research. Every sequence/graph result in Q1 uses private operator CDRs (True, WiseAthena client, Belgian telco, SyriaTel). Any sequence-model claim must therefore be validated on proprietary data with temporal splits and leakage-safe resampling.
- Profit-aware metrics (EMP/EMPC, lift@top-k) and calibration matter more than accuracy or F1 for campaign targeting. Both 2026 papers show that rankings change under these metrics.

### Gaps
- Exact Cell2Cell size varies by source (40k balanced in the 1901.06091 version; 51,047 in 2611.12942; 71,047 commonly cited, not verified here).
- I found no public telecom dataset with event-level sequences plus churn/upsell labels. Reality Mining (94 users) and similar call sets are too small.
