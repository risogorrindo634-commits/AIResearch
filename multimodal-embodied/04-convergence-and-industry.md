# 04 多模态统一与产业格局：哪些层会合并，谁会受益

> 最后更新：2026-12-09 · **一句话判断**：短期内（到 2027 年底）不会出现"一个模型同时做语言推理、视频生成和机器人控制"的统一模型，格局是**分层的**；但层与层之间在两个方向合并：**向上**，LLM 厂商把视频生成做成原生模态（Gemini Omni）；**向下**，视频 / 世界模型和动作模型合并成世界-动作模型。资本押注的是中下层：机器人基础模型和世界模型公司的估值在 2026 年上升最快（Skild 140 亿美元、Physical Intelligence 正在谈 200 亿美元、World Labs 被 AMD 以 82 亿美元收购）。Google 是唯一在所有层都有布局的公司，是最可能把编排层和执行层打通的玩家。

返回 [专题总览](README.md)

---

## 1. 统一的进展：三个方向

### 1.1 LLM 吸收视频生成：Gemini Omni（2026-05-19）

[Gemini Omni](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-omni/)〔官方〕被描述为"可以从任意输入生成任何东西的新模型，从视频开始"：

- 从图像、音频、视频、文本的任意组合生成视频；**多轮对话编辑**，保持角色和场景连续性。
- 强调"改进的直觉物理"和"利用 Gemini 的世界知识"（历史、科学、文化背景）。
- 计划扩展到图像、音频等其他输出模态。
- 首发模型 Gemini Omni Flash，面向 Gemini 订阅用户和 Google Flow，在 YouTube Shorts 免费开放。
- 官方文章**没有说明它与 Veo 的关系**，无法判断是一个真正的统一模型还是 Gemini 前端 + 视频解码器的组合【待核实】。

**含义**：从用户的角度看，"文本模型做视频"和"视频模型做视频"的界限消失了，用户面对的是同一个对话界面。这是"专用模型被语言模型调用"的进一步形态：**专用模型被吸收进语言模型的产品里**。

### 1.2 视频模型吸收推理：Veo 3 零样本能力

