# 信息来源

每周汇总时按这个清单检索。来源分级：**A** 一手（论文、官方技术报告、基准数据），**B** 有可靠引用的二手分析，**C** 媒体与博客（只作线索，需回溯到 A/B）。

## 论文与预印本（A）
- arXiv：cs.LG、cs.AI、cs.CL、cs.RO、cs.CV（关键词：world model, JEPA, video generation + action, self-improvement, automated AI research, long-horizon agent, agent memory）
- 主要会议：NeurIPS、ICML、ICLR、CoRL、RSS

## 实验室官方（A）
- Google DeepMind（Genie、SIMA、AlphaEvolve 等）
- OpenAI、Anthropic、Meta FAIR / AMI Labs（LeCun）
- NVIDIA（Cosmos、GR00T）、World Labs（李飞飞）
- 各模型发布时的 system card / model card（包含自动化 AI 研发、智能体能力评估）

## 评估与数据（A/B）
- METR：任务时长（time horizon）测量、自动化 AI 研发评估
- Epoch AI：算力、训练规模、基准趋势
- 基准排行榜：SWE-bench、Terminal-Bench、OSWorld、MLE-bench、RE-Bench、PaperBench、GDPval
- Forecasting Research Institute、AI Futures Project

## 递归自我改进（RSI）专题（问题文件 [questions/rsi.md](questions/rsi.md)）
2026 年下半年起这个方向的材料从"实验室声明 + 综述"转向"可提交的基准"，所以按**出题方是谁**分两类检索。

- **第三方出题的基准（A）**：[RSI Bench](https://labs.scale.com/leaderboard/rsi-bench)（Scale Labs，解读见 [deep-dives/rsi-bench.md](deep-dives/rsi-bench.md)）、[Flex-RSI](https://arxiv.org/abs/2611.08946)、[RSI4S-Bench](https://arxiv.org/abs/2612.10785)、MLE-bench 与 PaperBench（OpenAI）、RE-Bench（METR）
- **厂商自建自评的基准（A，一手陈述，须标注未经第三方复现）**：[Hypervolve RSI-Compass](https://hypervolve.ai/research/rsi-compass)（[排行榜](https://hypervolve-ai.github.io/rsi-compass/)、[仓库](https://github.com/hypervolve-ai/rsi-compass)，技术报告在 `docs/paper/rsi-compass.pdf`）
- **公司与实验室的一手页面（A）**：[Hypervolve 研究页](https://hypervolve.ai/research)（M-RSI 技术博客与案例库，解读见 [deep-dives/hypervolve-rsi.md](deep-dives/hypervolve-rsi.md)）、[Anthropic Institute](https://www.anthropic.com/institute/recursive-self-improvement)、[OpenAI 研究加速](https://openai.com/index/research-acceleration-view-inside-openai/)、[Weco AI 博客](https://weco.ai/blog/first-evidence-of-recursive-self-improvement)、Google DeepMind（AlphaEvolve、前沿安全框架）、Sakana AI（Darwin Gödel Machine、AI Scientist）、Meta FAIR（Hyperagents）
- **方法性长文（A/B）**：[Lil'Log](https://lilianweng.github.io/)（翁荔，harness 工程与自我改进）
- **线索索引（C，不直接引用，须回溯到 A/B）**：[lobehub/awesome-rsi](https://github.com/lobehub/awesome-rsi)
- **arXiv 关键词**：recursive self-improvement、self-evolving agent、harness optimization、automated AI research、meta-agent、skill evolution

## 预测市场（B）
- Metaculus、Manifold：用于校准自己的概率

## 二手分析（B/C）
- Import AI（Jack Clark）、Interconnects（Nathan Lambert）、SemiAnalysis 等通讯
- 相关 awesome 列表（如 awesome-rsi）作为线索索引

## 推荐系统 / 用户行为预测（专题 [recsys/](recsys/README.md)）
- arXiv：cs.IR（关键词：generative recommendation, semantic ID, recommendation scaling law, user behavior modeling, CTR prediction, sequential recommendation, LLM recommender）
- 会议（A）：RecSys、KDD（ADS 工业赛道）、WWW、SIGIR、CIKM、WSDM
- 工业技术博客与报告（A/B）：Engineering at Meta、Netflix TechBlog、Google Research、Pinterest Engineering、快手 OneRec 团队技术报告、字节跳动、阿里妈妈技术、美团技术团队
- 开源代码与基准（A）：xai-org/x-algorithm、TorchRec、FuxiCTR/BARS、RecBole、Kwai26 等公开数据集
- 公开数据集一手页面（A）：Hugging Face 数据卡（yandex/yambda、deepvk/VK-LSVD、criteo/CriteoClickLogs、t-tech/T-ECD、McAuley-Lab/Amazon-Reviews-2023、TAAC2025/TencentGR-10M 与 TencentGR-1M、criteo/CriteoPrivateAd）、ailab.criteo.com、kuairand.com、天池数据集、Harvard Dataverse（Telecom Italia）、Zenodo、webscope.sandbox.yahoo.com（Yahoo Webscope 目录，用于核实 R10 下架）、habr.com/ru/companies/tbank（T-ECD 厂商博客，用于核实时间戳加噪）、recsyschallenge.com、metabrainz.org/datasets/derived-dumps（MLHD+ 许可）、recsys.westlake.edu.cn（MicroLens 条款）、github.com/TencentAdvertisingAlgorithmCompetition/baseline_2025（TencentGR 截断规则）、ailab.criteo.com/download-criteo-1tb-click-logs-dataset（Criteo 1TB schema）、github.com/RecFlow-ICLR/RecFlow（字段清单）、reczoo/TaobaoAd_x1 数据卡（Taobao Ad 字段）；核实口径见 [recsys/datasets/](recsys/datasets/README.md)

## 多模态生成与具身智能（专题 [multimodal-embodied/](multimodal-embodied/README.md)）
- arXiv：cs.RO、cs.CV（关键词：world action model, video policy, policy evaluation world model, embodied reasoning, hierarchical VLA, code as policy, code-to-video, agentic video editing）
- 实验室与公司官方（A）：Google DeepMind（Gemini Robotics、Veo、Genie、Gemini Omni）、NVIDIA GEAR（GR00T、DreamZero、Cosmos）、Physical Intelligence、Figure、Runway Research、Anthropic Frontier Red Team、ByteDance Seed、HeyGen Research、Remotion
- 行业数据（B/C）：IDC / Counterpoint 人形机器人出货、快手财报（可灵收入）、Sacra、Activant 等投资研究

