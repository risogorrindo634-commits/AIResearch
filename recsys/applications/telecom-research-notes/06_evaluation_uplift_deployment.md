# Evaluation, Uplift/Causal Targeting, Deployment and Privacy for Telecom User-Behavior Models (GBDT → Sequence/Foundation Models)

Scope: how to evaluate properly, how to turn predictions into retention value (uplift), survival vs. fixed-window classification, how to deploy and monitor user-embedding / foundation models at 10^7–10^8 users, and privacy/regulatory constraints (China PIPL + MIIT telecom rules; EU GDPR/ePrivacy). Research date: 2026-12-03. Items marked [UNVERIFIED] were not confirmed from a primary source in this session.

---

## Q1. Evaluation methodology: temporal splits, sample construction, leakage, imbalance, profit metrics, lift, drift

### Takeaway
Random splits measurably distort both absolute scores and model rankings (Criteo CTR study: model-rank Spearman only 0.24 between random and temporal splits, p<0.0001 for AUC differences). In prepaid churn, the churn *definition* matters more than the features: one Deutsche Telekom study saw top-20% churner capture fall from ~80% to 50% just by changing the outcome definition. Choose models with profit-based metrics (EMPC/MP), not AUC. The best class-imbalance treatment depends on both the metric and the classifier, and moderate rebalancing (1:3) beats full 1:1 balancing.

### Cited Findings

