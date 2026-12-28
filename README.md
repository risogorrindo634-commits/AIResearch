# AIResearch：AI 前沿问题追踪

跟踪 AI 研究最前沿的关键问题，记录进展，识别并预测下一步的发展方向。

按**问题**组织，而不是按论文组织：每个问题一份持续更新的"现状判断"，配合按月的进展日志和可回顾的预测记录，用来检验自己的判断是否准确。

## 正在追踪的问题

| 问题 | 文件 | 当前判断（一句话） |
|---|---|---|
| 世界模型 | [questions/world-models.md](questions/world-models.md) | 交互式世界生成已产品化，但用于机器人规划和训练的可靠性尚未被证明，缺少独立基准 |
| 递归自我改进（RSI） | [questions/rsi.md](questions/rsi.md) | 有界自我改进已是常态，头部实验室自报越过研发自动化阈值；开放式 RSI 未被证明，2026 年底新增的几个基准进一步显示"改进带不出原任务" |
| 长程智能体 | [questions/long-horizon-agents.md](questions/long-horizon-agents.md) | 可验证任务的时间跨度达数十小时、约 3.6 个月翻倍；瓶颈转向验证与判断力 |

日志标签：`世界模型` `RSI` `长程智能体` `推荐系统` `多模态与具身` `多智能体`

## 专题调研

