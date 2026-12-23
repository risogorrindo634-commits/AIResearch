# 多智能体（Multi-Agent）架构全景：主要框架、架构模式、优缺点与发展方向

> 最后更新：2026-12-21 · 起点问题：全网和 GitHub 上主要有哪些多智能体框架？它们分别是什么架构、有什么特色和优缺点？后续会往哪里发展？
>
> **一句话判断**：到 2026 年底，"多智能体"已经分成两个市场。**一个是开发框架**（LangGraph、CrewAI、Microsoft Agent Framework、OpenAI Agents SDK、Google ADK、Claude Agent SDK、AgentScope 等），用来自己写编排逻辑。这一层正在收敛：各家都从"多 agent 对话"转向**带沙箱、文件系统、子 agent 和持久执行的单一 harness**，多 agent 变成 harness 的一项能力，而不是框架的卖点。**另一个是编程智能体的团队编排层**（Claude Code Agent Teams、Gas Town、Paperclip、Multica、ClawTeam、Clowder AI、Ruflo，以及上百个并行工作台）。这一层把现成的 Claude Code、Codex、Gemini CLI 当作"员工"，重点不在 agent 之间怎么对话，而在**工单、合并队列、预算和审批**。两边的证据指向同一条经验：**多个 agent 一起"想"有用，多个 agent 一起"写"很难**。并行搜索、独立审查、广度调研收益明确；共享上下文、强顺序依赖的任务（多数编程任务）里，多 agent 往往更差。

**证据标注**：沿用仓库约定。**〔论文〕** arXiv / 会议论文；**〔官方〕** 项目官方文档、README、官方博客；**〔媒体〕** 新闻报道与第三方评测文章；**〔分析〕** 研究机构或从业者的分析。星数、版本号和性能数字大多来自第三方汇总或项目自报，单一来源或口径存疑的标注【待核实】。**本仓库会话的 GitHub 权限只覆盖本仓库**，所以没有直接通过 API 读其他仓库，README 内容通过网页抓取获得，读取日期见第 11 节。

---

## 0. 结论摘要