见 [03 第 4 节](03-world-models-and-wam.md#4-视频模型作为通用视觉推理者反方向的统一)。视频模型表现出短程物理推理能力，但长程逻辑仍弱。

### 1.3 视频模型吸收动作：世界-动作模型

见 [03 第 2 节](03-world-models-and-wam.md#2-世界-动作模型wam视频模型变成机器人控制器)。这是 2026 年最实质的合并。

### 1.4 什么时候会完全统一

| 条件 | 现状 |
|---|---|
| 一个模型同时有前沿级语言推理 | ✅ 前沿 LLM 具备 |
| 同一模型生成高质量视频 | ⚠️ Gemini Omni 可能是，但未公开架构 |
| 同一模型输出机器人动作 | ❌ 前沿 LLM 直接控制成功率 0–5.5%；机器人模型的语言能力远弱于前沿 LLM |
| 推理速度满足实时控制 | ❌ LLM 0.2–0.4 Hz；WAM 7 Hz；底层控制要求 200 Hz–1 kHz |

**判断**：控制频率的差距意味着即使出现统一模型，也会以**分层部署**的方式运行：同一套权重的不同"速度档位"，或一个大模型蒸馏出多个小模型。物理上的分层不会消失。见预测 [P-ME-03](../predictions.md)。

---

## 2. 主要玩家的布局

按 [README 第 2 节](README.md#2-分层格局图) 的四层：L1 编排层（通用 LLM）、L2 具身推理层、L3 物理先验层（视频 / 世界模型）、L4 执行层（动作模型）。

| 公司 | L1 | L2 | L3 | L4 | 2026 年关键动作 |
|---|---|---|---|---|---|
| **Google / DeepMind** | Gemini | Gemini Robotics ER 2（公开） | Veo、Genie 4、Gemini Omni | Gemini Robotics 2、On-Device 2 | **唯一全栈**；ER 2 把 VLA 当工具；Genie 4 演示与机器人结合；Waymo 用 Genie 3 做自动驾驶仿真 |
| **OpenAI** | GPT | 未公开 | Sora（产品已关停，研究转向机器人世界模拟） | 未公开 | 关停 Sora App / API；投资 Physical Intelligence【待核实】 |
| **Anthropic** | Claude | — | — | — | 以安全研究方式进入（Frontier Red Team 机器人实测）；Claude Code 是代码视频的主要工具之一 |
| **NVIDIA** | — | GR00T 2 中的推理智能体 | Cosmos 3（开放权重） | GR00T 2（WAM）、DreamZero | 定义并推动"世界-动作模型"；全栈工具链（Isaac、Jetson Thor） |
| **Meta / AMI Labs** | Llama | — | V-JEPA 2（Meta）；AMI Labs（LeCun，2026-03 融资 10.3 亿美元） | — | 潜空间路线，尚无大规模演示 |
| **Runway** | — | — | Gen-4.5、GWM-1、GWM Worlds 2 | **Praxis-1**（开放权重 WAM） | 从视频生成转向机器人；估值约 53 亿美元 |
| **World Labs**（被 AMD 收购） | — | — | Marble、Atlas | — | AMD 82 亿美元收购（2026-09 宣布） |
| **Physical Intelligence** | — | π0.7 高层策略 | π0.7 内含世界模型子目标 | π0.x | 2026-11 约 10 亿美元融资，Lux Capital 与 Situational Awareness 联合领投，正在谈 200 亿美元估值 [Dealroom](https://dealroom.co/news/178507-aschenbrenner-letter-reveals-stake-in-1b-physical-intelligence-round/)【待核实，来源为泄露的投资人信件】 |
| **Skild AI** | — | Skild Brain | — | Skild Brain | 2026-01 估值超过 140 亿美元 [TechCrunch](https://www.techcrunch.com/2026/01/14/robotic-software-maker-skild-ai-hits-14b-valuation/)〔媒体〕 |
| **Figure** | — | Helix S2 | — | Helix S1 / S0 | 全身三层架构；自研 BotQ 工厂 |
| **Tesla / xAI** | Grok | — | — | Optimus 自研 | Optimus 接入 Grok 语音助手；Tesla 与 xAI 合作 "Digital Optimus" [Electrek](https://electrek.co/2026/03/11/musk-confirms-xai-tesla-joint-digital-optimus-project-shareholder-lawsuit/)〔媒体〕【待核实，细节有限】 |
| **快手** | — | — | 可灵 | — | 视频生成商业化最成功：2026Q2 收入超过 8.5 亿元 |
| **字节跳动** | 豆包 | — | Seedance 2.0 | GR-3（Seed） | 视频与机器人两条线都有 |
| **阿里 / 蚂蚁** | Qwen | — | HappyHorse 1.0（开源）、Wan | LingBot-VA（蚂蚁，WAM） | 开源路线 |
| **智元、宇树、智平方等** | — | 自研 | — | 自研 | 硬件出货领先 |

**观察**：

1. **只有 Google 在四层都有产品**。如果"编排层 + 执行层打通"是终局，Google 的位置最好。
2. **OpenAI 和 Anthropic 都没有自己的执行层产品**。OpenAI 关停了 Sora 产品；Anthropic 只做研究。它们的机器人策略更像"做最好的 L1，让别人来调用"。
3. **NVIDIA 是 L3 + L4 的主要定义者**，而且以开放权重方式发布，目的是卖芯片和工具链，不是卖模型。
4. **视频生成公司里，Runway 是唯一明确转向 L4 的**。快手、字节的视频业务目前仍以内容和广告为主。

---

## 3. 资本：钱流向哪一层

| 时间 | 事件 | 层 | 来源 |
|---|---|---|---|
| 2025-11 | Physical Intelligence 估值 56 亿美元 | L2–L4 | [Bloomberg](https://news.bloomberglaw.com/private-equity/robotics-startup-physical-intelligence-valued-at-5-6-billion)〔媒体〕 |
| 2026-01 | Skild AI 估值超过 140 亿美元（约为此前三倍） | L2–L4 | [TechCrunch](https://www.techcrunch.com/2026/01/14/robotic-software-maker-skild-ai-hits-14b-valuation/)、[Crunchbase](https://news.crunchbase.com/venture/robotics-startup-skild-ai-triples-valuation/)〔媒体〕 |
| 2026-02 | Runway E 轮 3.15 亿美元，估值约 53 亿美元 | L3 | [汇总](https://newmarketpitch.com/blogs/news/ai-video-generation-market-size)〔分析〕 |
| 2026-03 | AMI Labs 融资 10.3 亿美元，投前估值 35 亿美元 | L3 | [TechCrunch](https://techcrunch.com/2026/03/09/yann-lecuns-ami-labs-raises-1-03-billion-to-build-world-models/)〔媒体〕 |
| 2026-03 | Physical Intelligence 洽谈以 110 亿美元估值融资 10 亿美元 | L2–L4 | [Bloomberg](https://news.bloomberglaw.com/artificial-intelligence/ai-robotics-lab-in-talks-to-nab-1-billion-at-11-billion-value)〔媒体〕 |
| 2026-03 | OpenAI 宣布关停 Sora | L3（消费产品） | [Axios](https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app)〔媒体〕 |
| 2026-06 | 智平方近 50 亿元融资，估值超过 200 亿元 | L2–L4 | [IT之家](https://www.ithome.com/1/020/289.htm)【待核实】 |
| 2026-09 | AMD 宣布 82 亿美元收购 World Labs | L3 | [TechCrunch](https://techcrunch.com/2026/09/28/amd-will-acquire-fei-fei-lis-world-labs-for-8-2-billion/)〔媒体〕 |
| 2026-11 | Physical Intelligence 约 10 亿美元融资完成，传正在谈 200 亿美元估值 | L2–L4 | [Dealroom](https://dealroom.co/news/178507-aschenbrenner-letter-reveals-stake-in-1b-physical-intelligence-round/)【待核实】 |

**解读**：2026 年估值上升最快的不是视频生成公司（Runway 约 26 倍 ARR 的估值，相对平稳），而是**机器人基础模型公司**。资本的判断与本专题一致：文本模型没有吃掉执行层，执行层的价值还在上升。

---

## 4. 硬件与出货：中国领先

| 数据 | 来源 |
|---|---|
| 2025 年中国厂商占全球人形机器人出货 97% | [Bloomberg](https://www.bloomberg.com/news/articles/2026-01-08/chinese-firms-dominated-global-humanoid-robot-shipments-in-2025)、[TechRepublic](https://techrepublic.com/article/news-humanoid-robot-shipments-chinese-vendors)〔媒体〕 |
| 宇树 2025 年出货超过 5,500 台人形机器人 | [SCMP](https://scmp.com/tech/tech-trends/article/3340446/chinas-unitree-ships-more-5500-humanoid-robots-2025-surpassing-us-peers)〔媒体〕 |
| 2026H1 全球人形机器人出货近 2.5 万台，同比 +432%；智元超过 8,600 台，约 35%，位居第一 | IDC，经 [Robotics & Automation News](https://roboticsandautomationnews.com/2026/10/02/idc-data-shows-agibot-led-global-humanoid-robot-shipments-in-h1-2026/105463/) 转述〔媒体〕 |

**含义**：模型层的进步在降低"每台机器人需要的示教数据"（GR00T 2：5 条演示把未见任务成功率从 40% 提到 95%；Gemini Robotics On-Device 2：少于 200 个示例适配新本体）。这对出货量大、本体种类多的中国硬件厂商是利好：它们可以采用开放权重的基础模型（GR00T、π0 系列、Praxis-1），把竞争集中在硬件成本和场景数据上。但这也意味着**模型层的价值可能被少数基础模型公司拿走**，硬件厂商面临"安卓化"。

---

## 5. 商业模式的变化

| 旧模式 | 新模式 | 证据 |
|---|---|---|
| 视频模型直接卖给消费者（订阅） | 视频模型作为 API 被智能体和企业工作流调用；或由平台补贴（快手、字节、Google） | Sora 关停；可灵企业 + 海外收入增长；Activant："持久价值在编排层" |
| 模板 / 动画工具卖给设计师 | 组件库和渲染框架卖给（或开源给）智能体 | Remotion Agent Skills、HyperFrames 开源 |
| 机器人公司自研全栈 | 基础模型公司授权模型，硬件公司专注本体 | π0 系列开放权重、GR00T 开放、Praxis-1 开放权重、Skild "通用大脑" |
| 机器人能力以"技能"出售 | 能力以"可调用的工具"暴露给 LLM 编排层 | Gemini Robotics ER 2 把 VLA 声明为工具 |
| 世界模型作为娱乐产品 | 世界模型作为机器人 / 自动驾驶的评估和数据基础设施 | Runway 评估相关性 0.95；Waymo World Model |

---

## 6. 五种情景（到 2028 年）

| 情景 | 描述 | 主观概率 | 什么信号会提高它 |
|---|---|---|---|
| **A. 稳定分层** | LLM 编排、VLA / WAM 执行的分层长期稳定；各层由不同公司主导 | 40% | 机器人模型公司继续独立融资；LLM 厂商不推出执行层产品 |
| **B. 全栈整合** | 少数全栈厂商（Google、NVIDIA）打通编排层和执行层，第三方专用模型被边缘化 | 25% | Gemini Robotics VLA 公开可用；Google 在机器人基准上明显领先 |
| **C. 自下而上统一** | 机器人基础模型（π、GR00T 系列）的语言能力赶上来，不再需要外部 LLM 编排 | 15% | π0.7 式"语言指导蒸馏"规模化；机器人模型在通用语言基准上接近前沿 LLM |
| **D. 自上而下统一** | 前沿 LLM 吸收视频和动作，直接控制机器人 | 5% | 见预测 [P-ME-02](../predictions.md)：前沿 LLM 直接控制达到 50% |
| **E. 视频底座主导** | 视频 / 世界模型预训练成为机器人能力的主要来源，视频公司成为机器人基础模型公司 | 15% | 人类视频比例继续提升带来能力提升；Runway Praxis-1 等被广泛采用 |

情景之间不完全互斥（例如 B 和 E 可以同时发生：Google 用 Veo / Genie 做底座）。概率是写下时的主观判断，供季度回顾对照。

---

## 7. 对初步判断"几个值得注意的信号"的核对

| 信号 | 核对 |
|---|---|
| 代码正在成为模型和物理世界之间的通用接口，谁的编码和工具调用能力强，谁就能当编排层 | **前半句部分成立**：视频侧是代码，机器人侧主要是工具调用和视觉接口（画面标点、子目标图像）。**后半句成立**，但要补充"视觉能力"：GR00T 2 和 Anthropic 的实验都显示，编排者的视觉理解比编码能力更关键 |
| 专用模型的价值从"直接面向用户"转向"被语言模型调用的工具"，商业模式会跟着变 | **成立**，见第 5 节 |
| 真正的分水岭是语言模型能不能学会物理直觉 | **成立**，但更可能从下往上发生（视频 / 动作模型获得语言能力），见情景 C、E |

---

## 8. 开放问题

- [ ] Gemini Omni 是否真的是单一模型？Google 会不会把 Omni 与 Gemini Robotics 合并？
- [ ] OpenAI 关停 Sora 产品后，机器人世界模拟研究会以什么形式发布？
- [ ] 中国硬件厂商会采用开放权重的西方基础模型，还是坚持自研（智元、智平方、字节 GR 系列）？
- [ ] 机器人基础模型公司的收入何时出现公开数字？目前估值几乎完全基于技术预期。
