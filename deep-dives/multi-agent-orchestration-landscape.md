# 多 Agent 编排与 System Harness 全景调研（2026-12）

> 来源读取时间：2026-12-21 · 一手来源：各项目 GitHub 仓库实时元数据、官方 `README.md`、`SPEC.md`、架构文档与许可文件（通过 `gh api` 逐项核查）〔A〕；外部综述与基准背景辅以 [arXiv 2606.17799](https://arxiv.org/html/2606.17799v1)〔A〕与社区技术笔记〔B/C〕
>
> **阅读前提**：本文聚焦 **2025–2026 年兴起于 Claude Code / Codex / OpenClaw 等现成编码与执行 Agent 之上的"系统级编排层"（System Harness）**，以 [Clowder AI 详细调研](clowder-ai.md) 为锚点做全网与 GitHub 横向对照；传统的 API 层多 Agent SDK（CrewAI、LangGraph、AutoGen、MetaGPT 等）与单 Agent 自进化底座（OpenClaw、Hermes Agent）仅作分层对照，不混为一谈。所有 GitHub Stars / Forks / Open Issues / License / 最近推送日期均为 **2026-12-21** 实测值；各项目自报的性能数字（如 Zeroshot 的 ReviewBench/ProgramBench、ClawTeam 的 2,430 次实验）均标为**厂商/作者一手陈述，未经第三方复现**。

## 一句话结论

2026 年的多 Agent 领域发生了一次清晰的分层迁移：主战场不再是"写 Python SDK 拼装 LLM API 调用链"，而是**在现成 Coding Agent CLI / 运行时之上构建外层系统编排（System Harness）**——解决多实例并发冲突、跨会话状态持久化、强制独立验证、成本治理与人机介入边界。

全网与 GitHub 的代表项目已经分化为 **六条路线**（对话房间团队、AI 公司治理控制面、确定性图/软件工厂、看板舰队调度、蜂群外挂、以及经典 API SDK / 自进化单体参照系）。横向看下来，最有信息量的四个判断是：

1. **架构正在围绕四个结构性问题收敛，而非无限发散**：把"持久化工作账本/身份"与"易失的 Agent 会话"解耦（Gas Town/City、Clowder AI、Paperclip）、每任务独立 `git worktree` 或容器隔离、机械强制的**执行者 vs 独立验证者**循环（Zeroshot、TAKT、Clowder AI）、以及把人从"盯屏幕"升级为"审批异常与管理工作项"（Symphony、Archon、Paperclip）。
2. **最热的高星项目普遍刻意回避"自进化"**：2026 年爆发的头部编排平台（Paperclip 123k★、Multica 61k★、Vibe Kanban 29k★、Symphony 28.6k★、Archon 24.2k★）核心卖点都是**调度、隔离、预算、审批与确定性流程**；真正把长期记忆与 Harness/技能自进化做成核心命题的，主要是单 Agent 路线的 **Hermes Agent（275k★）** 与多 Agent 路线的 **Clowder AI（4.3k★）**。
3. **"AI 写框架"的另一面是极高的维护熵与上游耦合**：Paperclip 开放 Issue 接近 7,000、Gas City 超过 2,000、Orchestrator.inc 与 Multica 均超过 2,400；Steve Yegge 本人更在 2026-08 公开承认 Gas Town 因新模型行为变化而失效。这与我们在 Clowder AI 里观察到的"160 万行自举膨胀 + 上游 CLI 适配维护税"是同一类结构性现象。
4. **选型不存在通吃架构，本质是"人类注意力形态"与"控制刚性"的取舍**：要预算与企业级治理选 Paperclip；要可复现流程和强制 QA 闭环选 Archon / TAKT / Zeroshot；要团队共享 Issue 看板选 Multica / Vibe Kanban / Orchestrator.inc；要企业容器化 IM 协作选 AgentTeams；要异构多模型对等共创 + 跨模型互审 + Harness 演进，Clowder AI 仍是最独特的一份实战样本。

---

## 1. 先划清分层：Agent Harness vs System Harness

2026 年 6 月的立场论文 [arXiv 2606.17799](https://arxiv.org/html/2606.17799v1) 给出了一个很好用的二分法：

- **Agent Harness（单智能体底座）**：单个 LLM + 工具调用循环 + 提示词与上下文（例如 Claude Code、Codex CLI、Cursor Agent、OpenHands、OpenClaw、Hermes Agent）。传统编码基准（SWE-bench 等）测的基本都是这一层。
- **System Harness（系统级编排层）**：位于一个或多个 Agent Harness 之外的外层编排系统——负责把高层目标拆成具体任务、派发给不同 Agent、管理隔离环境（worktree / 容器 / 沙盒）、以及把产出送进验证与合并闭环（例如 Symphony、Gas City、Paperclip、AgentTeams、Clowder AI、Archon、Zeroshot）。

下面的全景调研聚焦 **System Harness**，按**核心协作范式**拆为五类，并在第 7 节补上经典 API SDK 与单 Agent 底座作为参照系。

---

## 2. 路线一：对话房间 / 虚拟团队协作平台（与 Clowder AI 最接近）

这一派的核心隐喻是**"把多个有角色的 Agent 放进共享沟通空间"**，人类像团队成员或负责人一样在房间里观察、插话、引导（Steer）与拍板。

### 代表项目

| 项目 | 实时指标（2026-12-21） | 许可 / 语言 | 核心架构与机制 | 典型特色与边界 |
|---|---|---|---|---|
| **[Clowder AI](https://github.com/zts212653/clowder-ai)**（参照锚点，详见 [clowder-ai.md](clowder-ai.md)） | ★4.3k · Forks 966 · Issues 368 · 2026-12-17 | MIT · TypeScript | 无 Boss 对等传球 + 单队列 A2A 投递内核 + 跨模型互审 + 双仓插件契约（47 包）+ F192 Eval 与三套自进化 | 本地优先、强异构多模型、工程尸检极深；但体量极重（~160 万行 TS）且处于 `next` 瘦身过渡期 |
| **[AgentTeams](https://github.com/agentscope-ai/AgentTeams)**（阿里 AgentScope 团队，前身 HiClaw） | ★6.4k · Forks 790 · Issues 247 · 2026-12-21 | Apache-2.0 · Go | **Manager-Workers + 可选 Team Leader**；以 **Matrix 协议（Tuwunel + Element Web）** 做公开可审计协作房间，**MinIO** 做共享文件交换以省 token，**Higress** 做 AI 网关与凭据隔离，**Go Controller** 协调 `Worker / Manager / Team / Human` CRD | **最强的云原生/企业部署架构**：同时支持本地单容器和 K8s 多容器；支持 6 类异构 Harness 镜像（`openclaw` / `qwenpaw` / `hermes` / `deepseek` / `openhuman` / `codex`）；v1.3.0（2026-12-18）加入 Debate Squad、定向 Steer 与按依赖重跑步骤 |
| **[Munder Difflin](https://github.com/HarnessMD/munder-difflin)** | ★10.7k · Forks 1,515 · Issues 240 · 2026-12-21 | MIT（像素素材另列）· JS/Electron | 本地 Electron 像素风"虚拟办公室" harness，通过 `node-pty` 托管 Claude Code、Codex 等多厂商 CLI，支持办公室内消息路由、记忆与自定义世界 | 交互氛围与"猫咖"最神似，PR 要求强制附前后截图/录屏证据；偏轻量本地趣味与日常体验，不做重型治理控制面 |
| **[Agent Teams Desktop](https://github.com/777genius/agent-teams-ai)** | ★2.7k · Forks 427 · Issues 67 · 2026-12-21 | **AGPL-3.0** · TypeScript | 本地桌面端，人类当 Boss 设定目标、拆分角色和通信拓扑；兼容 Claude Code / Codex / OpenCode 及 200+ 服务商；支持队友 1v1 私聊与 Lead 汇报阻塞 | 零门槛桌面多模型组队；受限于单机资源，且 AGPL-3.0 许可对商业二次开发有传染性约束 |

**本路线小结**：**AgentTeams** 与 **Clowder AI** 构成了一对极好的镜像对照——两者都把"多运行时共处一室、人类可随时旁观和 Steer"作为核心体验，但 AgentTeams 用**企业云原生基建（Matrix + MinIO + Higress + K8s CRD + Manager-Workers）**解决隔离、安全与扩展性，而 Clowder AI 用**本地优先单队列内核 + 深度记忆/Eval 治理 + 无 Boss 对等协作**解决长期默契与自进化。

---

## 3. 路线二："AI 公司 / 组织治理"控制面

这一派不再把问题框定在"写代码 / 合并 PR"，而是把**公司组织管理学**直接翻译成软件控制面。

### 代表项目

| 项目 | 实时指标（2026-12-21） | 许可 / 语言 | 核心架构与机制 | 典型特色与边界 |
|---|---|---|---|---|
| **[Paperclip](https://github.com/paperclipai/paperclip)** | **★123.4k** · Forks 20,608 · Issues **6,972** · 2026-12-21 | MIT · TypeScript | Node.js + React 控制面，号称 *"If OpenClaw is an employee, Paperclip is the company"*。核心原语：**Org Chart 组织树、Goal Alignment 目标溯源、Heartbeat 定时心跳自主巡检、每 Agent 月度预算硬封顶、工单与工具调用不可变审计日志、MCP 权限治理、多公司隔离**；支持沙盒镜像挂载 OpenClaw、Claude Code、Codex、Gemini、Hermes、Cursor | **2026 年关注度最高的控制面架构**。仓内沉淀了 150+ 篇内部设计文档（涵盖 `UNTRUSTED-PR-REVIEW`、`LOW-TRUST-PRESETS`、`prompt-injection-prevention`、`MCP-ACCESS-GOVERNANCE`、`idle-agent-timers` 等），把**财务约束与企业安全治理**做成了一等公民；代价是系统极度庞大（近 7,000 个开放 Issue） |
| **[Agent Swarm](https://github.com/desplega-ai/agent-swarm)** | ★1.2k · Forks 215 · Issues 69 · 2026-12-21 | MIT · TypeScript | 定位 "Company Agentic OS"，以 MCP 为通信底座，由 Lead Agent 统筹并在 **Docker 隔离容器**中并发运行大量 Worker 处理 Issue | 强隔离 + 广度并发，适合多 Issue 并行吞吐，弱于深度人机共创 |

**本路线小结**：Paperclip 证明了一个非常现实的行业共识——当 Agent 能够 7×24 小时自动干活后，团队最先撞上的不是"不够聪明"，而是**账单失控（需要月度预算熔断）、权限越界（需要 MCP 访问治理与低信任预设）和目标漂移（需要 Org Chart 与 Goal 溯源）**。

---

## 4. 路线三：确定性工作流 / 图引擎与"软件工厂"

这一派的核心批判非常直接——如 Zeroshot 的标语 **"Prompts are suggestions. Graphs are enforced."** 以及 TAKT 所言 **"往 `CLAUDE.md` 和 skills 里加再多规则，流程是否被遵守依然取决于 Agent 的自觉"**。它们主张把协作拓扑、审查闭环和质量门禁外置到确定性引擎中。

### 代表项目

| 项目 | 实时指标（2026-12-21） | 许可 / 语言 | 核心架构与机制 | 典型特色与边界 |
|---|---|---|---|---|
| **[OpenAI Symphony](https://github.com/openai/symphony)** | **★28.6k** · Forks 2,930 · Issues 0 · 2026-09-15 | Apache-2.0 · Elixir | 监听项目看板（如 Linear），把工单转化为隔离的自主实现运行；要求产出**工作证明**（CI 状态、PR review 反馈、复杂度分析、演示录屏）后再安全合入。核心交付物是一份 **18 章语言无关的 [`SPEC.md`](https://github.com/openai/symphony/blob/main/SPEC.md)**（涵盖状态机、轮询与协调、工作区安全、Runner 协议、失败恢复与参考算法），附 Elixir 实验参考实现 | OpenAI 将其定性为 [Harness Engineering](https://openai.com/index/harness-engineering/) 的下一步，甚至鼓励开发者直接让 Coding Agent 按 `SPEC.md` 用任意语言重写一套 Symphony；但自 2026-09-15 后仓库未再更新，官方标注为"受信任环境下的工程预览" |
| **[Archon](https://github.com/coleam00/Archon)** | **★24.2k** · Forks 3,545 · Issues 295 · 2026-12-19 | MIT · TypeScript | 类比 "AI Coding 界的 Dockerfile / GitHub Actions"。用 **YAML 节点图**混编确定性命令与 Agent 步骤，支持 `loop` + `until_bash: "bun run test"` + `fresh_context: true`（代码决定循环何时结束）以及 `wait: { attention, form: approval }` 人工审批暂停点；驱动 Claude Code / Codex / Pi，默认 SQLite/PostgreSQL 持久化全量事件日志与成本 | 清晰实现 **"Human on the loop, not in it"**；2026 年彻底抛弃旧 Python RAG 版本重写为纯确定性工作流引擎，是 YAML 流程派目前最成熟的项目之一 |
| **[Gas Town](https://github.com/gastownhall/gastown)** → **[Gas City](https://github.com/gastownhall/gascity)** | ★19.2k / ★1.7k · Issues 552 / **2,050** · 2026-12-21 | MIT · Go | Steve Yegge 发起的"软件工厂"原型：由 **Mayor** 拆任务写入 **Beads**（Git/Dolt 支撑的结构化工作账本）→ 派发给独立 worktree 的短命工人 **Polecats** → 送入带验证门的合并队列 **Refinery** → **Watchdog** 重启卡死进程。继任者 **Gas City** 把这套流程抽象成可配置 **Formula / Pack** 引擎，支持 tmux / subprocess / ACP / K8s | 架构影响力极大——率先把**持久账本/身份**与**临时 Agent 会话**彻底解耦。但极具警示意义的是：Yegge 于 2026-08 公开称自己停用了 Gas Town（因新模型行为偏移导致原工作流崩溃）并转向私有 harness Wheelhouse，却发现 Wheelhouse 又独立收敛回了相同的四件套（持久身份、Git 账本、角色分工、合并队列）〔B/C〕 |
| **[Zeroshot](https://github.com/the-open-engine/zeroshot)** | ★2.4k · Forks 230 · Issues 69 · 2026-12-21 | MIT · Rust | 用**带类型的 JSON 有向有环图（DCG，原生支持循环而非仅限 DAG）**包裹 Claude Code、Codex、Copilot CLI、Pi、Antigravity、OpenCode、Hermes；强制并行独立审查（功能/代码/视觉/完整性）+ 对抗测试，任何拒绝或 CI 失败机械回环修复 | 少数**附带公开基准自测**的编排器〔A（一手陈述），未见第三方复现〕：自报在 ReviewBench（219 PR）上并行 Claude Code + Codex 审查达 **70.7% grounded F1**（2m42s/PR）；在 ProgramBench（20 题）上双节点构建-审查循环以**中位 58% 成本**打平大模型，且对照组 **100/100** 个单会话自检都在一次构建后过早停止 |
| **[TAKT](https://github.com/nrslib/takt)** | ★1.5k · Forks 127 · Issues 64 · 2026-12-18 | MIT · TypeScript | YAML 声明多 Agent 协调拓扑（TAKT = TAKT Agent Koordination Topology），**按步骤切面注入 persona / policy / knowledge / output contract**，外置并行评审、裁决节点与循环监控；支持 Claude/Codex/OpenCode/Pi/DeepSeek Harness SDK 等多后端 | 把"防上下文污染"做得很彻底——每个步骤只拿到当前阶段必需的规则与知识，且自带 dogfooding；不足是维护者高度集中（单作者主导绝大多数提交） |
| **[Continuous Claude](https://github.com/AnandChowdhary/continuous-claude)** | ★1.4k · Forks 91 · Issues 2 · 2026-10-29 | MIT · Shell | 极简 "Ralph Loop" 脚本：每轮建分支 → 跑 Claude Code/Codex → 开 GitHub PR → 等 CI 与 review → 通过合并、失败丢弃，靠 `SHARED_TASK_NOTES.md` 跨轮传笔记 | 把整套控制面极简到"一次坐下来就能读完"，直接借用 GitHub 现有治理基础设施；适合 CI 极强、边界清晰的机械任务，但缺乏精细风控且 10 月底后已趋于停更 |

**本路线小结**：这是 2026 年工程化信号最硬的一条线。特别是 **Archon（YAML DAG + `until_bash`）**、**Zeroshot（DCG 对抗循环）** 与 **Symphony（18 章语言无关规范）** 共同证明了一个判断：对于可验证软件交付，**把评审和重做写成外层确定性图，往往比在 prompt 里反复叮嘱更省钱、更稳**。

---

## 5. 路线四：看板与舰队调度台（人当调度员的并发工作台）

这一派假设：**短期内最有性价比的模式不是全自动自治，而是把一个工程师放大成"同时指挥 5–20 个并行 Coding Agent 的 Tech Lead"**。

| 项目 | 实时指标（2026-12-21） | 许可 / 语言 | 核心架构与特色 | 典型局限 |
|---|---|---|---|---|
| **[Multica](https://github.com/multica-ai/multica)** | **★61.1k** · Forks 8,035 · Issues 2,512 · 2026-12-21 | **Source-Available**（Apache-2.0 附加条款 + `ee/` 商业许可）· Go + Postgres/pgvector | 面向人类与 Agent 混编团队的共享 Issue 看板：把 Antigravity、Claude Code、Codex、OpenClaw 等当普通队友指派工单、后台巡检、集体审 diff，支持自托管与云端 | 团队协作 UX 极强、增长极快；但**非纯 OSI 开源许可**，且无内置自进化闭环（技能需人工维护） |
| **[Vibe Kanban](https://github.com/BloopAI/vibe-kanban)** | **★29.1k** · Forks 3,100 · Issues 483 · 2026-12-05 | Apache-2.0 · Rust | Rust 构建的高性能本地看板，围绕 Git Worktree 批量排队并行运行 Claude Code / Codex 等各类 Agent，聚焦异步任务流与批量 diff 审查 | 偏本地单人多任务提效，不含复杂 Agent 间通信协议或企业治理 |
| **[Agent Orchestrator](https://github.com/OrchestratorInc/agent-orchestrator)**（原 `ComposioHQ/agent-orchestrator`） | **★16.1k** · Forks 2,183 · Issues 2,434 · 2026-12-21 | Apache-2.0 · TypeScript | 支持 **35+ 编码 Agent** 的舰队工作台：主 Agent 拆任务给多 worktree Worker，CI 失败、PR 评论和冲突自动路由回对应分支的 Worker；内置终端、文件、浏览器与 **iOS/Android 模拟器**，并提供**桌面端 + 手机端远程监工 App** | 功能面最广的"任务到 PR 合并"舰队产品之一，但多代理兼容与跨端维护负担很重（2,400+ 开放 Issue） |
| **[Claude Squad](https://github.com/smtg-ai/claude-squad)** | ★9.0k · Forks 649 · Issues 50 · 2026-11-13 | **AGPL-3.0** · Go | 极简终端多路复用器：用 `tmux + git worktree` 管理并发 CLI Agent（Claude Code / Codex / OpenCode / Amp） | 适合重度终端开发者；无状态机、无跨 Agent 通信、AGPL 许可 |

---

## 6. 路线五：蜂群智能（Swarm）与 CLI 原生外挂

这一派直接贴附在 Claude Code / Codex CLI 之上，通过插件、MCP 或纯文件系统让单次 CLI 会话膨胀成多角色蜂群。

| 项目 | 实时指标（2026-12-21） | 许可 / 语言 | 核心架构与特色 | 典型局限 |
|---|---|---|---|---|
| **[Ruflo](https://github.com/ruvnet/ruflo)**（原 `claude-flow`） | **★84.8k** · Forks 9,978 · Issues 675 · 2026-12-20 | MIT · TS + Rust/WASM | 2026 年星数最高的蜂群元框架之一：**Queen-Led Hive-Mind**、SPARC 方法论、共识拓扑、自适应向量记忆、跨团队密钥联邦（federation）、ruOS 桌面端与手机连接器，已支持 Claude Code / Codex / Hermes | 概念与功能面极度庞杂（官方称 v3.6 重写超 25 万行），社区对其真实工程收益与复杂度比一直存在争议【待核实】 |
| **[oh-my-claudecode (OMC)](https://github.com/Yeachan-Heo/oh-my-claudecode)** | **★41.4k** · Forks 3,683 · Issues 132 · 2026-12-21 | 自定义（`NOASSERTION`）· TypeScript | 面向 Claude Code 的零配置团队外挂：内置 19+ 专业角色与 Team / Autopilot / Ralph 模式，v4.4+ 通过 tmux worker 接入 Codex、Gemini 与 Antigravity CLI | 上手门槛极低、生态活跃；本质仍深度绑定 Claude Code 会话范式，缺少独立于单次会话的强持久化治理内核 |
| **[ClawTeam](https://github.com/HKUDS/ClawTeam)**（港大 HKUDS） | ★5.6k · Forks 755 · Issues 35 · **2026-05-09** | MIT · Python | **无数据库、纯本地文件系统（`~/.clawteam/`）+ 可选 ZeroMQ P2P** 的 CLI 自组织蜂群：由 Leader Agent 自己执行 CLI 命令拉起队友、建 worktree、维护任务依赖；曾演示 8 卡 H100 × 8 Agent 跑 2,430+ 次 ML 实验（`val_bpb` 1.044→0.977）〔A（一手陈述）〕 | 架构极简抗崩溃，很适合科研集群并行试错；但自 2026 年 5 月起仓库已停止更新，活跃度明显落后于其他梯队 |
| **原厂内建多 Agent** | — | 闭源 / 官方 SDK | **Anthropic Claude Code Agent Teams & Managed Agents**（内置子代理上下文隔离、同机平行队友与托管协调器）、**[OpenHands](https://github.com/OpenHands/OpenHands)**（★96.0k，通过 `AgentDelegateAction` 做层级委派） | 与原厂模型和权限体系集成最紧，但通常为单厂商生态，缺乏跨家族互审 |

---

## 7. 参照系：经典 API 层框架 & 自进化单 Agent 底座

调研时容易把以下两类高星项目和 Clowder AI 混为一谈，实际上它们处于**不同抽象层**：

1. **API 层多 Agent 开发框架（面向开发者从零写 Agent 应用）**：
   - **[MetaGPT](https://github.com/FoundationAgents/MetaGPT)**（★71.8k，2026-01 停更迹象明显）：SOP 驱动虚拟软件公司的早期开山之作，定义了角色流水线范式。
   - **[CrewAI](https://github.com/crewAIInc/crewAI)**（★62.1k，2026-12 活跃）：以 Role + Crew + Flows 为核心的企业级 Python 多 Agent 框架。
   - **[AutoGen](https://github.com/microsoft/autogen)**（★62.0k，2026-11）：异步事件驱动对话群范式，演化出 Microsoft Agent Framework 生态。
   - **[LangGraph](https://github.com/langchain-ai/langgraph)**（★46.6k，2026-12 活跃）：有状态图、持久化检查点与 Supervisor/Swarm 模式，仍是 API 层编排事实标准之一。
   - **云厂商官方 SDK**：OpenAI Agents SDK、Google ADK、AWS Strands Agents。
   - **本质差异**：它们编排的是**自己定义的 LLM API 调用节点**；而 Clowder / Paperclip / AgentTeams / Archon / Zeroshot 编排的是**已经具备完整文件、终端、MCP 和子循环能力的成熟 Coding Agent**。
2. **高星单 Agent 运行时与自进化底座**：
   - **[OpenClaw](https://github.com/openclaw/openclaw)**（★396.5k，TS，2026-12 活跃）：2026 年现象级跨平台个人 Agent 运行时，已成为 Paperclip、AgentTeams、Multica 共同接入的"标准员工载体"。
   - **[NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)**（★275.0k，Python，2026-12 活跃）：把跨平台网关（Telegram/Discord/Slack/WhatsApp/Signal/CLI）、多沙盒后端（Local/Docker/SSH/Modal/Daytona/Vercel）、跨会话记忆检索与基于 **GEPA（ICLR 2026）** 的技能自进化做到极致的个人 Agent，并支持派生隔离子代理。它与 Clowder AI 在**"记忆 + 技能自进化"**轴上最为接近，但核心单元是**不断成长的单体 + 子代理**，而非异构多模型对等团队。

---

## 8. 跨架构核心能力对比总表

| 项目 | 核心范式 | 协作拓扑 | 跨模型异构 | 独立审查/门禁机制 | 记忆与自进化 | 隔离与部署重心 | 许可 |
|---|---|---|---|---|---|---|---|
| **Clowder AI** | 对话团队 + 自举 Harness | **无 Boss 对等** | 强（Claude/Codex/AGY/Kimi/OpenCode） | 跨家族互审 + SOP 谓词 + GitHub 保护 | **极深**（多 lane 记忆 + F192 Eval + 三套进化 + Sunset） | 本地优先 + 双仓插件 | MIT |
| **AgentTeams** | Matrix 房间协作 OS | Manager-Workers | 强（6 类 Harness 容器镜像） | 独立验收 + Debate Squad + 审批 | 依托下层 Harness + AgentLoop 观测 | **云原生 K8s / 容器 + Higress + MinIO** | Apache-2.0 |
| **Paperclip** | AI 公司控制面 | **Org Chart 层级** | 强（挂载各类沙盒运行时） | **月度预算硬封顶** + 审批 + 审计日志 + MCP 治理 | 偏企业文档/工单历史，弱自进化 | 自托管 / 沙盒镜像 / 多公司 | MIT |
| **Symphony** | 规范优先自主交付 | 工单驱动异步池 | 规范中立（参考实现偏 Codex） | Proof of work（CI + PR review + 录屏） | 无状态工作区隔离为主 | 独立工作区（Elixir 监督树） | Apache-2.0 |
| **Archon** | 确定性工作流引擎 | **YAML DAG + Loop** | 中（Claude/Codex/Pi） | `until_bash` 硬门禁 + 人工审批暂停 | 弱（聚焦可复现流程） | 本地 / 自托管 + Git Worktree | MIT |
| **Gas Town / City** | 软件工厂 | Mayor + 工人 + 合并队列 | 强（Gas City 支持多 provider） | Refinery 合并队列 + Watchdog | **Beads 持久工作账本**，弱反思自进化 | tmux / 子进程 / ACP / K8s | MIT |
| **Zeroshot** | 对抗验证软件工厂 | **JSON 有向有环图** | 强（7 类 CLI/Agent 混编） | **强制并行审查 + 对抗测试回环** | 弱（聚焦图级质量保证） | 本地并行 + 订阅复用 | MIT |
| **Multica** | 人机混编团队看板 | 看板指派 | 强（Antigravity/Claude/Codex/OpenClaw） | 人工集体审 diff + 后台巡检 | 无内置自进化 | 自托管 / 云端（Go + PG） | **Source-Available** |
| **Orchestrator.inc** | 多端舰队调度台 | Lead 拆单 + 看板 | **极广（35+ Agent）** | CI/PR 评论自动回流对应 Worker | 偏会话历史与摘要 | 桌面 + 移动端 + 云控制面 | Apache-2.0 |
| **Ruflo** | 蜂群元框架 | Queen-Led Hive-Mind | 强（Claude/Codex/Hermes） | 共识拓扑 + SPARC 阶段门 | 自适应向量 RAG + 联邦 | 本地 CLI / MCP / 桌面 | MIT |
| **Hermes Agent** | 自进化个人 Agent | 单体 + 隔离子代理 | 极广（OpenRouter/Ollama 等） | 子代理限额与沙盒隔离 | **强（GEPA + 技能蒸馏 + 记忆检索）** | 本地 + 6 类云/容器沙盒 | 自定义（`NOASSERTION`） |

---

## 9. 四个深层结构性规律（对本仓库的启示）

1. **对 [questions/long-horizon-agents.md](../questions/long-horizon-agents.md)（长程智能体）**：
   - 2026 年的多 Agent 工程已经清晰暴露出 **"模型单次跨度增长"与"工程可靠性"之间的断层**。如 Zeroshot 的对比观测所示，单会话自检几乎总是过早停止；而真正能稳定跑数小时到数天的系统，无一例外靠外层结构补齐短板：**解耦的工作账本（Beads / Paperclip Ticket / A2A Queue）、独立上下文验证者（fresh-context review / DCG 对抗循环）、以及明确的成本与权限边界（预算熔断、Higress 网关、沙盒）**。
   - **模型漂移会打穿重型编排**：Steve Yegge 弃用 Gas Town 的复盘与 Clowder AI 的 F234 Harness Sunset 指向同一个真相——当底层模型每隔 1–3 个月换代时，写死过多脆弱行为假设的编排层会迅速老化。因此，**薄内核 + 可替换规范/插件（如 Symphony `SPEC.md`、Gas City Pack、Clowder `next` 瘦身）**正在成为共同演进方向。

2. **对 [questions/rsi.md](../questions/rsi.md) 与 [deep-dives/hypervolve-rsi.md](hypervolve-rsi.md)（RSI 与自进化）**：
   - 整个 2026 年的开源市场给出了一个非常冷静的侧证：最火的商业/工程落地编排器（Paperclip、Multica、Vibe Kanban、Archon、Symphony）几乎全部**不做开放式自进化**，而是先把确定性控制面做扎实；少数在生产里硬磕自进化的系统（Clowder AI、Hermes Agent、Hypervolve M-RSI）共同印证了**"权重冻结 + 进化外围技能/规则"**是当下唯一可落地的路径，且都面临"如何证明改完后净效用为正、不退化、不膨胀"的同一道瓶颈。

3. **对 [recsys/rsi-framework/design.md](../recsys/rsi-framework/design.md)（本仓库自建实验框架）**：
   - 本仓库自建框架采取的**"编排层 / 执行层 / 评测层三层分离 + 外部固定契约 + 只进化技能文本"**路线，恰好落在 **Archon / Zeroshot（外置确定性校验与循环）+ Symphony（清晰规范契约）+ Clowder AI / Hypervolve（技能文本进化与退役）** 的交集上。
   - 可从本次全景调研中额外吸收三项轻量化设计：① 借鉴 **Paperclip** 给编排环加上硬性的**单轮/周期算力与 token 预算熔断**；② 借鉴 **Zeroshot / TAKT**，把独立审查或异常诊断拆成**干净上下文（fresh context）的显式图节点**而非让同一会话自我检查；③ 借鉴 **Gas Town / Symphony**，保持任务状态机与账本完全独立于任何单次 Agent 会话，确保任意执行器崩溃可幂等重入。

---

## 10. 待核实

| 项 | 现状 |
|---|---|
| Zeroshot 的 ReviewBench / ProgramBench 第三方复现 | 70.7% F1 与 58% 成本打平大模型均为项目方自报〔A（一手陈述）〕，尚未检索到独立第三方复现报告【待核实】 |
| Ruflo（84.8k★）在真实大型代码库中的净收益与稳定性 | 星数与下载量极高，但架构极重且社区存在两极评价，本轮未深入审计其 25 万行源码与第三方实测【待核实】 |
| Paperclip（123k★）近 7,000 个 Open Issues 的结构构成 | 未抽样分析其中有多少是真实稳定性缺陷 vs 社区功能请求 vs 自动化创建的工单【待核实】 |
| OpenAI Symphony 2026-09 之后是否转为内部闭源或并入 Codex App | 仓库自 2026-09-15 后无新提交，未见官方归档或后续路线说明【待核实】 |
| Hermes Agent（GEPA 自进化）在开放式长程工程任务中的防退化效果 | ICLR 2026 论文有学术验证，但社区普遍质疑其在模糊任务上的"自我表扬（self-congratulation）"风险，第三方生产量化对比仍缺【待核实】 |
| 同预算下各 System Harness 的统一横向基准对比 | 截至 2026-12，尚无权威第三方基准在同等 token/算力预算下把 Clowder AI、Paperclip、AgentTeams、Archon、Zeroshot、Gas City 与单模型基线拉到同一张表上盲测【待核实】 |
