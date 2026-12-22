# Clowder AI 详细调研：多 Agent 协作平台、Harness 新陈代谢与自举工程实践

> 来源读取时间：2026-12-17 · 一手来源：[GitHub 主仓 `zts212653/clowder-ai`](https://github.com/zts212653/clowder-ai)（核查 `main` 分支 `e6478174` 与 `next` 分支截至 `2b7c275f` / PR #2412）、[官方插件仓 `zts212653/clowder-ai-plugins`](https://github.com/zts212653/clowder-ai-plugins)、[配套教程仓 `zts212653/cat-cafe-tutorials`](https://github.com/zts212653/cat-cafe-tutorials)、仓内架构文档（`docs/architecture/`、`MAINTAINERS.md`、`SECURITY.md`、`sop-definitions/development.yaml`、`cat-cafe-skills/`）
>
> **阅读前提**：本文对架构、代码体量、机制边界与事故复盘的判断全部基于**仓库源码与一手文档实查**〔A〕；但 README 中的真实运行案例（如"一夜 9 猫 49 对话 262 次交接合入 37 PR"）属于作者团队自述演示〔A（一手陈述）〕，项目没有在标准化公开基准上做过受控对照评测，也没有公开 token 成本与净产出 ROI。

## 一句话结论

Clowder AI（前身 **Cat Café**）不是又一个"套壳调用 LLM API 的多 Agent SDK"，而是目前开源社区里**运行时间最长、工程化最重、自举程度最高的多模型 Agent 协作平台与 Harness 实验样本之一**：截至 2026-12-17，主仓已积累约 **160 万行 TypeScript/TSX**、**1,325 个 PR（已合入 834 个）**、**331 份 Feature 规格**、**106 条公开教训**与 **60+ 个按需技能**，且项目本身长期由这套多模型"猫群"协作开发和维护。

它对本仓库最有研究价值的不是"猫咖"人设或功能列表，而是三件经过实战暴露出来的深层东西：

1. **CLI 之上的统一投递内核与多载体工程**：它放弃直接接模型 API，选择把 Claude Code（CLI / SDK / `--bg`）、Codex（CLI + 池化 App-Server）、Antigravity CLI（`agy`）、Kimi、OpenCode 统一收口到一套单队列、单真相源、失败关闭（fail-closed）的 **A2A 投递内核**之下，并沉淀出了进程树归属清单、崩溃回收器、跨模型互审等一整套真实生产基础设施。
2. **极其坦诚的"长期运行失败解剖"**：仓内保留了两份罕见的高质量一手尸检报告——写侧解剖显示 **12 条记忆写入路径里只有 3 条健康**，云端记忆复盘揭示了把"批判对象/交付话术"洗白成"用户信念"的 **stance collapse / belief laundering**。这比任何架构白皮书都更能说明长程智能体到底死在哪里。
3. **自举系统的膨胀与反向瘦身**：在"AI 写自己"高速迭代 9 个月、代码膨胀到 160 万行之后，项目在 2026-12 的 `next` 分支上启动了剧烈的 **Host 瘦身与双仓插件化切分**（把 Agent 载体、记忆域、Taste 域整体剥离进 `clowder-ai-plugins`），同时在治理上明确引入 **Harness 退役（Sunset）** 与"不默认新增护栏"的克制原则。这为"权重冻结、只进化 Harness"的路线提供了一份极其珍贵的长期工程样本。

---

## 1. 项目概况、起源与治理演进

### 1.1 仓库与生态版图（截至 2026-12-17）

| 仓库 | 创建 / 最近推送 | 规模与活跃度 | 定位 |
|---|---|---|---|
| [`zts212653/clowder-ai`](https://github.com/zts212653/clowder-ai) | 2026-03-12 / 2026-12-17 | **4,268 Stars · 966 Forks** · 24 个 Release（最新 `v0.14.1`，2026-10-31）· **1,325 PR（834 已合入）**· **1,118 Issue（312 开放 / 806 已关）**· MIT 许可 | 平台内核（Host Broker、A2A 内核、Web Hub、Electron 桌面端、MCP Server、共享技能与 SOP） |
| [`zts212653/clowder-ai-plugins`](https://github.com/zts212653/clowder-ai-plugins) | 2026-07-12 / 2026-12-17 | 3 Stars · 6 Forks · **47 个子包** | 插件契约（`@clowder-ai/plugin-contract`）、插件 SDK（`@clowder-ai/plugin-sdk`）与官方插件生态 |
| [`zts212653/cat-cafe-tutorials`](https://github.com/zts212653/cat-cafe-tutorials) | 2026-02-11 / 2026-03-30 | 879 Stars · 162 Forks | 起源复盘教程《从零搭建 AI 猫猫协作系统》 |

**两个值得注意的分支与治理事实**：

- **`main` 与 `next` 明显分轨**：自 `v0.14.1`（2026-10-31）起，日常合入和重型重构全部落在 `next` 分支，再经验证晋升到 `main`。截至 2026-12-17，`next` 领先 `main` **263 个 commits**；如果只看 `main` 的最新 Release，会严重低估其 11–12 月正在进行的内核瘦身与插件化切分。
- **治理权切分与"多 Host"信号**：2026-12-04 合入的 [`MAINTAINERS.md`](https://github.com/zts212653/clowder-ai/blob/main/MAINTAINERS.md)（PR #2260 / #2271 / #2273）把普通代码评审、`next → main` 晋升、打包和发版全部下放给 9 人社区维护者团队（`mindfn` 协调发版），而创始人 `zts212653`（Lysander Su）只保留四类核心资产的审批权：① 治理与安全规则（`CODEOWNERS` / `MAINTAINERS.md` / `CONTRIBUTING.md` / `SECURITY.md`）；② 猫的 L0 系统提示词与注入链（`assets/system-prompts/`、`SystemPromptBuilder.ts` 等）；③ `cat-cafe-skills/`；④ 插件契约采纳与校验边界。文档里有一句很关键的说明：**"Other Hosts run the same catalog plugins"**——表明 `clowder-ai-plugins` 的契约被设计为供多个宿主共用。
- **与华为云 OfficeClaw 的关系〔C，二手媒体报道〕**：2026 年 4 月媒体报道（[CSDN 转载新闻](https://blog.csdn.net/csdnnews/article/details/160221124)）称华为云推出的企业级办公智能体 **OfficeClaw** 源于"华为云一位研发工程师的个人开源社区项目 Cat Café（`github.com/zts212653/clowder-ai`）"，并引入了其中的"思辨专家团"与 Harness 底座；`clowder-ai` 仓内 `cat-cafe-architecture-lineage.md` 也提到过 `Huawei PPT`（`ppt-huawei-pitch-v0.md`），但仓库官方 README 与治理文档未对商业产品关系作正式背书，此点记作外部产业背景参考。

### 1.2 代码体量实测（`main` 分支）

对 `clowder-ai` `main` 分支各包（排除 `node_modules` / `dist` / `vendor`）逐一统计：

| 包 / 目录 | TS/TSX 文件数 | 测试文件数 | 代码行数（LOC） | 核心职责 |
|---|---:|---:|---:|---|
| `packages/api` | 4,773 | 814 | **782,496** | Express + Redis/SQLite 后端，含 36 个业务域（`cats`、`memory`、`messaging`、`plugin`、`approval-hub`、`ball-custody`、`auto-dream`、`taste` 等） |
| `packages/web` | 4,414 | 1,725 | **677,014** | Next.js 前端工作台（多对话线程、审批中心、Eval Hub、Workspace、Works 沙盒预览等） |
| `packages/shared` | 450 | 86 | 62,255 | 共享领域类型、L0 输入契约与工具函数 |
| `packages/collective-client` | 308 | 93 | 42,154 | 协同/集体面板客户端 |
| `packages/mcp-server` | 188 | 48 | 34,695 | 暴露给各 Agent 回调平台的 MCP 工具服务 |
| `packages/ui` | 29 | 0 | 3,090 | 基础 UI 组件 |
| `packages/finance` | 6 | 0 | 472 | 实验性子包（已在 `next` 移除） |
| `desktop/` | 177（含 JS/MJS） | — | — | Electron 桌面应用与 Windows/macOS 打包器 |
| **合计（`packages/*`）** | **10,168** | **2,766** | **1,602,176** | 另含 331 份 Feature Doc、60+ Skills、106 条公开教训 |

9 个月写出 **160 万行 TypeScript** 与近 **2,800 个测试文件**，在传统个人或小团队开源项目中几乎不可能发生。这本身就是"AI 团队高强度自举开发"的直接产物——同时也构成了项目后期最核心的架构张力（见第 6 节）。

---

## 2. 核心架构：从"CLI 之上的平台层"到"微内核 + 插件身体"

### 2.1 三层定位与 TeamAct 循环

Clowder AI 的核心口号是**"模型决定天花板，平台决定地板"**（`docs/architecture/overview.zh-CN.md`）：

- **模型层**：负责推理与生成，但不承担长期记忆、纪律与团队协调。
- **Agent CLI 层**：负责工具使用、文件读写与 shell 执行，但不承担跨模型协同与评审协议。
- **平台层（Clowder）**：负责持久身份、A2A 投递、按需技能、记忆/证据、SOP 守护、MCP 回调桥与插件 Host Broker。

与许多"Manager Agent 拆任务 → Worker Agent 执行"的层级框架不同，Clowder 强调**无 Boss Agent 的对等协作**（`docs/VISION.md`、`docs/architecture/collaboration-landscape.md`），并把单 Agent 的 ReAct（`Thought → Action → Observation`）外扩为团队级分形循环 **TeamAct**：

```text
State（共享真相/记忆/resumeCapsule）
  → Owner（谁持球：@路由 / hold_ball / 等待契约）
  → Action（持球猫执行内部 ReAct，绑定 workId）
  → Evidence（commit / test / trace / 截图）
  → Verdict（跨猫评审 / QC 门禁 / /vote / operator 确认）
  → Route（@下一只猫 / 提议新线程 / 交还 operator）
```

默认角色模板（`cat-template.json`）按模型家族差异分配认知分工（而非只做"同模型多实例"）：布偶猫（Claude，架构与主力实现）、缅因猫（Codex/GPT，代码审查与安全）、暹罗猫（Gemini，视觉设计与表达）、孟加拉猫（Antigravity，多模型/视觉/浏览器）、梵花猫（Kimi）、小鲸鱼（DSH）、狸花猫（GLM）、金渐层（OpenCode）。

### 2.2 Carrier 接入层：README 写得很简单，源码里其实极其硬核

README 只列了 4 个 CLI（Claude Code、Codex CLI、Gemini CLI、opencode），但实查 `packages/api/src/domains/cats/services/agents/providers/` 与 `docs/architecture/cli-integration.md`，其真实演进远超"spawn 一个 CLI 子进程"：

1. **为什么早期选 CLI 而不是 SDK**（`cli-integration.md`）：四条非常务实的工程理由——① **订阅复用**（复用用户已有的 Claude Max / ChatGPT Plus / 个人 OAuth，不必另付高额 API 账单）；② **能力完整**（直接继承各家 CLI 已实现的 MCP、文件编辑与沙盒）；③ **进程隔离**；④ **更新解耦**。
2. **实际源码里的多载体矩阵**：
   - **Claude 家族**：同时存在 `ClaudeAgentService`（headless CLI stream-json）、`ClaudeSdkAgentService`（SDK）、`ClaudeBgCarrierService`（`claude --bg` dispatcher-first 后台守护模式）与 `ClaudeInteractivePtyCarrierService`（PTY 载体）。
   - **Codex 家族**：除了 `CodexAgentService`，还演化出约 **35 个文件**的 **Codex App-Server 池化子系统**（`CodexAppServerHostPool`、`Lease`、`UnixWebSocketSession`、`CapacityRecoveryCheckpoint`、`NativeEffectGuard` 等），专门解决上下文压缩后继续同一任务、多租户连接复用和配额耗尽恢复。
   - **Google / Antigravity**：旧 `gemini-cli` 与 IDE 轮询入口已经退役，切换为 `AgyNativeAgentService`（官方 `agy` CLI + Native profile + stream-json，强制在 `init` 确认会话后才写入正文）。
   - **Kimi / OpenCode / ACP / Pi**：支持 `KimiAgentService`（含 `kimi-l0-agent-file` 与凭据租约）、`OpenCodeAgentService` 与 ACP（Agent Client Protocol）连接池。
3. **两条含金量极高的底盘工程实践**：
   - **进程树所有权与崩溃回收（`cli-supervisor`）**：由于 Codex 的子进程（如 `code-mode-host`）会自建新进程组（PGID），仅靠 Unix PGID 杀进程会漏掉孤儿。Clowder 在启动前原子写入 `${CAT_CAFE_DATA_DIR}/cli-process-owners/<ownerId>.json` 并注入随机环境变量 `CAT_CAFE_PROCESS_OWNER_ID`（被子孙继承）；终止或 API 重启崩溃恢复时，凭 `supervisor PID + lstart` 栅栏跳过存活 owner，只按 token 精准回收死亡子树，**严禁退化为 `pkill -f`**。
   - **"stderr 是诊断证据，不是续命信号"**：早期用 stderr 活动重置超时计时器，结果 CLI 断连重连的 debug 日志让真正卡死的进程永远不超时；现改为仅有效 stdout 活动 + 每 60s 采样 PID/CPU 活性探针判断状态，且默认 `CLI_TIMEOUT_MS=0`（卡顿只告警、把终止权留给用户 `AbortSignal`）。

### 2.3 A2A 投递内核：不是消息总线，而是状态机

`docs/architecture/a2a-protocol.zh-CN.md` 展示了一套相当严谨的并发投递设计，刻意压缩到**恰好三个内核对象**：

| 对象 | 持久化 | 职责与核心不变量 |
|---|---|---|
| **队列条目（Queue Entry）** | 是 | 有序待处理输入与目标意图。**未准入前对聊天面板和其他 Agent 完全不可见** |
| **聊天历史消息（Chat History Message）** | 是 | 进入共享时间线的气泡，带固定排序键与因果 `dispatchRefs` |
| **活动运行（Active Run）** | 否（内存） | 仅记录某 Agent 的某次已准入调用与对应气泡 |

关键机制包括：
- **唯一准入切换点**：每线程只有一个持久化优先级队列（手动拖拽排序 > `urgent` > `normal` > FIFO，无隐藏优先级）。事件驱动排空（靠 dirty-bit 保证无遗漏，不用轮询看门狗）严格只看队首；在单个持久化事务里完成"队列项 → 历史消息 + `processing` 气泡"后，才真正调用 Agent。
- **排序屏障与单跳终结**：先开始但慢完成的 `processing` 气泡会形成 Agent 读取游标不可跨越的屏障，保证用户与所有 Agent 看到完全一致的时间线顺序。每一跳 `A → B` 独立终结，B 再 `@D` 不会把 `A → B` 挂成递归等待；失败时只把托管权交还给来源所有者指名的确切前驱。
- **四项显式人工干预**：`Append`（追加进现有运行）、`Steer`（取消当前运行并准入新引导，即"猫还在改就打断引导"）、`Cancel queued`、`Stop agent`。
- **Fail-closed 投影**：明确区分"已派发 ≠ 已看到 ≠ 已处理"；证据缺失时宁可显示诊断信息，绝不伪造"已看到"或"已完成"。

### 2.4 2026-12 `next` 分支大手术：Host 瘦身与双仓插件契约

如果只看 `main` 分支，Clowder AI 还是一个 36 个领域塞在 `packages/api` 里的巨型单体。但在 2026-12 的 `next` 分支上，团队正在执行一次彻底的架构瘦身：

- **双仓边界**（`docs/architecture/plugin-architecture.zh-CN.md`）：`clowder-ai` 只保留 Host Broker、会话与消息真相、编排与审计（"灵魂"）；`clowder-ai-plugins` 承载机器可读契约（`@clowder-ai/plugin-contract`，把每个输入按 `origin × epistemicStatus` 两轴描述）、插件 SDK（`@clowder-ai/plugin-sdk`）以及所有外部"身体"——截至 2026-12-17 已有 **47 个子包**，覆盖：
  - **9 个 Agent 载体插件**：`agent-claude-code`、`agent-codex`、`agent-agy`、`agent-kimi`、`agent-opencode`、`agent-dsh`、`agent-a2a`、`agent-codeagent`、`chatgpt-dot`（PR #2347 正在完成 Stage 1 切分与 Host 瘦身）；
  - **独立记忆插件**：`memory-plugin`（2026-12-11 合入的 PR #2372 通过中立生命周期钩子把内嵌记忆彻底迁出，`domains/memory/` 与 `domains/taste/` 在 Host 侧**物理归零**，`index.ts` 净减 788 行、`invoke-single-cat.ts` 净减 485 行）；
  - **10 个 IM 与办公连接器**：飞书、飞书会议、钉钉、企微（Bot/Agent）、微信、公众号、Telegram、小艺、桌面 Chrome 伴侣等；
  - **多模态与物理肢体**：`stackchan`（物理机器人肢体契约，刻意排除原始传感器媒体）、视频/音乐/3D 生成，以及一个值得留意的实验性插件 `rsi-lab-portal`（对接外部 RSI Lab 站点与 MCP 工具）。
- **无任意同权脚本**：插件只能声明四类受控资源（`Skill` / `MCP` / `Limb` / 白名单工厂 `Schedule`），凭据走 Host 机密存储 `secrets.get`，写操作需本地回环授权与审计事件。

---

## 3. "硬约束 · 软力量"源码核验：到底哪一层在兜底？

Clowder AI 最核心的品牌叙事是 **"Hard Rails, Soft Power"**（硬约束兜底线，软力量靠文化与技能自协调）。对照 `SECURITY.md`、`AGENTS.md`、`sop-definitions/development.yaml` 与 `packages/api/src/` 源码逐条核验后，真实图景比 README 更细致——它实际上分为**三层强弱不同的执行机制**：

| 宣称的约束 | 实际实现位置 | 真实执行层级 | 核验结论 |
|---|---|---|---|
| **身份不可变** | `SystemPromptBuilder.ts`、`l0-compiler.ts`、`kimi-l0-agent-file.ts`、`agy-native-l0-rules.ts` | **执行前硬注入** | 身份、角色与 L0 规则由宿主平台在启动调用前编译注入，不由 Agent 自我声明；该路径由 `zts212653` 个人独占审批权 |
| **数据存储圣域**（不碰生产 Redis 6399） | `f254-withheld-message-recovery/core.ts`、`f276-approval-history/backfill-settled-index.ts`、`mint-agent-key.ts`、`development.yaml` | **脚本级强护栏 + 环境隔离 + 事后 SOP 谓词** | 关键运维脚本对 6399 端口硬编码拒绝写入，除非显式传入 `--i-understand-runtime-redis` 或特定确认字符串；开发 worktree 走 6398 端口。但若 Agent 获得通用 shell 权限，OS 级仍依赖环境隔离而非完整容器沙盒 |
| **禁止自我审查（No Self-Review）** | `sop-predicate-evaluator.ts`（`handle_check: reviewer_not_author`）、`MAINTAINERS.md` + GitHub `CODEOWNERS` / 分支保护 | **GitHub 仓库硬门禁 + 事后 SOP 谓词** | 平台内 `handle_check` 属于 `harness-eval/sop` 评估谓词；真正不可绕过的硬拦阻落在 GitHub 分支保护上——`MAINTAINERS.md` 明确规定"同一作者账号下的另一只 Agent 评论不能替代非作者维护者 Approve" |
| **开发 SOP 硬规则**（风险评估、愿景覆盖、测试检测力等） | `sop-definitions/development.yaml` | **混合：机械谓词 + 显式 `manual_only`** | 可机械验证的规则（如 `gh pr merge --squash`、改动约定面前先跑 `convention-graph`、`git worktree` 前 `main` 双向同步）有自动谓词；但语义类规则（五轴风险评估、愿景覆盖度、测试防假绿、原始需求摘录）被**诚实地标为 `manual_only`** |

**核验小结**：Clowder AI 并没有把"所有纪律都靠 prompt 喊口号"，也没有吹嘘"全自动沙盒防住一切"。它把确定性边界放进代码、脚本门禁和 GitHub 分支保护，把半结构化规范放进可机检的 SOP 谓词，并把语义判断明确标成 `manual_only` 交给跨模型审查与人工裁决。这是一种相当诚实的工程分层。

---

## 4. 记忆系统与两份罕见的生产尸检

记忆是 Clowder AI 投入最重、架构最复杂、同时也踩坑最深的子系统。

### 4.1 架构设计：八层 + 双 Opportunity Plane

在 `docs/architecture/memory-system-overview.md` 中，Clowder AI 明确反对"把旧聊天自动总结塞进 prompt"的常见 RAG 做法，主张**"摘要是入口，原文是证据"**（anchor-first recall + bounded drill-down），设计了一套八层拓扑：

1. **Evidence Substrate**（原始线程、转录、文档与精确坐标；索引只是可重建导航，不是真相）；
2. **Write Opportunity Plane**（机械观察触发一次写入判断机会，迫使猫显式做出 `propose | defer | abstain`，不让 detector 直接落盘真相）；
3. **Governance + Canonical Truth**（按类型分 lane 治理：durable 决策 F152、Taste 品味 F221、Event 事件 F227、Profile 画像 F231、实体修订 F260、第三方人物 F276、私人种子 F255，均需审批/修订/遗忘权）；
4. **Projection / Derived View**（FTS / 向量 / 图 / 摘要带 source lineage 与 valid-time，永不夺取真相权）；
5. **Pull Recall + Recall Opportunity Plane**（主动搜索 14 层检索管线 + F287 封闭类型目录的主动提示 cue，明确不合并读写两张 plane）；
6. **Context Presentation（F296）**（按冷/热上下文、版本与 compaction epoch 分级呈现指令/状态/指针，避免重复倾倒）；
7. **Outcome + Invalidation**（记录呈现、下钻、应用与纠错失效传播）；
8. **Cat-owned Memory & Action**（猫自己的私人日记、采纳的 seed 与主动行动）。

### 4.2 尸检一：写侧解剖报告——"12 条写路径只有 3 条健康"

2026-07-08，在继续堆新功能前，团队对生产环境记忆写侧做了一次彻底的"解剖尸检"（`docs/architecture/memory-write-side-autopsy-2026-07.md`，纪律为**"库证据 ≻ 猫的自述 ≻ 评委推断"**，每条附可复现 SQLite/git 命令，并经跨模型复核）：

- **总结果触目惊心**：12 条写路径中，仅 **3 条健康**（lessons 落盘、frontmatter 挂边、F200 消费回写），其余 **9 条全部带病**。
- **归纳出记忆写侧"五类病"**：
  1. **触发器缺失**：读侧工具完备，写侧无门或纯靠自觉——Taste lane 上线后 **35 天零新增**（滑向自身 sunset）；`event-memory-tools` 甚至**从未实现写入工具**（只有读与回填，导致猫侧写入次数为 0，此前还误以为是"猫懒得用"）；EntityRegistry 词表"死于出生日"（启动加载一次后运行时零调用）。
  2. **拓扑分裂**：主仓真相源、runtime 生效副本与索引三处分裂且无同步守护，猫改了主仓画像/关系词典，生效副本仍是旧的。
  3. **索引盲区**：`private/` 目录（含日记本与关系词典）被 `docsRoot` 和 `.gitignore` 双重排除，写了检索不到。
  4. **易失写入与真相源倒置**：知识蒸馏（distillation）候选队列放在进程内 `Map` 里（重启即清零）；更致命的是，审批通过的 `distilled:*` 直接写进可重建的 `global_knowledge.sqlite`，下次 `GlobalIndexBuilder` 重建就把不在编译器输入集里的批准物全抹掉了（实测 live 库 193 条全是 `global:*`，`distilled:*` 为 0）。
  5. **失败无观测**：摘要压缩与索引构建存在多处 `catch { continue }` 和 `null` fail-open，失败的 session 在索引里变成"无声幽灵"；读侧 zero-hit 查询也无任何记录。

### 4.3 尸检二：云端记忆 Stance Collapse——"提到过 ≠ 认可"

几乎同一时间（2026-07-08，2026-08-24 修订），团队记录了一起真实事故复盘（`docs/architecture/cloud-memory-stance-collapse-postmortem-2026-07.md`）：云端模型把用户此前**为了批判而引用**的外部概念，以及**为了帮领导写交付稿**而使用的包装词，当成了用户本人的核心理论，并以高权重画像注入后续对话。

报告提炼出两个极具穿透力的诊断概念与 10 种失败模式（FM-01 至 FM-10）：
- **Belief Laundering（信念洗白）**：候选/摘要/推断经过记忆表层转手，丢掉语用语境后获得了"像既有共识"的权威外观；
- **False Familiarity（虚假熟悉感）**：系统表现得非常了解用户，但熟悉的其实是被压缩模型扭曲过的共同历史。

据此定下四条直接影响设计的硬边界：① 记忆条目必须携带 `origin_type / stance / status / scope / source_refs / usage_policy` 最小权力字段；② **负向记忆（`critique_target` / `rejected` / `do_not_generalize`）是一等公民**，用作阻止误用的护栏而非自动注入文本；③ 被纠正时触发 **correction neighborhood quarantine**（把同一语境下的相邻概念一起降权为 `requires_context_check`，防止"删掉 A 就急着把 B 当替代品"的二次误修）；④ 文档别名和摘要默认 `auto_inject: never`，必须回原文下钻。

### 4.4 诚实的现状边界

需要强调的是：即便到了 `memory-system-overview.md` 的 2026-08-15 快照，这套精密设计也远未"全部闭环有效"——Standing Reflex v1、Derived View v1、F296 仍停在"合同冻结、runtime 未完全迁移"阶段；`f256-health-v2` 虽然打通了可观测性（21 条 durable row、56 个 presented hint），但 **`followed=0 / used=0`**，文档明确注明**"仍不支持效用结论"**；且 2026-12 的 `next` 分支刚刚把整个记忆域迁出 Host 做插件化重构。换言之，Clowder AI 记忆系统目前最值钱的产出是**经过生产毒打后的问题定义、失败分类学与合同设计**，而不是已经验证过的记忆增益数字。

---

## 5. Harness 评估与自我进化：从"改自己"到"克制地改自己"

这部分与本仓库追踪的 **RSI（递归自我改进）** 和 **Harness 工程**高度重合。

### 5.1 Eval 控制面（F192）：四层覆盖模型与"Signal 不是 Truth"

`docs/architecture/eval-system-overview.md` 明确区分了五种常被混为一谈的东西：**单元测试、Lint/Gate、可观测性（F153）、指标看板、以及 Eval（F192）**。其核心命题是：

- **E1–E4 四层覆盖模型**：
  - **E1 机械正确性**（gate / regex / predicate，当前最强）；
  - **E2 路由与决策质量**（该传给谁、该不该用某能力）；
  - **E3 任务交付质量**（用户的事办成了吗、返工与强纠偏，最难）；
  - **E4 链路效率**（成本与反事实最优，目前非主战场）。
- **Eval 不是打分器，而是闭环工作流**：`docs/harness-feedback/eval-domains/*.yaml` 注册了约 12 个评估域（`eval:a2a`、`eval:memory`、`eval:sop`、`eval:friction`、`eval:task-outcome`、`eval:capability-wakeup`、`eval:capability-evolution`、`eval:design-gate`、`eval:freshness`、`eval:qc`、`eval:anchor-first`、`eval:trajectory-inspector`）。每个域由专门的 eval cat 在长期 system thread 里读取有界快照，输出结构化的 `VerdictHandoffPacket`（现象、证据坐标、根因假设、owner 行动建议、复验计划），并规定 **owner 不能口头宣称"修了"就关闭问题，必须等下一轮 eval 复验或 operator 显式 accept/suppress**。
- **防虚荣指标纪律**：明确写出"F200 consumed 只说明猫点开了，不说明文档是对的"、"SOP predicate fail 不说明最终产物一定坏"；只有同时具备 **utility claim、明确 consumer、以及 keep/tune/sunset 决策** 的问题，才配进入 Eval Hub。

### 5.2 三套进化机制与显式边界

Clowder AI 把笼统的"AI 自我进化"拆成了三个边界清晰、互不越权的机制：

| 机制 | 时间方向 | 触发条件 | 核心闭环与护栏 |
|---|---|---|---|
| **`code-as-harness`**（技能 + 摩擦传感） | 面向当下/重复摩擦 | 用户纠偏或猫自报 `[爪感差: 工具+现象]` | **证据驱动而非关键词驱动**（先搜历史确认是否真重复）；分流为 Harness 缺陷（代码修）/ 撤掉多余关卡 / 架构限制（立项研究）/ Taste 信号（不写代码修，走审批入品味库）；猫作为"绕路大师"天然倾向忍受摩擦，因此设"双向雨刮器"强制低成本上报、禁止私修别人现场 |
| **`self-evolution`**（技能） | 面向过去（复盘沉淀） | Scope 漂移 / 同类错 ≥2 次 / 高价值知识产出 | 三模式：**Mode A Scope Guard**（防讨论发散偏离 AC）、**Mode B Process Evolution**（5 槽提案 + 最小杠杆排序：`复述 scope → 改 memory → 改单 skill → 改 SOP → 改 SystemPromptBuilder → 改 L0` + 30 天回放验证）、**Mode C Knowledge Evolution**（Episode Card → 蒸馏为 Method Card 或 Skill Draft → Eval Ledger 低温配对 A/B，且 **Judge 不能是创建知识的同一 Agent**）。共享 **L0→L4 五级知识成熟度阶梯**（从单次 Episode 到 ≥12 次使用且最近 10 次 ≥90% 通过并经人批准） |
| **`capability-evolution`（F311）** | 面向未来（定向进化某对象） | 明确业务/能力目标（如"让 PM Agent 更专业"） | 启动受治理的 `Evolution Program`，拆为 `object_map`（对象地图）、`success_contract`（好坏规约）、`measurement_plan`（测量与 GT 来源）、`baseline_diagnosis`（基线与竞争解释）四块版本化准备，与 `eval-design` 往返；**明文边界：不持有也不直接改模型权重** |

### 5.3 一个极其关键的反直觉演化：Harness 退役（Sunset）与克制加栏

早期迭代中，团队倾向于"一出问题就加 hook / lint / guard / skill 规则"。但到 2026 年中后期，仓内明确出现了反思与纠偏：
- 引入 **F234 Harness Sunset**，把"删除过时规则和不再需要的护栏"定为与新增同等重要的新陈代谢动作（因为模型能力变强后，旧护栏会变成新的摩擦税）。
- `code-as-harness/SKILL.md` 在 2026-10-27 修订时明确写进原则：**"确定的程序错误用代码修；多余的前提、关卡直接撤；判断失误拿实际交付检验。不默认再加 hook/lint/guard——加一道关卡也有成本，可能拦住正事。"**
- `docs/public-lessons.md` 的 `LL-020` 也总结了"补丁数量是方向信号——同类补丁 N > 3 时停下来复检方向"。

---

## 6. 横向对比与批判性评估

### 6.1 在 2026 年底多 Agent 编排格局中的位置

> 更完整的 20+ 项目全景对照（涵盖 AgentTeams、Paperclip、OpenAI Symphony、Archon、Gas Town/City、Zeroshot、Multica、Ruflo、Hermes Agent 等六条路线）见 [多 Agent 编排与 System Harness 全景调研](multi-agent-orchestration-landscape.md)。

| 维度 | Clowder AI | Claude Code Agent Teams / Subagents | TAKT（YAML 工作流） | Continuous Claude（循环脚本） | Hypervolve M-RSI |
|---|---|---|---|---|---|
| **核心抽象** | 持久身份的跨模型团队 + 共享线程/A2A 投递内核 | 单厂商内的主/从或同家族团队协作 | 外置 YAML 状态机 + 每任务独立 worktree | 围绕 GitHub PR/CI 的 Bash 迭代循环 | Research Loop + Evolve Loop 双环科研系统 |
| **模型跨度** | 强异构（Claude / Codex / AGY / Kimi / OpenCode 等） | 单一厂商为主 | 支持跨 provider | Claude Code / Codex | 冻结基座模型 + 外部 harness 进化 |
| **评审与门禁** | 跨模型互审 + SOP 谓词 + GitHub 分支保护 | 取决于用户 prompt/hook | YAML 显式评审回路与命令门 | 借用 GitHub CI 与分支保护 | 独立只读容器 + 隐藏测试集 + 晋级门 |
| **记忆与演变** | 复杂多 lane 记忆 + 摩擦传感 + 三套进化技能 | 会话级/项目级文件记忆 | 无状态步骤级隔离 | 单个 `SHARED_TASK_NOTES.md` | 离线 Skills Evolve / 在线改 harness |
| **体量与复杂度** | **极重**（~160 万行 TS + 47 插件包 + Electron） | 轻量内置 | 中轻量 CLI | 极轻（单脚本可读完） | 平台型实验系统 |

### 6.2 优势与真实风险 / 局限

**明确优势**：
1. **真实长期自举带来的问题真实性**：相比大量停留在 demo 层的开源多 Agent 框架，Clowder AI 的核心设计（A2A 排序屏障、进程树所有权回收、上下文压缩续传、记忆写侧尸检、摩擦雨刮器）几乎全部是被真实生产故障逼出来的，工程含金量远高于概念框架。
2. **跨模型异构协作是一等公民**：不是简单"换个 API endpoint"，而是围绕不同模型家族的真实工程特点（Codex App-Server、Claude `--bg`/SDK、AGY Native、Kimi L0 文件）建立了统一编排层与跨家族互审文化。
3. **极高的认识论自律**：仓内文档普遍标注 `as_of` 时间戳、区分 current truth 与 target state、区分 signal 与 truth、公开记录写侧 9/12 故障与 `followed=0/used=0` 的无结论状态——这种工程诚实度在开源 AI 项目中非常少见。

**主要风险与局限**：
1. **AI 自举带来的惊人复杂度与概念膨胀**：9 个月膨胀出 160 万行 TS、331 个 Feature、36 个后端域、60+ 个 Skill 与动辄数万字的架构文档，反映出一个普遍的 AI-native 研发悖论——**当 AI 把"写代码、写 spec、加规则"的边际成本打到接近零时，系统的概念表面积和架构熵会以远超人类消化的速度膨胀**。2026-12 `next` 分支把记忆和 Agent 载体大动干戈拆出 Host，某种程度上正是对前 9 个月过度膨胀的偿债。
2. **精妙合同与运行态实效之间存在明显落差**：从仓内文档自述可见，多套重型子系统（Standing Reflex v1、Derived View v1、F296 Context Presentation、F256 搜索策略效用验证、Mode C 五级知识阶梯）呈现出"**文档契约极其完备，但真实生产效用尚未闭环证明**"的状态。外部读者如果只看 `docs/architecture/` 的总图，很容易把"已冻结的目标合同"误读成"已验证生效的生产能力"。
3. **缺乏标准化外部评测与成本账本**：README 的核心震撼案例（"10 月 22 日一夜 9 猫 49 对话 262 次交接合入 37 PR"）未公开任务难度分布、人工返工率、代码长期留存率以及总 token/算力消耗。在没有对照组（例如同预算下的单前沿模型 + 简单脚本）的情况下，无法量化这套重型多猫编排相对单 Agent 的净 ROI。
4. **对上游 CLI 版本与订阅条款的高耦合维护税**：从 2026-12-12 至 12-16 的最新开放 Issue（#2431、#2433、#2434、#2436、#2438、#2440）可以直观看到，只要上游 CLI（如 AGY 1.5.30/1.5.32、Codex 桌面端、DSH ACP）改一个工具别名、长 MCP 名称行为或会话占用锁，平台就会出现一批跨载体兼容故障。此外，自动化调度个人消费级订阅（Claude Max / ChatGPT Plus 等）始终面临上游厂商 ToS 与限流策略收紧的风险。
5. **生态仍处拆分过渡期，外部复现门槛高**：尽管主仓有 4.27k Stars，但最新发版停留在 10 月底的 `v0.14.1`、`next` 领先 263 commits、`clowder-ai-plugins` 仅 3 Stars、开放 Issue 达 312 个。对外部用户而言，直接复刻其完整"多猫 + 多订阅 + 记忆插件 + Eval 域"运行栈的配置与认知门槛依然很高。

---

## 7. 对本仓库的意义

- **对 [questions/long-horizon-agents.md](../questions/long-horizon-agents.md)**：正好填补该文件第 7 节"记忆与上下文管理：多天任务中的状态保持（待补充）"的空白。Clowder AI 的一手实践说明，长程智能体走出数小时进入数天/数月协作后，**工程瓶颈不在推理链长度，而在三件事：载体进程与会话所有权、记忆写侧静默腐烂（9/12 失效）与语境坍塌（stance collapse）、以及验证/评审与摩擦反馈闭环**。
- **对 [questions/rsi.md](../questions/rsi.md) 与 [deep-dives/hypervolve-rsi.md](hypervolve-rsi.md)**：Clowder AI 是"权重冻结、只进化外部 Harness 与技能文本"（翁荔 2026-07 长文与 Hypervolve M-RSI 的共同前提）在真实超大型软件项目里连续运转 9 个月的**野生对照样本**。两份材料互相印证了两条关键规律：
  1. Hypervolve 在基准上发现"在线改代码容易过拟合、轻量文本规则更能迁移"；Clowder AI 在生产中同样总结出了"最小杠杆排序"（先记忆/单 skill，最后才动 `SystemPromptBuilder` 与 L0），并且被迫演化出 **Harness Sunset（F234）** 来对抗规则与代码层的单向膨胀。
  2. 两者都碰到了同一道天花板——**能证明"跑通了、呈递了、变复杂了"，却很难低成本证明"改完之后净效用真的提升了"**（Hypervolve 缺算力对齐不进化对照组；Clowder AI 的记忆与 eval 线在实测中出现 `followed=0/used=0` 与效用归因缺口）。
- **对 [recsys/rsi-framework/design.md](../recsys/rsi-framework/design.md) 的直接可借鉴点**：
  1. **严分契约守护 / 观测 / 效用 Eval**：不要把实验账本和监控指标当成 eval；只有绑定明确决策（keep / tune / sunset）的指标才进入优化环。
  2. **记忆与经验条目必须带语用元数据**：吸收 `origin_type / stance / status / source_refs` 与负向记忆机制，防止编排层把某次特定数据分布下的失败经验或临时妥协"洗白"成全局真理。
  3. **先证重复再改 Harness + 设退役条款**：照搬 `code-as-harness` 的"先查历史证据确认重复"前置闸门，并给技能文本设定消费计数与退役阈值，避免技能库越积越脏。
  4. **A2A/调度内核单真相源与 fail-closed**：所有异步执行状态（入队、运行中、终态）坚持单一持久化所有者和原子切换点，证据缺失时暴露诊断而非静默兜底。

---

## 8. 待核实

| 项 | 现状 |
|---|---|
| `next` 分支大重构何时晋升为正式 Release（`v0.15.0`?） | 截至 2026-12-17，`next` 领先 `main` 263 commits，已完成 Agent 插件切分（#2347）与内嵌记忆退场（#2372），但尚未合并发版 |
| 记忆系统迁移至 `memory-plugin` 后的真实效用指标 | 2026-08-15 快照仍为 `followed=0 / used=0`；12 月插件化迁出后是否有新的实测消费/效用数据【待核实】 |
| "一夜 9 猫 49 对话 262 交接 37 PR"的成本与返工率 | 仅见 README 演示视频与文字自述〔A（一手陈述）〕，未见公开 token 消耗、总费用、后续 revert/bugfix 占比数据【待核实】 |
| `clowder-ai-plugins` 中 `rsi-lab-portal` 的具体用途与外部对接方 | `plugin.yaml` 指向 `rsi-lab.59-110-94-180.sslip.io`（`0.1.0-alpha.0`），本轮未深查该外部服务源码与定位【待核实】 |
| 与华为云 OfficeClaw 的官方技术共享边界 | 仅见 2026-04 媒体报道〔C〕与仓内零星 `Huawei PPT` 引用，未见双方关于代码/插件契约互通的官方技术说明【待核实】 |
| 第三方独立用户的长期生产复现评价 | 除 `tomrochette.com` 的编排横向对比笔记（2026-12-05，AI 整理〔C〕）与社区 PR/Issue 交互外，尚未找到第三方团队发布的长期量化评测报告【待核实】 |