| 专题 | 目录 | 一句话 |
|---|---|---|
| 用户行为预测与推荐系统（2016–） | [recsys/](recsys/README.md) | 14 个方向的突破性工作与时间线；当前主线是生成式、可扩展的推荐基础模型能否取代多阶段级联 |
| 公开数据集调研（规模/获取/RSI 适配度） | [recsys/datasets/](recsys/datasets/README.md) | 把通用大规模、中小规模与电信相关的公开数据集逐一核实规模、下载方式、字段、许可与评测协议，给出 RSI 适配度排序与三层选型组合（非商用研究前提，NC 条款不设限）。**规模按仓库体积、行为日志体积、交互条数三个维度分档**：仓库体积 100 GB 以上有 8 个仓库，行为日志百 GB 级只剩 5 份，交互条数 100 亿以上有 4 份；三者齐全且有官方时序协议、可直接下载的只有 **2 份**——Yambda-5B（195 GB、47.9 亿事件、官方时序协议 + 基线）与 VK-LSVD（452 GB、407.7 亿交互、官方 GTS），**"能做百亿级序列实验"的实际上只有 VK-LSVD 一份**；Criteo 1TB（276 GB）无用户 ID 只能做 CTR，Amazon Reviews 2023（750 GB）无官方切分，T-ECD（2.81 TB）时间戳被刻意加噪，TencentGR-10M 仓库 414 GB 但行为序列仅 9.8 GB，Kwai26 发布方未授予使用权，Yahoo R10（1,190 亿事件）已下架。**字段宽度**上"百 GB 级大宽表"不存在：100 GB 以上字段最多的是 Criteo 1TB 的 40 列（属高基数稀疏而非多列），真正上千列的 KDD Cup 2009（约 1.5 万变量）只有 5 万行，大规模宽表只能自己 join 多表；电信侧四类数据互不衔接，最接近运营商离网结构的是 KKBox，最接近画像宽表的是 KDD Cup 2009 |
| 跨公司汇总：十家推荐体系对电信的借鉴 | [recsys/applications/telecom-lessons-from-ten-companies.md](recsys/applications/telecom-lessons-from-ten-companies.md) | 把十份案例约 120 条"对电信的借鉴"去重为约 30 个手段并标注共识度，归纳生成式与判别式收敛、离线用户表示、长历史、多场景、延迟反馈等共性规律和九处路线分歧，按流失、携转、升降档、融合加装、营销决策、31 省多渠道映射，评估运营商条件下的可行性，给出 P0–P3 路线、合并后的 8 个实验和不适用经验的七个根因 |
| 公司案例：Meta 推荐系统 | [recsys/case-studies/meta/](recsys/case-studies/meta/README.md) | 以长记忆检索为起点拆解 Meta 的召回、排序、长历史建模与基础模型路线，并给出对电信预测的启示 |
| 公司案例：阿里巴巴推荐系统 | [recsys/case-studies/alibaba/](recsys/case-studies/alibaba/README.md) | 以长序列建模谱系为起点拆解阿里的召回、精排、多任务多场景、混排与大模型路线，与 Meta 横向对比，并给出对电信预测的启示 |
| 公司案例：Pinterest 推荐系统 | [recsys/case-studies/pinterest/](recsys/case-studies/pinterest/README.md) | 以离线批量用户表示为主线拆解 Pinterest 的嵌入体系、终身序列、生成式召回与冷启动，对比 Meta，并给出对电信预测的启示 |
| 公司案例：Google / YouTube 推荐系统 | [recsys/case-studies/google-youtube/](recsys/case-studies/google-youtube/README.md) | 以两阶段漏斗为起点拆解 Google 输出的经典组件（Wide & Deep、DCN、MMoE、logQ、REINFORCE）与 2025–2026 年的 Gemini 化（语义 ID、PLUM、TokenMinds），对比 Meta，并给出对电信预测的启示 |
| 公司案例：快手推荐系统 | [recsys/case-studies/kuaishou/](recsys/case-studies/kuaishou/README.md) | 以 OneRec 系列为起点拆解快手"用一个生成模型替换级联"的做法、证据边界与全业务扩张，与 Meta（保留级联）、阿里（大模型嵌入级联）对比，并给出对电信预测的启示 |
| 公司案例：字节跳动 / TikTok 推荐系统 | [recsys/case-studies/bytedance/](recsys/case-studies/bytedance/README.md) | 以 Monolith 实时训练与无冲突嵌入表为起点，拆解字节的排序骨干（RankMixer 家族）、端到端长序列（1 万到 10 万条）、统一架构（OneTrans-V2）与召回端生成式，与 Meta、快手、阿里、Pinterest 对比，并给出对电信快变任务的启示 |
| 公司案例：Netflix 推荐系统 | [recsys/case-studies/netflix/](recsys/case-studies/netflix/README.md) | 以"为留存而推荐"为主线拆解订阅制推荐体系：代理奖励与延迟反馈预测、推荐基础模型 FM 及三种接入方式、LLM 排序器 GenRec、整页生成 GenPage、封面个性化与因果测量，对比 Meta GEM，并给出对电信流失预测的启示 |
| 公司案例：Spotify 推荐系统 | [recsys/case-studies/spotify/](recsys/case-studies/spotify/README.md) | 以"免费增值 + 订阅"的留存为主线拆解音频推荐：消费广度预测流失（泛听型最多低 25 个百分点）、跨品类冷启动（音乐→播客→有声书）、通用用户嵌入、长期奖励的渐进估计（Impatient Bandits、LOPE）、语义 ID 生成式召回 GLIDE 与统一模型 NEO、用户可操控推荐（Prompted Playlist、Taste Profile、对话智能体），对比 Netflix，并给出对电信预测的启示 |
| 公司案例：LinkedIn 推荐系统 | [recsys/case-studies/linkedin/](recsys/case-studies/linkedin/README.md) | 以 2026 Feed 重建（LLM 双塔召回 + Feed SR 序列排序）为起点，拆解 LinkedIn 如何使用结构化职业档案与全站图、为什么 150B 的 360Brew 没有上线、LLM 实际进入了哪些环节，覆盖 Feed、PYMK、职位匹配、广告、通知，对比 Meta 与 Netflix，并给出对电信预测（套餐、终端、合约等结构化属性）的启示 |
| 公司案例：腾讯推荐系统 | [recsys/case-studies/tencent/](recsys/case-studies/tencent/README.md) | 以"多场景、多任务、样本稀疏"为主线拆解腾讯的 PLE、多嵌入与 STEM/AME、跨域长序列、广告基础模型 LFM4Ads、按价值扩容（Moira）与视频号广告生成式单模型（GPR、OneRanker），对比 Meta、阿里、快手，并给出对电信多省多渠道预测的启示 |
| 通用用户行为建模研究框架（v0.3） | [recsys/user-modeling-framework/](recsys/user-modeling-framework/README.md) | 先定决策、再验假设、最后选模型：六个要素、三个机制、四层问题，加五个可以被推翻的假设（可压缩、顺序有用、可共享、可迁移、可分离），每个假设给出实验分组、判定门槛、样本量和“不成立时怎么办”，并适配到电信。已用模拟数据和 Yambda 真实音乐数据检验前两个假设：两个任务都用不着序列模型，统计特征的设计更重要；框架自身也写明了怎样算失败 |
| 多模态生成与具身智能 | [multimodal-embodied/](multimodal-embodied/README.md) | 文本模型拿下了视频和机器人两边的编排层（代码做设计类视频、工具调用编排 VLA），但没拿下执行层（直接控制机械臂成功率 0–5.5%）；格局真正的变化是视频 / 世界模型预训练变成机器人策略的底座（世界-动作模型），三条线收敛为"语言编排 + 物理先验 + 动作执行"的分层结构 |
| RSI 推荐系统实验框架（编排 + 执行 + 评测） | [recsys/rsi-framework/](recsys/rsi-framework/design.md) | 把"用 RSI 方式自动迭代推荐模型"做成可执行的实验系统：三层分离 + 两份契约（编排层只输出实验卡、执行层只执行并返回证据、评测层独立持有封存测试集），固定且防刷分的评测协议（全局时序切分、全量排序、四种数据可见度、无偏校准集看门、哨兵任务、固定类别反馈），用小规模实验与缩放规律当"世界模型"但持续审计其保序率，以及停机规则和阶段 0–4 的出口标准；第 9 节用 2026 年下半年新出的四个 RSI 基准做了一轮外部对照，据此把"要进化的是技能文本而不是执行层代码"定为长期约束。2026-12-17 拆成两份：[design.md](recsys/rsi-framework/design.md) 是完整的设计文档，README.md 留作调研与证据底稿（核实记录、外部基准的完整数字与口径讨论都在那里，五处自相矛盾已就地改掉并留了更正标记）。design.md 补上字段级契约 A/B、`protocol.yaml` 与账本的完整 schema、闭环状态机、角色与权责、一张覆盖各层的指标总表（16 条门禁 + 14 条诊断），把"人工审核"拆成授权 / 仲裁 / 异常处理三类，并把测试集开封预算改成中心配额 |
| Clowder AI 项目调研（多 Agent 协作平台与 Harness 实践，2026-12） | [deep-dives/clowder-ai.md](deep-dives/clowder-ai.md) | 拆解 `zts212653/clowder-ai`（前身 Cat Café，约 160 万行 TS 自举工程、4.27k Stars）的 CLI 之上多载体接入、A2A 单队列投递内核、`next` 分支 Host 瘦身与 47 包插件化切分、Hard Rails 源码核验、记忆写侧尸检（12 条路径仅 3 条健康）与 stance collapse 复盘、以及 F192 Eval 控制面与三套自进化/Harness Sunset 机制 |
| 多 Agent 编排与 System Harness 全景调研（2026-12） | [deep-dives/multi-agent-orchestration-landscape.md](deep-dives/multi-agent-orchestration-landscape.md) | 以 Clowder AI 为锚点，横向核查 2026 年底全网与 GitHub 上 20+ 个 System Harness 与多 Agent 编排项目（AgentTeams、Paperclip、OpenAI Symphony、Archon、Gas Town/City、Zeroshot、TAKT、Multica、Vibe Kanban、Orchestrator.inc、Ruflo、OMC、ClawTeam，及 API SDK / Hermes Agent 参照系），按六条路线拆解协作拓扑、控制刚性、许可差异、自进化取舍与维护熵 |
| Hypervolve 的 RSI 工作解读（2026-12） | [deep-dives/hypervolve-rsi.md](deep-dives/hypervolve-rsi.md) | 拆解 RSI-Compass 基准（Tier 0/1/2 三层阶梯、5 个 Base–Near 配对族、隔离与防刷分机制）、M-RSI 双环方法与三个案例，并给出这些厂商自测数字能当什么用、不能当什么用；最值得记住的两点是"在线改代码在配对近迁移任务上负迁移、只有轻量技能文本正迁移"和"Tier 2 递归层榜上仍然是空的" |
| RSI Bench 解读（Scale Labs, 2026-12） | [deep-dives/rsi-bench.md](deep-dives/rsi-bench.md) | 45 个 LLM 研发任务的基准：评分口径、各模型结果、局限，以及对 P-RSI-01 至 04 的影响 |
| 用户行为大模型向电信迁移（2026-12） | [deep-dives/user-behavior-telecom-transfer.md](deep-dives/user-behavior-telecom-transfer.md) | 回答“用公开数据训练的用户行为大模型能否快速泛化到电信预测与推荐”：公开点击 / 购买数据训练的 ID 序列模型不能，相邻领域证据也不稳定；更有依据的是表格 / 关系型基础模型（见效快，但有许可与推荐任务的限制）和同 schema 的跨省预训练（银行、支付业有先例）。附障碍排序、五种方案对比、八组对照实验、样本量推算与停止条件 |
| 多智能体架构全景 | [multi-agent/](multi-agent/README.md) | 把"多智能体"拆成四层（开发框架、编程智能体团队编排、并行工作台、角色扮演与研究平台）加协议层，逐一拆解 LangGraph、CrewAI、Microsoft Agent Framework、OpenAI Agents SDK、Google ADK、Claude Agent SDK、AgentScope，以及 Claude Code Agent Teams、Gas Town、Paperclip、Multica、ClawTeam、Clowder AI、Ruflo 的架构、特色和优缺点；判断是框架层正在收敛为"带子 agent 的单一 harness"，编程编排层的竞争点转向工单、合并队列、预算和审批，证据一致指向"多个 agent 一起想有用，一起写很难" |

