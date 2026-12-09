# 来源清单：多模态生成与具身智能

> 最后更新：2026-12-09 · 分级沿用仓库 [sources.md](../sources.md)：**A** 一手（论文、官方技术报告、官方博客），**B** 有可靠引用的二手分析，**C** 媒体与博客（只作线索）。

返回 [专题总览](README.md)

## 代码生成视频

| 来源 | 级别 | 引用的关键内容 |
|---|---|---|
| [Remotion：Building with Remotion and AI](https://remotion.dev/docs/ai/) | A | Agent Skills、Claude Code / ChatGPT 插件、WebMCP、Markdown 文档 |
| [HeyGen Research：HTML to Video（2026-06-22）](https://www.heygen.com/research/html-to-video)、[GitHub](https://github.com/heygen-com/hyperframes) | A | HyperFrames 设计：纯 HTML 恢复创作幅度、seek 逐帧确定性渲染、围绕 Gemini Flash 设计 |
| [Code2Video（arXiv 2510.01174）](https://arxiv.org/abs/2510.01174) | A | 规划-编码-审查三智能体；TeachQuiz；比直接写代码提升 40% |
| [a16z：It's time for agentic video editing（2026-01）](https://a16z.com/its-time-for-agentic-video-editing/) | B | 智能体剪辑的三个条件；Eddie AI、Glif、Descript 等案例 |
| [Activant：Is Video AI Having Its GPT-3 Moment?（2026-06）](https://www.activantcapital.com/pdfs/is-video-ai-having-its-gpt-3-moment.pdf) | B | 编排层价值；模型半衰期约 30 天；Sora 算力与收入【单一来源】；企业侧 ROI 案例 |
| [AI 视频市场规模与算力经济汇总](https://newmarketpitch.com/blogs/news/ai-video-generation-market-size) | B | 可灵季度收入、Runway ARR 估算、API 价格、Sora 关停日期 |
| [财新：中国科技巨头 AI 视频淘金（2026-04-24）](https://www.caixinglobal.com/2026-04-24/in-depth-chinas-tech-titans-tussle-in-ai-video-gold-rush-102437533.html) | C | 可灵 2025 年收入、Seedance 2.0 定价、中国其他玩家 |
| [Axios：OpenAI 关停 Sora（2026-03-24）](https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app) | C | Sora 关停与研究团队转向 |

## 文本模型控制机器人

| 来源 | 级别 | 引用的关键内容 |
|---|---|---|
| [Anthropic Frontier Red Team：Claude plays robotics（2026-07-09）](https://anthropic.com/research/claude-plays-robotics) | A | 直接操作 0–5.5%；人形站立 0 次；83 Hz vs 0.2–0.4 Hz；监督 VLA 更差；光标工具 6% → 32% |
| [Gemini Robotics 2（2026-07-30）](https://deepmind.google/blog/gemini-robotics-2-brings-whole-body-intelligence-to-robots/) | A | 三模型产品线；各类任务成功率；On-Device 2 少于 200 示例 |
| [Gemini Robotics ER 2](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-robotics-er-2/)、[Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/gemini-robotics-embodied-reasoning-2-is-now-available-on-google-cloud) | A | 把 VLA 声明为工具；Live API；Spot 演示 |
| [Figure Helix 02（2026-01-27）](https://figure.ai/news/helix-02)、[Helix（2025-02）](https://figure.ai/news/helix) | A | S2 / S1 200 Hz / S0 1 kHz；替换 109,504 行 C++；4 分钟洗碗机任务 |
| [Physical Intelligence π0.7（2026-04-16）](https://pi.website/pi07)、[arXiv 2604.15483](https://arxiv.org/abs/2604.15483) | A | 高层策略 + 世界模型子目标 + 动作专家；组合泛化；语言指导蒸馏 |
| [The Decoder 对 π0.7 的评论](https://the-decoder.com/physical-intelligence-shows-robot-model-with-llm-like-generalization-flaws-included/) | C | "像 LLM 一样的泛化与缺陷" |
| [NVIDIA GR00T 2（2026-11）](https://research.nvidia.com/labs/gear/gr00t-2)、[白皮书](https://research.nvidia.com/labs/gear/gr00t-2/assets/gr00t2_whitepaper.pdf) | A | WAM；推理智能体 71–84 → 97–98 / 100；视觉引导 40% → 92%；预训练数据构成 |
| [Weights or Skills? 综述（arXiv 2608.01851）](https://www.alphaxiv.org/overview/2608.01851) | A | 权重 vs 技能；自我改进阶梯；77 个系统 |
| [ByteDance Seed GR-3 技术报告](https://seed.bytedance.com/zh/public_papers/gr-3-technical-report) | A | 通用机器人 VLA |
| [IT之家：智平方 AlphaBrain（2026-10-30）](https://www.ithome.com/1/020/289.htm) | C | 类脑三层架构；估值；宣传性数字【待核实】 |
| [SayCan](https://arxiv.org/abs/2204.01691)、[Code as Policies](https://arxiv.org/abs/2209.07753)、[VoxPoser](https://arxiv.org/abs/2307.05973)、[RT-2](https://arxiv.org/abs/2307.15818) | A | 历史脉络 |

## 世界模型与世界-动作模型

| 来源 | 级别 | 引用的关键内容 |
|---|---|---|
| [DreamZero：World Action Models are Zero-shot Policies（arXiv 2602.15922）](https://arxiv.org/abs/2602.15922) | A | 14B、7 Hz；泛化比 SOTA VLA 高 2 倍以上；纯视频演示 +42% |
| [NVIDIA：Pretrained to Imagine, Fine-Tuned to Act（2026-06）](https://developer.nvidia.com/blog/pretrained-to-imagine-fine-tuned-to-act-the-rise-of-world-action-models/) | A | WAM 定义、代表工作、训练与推理代价（7.4 倍算力、3–4 倍延迟）、RoboArena 分数 |
| [The Robot Report：Runway Praxis-1（2026-10-02）](https://www.therobotreport.com/runway-introduces-praxis-1-world-action-model-robotics/)、[Runway 策略评估](https://runwayml.com/research/accelerating-robot-policy-evaluation)、[Runway GWM-1](https://runwayml.com/research/introducing-runway-gwm-1) | A / C | 开放权重 WAM；评估相关性 0.95 |
| [GigaWorld-1 / WMBench（arXiv 2607.02642）](https://arxiv.org/abs/2607.02642) | A | 评估器可靠性取决于长时程动作忠实性 |
| [WorldGym](https://arxiv.org/html/2506.00613v3)、[WorldEval](https://arxiv.org/html/2505.19017v1)、[Scalable Policy Evaluation](https://arxiv.org/html/2511.11520v2)、[1X World Model](https://www.1x.tech/1x-world-model.pdf) | A | 世界模型作为策略评估环境 |
| [Video models are zero-shot learners and reasoners（arXiv 2509.20328）](https://arxiv.org/abs/2509.20328) | A | Veo 3 零样本视觉任务；帧链 |
| [MME-CoF：Are Video Models Ready as Zero-Shot Reasoners?（arXiv 2510.26802）](https://arxiv.org/abs/2510.26802v1) | A | 尚不能独立推理；短程好、长程差 |
| [Dreamer 4（arXiv 2509.24527）](https://arxiv.org/abs/2509.24527) | A | 在可扩展世界模型中训练智能体 |
| [questions/world-models.md](../questions/world-models.md) | — | Genie 4、Cosmos 3、AMI Labs、World Labs 等持续追踪 |

## 统一与产业

| 来源 | 级别 | 引用的关键内容 |
|---|---|---|
| [Google：Introducing Gemini Omni（2026-05-19）](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-omni/)、[TechCrunch](https://techcrunch.com/2026/05/19/googles-gemini-omni-turns-images-audio-and-text-into-video-and-thats-just-the-start/) | A / C | 任意输入生成视频、多轮编辑、直觉物理 |
| [TechCrunch：Skild AI 估值 140 亿美元（2026-01-14）](https://www.techcrunch.com/2026/01/14/robotic-software-maker-skild-ai-hits-14b-valuation/) | C | Skild 估值 |
| [Bloomberg：PI 估值 56 亿美元（2025-11）](https://news.bloomberglaw.com/private-equity/robotics-startup-physical-intelligence-valued-at-5-6-billion)、[Bloomberg：PI 洽谈 110 亿美元估值（2026-03）](https://news.bloomberglaw.com/artificial-intelligence/ai-robotics-lab-in-talks-to-nab-1-billion-at-11-billion-value)、[Dealroom：PI 10 亿美元轮（2026-12-03）](https://dealroom.co/news/178507-aschenbrenner-letter-reveals-stake-in-1b-physical-intelligence-round/) | C | PI 融资与估值【后者待核实】 |
| [TechCrunch：AMD 收购 World Labs（2026-09-28）](https://techcrunch.com/2026/09/28/amd-will-acquire-fei-fei-lis-world-labs-for-8-2-billion/)、[TechCrunch：AMI Labs 融资（2026-03-09）](https://techcrunch.com/2026/03/09/yann-lecuns-ami-labs-raises-1-03-billion-to-build-world-models/) | C | 世界模型公司资本事件 |
| [IDC H1 2026 人形机器人出货（转述）](https://roboticsandautomationnews.com/2026/10/02/idc-data-shows-agibot-led-global-humanoid-robot-shipments-in-h1-2026/105463/)、[Bloomberg 2025 出货](https://www.bloomberg.com/news/articles/2026-01-08/chinese-firms-dominated-global-humanoid-robot-shipments-in-2025)、[SCMP：宇树 2025](https://scmp.com/tech/tech-trends/article/3340446/chinas-unitree-ships-more-5500-humanoid-robots-2025-surpassing-us-peers) | C | 出货量 |
| [Electrek：Tesla 与 xAI 的 Digital Optimus（2026-03-11）](https://electrek.co/2026/03/11/musk-confirms-xai-tesla-joint-digital-optimus-project-shareholder-lawsuit/) | C | Tesla / xAI 合作【待核实】 |

## 后续检索关键词

arXiv cs.RO / cs.CV：world action model, video policy, policy evaluation world model, embodied reasoning, hierarchical VLA, code as policy, LLM robot supervision；视频：agentic video editing, code-to-video, HTML video rendering。