| # | 结论 | 关键证据 |
|---|---|---|
| 1 | **框架层在向"harness"收敛**：2026 年 OpenAI Agents SDK 加入沙箱和 harness（4 月），Microsoft Agent Framework 1.0 GA（4 月）后又把 Agent Harness 做到 GA（6 月 Build），LangChain 在 LangGraph 上推出 Deep Agents。共同点是：待办规划、文件系统、子 agent、上下文压缩、技能、沙箱执行。"多 agent"从顶层抽象降为 harness 里的一个工具 | [OpenAI](https://openai.com/index/the-next-evolution-of-the-agents-sdk/)〔官方〕、[InfoQ](https://infoq.com/news/2026/08/agent-framework-harness-ga)〔媒体〕、[Deep Agents](https://docs.langchain.com/oss/python/deepagents.md)〔官方〕 |
| 2 | **第一代"对话式"多 agent 框架在退场**：AutoGen 进入维护模式并并入 Microsoft Agent Framework；MetaGPT 开源仓库自 2026-01 起不再更新、公司转向商业产品；ChatDev 2.0 改成零代码工作流平台 | [the-agent-report](https://the-agent-report.com/2026/07/ai-agent-frameworks-comparison-2026-langgraph-crewai-autogen/)〔媒体〕、[rework](https://resources.rework.com/tools/ai-agents/best-multi-agent-frameworks-2026)〔媒体〕、[ChatDev](https://github.com/OpenBMB/ChatDev)〔官方〕 |
| 3 | **编程智能体催生了新的一层"团队编排"**：不再自己实现 agent，而是把 Claude Code、Codex、Gemini CLI 等当作 worker，编排层负责身份、任务板、消息、worktree 隔离、合并队列、预算和人工审批。这一层 2026 年爆发，单是 awesome 列表就收录了两百个以上的项目 | [awesome-agent-orchestrators](https://github.com/andyrewlee/awesome-agent-orchestrators)〔社区〕 |
| 4 | **多 agent 什么时候有用，开始有定量答案**：Google 等在 180 种配置上测出，可并行任务上中心化协调比单 agent 高 80.9%，顺序任务上所有多 agent 变体都下降 39–70%；无协调的独立多 agent 把错误放大 17.2 倍，有编排者时为 4.4 倍 | [Google Research](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/)〔论文/官方〕 |
| 5 | **成本是硬约束**：Anthropic 的多 agent 研究系统比单 agent 好 90.2%，但 token 消耗约为普通对话的 15 倍；BrowseComp 上 80% 的性能差异由 token 用量解释。多 agent 在很大程度上是"花更多 token"的一种组织方式 | [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)〔官方〕 |
| 6 | **"写入单线程"成为工程共识**：Cognition 从 2025 年的"不要构建多 agent"改为 2026-04 的"多 agent 能用，但写入保持单线程"，有效的是审查循环、"聪明朋友"（小模型求助大模型）和经理-子 agent；无结构的 agent 蜂群"基本是干扰" | [Cognition](https://cognition.com/blog/multi-agents-working)〔官方〕 |
| 7 | **协议层基本定型**：MCP（agent 连工具）和 A2A（agent 连 agent）都归入 Linux 基金会下的 Agentic AI Foundation（AAIF），同时纳入的还有 AGENTS.md 和 goose | [ai-solutions.wiki](https://ai-solutions.wiki/news/a2a-joins-agentic-ai-foundation/)〔媒体〕 |
| 8 | **编排层的洗牌已经开始**：Vibe Kanban 背后公司 2026-04 关停转社区维护，Conductor 团队加入 Meta（其云服务去留说法不一），官方工具（Claude Code Agent Teams 等）在吃掉"并行跑几个 agent"这一基本需求 | [crystl](https://crystl.dev/blog/best-ai-agent-orchestration-tools/)〔媒体，作者为竞品方〕 |

---

## 1. 分类法：先分清"多智能体"指的是哪一层

"多 agent 框架"这个词现在至少指四类东西，它们解决的问题、使用者和竞争对手都不一样。混在一起比较是很多对比文章结论混乱的根源。

| 层 | 是什么 | 使用者 | 代表 |
|---|---|---|---|
| **L1 开发框架 / SDK** | 用代码定义 agent、工具和协作关系，自己搭应用 | 应用开发者 | LangGraph、CrewAI、Microsoft Agent Framework、OpenAI Agents SDK、Google ADK、Claude Agent SDK、AgentScope、Mastra |
| **L2 编程智能体团队编排** | 把现成的编程 agent CLI 组织成一个团队：角色、任务板、消息、合并、预算 | 用 Claude Code / Codex 写代码的工程师和团队 | Claude Code Agent Teams、Gas Town、Paperclip、Multica、ClawTeam、Clowder AI、Ruflo |
| **L3 并行工作台** | 给每个 agent 一个 git worktree 和终端，人来看 diff、合并；agent 之间基本不沟通 | 个人开发者 | Claude Squad、Conductor、Vibe Kanban、Sculptor，以及上百个 TUI / 桌面应用 |
| **L4 角色扮演与研究平台** | 用"虚拟公司 / 角色对话 / agent 社会"研究协作本身，或做零代码工作流 | 研究者、低代码用户 | MetaGPT、ChatDev、CAMEL、Swarms |
| **协议层** | agent 与工具、agent 与 agent 之间的互操作标准 | 所有层 | MCP、A2A、AGENTS.md |

**L1 和 L2 的根本区别**：L1 里 agent 是你写的（一段提示词 + 工具 + 一个模型），框架控制它每一步；L2 里 agent 是别人做好的完整产品（Claude Code 本身就有规划、工具、记忆、子 agent），编排层只能从外面给它派活、收结果、管权限。所以 L1 的竞争点是**抽象和运行时**，L2 的竞争点是**组织和治理**。

---

## 2. 架构模式：七种协作拓扑

几乎所有框架都是下面七种模式的组合。理解模式比记住框架名更有用，因为框架之间互相抄得很快。

| 模式 | 结构 | 信息流 | 适合 | 典型风险 | 代表 |
|---|---|---|---|---|---|
| **编排者-工作者**（Orchestrator-Worker / Supervisor） | 一个主 agent 拆任务，派给多个子 agent，汇总结果 | 星形，子 agent 只向主 agent 汇报 | 广度调研、并行搜索、可拆分任务 | 主 agent 成为瓶颈；子 agent 拿不到全局上下文 | Anthropic Research、Claude Agent SDK 子 agent、Deep Agents、LangGraph supervisor、MAF Magentic |
| **交接**（Handoff） | 当前 agent 把对话连同历史整个交给另一个专家 agent | 链式，任一时刻只有一个 agent 在说话 | 客服分诊、按领域路由 | 交接时上下文丢失或膨胀 | OpenAI Agents SDK、MAF Handoff、LlamaIndex `canHandoffTo` |
| **群聊**（Group Chat） | 多个 agent 共享一个对话，由选择器决定下一个发言者 | 广播 | 头脑风暴、辩论 | 发散、重复、token 浪费，难以终止 | AutoGen GroupChat、MAF Group Chat、AG2 |
| **图 / 状态机**（Graph） | 节点是 agent 或函数，边是条件转移，有显式共享状态 | 由图定义 | 需要确定性控制、可恢复、可审计的生产流程 | 图设计成本高，灵活性受限 | LangGraph、MAF Workflows、Google ADK 工作流、Swarms GraphWorkflow |
| **SOP 流水线**（Role Pipeline） | 固定角色顺序传递结构化文档 | 顺序 | 流程明确的生成任务 | 错误沿流水线累积，无法回头 | MetaGPT、ChatDev 1.x、CrewAI Sequential |
| **层级组织**（Hierarchy / Org Chart） | 多层管理者和员工，带汇报线、权限和预算 | 树形，可上下委派 | 长期运行、多项目、需要治理 | 层级越多开销越大，责任链长 | Paperclip、Gas Town（Mayor/Witness/Deacon）、CrewAI Hierarchical、Ruflo Queen |
| **任务板 / 黑板**（Blackboard / Task Board） | 共享任务列表（带依赖），agent 自行认领，邮箱直连 | 去中心化读写共享状态 | 多个对等 agent 长时间并行工作 | 认领竞争、状态滞后、合并冲突 | Claude Code Agent Teams、ClawTeam、Multica、Paperclip 工单 |

**2026 年的实际偏好**：生产系统里最常见的是"**图 / 状态机做外骨架 + 编排者-工作者做内循环**"，群聊和无结构蜂群用得越来越少。编程场景里最常见的是"**任务板 + worktree 隔离 + 合并队列**"，再加一个独立的审查 agent。

---

## 3. L1 开发框架逐一拆解

### 3.1 LangGraph（LangChain）+ Deep Agents

- **架构**：显式的有向图，节点是 LLM 调用、工具或子图，边可以按状态条件分支，状态是带类型的共享对象。每个节点执行后写 checkpoint，所以能持久执行、断点恢复、"时间旅行"调试（回到某一步改状态再重放）和人工中断。Python 和 TypeScript 双版本〔官方〕。
- **多 agent 方式**：supervisor（主管路由）和 swarm（对等交接）两种预置模式，也可以把子 agent 做成子图〔媒体〕。
- **Deep Agents**：LangChain 在 LangGraph 运行时上做的"开箱即用 harness"，提供 `write_todos` 规划、可插拔后端的虚拟文件系统（`ls`、`read_file`、`edit_file`、`grep` 等）、`task` 工具派生子 agent（同步只返回最终报告，异步可并行并中途纠偏）、按需加载技能、`AGENTS.md` 记忆、大结果卸载与摘要〔官方〕。分工是 **LangGraph 提供运行时，Deep Agents 提供 harness**。
- **优点**：控制粒度最细，持久化和人工介入是一等公民，可观测性（LangSmith）成熟，生产采用最广。
- **缺点**：代码量比 CrewAI 多，学习曲线陡；对只想要"薄薄一层"的团队偏重；LangChain 生态的抽象层多、版本迭代快，升级成本高。
- **状态**：LangGraph 1.x（具体小版本各来源说法不一【待核实】），GitHub 约 3 万多星【待核实】。

### 3.2 CrewAI

- **架构**：Crew（团队）由多个 Agent 组成，每个 Agent 有 role（角色）、goal（目标）、backstory（背景故事）和工具；Task 分派给 Agent，由 Process 决定执行方式（Sequential 顺序或 Hierarchical 由经理 agent 分派）。记忆分短期、长期和实体三类。1.0 之后加入 **Flows**：事件驱动、带条件分支和状态管理的代码优先工作流，和 Crew 搭配使用〔媒体〕。
- **优点**：心智模型最直观（"组建一个团队"），上手最快，模型无关，独立于 LangChain，发布节奏活跃。
- **缺点**：只有 Python；角色和背景故事这种"拟人化"抽象在复杂场景下控制力不足，第三方评测认为在生产规模下会吃力，评测集成和持久化只算部分支持〔媒体〕。
- **状态**：1.x（2026-04 为 v1.14.4），约 5 万星【待核实】。

### 3.3 Microsoft Agent Framework（MAF）+ AutoGen / AG2

- **来历**：AutoGen（微软研究院，以"多 agent 结构化对话"著称，含 GroupChat、Magentic-One、gRPC 分布式运行时、AutoGen Studio）与 Semantic Kernel 于 2025-10 合并为 Microsoft Agent Framework。AutoGen 进入维护模式，README 明确"不再接收新功能，转为社区管理"〔媒体〕。
- **架构**：Python 和 .NET 两套一致的 API；图式 Workflows 支持顺序、并发、交接、群聊和 **Magentic**（一个编排者维护任务账本、动态调度专家 agent）五种模式；中间件、YAML 声明式 agent、OpenTelemetry 内置〔媒体〕。
- **2026 年进展**：1.0 GA 在 2026-04-02 发布；编排模式与 **Agent Harness** 在 Build 2026（6 月初）前后进入稳定 / GA。Harness 默认开启函数调用、逐次历史持久化、上下文压缩、带计划/执行模式的待办列表、文件记忆和技能、网页搜索、工具审批和 OpenTelemetry；shell、文件访问、后台子 agent 和自动循环需要显式开启并会发出警告。同时发布了 GitHub Copilot SDK 和 Claude Agent SDK 的连接器，可以把这两家的 agent 当作 MAF 里的成员〔媒体〕。
- **AG2**：AutoGen 的社区分叉（Apache-2.0），v1.0 用"类型化通道网络 + 中心 Hub"取代群聊【待核实】。
- **优点**：企业级（.NET 一等支持、持久运行时、治理、OTel），Azure / Foundry 托管顺畅，危险能力默认关闭的设计适合合规场景。
- **缺点**：较新，仍在成熟中；与 Azure 绑定较紧；从 AutoGen 迁移有成本。

### 3.4 OpenAI Agents SDK

- **架构**：极简原语——Agent、**Handoff**（分诊 agent 把对话连同完整历史转给专家）、Guardrail（输入/输出校验）、Session（会话状态），内置 tracing 和实时语音。通过 LiteLLM 支持 100 多种模型〔媒体〕。也支持"agent 作为工具"被另一个 agent 调用。
- **2026-04 的大更新**：加入**沙箱 agent**（在受控环境里读写文件、装依赖、跑代码，用 Manifest 描述工作区、挂载本地或云存储）和**harness**（可配置记忆、沙箱感知的编排、类 Codex 的文件系统工具，标准集成 MCP、skills、AGENTS.md、shell 和 apply-patch），内置 Blaxel、Cloudflare、Daytona、E2B、Modal、Runloop、Vercel 等沙箱。子 agent 可以路由到各自隔离的沙箱并行运行，但**专门的子 agent 支持被列为"下一步"**，尚未发布；先上 Python，TypeScript 随后〔官方〕。
- **优点**：概念最少、上手最快；OpenAI 新能力（并行工具调用、结构化输出、Realtime）最先可用；交接模式在客服类场景很自然。
- **缺点**：仍是 0.x 版本号；默认状态短暂，分布式编排留给应用层；交接链上上下文会越来越长；多 agent 能力相对浅〔媒体〕。

### 3.5 Google Agent Development Kit（ADK）

- **架构**：代码优先，协调者 + 子 agent 结构，加上图式工作流运行时（路由、循环、重试、嵌套工作流）和 Task API（agent 之间委派任务，支持人工介入）。Python 和 Java 双版本，可部署到 Vertex AI Agent Builder〔媒体〕。
- **特色**：**原生支持 A2A 协议**，可以调用其他框架写的 agent；Gemini 原生、多模态输入处理好。
- **优点**：跨框架互操作的路线最清晰；Google Cloud 托管一体化。
- **缺点**：Google 优先，换模型要适配器；生态仍在成熟中。版本已到 2.x【待核实】。

### 3.6 Claude Agent SDK（Anthropic）

- **架构**：把 Claude Code 的运行时打包成可编程的 SDK：hooks、进程内 MCP 服务器、权限白名单、子 agent、技能、上下文压缩、计算机使用〔媒体〕。多 agent 方式是**主 agent + 子 agent**，每个子 agent 在隔离的上下文窗口里工作，只回传摘要〔媒体〕。
- **优点**：直接复用一个经过大规模使用打磨的编程 agent harness；子 agent 隔离上下文，主 agent 不会被细节淹没。
- **缺点**：只能用 Claude 模型；在显式编排（图、持久工作流）上比 LangGraph、MAF 弱，第三方评测认为它"在多 agent 编排上偏轻"〔媒体〕。
- **定位**：与其说是多 agent 框架，不如说是"单个强 agent 的运行时"，多 agent 可以在它外面用 LangGraph / MAF 搭，也可以由 L2 编排层接管。

### 3.7 AgentScope（阿里巴巴通义实验室）

- **架构**：1.0 版以 ReAct 为 agent 行为基础，把模型、记忆、工具、MCP 等抽象成统一接口；**系统性的异步设计**同时支持人-agent 和 agent-agent 交互；内置若干场景 agent、可扩展的评估模块和可视化 Studio（追踪长轨迹）、运行时沙箱用于安全执行和快速部署〔论文〕。
- **优点**：中文社区和国产模型支持好，工程化完整（评估、可视化、沙箱一套），异步与分布式是一开始就设计进去的。
- **缺点**：国际社区与第三方集成少于 LangGraph / CrewAI；本文只读了论文摘要，细节未逐项核实【待核实】。

### 3.8 其他值得知道的

| 框架 | 一句话 | 适合 |
|---|---|---|
| **Mastra** | TypeScript 原生（不是 Python 移植），工作流（分支、循环、重试、持久状态）+ 记忆 + 内置评测 + OTel；1.x | TS 全栈团队 |
| **Vercel AI SDK** | v7 提供 ToolLoopAgent、HarnessAgent、WorkflowAgent | Next.js / 前端团队 |
| **Pydantic AI** | 类型安全的 agent，带持久执行；2.x | 重视类型和校验的 Python 团队 |
| **Strands Agents（AWS）** | "模型驱动"，少写编排逻辑，Bedrock 一等支持；1.x | AWS 用户 |
| **smolagents（Hugging Face）** | 极简的"写代码执行"单 agent 循环 | 研究、教学 |
| **LlamaIndex Workflows** | `AgentWorkflow` 加 `canHandoffTo`，适合检索密集型流程 | RAG 为主的应用 |
| **Dify / Coze 类** | 低代码可视化编排 | 非开发者 |

以上来自 [the-agent-report](https://the-agent-report.com/2026/07/ai-agent-frameworks-comparison-2026-langgraph-crewai-autogen/) 与 [rework](https://resources.rework.com/tools/ai-agents/best-multi-agent-frameworks-2026)〔媒体〕，版本号【待核实】。

### 3.9 L1 横向对比

| 维度 | LangGraph | CrewAI | MS Agent Framework | OpenAI Agents SDK | Google ADK | Claude Agent SDK | AgentScope |
|---|---|---|---|---|---|---|---|
| 核心抽象 | 图 + 共享状态 | 角色团队 + Flows | 图式工作流 + 五种编排模式 | Agent + Handoff | 协调者 + 子 agent + 工作流 | 主 agent + 隔离子 agent | ReAct agent + 异步消息 |
| 语言 | Py / TS | Py | Py / .NET | Py / TS | Py / Java | Py / TS | Py |
| 模型绑定 | 无 | 无 | 弱（Azure 优先） | 弱（OpenAI 优先，LiteLLM） | 中（Gemini 优先） | 强（仅 Claude） | 无（国产模型友好） |
| 持久执行 | 强 | 中 | 强 | 弱 | 中 | 中 | 中 |
| 沙箱 / 代码执行 | 经 Deep Agents 后端 | 弱 | Harness 内置（默认关闭） | 2026-04 内置多家 | 经 Vertex | 内置 | 内置运行时沙箱 |
| 互操作 | MCP（A2A 有官方示例，原生支持【待核实】） | MCP、A2A（文档有 A2A 委派） | MCP、A2A、连接 Copilot / Claude SDK | MCP | **A2A 原生**、MCP | MCP | MCP |
| 上手难度 | 高 | 低 | 中 | 低 | 中 | 低 | 中 |
| 最适合 | 复杂、需审计的生产流程 | 快速原型、流程清晰的业务 | 企业 / .NET / Azure | OpenAI 生态、客服分诊 | Google Cloud、跨框架 | 编程类 agent、Claude 用户 | 国内落地、研究 |

---

## 4. L2 编程智能体团队编排

这是 2026 年变化最快的一层。共同前提：**单个编程 agent 已经足够强，瓶颈变成了"怎么让十几个同时干活而不打架"**。下面按"协调方式从轻到重"排列。

### 4.1 Claude Code Agent Teams（Anthropic 官方，研究预览）

- **架构**：一个会话做 **lead**，派生多个 **teammate**，每个 teammate 是独立的 Claude Code 实例、有自己的上下文窗口，继承项目的 CLAUDE.md、MCP 和技能，但**不继承 lead 的对话历史**。共享任务列表有 pending / in progress / completed 三种状态和依赖关系，被阻塞的任务不能认领，teammate 可自行认领，**用文件锁防止认领竞争**。与子 agent 只向调用者汇报不同，teammate 之间可以通过**邮箱**直接通信〔媒体〕。
- **优点**：零额外安装（设置环境变量即可）；与 Claude Code 的权限、技能、hooks 体系天然一致；"delegate 模式"可以强制 lead 只协调不动手。
- **缺点**：每个 teammate 都是一个完整实例，token 成本高；一个会话只能有一个团队、teammate 不能再建团队；进程内 teammate 不能被 `/resume` 恢复；任务状态可能滞后；只支持 Claude〔媒体〕。
- **意义**：官方把"任务板 + 邮箱"这一模式做进了产品，基本需求层面会挤压第三方工具。

### 4.2 ClawTeam（港大 HKUDS，MIT）

- **架构**：leader agent 自己调用 `clawteam spawn` 派生 worker，每个 worker 有独立 **git worktree**、tmux 窗口和身份；共享看板有 pending / in progress / completed / blocked 四种状态，**依赖完成后自动解锁**；点对点和广播收件箱，默认基于文件，可选 ZeroMQ P2P；状态以 JSON 存在 `~/.clawteam/`，**不需要数据库和服务器**〔官方〕。
- **特色**：协调提示词在派生时自动注入，**agent 自己操作 CLI 组队**，人不写编排代码；TOML 团队模板（含一个 7 agent 的"AI 对冲基金"模板）；计划审批和优雅关闭协议。支持 Claude Code、Codex、OpenClaw、nanobot、Kimi CLI，Cursor 实验性支持。
- **优点**：基础设施最轻（文件系统 + tmux），容易理解和改造。
- **缺点**：文件型消息在规模和可靠性上有上限；README 中"8 个 agent 在 8 张 H100 上跑约 2,430 次实验"的结果是项目自报【待核实】。

### 4.3 Clowder AI（MIT，TypeScript）

- **架构**：在 Claude Code、Codex CLI、Gemini CLI、opencode 之上加一层团队平台。agent 有**持久身份和跨会话的共享记忆**，通过 **@mention 和结构化交接**异步通信，团队共享证据、经验和决策日志〔媒体〕。
- **特色**：**跨厂商互审**（一个写、另一个审）；**配额耗尽时把任务转给别的 agent 或会话**；按角色路由；可中途纠偏；接入飞书、Telegram；可响应定时任务和 GitHub 事件；桌面安装包或源码运行，Redis 可选。
- **优点**：充分利用"不同厂商模型的错误不相关"这一点做互审；对已经同时订阅多家的个人和小团队最实用。
- **缺点**：架构细节公开较少；第三方健康度评估提到测试不明显、issue 关闭率偏低。约 4.1k 星、v0.14.1 均来自第三方页面【待核实】。

### 4.4 Multica（源码可见，可自托管）

- **架构**：Next.js Web + Electron 桌面 + Expo 移动端；Go 后端 + PostgreSQL；**agent 守护进程跑在你自己的机器上**，通过 WebSocket 连后端并在本地拉起 agent CLI，代码不出本机〔官方〕。
- **工作方式**：像给同事派活一样把 issue 指派给 agent，agent 领取、评论进度、提出阻塞、移到 review；Squads 把 agent 和人编组，由 leader 路由；Autopilots 定时跑审计或报告；解决过的问题沉淀为技能；review 门禁保证人批准前不进 main。
- **特色**：支持 31 种 agent CLI（Gemini CLI 明确不支持）；可向运行中的 agent 发消息纠偏；带时间戳的执行日志和按 agent / issue 的用量分析；接入 Slack、飞书、钉钉、企业微信、Telegram、微信；支持 GitHub / GitLab / Gitea / Forgejo 自托管实例。
- **缺点**：项目管理能力有限（无 sprint、路线图）；不是 OSI 意义上的开源（source-available）。

### 4.5 Paperclip（MIT）

- **定位**："如果 OpenClaw 是员工，Paperclip 就是公司"〔官方〕。
- **架构**：Node.js 服务 + React UI，表面是任务管理器，底下是**组织架构**（角色、头衔、汇报线、权限、预算）、**心跳**（agent 因被分派、收到消息或定时而被唤醒，数据库支撑的唤醒队列负责合并、预算检查和调用适配器）、**工单**（链接项目和目标，原子签出和执行锁防止重复认领）、**预算**（按公司 / agent / 项目 / 模型追踪 token 和成本，告警阈值和硬停止；按已记录支出执行，所以在途任务可能延后停止）、**治理**（审批流、评审阶段、暂停 / 恢复 / 终止、配置变更可回滚）。
- **特色**：自带 agent（任何能接收心跳的运行时，含 Claude Code、Codex、Cursor、Gemini CLI、OpenCode、Copilot、Kimi Code 等）；cron / webhook / API 触发的例行任务；Skill Studio；多组织；"公司"可导出导入；基于 MCP 的受控工具网关。
- **优点**：**治理能力最完整**（预算硬上限、审批、回滚），适合长期无人值守运行。
- **缺点**：重（Postgres、Node 24）；"公司"隐喻对单人小项目过度设计；遥测默认开启（可关）。

### 4.6 Gas Town（Steve Yegge）

- **架构**：一个"城镇"里的分工〔官方〕：
  - **Mayor**：主协调者和入口，描述目标后创建 convoy 并派活；
  - **Polecats**：worker，身份持久、会话短暂；
  - **Witness**：每个 rig（项目）一个，监控 polecat、发现卡死并触发恢复；
  - **Deacon**：后台巡检所有 rig 的总监督；**Dogs**：Deacon 派出的维护 worker；
  - **Refinery**：每个 rig 的**合并队列**，批量收集 `gt done` 的工作，跑验证门禁，用 Bors 式二分合并进 main，失败的单独隔离修复或重派；**polecat 从不直接推 main**；
  - **Beads**：git 支撑的问题追踪器，工作状态以结构化数据存进 git。
- **特色**：面向 **20–30 个 agent 常态运行、问题视图按 20–50+ 设计**；调度器可限制并发防止 API 限流；默认 Claude Code，预置 Gemini、Codex、Kiro、Cursor、Amp、OpenCode、Copilot 等。
- **优点**：**把"多人协作的软件工程实践"（合并队列、监督、恢复）完整搬给 agent**，是目前规模最大的设计。
- **缺点**：概念多、隐喻重，学习成本高；对小任务明显过度；大量 agent 并发意味着可观的费用。

### 4.7 Ruflo（原 claude-flow）

- **架构**：自称"Claude Code 和 Codex 的 agent meta-harness"：MCP 服务器 + 路由器 + 27 个 hooks；Queen 主导的层级、网状、自适应拓扑，并列出 Raft、拜占庭、Gossip 等共识协议；"100+"个专用 agent；AgentDB（HNSW 向量索引）+ ReasoningBank 记忆；mTLS 和 ed25519 跨机器联邦〔官方，均为项目自报〕。
- **优点**：通过 `init` 或 `claude mcp add` 一条命令接入；功能面最广。
- **缺点**：概念堆叠多、宣传性强，性能和准确率数字（如 89% 路由准确率、检索加速倍数）全部自报【待核实】；对于"多 agent 共识协议"在 LLM agent 上的实际价值缺乏独立证据。

### 4.8 L2 横向对比

| 维度 | Agent Teams | ClawTeam | Clowder AI | Multica | Paperclip | Gas Town | Ruflo |
|---|---|---|---|---|---|---|---|
| 协调核心 | 任务板 + 邮箱 | 看板 + 收件箱 | @mention + 交接 + 共享记忆 | issue 指派 + squad | 组织架构 + 心跳 + 工单 | Mayor + Beads + 合并队列 | Queen 蜂群 + MCP |
| agent 之间直接通信 | 是 | 是 | 是 | 弱（经 issue） | 弱（经工单评论） | 弱（经 Beads） | 是 |
| 跨厂商 | 否 | 是 | 是（4 家） | 是（31 种） | 是 | 是 | 部分 |
| 隔离 | 可选 worktree | worktree + tmux | — | 本地守护进程 | 适配器 | worktree | — |
| 合并治理 | 人 | 人 | 互审 | review 门禁 | 审批 + 回滚 | **合并队列 + 验证门禁** | — |
| 预算 / 成本控制 | 无 | 无 | 配额转移 | 用量分析 | **硬上限** | 并发限制 | — |
| 基础设施 | 无 | 文件 + tmux | Node（Redis 可选） | Go + Postgres | Node + Postgres | Go + git | Node |
| 规模定位 | 几个 | 几个到十几个 | 几个 | 团队 | 组织 | 20–50+ | — |

---

## 5. L3 并行工作台：拥挤、同质、正在被官方吃掉

这一层的共同模式是"**一个任务 = 一个 worktree + 一个终端 + 一个 agent，人在一个界面里看 diff、合并**"。agent 之间基本不沟通，所以严格说不算多智能体系统，而是"多个单智能体的并行管理"。

| 工具 | 形态 | 特点 | 现状 |
|---|---|---|---|
| **Claude Squad** | Go TUI，AGPL-3.0 | tmux + worktree，支持 Claude Code、Codex、Gemini、Aider，能走 SSH | 活跃；只是包装，审查合并靠人 |
| **Conductor**（Melty Labs） | macOS 桌面 | 一个窗口看所有 agent、读 diff、发版；本地免费，云和多人付费 | 团队加入 Meta，云服务去留说法不一【待核实】 |
| **Vibe Kanban** | CLI + 本地 Web，Apache-2.0 | 看板派任务，支持 10+ 种 agent | 公司 2026-04 关停，社区维护 |
| **Sculptor**（Imbue） | 桌面，MIT | 每个 agent 一个分支，实验性容器后端 | 研究预览 |
| 手工 tmux + worktree | 脚本 | 免费、可移植 | 超过 3–6 个 agent 就难以管理 |

来源：[crystl 对比文](https://crystl.dev/blog/best-ai-agent-orchestration-tools/)〔媒体，作者为竞品 crystl〕。[awesome-agent-orchestrators](https://github.com/andyrewlee/awesome-agent-orchestrators) 里 L3 的终端类有约 30 个、桌面 / Web 类约 100 个，差异主要在 UI 和平台，核心能力高度同质〔社区〕。

**判断**：这一层的进入门槛很低、护城河很浅。当 Claude Code、Codex、Cursor 自己提供并行和后台 agent 后，独立工作台只剩"跨厂商统一界面"和"移动端遥控"两个差异点。Vibe Kanban 关停是一个早期信号。

---

## 6. L4 角色扮演与研究型平台

| 项目 | 架构 | 贡献 | 现状 |
|---|---|---|---|
| **MetaGPT**（DeepWisdom） | 按 SOP 组织的固定角色流水线：产品经理 → 架构师 → 项目经理 → 工程师，逐级传递结构化文档 | 证明了"把人类组织的 SOP 写进提示"能显著减少多 agent 的发散 | 开源仓库自 2026-01 下旬起无更新，公司转向商业产品 Atoms【待核实】 |
| **ChatDev**（清华 OpenBMB） | 1.x：CEO / CTO / 程序员等角色的"虚拟软件公司"对话链；**2.0（DevAll，2026-01-07）**：零代码多 agent 平台，FastAPI 后端 + Vue 3 可视化画布，YAML 工作流，人工反馈，Python SDK | 从研究原型转成通用工作流平台，可被 OpenClaw 调用 | 约 3.5 万星，Apache-2.0〔官方〕 |
| **CAMEL**（CAMEL-AI） | 起点是两个角色扮演 agent（AI 用户 + AI 助手）的结构化轮流对话，无外部编排者；后扩展到 society 和 workforce | 多 agent 协作作为**研究对象**，数据合成 | 研究导向〔媒体〕 |
| **Swarms** | 一个包内置 12 种结构：顺序、并发、层级、群聊、DAG 图编排等，声称能与 LangChain、AutoGen、CrewAI 的 agent 互操作 | 模式大全 | 活跃，宣传性较强〔媒体〕 |

**这一类的历史意义**：2023–2024 年它们定义了"多 agent"的大众想象（虚拟公司、角色扮演）。但后来的证据（第 8 节）表明，**固定角色流水线把错误沿链路放大**，而强模型单 agent 加工具往往更好。所以这一类要么转型（ChatDev 2.0），要么停滞（MetaGPT 开源版），要么退回研究（CAMEL）。

---

## 7. 协议层：MCP、A2A、AGENTS.md

| 协议 | 解决什么 | 来源与治理 | 现状 |
|---|---|---|---|
| **MCP**（Model Context Protocol） | agent 怎么发现和调用**工具与数据** | Anthropic 发起，2025-12-09 作为创始项目进入 AAIF | 事实标准，上述所有框架都支持 |
| **A2A**（Agent2Agent） | agent 怎么发现、委派和协作**另一个 agent**（跨框架、跨厂商） | Google 发起，2025-06 捐给 Linux 基金会，2026-08-17 作为 Growth Stage 项目进入 AAIF | Google ADK 原生，MAF 支持，CrewAI 文档提供 A2A 委派（[CrewAI 文档](https://docs.crewai.com/v1.15.48/en/learn/a2a-agent-delegation.md)）；LangGraph 社区仍在请求原生支持（[论坛](https://forum.langchain.com/t/native-support-for-a2a-protocol/1302)） |
| **AGENTS.md** | 给 agent 读的项目说明文件（约定、命令、规范） | OpenAI 发起，AAIF 创始项目 | 被 Codex、Deep Agents、OpenAI SDK harness 等读取 |
| **goose** | Block 的开源 agent，作为参考实现 | AAIF 创始项目 | — |

AAIF 由 Anthropic、Block、OpenAI 联合发起，Google、微软、AWS、Cloudflare、Bloomberg 支持〔媒体：[ai-solutions.wiki](https://ai-solutions.wiki/news/a2a-joins-agentic-ai-foundation/)〕。

**意义**：协议统一后，L1 框架之间的锁定效应下降（用 A2A 互相调用），L2 编排层可以把任何实现了协议的 agent 当 worker。这会**加速"框架无关的编排层"**的出现，也意味着单纯靠"支持的 agent 数量"已经不是差异点。

---

## 8. 证据：多智能体到底什么时候有用

这是选架构前最该看的一节。以下按证据强度排序。

### 8.1 Google 等：《Towards a Science of Scaling Agent Systems》（2025-12，arXiv 2512.08296）〔论文〕

- 比较单 agent 和四种多 agent（独立、中心化、去中心化、混合），180 种配置、四个基准。
- **可并行任务**（Finance-Agent）：中心化协调比单 agent 高 **80.9%**。
- **顺序任务**（PlanCraft）：**所有多 agent 变体下降 39–70%**。
- **错误放大**：无协调的独立多 agent 放大错误 **17.2 倍**，有编排者时 **4.4 倍**。
- **工具越多协调开销越大**：工具数量上升时协调成本不成比例地增长（以使用 16+ 工具的编程 agent 为例）。
- 用任务属性（工具数、可分解性）建的预测模型 R² = 0.513，在未见过的配置上 **87%** 能选对最优协调策略。

**读法**：多 agent 不是"越多越好"，是否有用取决于任务的**可分解性**和**工具密度**，而且可以事先预测。

### 8.2 Anthropic：多智能体研究系统（2025-06）〔官方〕

- 编排者-工作者结构（Opus 4 做 lead、Sonnet 4 做子 agent），内部研究评测上比单 agent Opus 4 好 **90.2%**。
- BrowseComp 上三个因素解释 95% 的性能差异，**token 用量单独解释 80%**。
- agent 约用普通对话 4 倍 token，**多 agent 约 15 倍**。
- 并行搜索让复杂查询的研究时间最多缩短 90%；用一个"工具测试 agent"重写工具描述，任务完成时间缩短 40%。
- 明确说：**多 agent 适合广度、可并行、超出单个上下文窗口的研究；不适合需要共享上下文或依赖很多的任务，比如大多数编程任务**。

### 8.3 MAST：《Why Do Multi-Agent LLM Systems Fail?》（NeurIPS 2025，arXiv 2503.13657）〔论文〕

- 从 7 个流行多 agent 框架收集 1,600 多条标注轨迹，归纳出 **14 种失败模式、3 大类**：**系统设计问题**、**agent 间失配**、**任务验证缺失**。
- 结论：多 agent 在主流基准上往往只有很小的提升；很多失败通过更好的系统设计就能修复，剩下的需要更根本的方法。

### 8.4 Cognition：从"不要构建多 agent"到"写入单线程"（2025-06 → 2026-04）〔官方〕

- 2026-04 的新立场：**多个 agent 贡献智能，写入保持单线程**；并行写入的蜂群仍几乎没人真正用上。
- 有效模式：
  - **审查循环**：Devin 与 Devin Review 互相迭代，审查者平均每个 PR 找到约 2 个 bug，约 58% 是严重的；**审查 agent 事先不共享上下文时效果最好**；
  - **聪明朋友**：小模型遇到困难时调用大模型（两边都要够强才行）；
  - **经理 + 子 agent**：可行，但需要大量上下文工程。
- "无结构的 agent 蜂群基本是干扰"。

### 8.5 综合：一张决策表

| 任务特征 | 推荐 | 理由 |
|---|---|---|
| 可拆成独立子问题的广度调研、搜索、数据收集 | 编排者-工作者，子 agent 隔离上下文 | 8.1、8.2 的直接证据 |
| 强顺序依赖的规划、推理 | **单 agent** | 8.1：多 agent 下降 39–70% |
| 编程：同一代码库、同一功能 | 单 agent 写 + **独立上下文的审查 agent** | 8.2、8.4 |
| 编程：多个互不相干的 issue | 并行 agent + worktree 隔离 + **合并队列 / 验证门禁** | L2 的实践（Gas Town、Multica） |
| 客服、按领域路由 | 交接（Handoff） | OpenAI Agents SDK 的设计初衷 |
| 长期无人值守、多项目 | 层级组织 + **预算硬上限 + 审批** | Paperclip 的治理设计 |
| 预算紧 | 先把单 agent 做好，再考虑多 agent | 8.2：多 agent ≈ 15 倍 token |

---

## 9. 发展方向

以下是基于第 0–8 节证据的判断，按确定性从高到低排列。

### 9.1 框架 → harness：多 agent 被吸收进单 agent 运行时（高确定性，已在发生）

OpenAI、微软、LangChain、Anthropic 2026 年的主要发布都是 harness（规划、文件系统、沙箱、子 agent、技能、上下文压缩），而不是新的多 agent 抽象。**未来"多 agent"在 L1 里大概率就是 harness 里的 `task` / subagent 工具**，加上一层图式工作流做外骨架。群聊式、角色扮演式的框架会继续边缘化。

### 9.2 "多个想、一个写"成为默认模式（高确定性）

Anthropic（编程任务不适合多 agent）、Cognition（写入单线程）、Google（顺序任务多 agent 下降）三方证据一致。会成为主流的是：**并行的探索 / 调研 / 审查 / 验证 agent + 单一写入者 + 合并门禁**。跨厂商互审（Clowder 这类）会被更多采用，因为不同模型的错误相关性更低。

### 9.3 编排层变成"agent 公司操作系统"，竞争点转向治理（中高确定性）

L2 的头部项目（Paperclip、Multica、Gas Town）都在往**工单 + 身份 + 权限 + 预算 + 审批 + 合并队列 + 审计**的方向走，像是给 agent 用的 Jira + GitHub + 财务系统。差异化不再是"能接几种 agent"（协议统一后人人都能接），而是：
- **验证**：合并前跑什么门禁，失败怎么隔离（Gas Town 的 Refinery）；
- **成本**：按 agent / 项目的硬预算（Paperclip）；
- **可恢复**：卡死检测、心跳、断点续跑（Gas Town 的 Witness、Paperclip 的心跳）；
- **人在回路**：哪些动作必须人批准。

### 9.4 L3 工作台大幅洗牌（中高确定性）

官方产品（Claude Code Agent Teams、各家的后台 / 云端 agent）会覆盖"并行跑几个 agent + 看 diff"的基本需求。独立工作台预计大量停更或被收购，存活者靠跨厂商统一、移动端遥控、或升级成 L2。

### 9.5 协议驱动的跨框架互操作（中等确定性）

MCP 和 A2A 同归 AAIF 后，"用 LangGraph 写的 agent 调用 ADK 写的 agent"会变得常见，框架锁定减弱。但 A2A 的原生支持目前集中在 Google ADK、MAF 和 CrewAI，OpenAI、Anthropic 的 SDK 和 TypeScript 生态是否跟进是下一个观察点（P-MAS-01）。

### 9.6 多 agent 架构选择走向"可预测"（中等确定性）

Google 的预测模型（87% 选对）说明可以根据任务属性**自动选拓扑**。下一步可能是框架内置"该不该拆、拆几个、用什么拓扑"的自动决策，甚至让编排者在运行中动态切换（MAF 的 Magentic 已有雏形）。

### 9.7 模型原生的多 agent 能力（低到中等确定性）

目前的多 agent 主要靠 harness 和提示词组织。一个可能方向是模型被专门训练成会**自己派生、调度、汇总子 agent**（即多 agent 行为进入训练目标）。本文没有核实到成熟的一手证据，列为观察项。

### 9.8 什么证据会改变这些判断

- 如果看到**并行写入的多 agent 在 SWE-bench 类基准上稳定超过同等 token 预算的单 agent**，说明 9.2 的判断过于保守。
- 如果 **2027 年底 OpenAI、Anthropic 的 SDK 和主要 TypeScript 框架仍不原生支持 A2A**，说明 9.5 的进展慢于预期。
- 如果**某个 L3 工作台在官方产品覆盖后用户仍持续增长**，说明 9.4 低估了跨厂商需求。
- 如果有**独立第三方复现** Ruflo 类"共识协议 / 蜂群"的显著收益，需要重新评估无结构蜂群的价值。

---

## 10. 选型建议

| 你的情况 | 建议起点 | 备选 |
|---|---|---|
| 要做一个生产级 agent 应用，需要审计和可恢复 | LangGraph（+ Deep Agents） | Microsoft Agent Framework |
| 快速做个原型，流程清楚 | CrewAI | OpenAI Agents SDK |
| 企业 / .NET / Azure | Microsoft Agent Framework | — |
| Google Cloud，或需要跨框架调用 agent | Google ADK（A2A） | — |
| 做编程或文件密集型 agent，用 Claude | Claude Agent SDK | Deep Agents |
| TypeScript 全栈 | Mastra | Vercel AI SDK |
| 国内模型、国内部署 | AgentScope | LangGraph |
| 个人用 Claude Code 并行干活 | Claude Code Agent Teams | Claude Squad |
| 同时用多家编程 agent，想互审 | Clowder AI | ClawTeam |
| 团队把 issue 派给 agent | Multica | Paperclip |
| 长期无人值守、要预算和审批 | Paperclip | Gas Town |
| 十几到几十个 agent 并发写一个代码库 | Gas Town | — |
| 研究多 agent 协作本身 | CAMEL、AgentScope | MetaGPT（只读论文和代码，不建议新项目依赖） |

**通用原则**：先用单 agent 做出基线并测量 token；只有当任务可以清晰拆分、或需要独立审查时才上多 agent；上了多 agent 就同时上**验证门禁和预算上限**。

---

## 11. 来源（读取日期 2026-12-21，标注了 stored copy 的以抓取工具显示的存档日期为准）

**论文与一手研究**
- Google Research，《Towards a Science of Scaling Agent Systems》：[博客](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/)、[arXiv 2512.08296](https://arxiv.org/abs/2512.08296)
- Anthropic，[How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Cemri 等，[Why Do Multi-Agent LLM Systems Fail?（arXiv 2503.13657）](https://arxiv.org/abs/2503.13657v3)
- Cognition，[Don't Build Multi-Agents](https://cognition.ai/blog/dont-build-multi-agents)（2025）、[Multi-agents working](https://cognition.com/blog/multi-agents-working)（2026-04-22）
- AgentScope 1.0，[arXiv 2508.16279](https://arxiv.org/abs/2508.16279)（只读摘要）

**框架官方**
- OpenAI，[The next evolution of the Agents SDK](https://openai.com/index/the-next-evolution-of-the-agents-sdk/)（2026-04-15）
- LangChain，[Deep Agents 文档](https://docs.langchain.com/oss/python/deepagents.md)
- Microsoft，[Agent Framework 1.0](https://devblogs.microsoft.com/agent-framework/microsoft-agent-framework-version-1-0/)；InfoQ，[Agent Harness GA](https://infoq.com/news/2026/08/agent-framework-harness-ga)
- [ChatDev（OpenBMB）](https://github.com/OpenBMB/ChatDev)
- [ClawTeam README](https://raw.githubusercontent.com/HKUDS/ClawTeam/main/README.md)
- [Gas Town README](https://raw.githubusercontent.com/gastownhall/gastown/main/README.md)
- [Paperclip README](https://raw.githubusercontent.com/paperclipai/paperclip/master/README.md)
- [Multica README](https://raw.githubusercontent.com/multica-ai/multica/main/README.md)
- [Ruflo README](https://raw.githubusercontent.com/ruvnet/ruflo/HEAD/README.md)

**第三方对比与汇总（只作线索，数字须回溯）**
- [the-agent-report：AI Agent Frameworks in Mid-2026](https://the-agent-report.com/2026/07/ai-agent-frameworks-comparison-2026-langgraph-crewai-autogen/)
- [rework：Best Multi-Agent Frameworks in 2026](https://resources.rework.com/tools/ai-agents/best-multi-agent-frameworks-2026)
- [Future AGI：Best Multi-Agent Frameworks 2026](https://futureagi.com/blog/best-multi-agent-frameworks-2026/)（作者为评测产品厂商）
- [crystl：The best AI agent orchestration tools for coding in 2026](https://crystl.dev/blog/best-ai-agent-orchestration-tools/)（作者为竞品方）
- [Addy Osmani：Claude Code Agent Teams](https://addyosmani.com/blog/claude-code-agent-teams/)
- [osrepos：Clowder AI](https://osrepos.com/repo/zts212653-clowder-ai.md)
- [ai-solutions.wiki：A2A joins AAIF](https://ai-solutions.wiki/news/a2a-joins-agentic-ai-foundation/)
- [andyrewlee/awesome-agent-orchestrators](https://github.com/andyrewlee/awesome-agent-orchestrators)、[bradAGI/awesome-cli-coding-agents](https://github.com/bradagi/awesome-cli-coding-agents)

## 12. 相关预测

见 [predictions.md](../predictions.md) 中的 P-MAS-01 至 P-MAS-03。