## 目录结构

```
questions/     每个关键问题一个文件（模板：templates/question.md）
recsys/        专题调研：用户行为预测与推荐系统，按方向分子目录
  datasets/      公开数据集调研（规模、下载、字段、许可、RSI 适配度）
  rsi-framework/ RSI 实验框架（design.md 为设计文档：编排层、执行层、评测协议、迭代闭环、落地阶段；README.md 为调研与证据底稿）
  user-modeling-framework/ 通用用户行为建模研究框架（五个假设的检验方法、判定门槛与电信适配）
  case-studies/  公司案例调研（如 meta/、alibaba/、pinterest/、google-youtube/、kuaishou/、bytedance/、netflix/、spotify/、linkedin/、tencent/）
multimodal-embodied/  专题调研：多模态生成与具身智能（代码视频、LLM 控制机器人、世界模型与世界-动作模型、产业格局）
multi-agent/   专题调研：多智能体架构全景（框架、编排层、协议、证据与发展方向）
deep-dives/    单项成果或基准的详细解读
log/           按月进展日志 YYYY-MM.md，只追加
predictions.md 预测记录：概率、截止日期、判定标准、结果
reviews/       季度回顾 YYYY-QN.md（模板：templates/review.md）
sources.md     信息来源清单与分级
templates/     各类文件模板
```

## 更新节奏

| 频率 | 做什么 |
|---|---|
| 每周 | 按 [sources.md](sources.md) 检索新进展，追加到当月 `log/`，以 PR 形式提交审核 |
| 每月 | 把日志中的重要条目提炼进 `questions/` 下的问题文件，更新"当前判断"和指标表 |
| 每季度 | 在 `reviews/` 写回顾：给到期预测打分（Brier），记录判断变化，新增预测 |

## 写作约定

- 每条事实附来源链接；只有二手或单一来源的，标注【待核实】。
- 预测写下后不回改概率；改变判断就新增一条，引用旧编号。
- 新增问题：复制 `templates/question.md` 到 `questions/`，在上表和日志标签中登记，并在 `predictions.md` 中用新前缀编号。