**Random vs. temporal splits (evidence that random splits inflate or distort results)**
- CTR study on Criteo ("The Effects of Data Split Strategies on the Offline Experiments for CTR Prediction", arXiv:2406.18320, 2024). Every model's AUC dropped when moving from a random to a global temporal split. FinalMLP fell 0.81486 → 0.80604 and its logloss rose 0.43715 → 0.44829. Wide&Deep lost −0.0335 AUC, FiBiNET −0.0366 and xDeepFM −0.0281. Rankings changed sharply: DNN moved 9→2, DCNv2 12→5, EDCN 2→8 and Wide&Deep 7→12. A paired t-test on the AUC differences gave p<0.0001. Spearman rank correlation between the two splits was 0.2378 and Kendall τ was −0.06. Caveat: the paper has internal table inconsistencies (for example DCNv2's ranking in the random-split table, and Spearman positive while Kendall is negative). — [arXiv 2406.18320](https://arxiv.org/abs/2406.18320)
- The same study measured evaluation drift over consecutive temporal test days. FinalMLP's AUC slid from 0.80606 to 0.79936 across four test splits, with day-over-day drops of −0.36%, −0.57% and −0.83%. This is direct evidence that a single static test number overstates how a model will perform as deployment continues. — [arXiv 2406.18320](https://arxiv.org/abs/2406.18320)
- Nubank's nuFormer (credit default, 100M+ members) used train and test periods that were disjoint in time. It also used an extended out-of-time test set covering 6 months after the fine-tuning data, and "gains remain consistent as the gap from the training period grows". A data-integrity check found that Buy-Now-Pay-Later prepayments had altered timestamps and leaked future information. This is a concrete example of timestamp leakage in event-sequence models. — [Braithwaite et al., arXiv 2507.23267](https://arxiv.org/pdf/2507.23267)

**Sample construction, observation windows and leakage (subscription churn)**
- Han et al. (arXiv:2607.00473, KKBox, about 1.04M users, 8.37% churn) compared three window designs. In the fixed-cohort design (A), GBDT PR-AUC rose from 0.367 to 0.456 and ROC-AUC from 0.878 to 0.901 as the observation window grew from 0 to 120 days, and 62% of the PR gain arrived by day 45. The knee was at 45–60 days (bootstrap 95% CI [45, 60]). In the moving-target landmark design (B), the curve *inverts*: ROC peaked at 0.899 at N=7 and dropped to 0.821 at N=45. The lesson is that how the cohort and target are constructed can reverse conclusions about window length. — [arXiv 2607.00473](https://arxiv.org/pdf/2607.00473)
- The same paper found a leakage source: about 1% expiry-date leakage in the official KKBox labels. Labels re-derived from transactions agreed with the official labels on only 92.1% of users. Contract or plan variables explained 95.5% of the ROC ceiling, while behaviour-only features reached ROC 0.67–0.70. The authors restricted headline results to N ≤ 120 days because N = 180 could include pre-decision transactions. Note that this paper used stratified random 5-fold CV, not temporal splits. — [arXiv 2607.00473](https://arxiv.org/pdf/2607.00473)
- Rolling-window churn framework with explicit separation of observation and evaluation windows, for non-contractual churn: Mufti et al., arXiv:2606.06776 (cited by Han et al.; not fetched). — [arXiv 2606.06776](https://arxiv.org/pdf/2606.06776)

**Prepaid churn definition (telecom-specific)**
- Radosavljevik, van der Putten & Larsen (Leiden / Deutsche Telekom; prepaid data recorded in March 2009) studied how the experimental setup affects prepaid churn models. The operator's standard definition was 6 consecutive months of no activity, which the authors considered too long. Their baseline was ≥2 consecutive months of inactivity. Their grace-period variant required at least one activity in the 15 days after the reference date, followed by ≥2 months of inactivity. Churn rates were 3.88% (n=62,565, 15-day activity filter), 6.09% (30-day filter), 0.70% (0-day filter) and 2.40% (grace-period outcome).
- The *outcome definition* had the largest effect: top-20% churner capture fell from about 78–80% to about 50%. Changing the population's inactivity window or adding customer-experience (CEM) network data made little difference. Venue and year are not stated in the PDF [UNVERIFIED venue]. — [Radosavljevik et al. PDF](https://liacs.leidenuniv.nl/~puttenpwhvander/library/Impact_Experimental_Setup_Prepaid_Churn_DR_PvdP_KL_camera_ready.pdf)
- Orange Belgium churn-uplift dataset (Verhelst et al. 2023): churn is "customers terminating their subscription". The outcome is measured over a 2-month window after each campaign, and later churn is not attributed to the campaign. — [arXiv 2312.07206](https://arxiv.org/html/2312.07206v1)

**Class imbalance**
- Zhu et al. benchmarked imbalance handling for churn (J. Operational Research Society 69(1):49–65, 2018). They tested 11 churn datasets, mostly telecom, with churn rates of 1.8%–14.5%. They compared 9 sampling methods (ADASYN, Borderline-SMOTE, CLUS, MWMOTE, RUS, ROS, SMOTE, SMOTE-ENN, SMOTE-Tomek) plus no sampling, across LR, C4.5, SVM and RF. Metrics were AUC, top-decile lift and maximum profit (MP).
  - A **1:3 ratio** gave the best average ranks for MP (1.18) and top-decile lift (1.27). It beat 1:1 balancing, and its difference from 2:3 under AUC was not significant.
  - For logistic regression, sampling did not help: no sampling was best on AUC and lift.
  - For RF, ROS was best on AUC, SMOTE-Tomek on lift and RUS on MP.
  - Sampling did not significantly improve MP for SVM or RF.
  - "The best sampling method depends on both the metric and the classifier." — [Southampton eprint PDF](https://eprints.soton.ac.uk/421167/1/Benchmarking_sampling_techniques_for_imbalance_learning_in_churn_prediction.pdf); [RePEc record](https://ideas.repec.org/a/taf/tjorxx/v69y2018i1p49-65.html)

**Profit-based metrics (MP / EMPC) and lift**
- EMPC: Verbraken, Verbeke & Baesens, "A Novel Profit Maximizing Metric for Measuring Classification Performance of Customer Churn Prediction Models", *IEEE Transactions on Knowledge and Data Engineering* 25(5):961–973, 2013. — [researchportal.be record](https://researchportal.be/en/node/5177460)
- The churn profit function is P_C(t; γ, CLV, δ, φ) = CLV·(γ(1−δ) − φ)·π₀F₀(t) − CLV·(δ + φ)·π₁F₁(t). Here t is the threshold, γ is the probability a would-be churner accepts the offer, δ is the incentive cost as a fraction of CLV, φ is the contact cost as a fraction of CLV, and π₀/π₁ are the class priors. EMPC takes the expectation over γ, which is Beta distributed, of the profit at the optimal threshold. That optimal threshold also yields the profit-maximising fraction of customers to target.
  - Verbraken et al. showed "great discrepancies between the EMPC and AUC", and that selecting on AUC "leads to suboptimal profits". — [Höppner et al., "Profit Driven Decision Trees for Churn Prediction" (EJOR 2020), arXiv 1712.08101](https://ar5iv.labs.arxiv.org/html/1712.08101)
  - The commonly used defaults are CLV=200, δ=10/200, φ=1/200 and γ ~ Beta(6, 14), giving a mean acceptance of 0.3 (these are the EMP R-package defaults). **[UNVERIFIED in this session: these defaults could not be confirmed from the fetched text.]** — [CRAN EMP package](https://ftp.kaist.ac.kr/CRAN/web/packages/EMP/EMP.pdf)
- Predecessor metric: maximum profit (MP), from Verbeke et al., EJOR 218(1):211–229, 2012. — [RePEc](https://econpapers.repec.org/RePEc:eee:ejores:v:218:y:2012:i:1:p:211-229)
- e-Profits (arXiv:2507.08860) gives a per-customer CLV, CLV = monthly revenue × margin / (1 − min(retention, 0.995)), with retention taken from Kaplan–Meier. On IBM Telco (7,043 records, 26.5% churn), EBM had the best AUC (72.11%), but CatBoost and LightGBM had higher top-20% e-Profits. AUC-optimal is not profit-optimal. — [arXiv 2507.08860](https://arxiv.org/html/2507.08860v1)
- ProfTree (Höppner et al.) optimises EMPC directly inside tree induction and reports "significant profit improvements" over accuracy-driven trees. — [arXiv 1712.08101](https://arxiv.org/pdf/1712.08101)

### Inferences
- For a GBDT → sequence-model migration, evaluate both models on the same **rolling out-of-time backtest**. One way to set it up: score at reference date T, take features from strictly before T, apply a gap equal to the action lead time, and measure labels in (T+gap, T+gap+H]. Repeat for at least 6–12 monthly reference dates and report the mean and dispersion. The Criteo results suggest that model comparisons made on random splits can reverse.
- Sequence models raise leakage risk compared with aggregated features. Event timestamps can be backfilled or rewritten (as with BNPL at Nubank), and in telecom the same can happen with porting-out records, late-arriving CDRs and billing corrections. Pretraining corpora must also be cut off at T for each backtest, or the foundation model can memorise future behaviour of test users.
- Fix the churn definition first, separately for prepaid and postpaid and for port-out versus inactivity, and stress-test it. The Deutsche Telekom result shows definition choices outweigh feature or model choices.
- Report EMPC or MP plus top-decile lift as the primary selection metrics. Report calibration (Brier score, reliability) as a secondary check whenever scores feed expected-value calculations. Keep AUC as diagnostic only.

### Gaps
- No telecom-churn-specific study was found that quantifies random-split versus out-of-time inflation. The evidence above is from CTR prediction and from methodological arguments.
- Exact EMPC default parameters (Beta(6, 14), etc.) were not confirmed from the TKDE paper text.
- No published study was found that measures calibration drift of churn models over months at an operator.

---

## Q2. Uplift / causal targeting for retention

### Takeaway
Two RCT-based studies (Ascarza 2018, JMR) show that targeting by estimated treatment effect beats targeting by churn risk by 4.1 and 8.7 percentage points of churn. The top-risk and top-lift groups barely overlap, and an untargeted campaign can *increase* churn (a wireless carrier saw 10% vs. 6%). Profit-weighted uplift (Lemmens & Gupta) gains a further 23% over plain uplift. The honest counterpoint: on the public Orange Belgium churn-uplift dataset, a plain outcome model beat uplift models on AUUC, because uplift signals in churn are weak and noisy and require well-powered experiments.

### Cited Findings
- **Devriendt, Berrevoets & Verbeke (2021)**, "Why you should stop predicting customer churn and start using uplift models", *Information Sciences* vol. 548, pp. 497–515 (venue and year verified).
  - The paper introduces the **maximum profit uplift (MPU)** measure, an uplift analogue of MP, plus the liftup curve and liftup measure.
  - Its case study is a financial-industry retention dataset (the ING data in the repo). The authors conclude that "uplift models outperform predictive models and lead to improved profitability of retention campaigns."
  - Specific profit numbers were not retrieved. — [VerbekeLab GitHub repo](https://github.imc.re/VerbekeLab/predicting-customer-churn-vs-uplift-modeling)
- **Ascarza (2018)**, "Retention Futility: Targeting High-Risk Customers Might Be Ineffective", *JMR* 55(1), 80–98, DOI 10.1509/jmr.16.0163 (verified). The paper won the 2018 Paul E. Green Award and the 2023 Weitz-Winer-O'Dell Award. — [HBS PDF](https://www.hbs.edu/ris/Publication%20Files/ascarza_jmr_18_783d54d4-e548-41ed-b1d7-8a180f1ae85a.pdf); [AMA press release](https://www.ama.org/press-releases/eva-ascarza-receives-2023-weitz-winer-odell-award-for-retention-futility/)
  - Study 1 was a **prepaid wireless** carrier in the Middle East with 12,137 customers, 68% randomised to treatment. The treatment was an SMS offering bonus credit for a recharge within 3 days, and activity was measured at 30 days.
  - Study 2 was a North American membership organisation (n=2,100, 50/50 split, thank-you gift).
  - Targeting the top 40% by RISK cut churn by 1.9 pp, versus **6.0 pp** for the top 40% by LIFT (Study 1). In Study 2, RISK targeting *increased* churn by 4.4 pp, while LIFT targeting reduced it by 4.3 pp. The additional reduction from LIFT targeting was **4.1 pp** in Study 1 and **8.7 pp** in Study 2.
  - Only 16% of the top-10% RISK customers were also in the top-10% LIFT group in Study 1 (6% in Study 2), and about half of the retention spend was wasted.
  - Methods: an uplift random forest (Guelman et al. 2015, R *uplift* package) with honest splitting in the spirit of Athey–Imbens, against a LASSO logit risk model trained on control customers only. Results were averaged over 1,000 random calibration/validation splits. — [HBS PDF](https://www.hbs.edu/ris/Publication%20Files/ascarza_jmr_18_783d54d4-e548-41ed-b1d7-8a180f1ae85a.pdf)
- **Ascarza, Iyengar & Schleicher**, "The Perils of Proactive Churn Prevention Using Plan Recommendations" (wireless carrier field experiment, *JMR* 2016 [journal/year UNVERIFIED from fetched page]).
  - After a plan-recommendation retention campaign, 10% of treated customers churned within 2 months versus 6% of controls, a roughly 67% relative increase. Exposure itself triggered churn among high-overage, high-variance and declining-usage customers. — [Knowledge at Wharton](https://knowledge.wharton.upenn.edu/article/why-retention-plans-dont-work/)
- **Lemmens & Gupta**, "Managing Churn to Maximize Profits", *Marketing Science* (2020 [year UNVERIFIED; manuscript dated Dec 2019]). They use a profit-based loss in stochastic gradient boosting that weights errors by incremental profit, including post-campaign cash flows.
  - Study 1 (European interactive-TV subscriptions): holdout profit was €5,026, versus €1,872 for a churn-based loss (+168%) and €4,093 for a standard uplift model (+23%).
  - Study 2: the profit approach earned $1,328 and was the only positive result. The churn-loss approach lost $1,669 and the uplift model lost $1,305. — [Lemmens manuscript PDF](https://www.aurelielemmens.com/wp-content/uploads/2019/12/ManagingChurn_FullManuscript_06122019_SSRN.pdf)
- **Orange Belgium churn-uplift benchmark** (Verhelst, Mercier, Shrestha & Bontempi, arXiv:2312.07206, 2023): 11,896 customers, 178 features, 3 campaigns in Sep–Dec 2020, 75.74% treated. Churn was 3.6% in control and 3.4% in treatment, a tiny average effect.
  - AUUC on the original features: outcome RF 0.33±0.37, uplift RF 0.22±0.29, T-learner RF 0.33±0.39. A plain outcome model performed best and the variance was huge.
  - A randomisation check found treatment unpredictable from features (p=0.26).
  - The dataset is public on OpenML (ID 45580). — [arXiv 2312.07206](https://arxiv.org/html/2312.07206v1)
- **Meta-learners vs. causal forest at scale** (Singh, arXiv:2604.06123, Criteo Uplift v2.1, 13.98M records). Test Qini scores: S-learner 0.376, X-learner 0.362, T-learner 0.350, Causal Forest 0.252 (CF trained on a ~10% subsample), random ≈0.007. Targeting the top 20% by CATE captured 77.7% of incremental conversions (3.9× random). This is an advertising dataset, not telecom. — [arXiv 2604.06123](https://arxiv.org/html/2604.06123v1)
- **Representation learning plus causal heads**: Dragonnet (Shi, Blei & Veitch, NeurIPS 2019) adds a propensity head and targeted regularisation to a shared representation, as in TARNet-style two-headed outcome networks. This is the standard template for putting uplift heads on a learned user representation. — [NeurIPS 2019 proceedings](https://proceedings.neurips.cc/paper/2019/hash/8fb5f8be2aa9d6c64a04e3ab9f63feee-Abstract.html); [arXiv 1906.02120](https://arxiv.org/abs/1906.02120)

### Inferences
- The highest-value move for a telecom retention programme is usually not a better churn AUC. It is (a) a permanent randomised holdout or control in every retention campaign, (b) CATE or uplift models trained on those RCT logs, and (c) targeting by expected incremental profit (Lemmens–Gupta style), with an MPU or Qini-based campaign size.
- Sequence or foundation-model embeddings fit best as *covariates* for meta-learners (an X- or DR-learner with GBDT on [embedding + tabular]) or as the shared trunk of a Dragonnet/TARNet-style model. Benefits will be capped by experiment sample size: Orange's ~12k-sample study could not beat an outcome model.
- Power planning: with average treatment effects of 0.2–4 pp on churn base rates of 3–10%, detecting heterogeneity needs treated and control groups in the tens to hundreds of thousands, which a 10^7–10^8-subscriber operator can supply.

### Gaps
- Devriendt et al. 2021: the exact profit and MPU gains were not retrieved; only the qualitative conclusion is confirmed.
- No published study was found that combines transformer user embeddings with uplift models for telecom retention and reports gains.
- No public telecom RCT at the 10^6+ scale was found.

---

## Q3. Survival / time-to-event vs. fixed-window classification

### Takeaway
Survival models use censored users instead of discarding or mislabelling them, and they give a full hazard curve (when to intervene). Dynamic-DeepHit-type models consume longitudinal sequences directly. However, no peer-reviewed telecom benchmark was found showing deep survival models beating fixed-window GBDT on business metrics.

### Cited Findings
- DeepHit (Lee, Zame, Yoon & van der Schaar, AAAI 2018) learns the discrete-time joint distribution of event time and competing risks without proportional-hazards assumptions. The AAAI page was bot-blocked, so the citation is per the AAAI OJS listing. — [AAAI OJS](https://ojs.aaai.org/index.php/AAAI/article/view/11842)
- Dynamic-DeepHit (Lee, Yoon & van der Schaar, *IEEE Trans. Biomedical Engineering*, 2019) uses all repeated longitudinal measurements, through an RNN plus attention, to update survival predictions with competing risks. On 5,883 cystic-fibrosis patients it improved discrimination over the best benchmark by 4.36% and 9.67% for the two causes, and over the joint model by 6.26% and 14.97%, with comparable calibration. — [NSF PAR copy](https://par.nsf.gov/servlets/purl/10099761)
- Chen (arXiv:2410.01086, 2024) gives a tutorial covering Cox, DeepSurv, Cox-Time, DeepHit, Nnet-survival, SODEN and Dynamic-DeepHit. It notes that censored points should not be discarded, that discrete-time survival likelihood equals per-interval classification, and that "survival stacking" lets binary classifiers do time-to-event prediction at a computational cost. Subscription cancellation is named as a motivating use case, but there are no churn experiments. — [arXiv 2410.01086](https://pdf.arxiv.org/pdf/2410.01086)
- Deep Recurrent Survival Analysis (arXiv:1809.02403) is an RNN-based survival model for sequential data. — [arXiv 1809.02403](https://arxiv.org/pdf/1809.02403)
- e-Profits derives per-customer retention rates from Kaplan–Meier, showing survival estimates feeding CLV in profit metrics. — [arXiv 2507.08860](https://arxiv.org/html/2507.08860v1)

### Inferences
- Telecom churn has natural competing risks: port-out to a competitor (MNP), involuntary or credit churn, prepaid inactivity expiry, and downgrade. A competing-risks head (DeepHit-style) on a sequence-encoder trunk maps directly onto this structure.
- A practical hybrid is a discrete-time hazard: predict P(churn in month k | survived to k−1) for k=1..6, in one sequence model with multiple heads. This is the multi-horizon classification that the discrete-time likelihood equivalence describes. Evaluate with time-dependent C-index and integrated Brier score in out-of-time backtests.

### Gaps
- No telecom-specific benchmark of DeepSurv or DeepHit versus GBDT fixed-window classifiers, with business metrics, was found in this session.

---

## Q4. Deployment: batch embeddings, feature stores, versioning, staleness, drift, retraining, cost

### Takeaway
Industry practice converges on daily batch-computed user embeddings published to an embedding or feature store with explicit versioning. Pinterest, Nubank and Netflix all do this. Embeddings are recomputed only for users active since the last run. Retrain-to-retrain embedding drift is solved either with alignment (Netflix orthogonal Procrustes: cross-run user similarity 0.013 → 0.82) or with parallel version publishing and a "one-line" version switch (LinkedIn). Inference cost: Nubank scores 100M+ users daily in about 5 hours on 60 A100s.

### Cited Findings
- **Nubank nuFormer** ([arXiv 2507.23267](https://arxiv.org/pdf/2507.23267); [Nubank engineering blog](https://building.nubank.com/how-nubank-uses-transformers-to-model-financial-habits-at-scale/))
  - Model: GPT-style causal transformer with 24 layers; 24M (hidden 256) and 330M (hidden 1024) variants. About 14 tokens per transaction, versus about 55 for text serialisation.
  - Pretraining used about 500B tokens covering 100B+ transactions from 100M+ members.
  - Fine-tuning uses **joint fusion** with a DCNv2 + PLR tabular tower over 291 features and LoRA rank 64. It gave +1.25% relative AUC over LightGBM on credit default, versus +0.97% for late fusion and +0.08% for tabular-only DCNv2. Other tasks: +1.81% (market 2 default), +2.23% (lending), +7.54% F1 (income), +6.85% R² (spend).
  - Deployment: 100% of customers in one market (100M+ users) via a **daily batch job taking about 5h on 60 A100 GPUs**. Online it produced a +32% increase in a long-term surrogate metric, about 3× a typical model upgrade.
  - Training: about 7 days on 8 A100s for 203M rows. HPO: 60 Ray Tune trials over about 3 days on 5 H100s.
- **Pinterest PinnerFormer** (KDD 2022; [arXiv 2205.04507](https://arxiv.org/pdf/2205.04507))
  - Built for >500M users with the last 256 actions and a 256-d embedding; 1024-d gave negligible gain at 4× storage.
  - Explicitly designed for **daily batch** inference. The dense all-action loss predicts actions over the next 28 days, which beat 14 days (R@10 0.229 vs 0.223), and it "nearly halves" the realtime→daily gap. R@10 was 0.264 realtime, 0.243 daily and 0.229 inferred once; for SASRec the figures were 0.251, 0.216 and 0.198.
  - Incremental inference covers only users active in the past day, merged with previous embeddings.
  - A/B results: Homefeed time spent +1% and repins +7.5%; ads CTR +7.1% (Related Pins), +7.3% (Search) and +10.0% (Homefeed). One embedding serves many ranking models.
- **Netflix foundation model** ([ZenML LLMOps summary of Netflix talk](https://www.zenml.io/llmops-database/integrating-foundation-models-into-production-personalization-systems.md); [AI Engineer talk](https://ai.engineer/talks/AbZ4IYGbfpQ-one-model-rule-recommendations-netflixs-big-bet))
  - Three integration modes: (1) embeddings via an Embedding Store, the cheapest option but stale; (2) a subgraph inside the downstream model, with no staleness but costlier; (3) fine-tuning per application.
  - Cadence: monthly pretraining from scratch plus daily warm-start fine-tuning and daily batch embedding refresh. The Embedding Store handles versioning and timestamps. The summary is secondary, so the quantitative claims are limited.
- **Netflix embedding stabilisation** (Zielnicki & Hsiao, "Orthogonal Low Rank Embedding Stabilization", arXiv:2508.07574)
  - Cross-retrain embeddings are otherwise "completely different", and regenerating about 900M user embeddings daily is costly.
  - Method: a QR-based low-rank SVD followed by orthogonal Procrustes alignment to a reference run, using items. Because the transform is orthogonal, dot products are preserved and inference outputs are unchanged.
  - Results: cross-period user similarity rose from 0.013 to 0.82 and item similarity from 0.042 to 0.82; rank correlation rose from 0.035 to 0.62.
  - The cost is linear in users and items, with one e×e matmul per embedding. — [arXiv 2508.07574](https://arxiv.org/html/2508.07574v1)
- **LinkedIn Pensieve** ([LinkedIn engineering blog 2020](https://engineering.linkedin.com/blog/2020/pensieve))
  - Training is offline (TensorFlow on YARN). Inference is nearline (Beam on Samza), off the request path.
  - Embeddings are published to Venice (KV store) plus Kafka and exposed in the Feature Marketplace. Six versions were published in parallel, switching versions is a one-line change, and offline and nearline pipelines run in parallel for A/B tests. Unchanged embeddings are deduplicated rather than rewritten.
  - In downstream XGBoost, the embeddings took "a supermajority" of feature importance, and each integration gave statistically significant single-digit-% metric gains.
- **Backward-compatible embeddings** (Hu et al., "Learning Backward Compatible Embeddings", KDD 2022) are an alternative to post-hoc alignment that train new versions to stay compatible with old consumers. — [arXiv 2206.03040](https://ar5iv.labs.arxiv.org/html/2206.03040)

### Inferences
- **Compute sizing for a telecom operator (my extrapolation, not sourced)**: Nubank's ~300 A100-GPU-hours per day for 100M+ users with long transaction histories implies roughly 30–300 A100-hours per day for 10^7–10^8 subscribers with similar model sizes. Pinterest-style active-user-only incremental inference and shorter sequences (aggregating CDRs into hourly or daily tokens) can cut this a lot. Training a 24M–330M-parameter model is on the order of 1 week on 8 A100s per Nubank's numbers.
- **Recommended pattern**:
  - Monthly or quarterly pretraining with frozen, versioned checkpoints.
  - Daily batch embedding refresh for active users, published with `(model_version, as_of_ts)` keys.
  - Procrustes alignment, or dual-publishing N and N+1 for a migration window.
  - Point-in-time-correct historical embedding backfills, so downstream GBDTs can be retrained on embeddings as they existed at each training reference date (this avoids train/serve skew).
- **Monitoring**:
  - Per-version embedding distribution statistics: norms, PCA variance and population-stability on projected dimensions.
  - Cross-run neighbour overlap and rank correlation, as in Netflix.
  - Downstream score PSI and calibration.
  - Rolling out-of-time performance with a label delay equal to the churn horizon.
  - The Criteo drift numbers (−0.4% to −0.8% AUC per day in CTR) suggest drift should be measured, not assumed away. Churn labels drift more slowly but have long label latency.

### Gaps
- No telecom-operator write-up of a production user foundation model with costs was found.
- Uber was not covered in this session.
- No primary source was found for the Netflix Embedding Store's internals beyond the talk summary.

---

## Q5. Privacy and regulation: embedding inference attacks, DP/FL in telecom, PIPL/MIIT, GDPR/ePrivacy

### Takeaway
User embeddings are personal data. Membership and attribute inference against recommender embeddings is demonstrated (over 90% interaction-inference accuracy in federated settings), and DP defences currently carry large utility costs in recommenders. Telecom federated learning has been piloted (MTN–Ayoba). In China, CDR and location-derived data are "user personal information" under MIIT Order 24, and location tracking is *sensitive* PI under PIPL, requiring separate consent, a PIPIA, and an opt-out from personalised marketing. In the EU, ePrivacy Art. 6 and 9 require prior consent for using traffic or location data for marketing, and the replacement ePrivacy Regulation was withdrawn in February 2025, so the 2002 Directive still applies.

### Cited Findings
**Attacks and defences**
- A survey of membership inference on recommender systems (He et al., arXiv:2509.11080v3, Jan 2026) reports the following:
  - IFed-MIA achieved over 90% accuracy inferring user–item interactions in federated recommenders (Fed-NCF, Fed-LightGCN).
  - LDP reduced attack effectiveness by up to 67%, but cut recommendation accuracy by 65%.
  - In centralised recommenders, reaching 40% defence effectiveness cost 90% of model performance.
  - The privacy–utility trade-off remains open. — [arXiv 2509.11080](https://arxiv.org/html/2509.11080v3)
- Attribute inference from graph embeddings in recommendation, and defences against it: [arXiv 2101.12549](https://arxiv.org/pdf/2101.12549). Membership inference against recommender systems: [Zhang et al., arXiv 2109.08045](https://arxiv.org/pdf/2109.08045). Neither was fetched; they are listed for follow-up.

**Federated learning and DP in telecom**
- MTN (272M+ subscribers) and Ayoba piloted federated churn prediction with Flytxt and OpenMined (June 2022). They used vertical federated learning (SplitNN on PySyft) and private set intersection on encrypted MSISDNs. Churn was defined as 30 days of inactivity. Results were precision 84.78% and recall 82.64%, comparable to a shared-data RF baseline. DP was not used. — [OpenMined blog](https://openmined.org/blog/federated-privacy-preserving-analytics-for-secure-collaboration-among-telco-and-partners-to-improve-customer-engagement/)
- DP-FedProx churn (Sana et al., arXiv:2609.12470) used public Kaggle datasets only, 4 tenure-based clients, and ε=1.0 with δ=1e−5.
  - Dataset-1: DP-FedProx scored ROC-AUC 0.9735 versus 0.9756 centralised.
  - Dataset-2 (IBM Telco): 0.8272 versus 0.8737.
  - DP did not degrade the federated variants. This is weak evidence given the toy data. — [arXiv 2609.12470](https://arxiv.org/pdf/2609.12470)

**China**
- **MIIT Order No. 24**, 电信和互联网用户个人信息保护规定 (issued 2013-07-16, effective 2013-09-01).
  - Art. 4 defines user personal information to include "用户使用服务的时间、地点等信息", i.e. when and where the service was used. This means CDR and location data.
  - Art. 5 sets the principles of legality, propriety and necessity.
  - Art. 9 forbids collecting or using user PI without consent, or beyond what the service requires.
  - Art. 10 requires confidentiality and forbids selling or illegal provision to others. — [CAC copy](https://www.cac.gov.cn/2012-07/29/c_133142088.htm)
- **PIPL** (effective 2021-11-01):
  - Art. 13: legal bases, with no "legitimate interests" basis.
  - Art. 24: automated decision-making must be transparent and fair, and must not impose unreasonable differential pricing or treatment. Personalised marketing must offer non-personalised options or a convenient way to refuse, and individuals can request an explanation of decisions with major impact.
  - Arts. 28–29: sensitive PI includes "individual location tracking" (行踪轨迹) and requires specific (separate) consent where consent is the basis.
  - Art. 55: a PI impact assessment is required for sensitive PI, ADM and similar processing.
  - Art. 66: fines up to RMB 50M or 5% of prior-year revenue, plus RMB 10k–100k for responsible individuals. — [FPF analysis (secondary)](https://fpf.org/blog/chinas-new-comprehensive-data-protection-law-context-stated-objectives-key-provisions/)
- **工业和信息化领域数据安全管理办法（试行）** (MIIT, 工信部网安〔2022〕166号, effective 2023-01-01).
  - Telecom data is "data generated and collected in telecom business operations".
  - It sets three grades (general, important, core) with catalogues filed with the regulator, a named responsible person, and logs kept ≥6 months.
  - Important and core data need an annual risk assessment, domestic storage, and a security assessment before export. Data may not go to foreign enforcement bodies without MIIT approval. — [gov.cn](https://www.gov.cn/zhengce/zhengceku/2022-12/14/content_5731918.htm)

**EU**
- **ePrivacy Directive 2002/58/EC, Art. 6(3)**: traffic data may be processed for marketing electronic communications services or for value-added services only to the extent and for the duration necessary, with the subscriber's or user's *prior consent*, which can be withdrawn at any time. **Art. 6(1)** requires erasure or anonymisation when the data is no longer needed for transmission. — [legislation.gov.uk Art. 6](https://www.legislation.gov.uk/eudr/2002/58/article/6/data.html)
- **Art. 9(1)**: location data other than traffic data may be processed only if anonymised or with consent, for a value-added service. Users must be informed in advance of the type, purpose, duration and any third-party transfer, and consent can be withdrawn at any time. — [legislation.gov.uk Art. 9](https://www.legislation.gov.uk/eudr/2002/58/article/9/data.html)
- The Commission announced withdrawal of the proposed ePrivacy Regulation on 2025-02-11 (2025 work programme), so the Directive and its national transpositions remain in force. — [Hunton](https://www.hunton.com/privacy-and-cybersecurity-law-blog/european-commission-withdraws-eprivacy-regulation-and-ai-liability-directive-proposals); [TechCrunch](https://techcrunch.com/2025/02/12/eu-abandons-eprivacy-reform-as-bloc-shifts-focus-to-competitiveness-and-fostering-data-access-for-ai)
- The EDPB opinion on the ePrivacy–GDPR interplay (2019) says the ePrivacy-specific rules take precedence over GDPR legal bases where they apply. — [EDPB 2019 opinion PDF](https://www.edpb.europa.eu/sites/default/files/files/file1/201905_edpb_opinion_eprivacydir_gdpr_interplay_en.pdf) (not fetched; title-level citation)

### Inferences
- A user foundation model trained on CDR, location or traffic data produces embeddings that remain personal data, and that may encode sensitive location trajectories. Under PIPL, using them for retention marketing needs a consent basis that covers this purpose, separate consent for location tracks, a PIPIA, and an opt-out path from personalised offers. Under ePrivacy, prior consent is needed for traffic- or location-based marketing. Raw cell-ID trajectories are higher risk than aggregated usage counts.
- Engineering mitigations: tokenise at coarse spatial and temporal granularity, keep raw location out of pretraining unless consent covers it, restrict access to embedding tables (treat them as PI), audit with attribute-inference probes (can embeddings predict sensitive attributes?), and consider DP fine-tuning heads rather than DP pretraining, given the utility costs reported for recommenders.
- Uplift targeting interacts with PIPL Art. 24's ban on "unreasonable differential treatment". Giving offers only to "persuadables" is differential treatment that may need documented justification.

### Gaps
- No primary-source quantification was found of attribute inference specifically from telecom user embeddings.
- Full PIPL article text was taken from FPF's English analysis, not the NPC Chinese original.
- Whether MIIT classifies aggregated CDR features as "important data" depends on provincial catalogues, which were not retrieved.
- The current status of GDPR Art. 22 enforcement on churn-retention ADM in EU telcos was not researched.
