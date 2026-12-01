# 世界模型（World Models）

> 最后更新：2026-12-01 · 当前判断：交互式世界生成已经产品化（Genie、Marble），但"可用于规划和训练机器人的、物理可信的长时程世界模型"仍未被证明；行业缺少独立基准和公开的 sim-to-real 数据。

> ⚠️ 种子内容说明：本文件由首轮调研整理，部分数字来自二手或低质量来源，已标注【待核实】。下一轮汇总应优先回溯一手来源。

## 1. 问题定义
世界模型：能根据当前状态和动作预测环境未来状态的模型，用于（a）生成可交互的模拟世界、（b）让智能体在"想象"中规划、（c）为机器人/自动驾驶生成训练数据。

本文件关注的核心问题：**世界模型能否成为机器人和通用智能体的可靠"模拟器"和"规划器"，以及哪条技术路线会胜出？**

不包括：纯视频生成（除非接受动作输入或用于规划）、传统物理引擎。

## 2. 为什么重要
- 物理世界的数据稀缺，世界模型是突破机器人数据瓶颈的主要候选方案。
- LeCun 等人认为，仅靠语言模型无法得到对物理世界的理解，世界模型是通向更强智能的必要部件。
- 对游戏、仿真、自动驾驶产业有直接冲击（Project Genie 上线时游戏股下跌）。

## 3. 当前最好的证据

| 日期 | 进展 | 来源 | 说明了什么 |
|---|---|---|---|
| 2026-10-27 | Google DeepMind 发布 Genie 4（受信测试者研究预览），一致性约 2 分钟（Genie 3 的两倍）；未公布分辨率、帧率和基准；演示了与 Gemini Robotics 结合为 Apptronik Apollo 人形机器人规划 | [Wikipedia](https://en.wikipedia.org/wiki/Genie_(AI_model))、[ctaio](https://ctaio.dev/en/physical-ai/world-models/google-genie/) | 一致性时长每代约翻倍；开始从"可玩世界"走向"机器人规划" |
| 2026-09 | 【待核实】AMD 同意以约 82 亿美元股票收购 World Labs；World Labs 发布 Atlas 全模态模型 | [ctaio](https://ctaio.dev/en/physical-ai/world-models/google-genie/)（单一来源） | 如属实，说明硬件厂商在争夺世界模型入口 |
| 2026-09 | Runway GWM Worlds 2 研究预览，720p/24fps 带音频 | ctaio | 视频生成公司转向交互式世界 |
| 2026-06 | NVIDIA 发布 Cosmos 3，开放权重；可生成机器人动作数据（关节角、轨迹），而不仅是视频 | [personastack](https://ainews.personastack.ai/posts/world-models-predict-action-physical-ai-2026)、ctaio | 世界模型从"生成场景"转向"预测动作"，直接服务机器人训练 |
| 2026-05-19 | Project Genie 接入 Google 街景 | Wikipedia | 真实世界场景作为起点 |
| 2026-03 | 【待核实】LeCun 的 AMI Labs 完成约 10.3 亿美元种子轮（另有报道为 5 亿欧元目标） | ctaio、[ai2.work](https://ai2.work/technology/world-models-in-2026-why-lecun-fei-fei-li-and-deepmind-bet-billions-on-3d-ai/) | JEPA 路线获得大额独立资金 |
| 2026-03-24 | 【待核实】OpenAI 停止 Sora 产品，团队转向面向机器人的世界模拟 | ctaio | 纯视频生成作为产品的价值受质疑 |
| 2026-02 | Waymo 基于 Genie 3 推出 Waymo World Model，可输出激光雷达数据，用于模拟极端场景 | Wikipedia、ctaio | 世界模型首个大规模工业应用（自动驾驶仿真） |
| 2026-01-29 | Project Genie 面向 Google AI Ultra 订阅用户上线（美国），单次 60 秒 | Wikipedia | 交互式世界生成首次面向消费者 |
| 2025-12 | LeCun 离开 Meta，在巴黎创立 AMI Labs | ctaio、ai2.work | 潜空间预测路线独立化 |
| 2025-11 | World Labs 发布 Marble：可导出的持久 3D 世界；2026-01 开放 World API | personastack | "生成静态 3D 资产"绕开长时程一致性问题 |
| 2025-08 | Genie 3：实时 720p/24fps，约 1 分钟记忆 | Wikipedia | 实时交互世界生成的里程碑 |
| 2025-06 | Meta 开源 V-JEPA 2，在潜空间而非像素空间预测，展示在新环境中做抓取放置规划 | ctaio | JEPA 路线能用于机器人规划的早期证据 |

## 4. 主要路线与分歧
1. **像素生成派**（Google Genie、Runway、OpenAI 早期 Sora）：直接生成可交互的视频帧。优点是通用、可视化；问题是物理"幻觉"、长时程漂移、算力昂贵。
2. **潜空间预测派**（LeCun / AMI Labs、Meta V-JEPA）：在抽象表示中预测，不重建像素。主张这才是规划所需；问题是缺少令人信服的大规模演示和产品。
3. **训练数据引擎**（NVIDIA Cosmos）：把世界模型当作合成数据工厂，服务机器人和自动驾驶。
4. **持久 3D 生成**（World Labs Marble）：生成可导出的 3D 场景，交给传统引擎运行。

核心争论：这几条路线是竞争关系，还是会融合成"语言模型做接口 + 世界模型做骨干"的架构？目前仍是分析师观点，没有定论。

## 5. 关键指标与基准

| 指标 | 当前水平 | 日期 | 来源 |
|---|---|---|---|
| 交互一致性时长（最佳公开系统） | 约 2 分钟（Genie 4） | 2026-10 | ctaio |
| 实时分辨率/帧率 | 720p / 24fps（Genie 3、Runway GWM 2） | 2025-08 / 2026-09 | Wikipedia、ctaio |
| sim-to-real 迁移（在世界模型中训练策略，到真机上的性能损失） | **无主要实验室公开数字** | 2026-11 | ctaio |
| 独立基准 | **尚无公认基准** | 2026-11 | ctaio |

## 6. 主要参与者
Google DeepMind（Genie）、Waymo、NVIDIA（Cosmos）、AMI Labs（LeCun）、Meta FAIR（V-JEPA）、World Labs（李飞飞）、Runway、OpenAI（机器人世界模拟，未公开）、Wayve（GAIA 系列）。

## 7. 未解决的子问题
- [ ] 长时程一致性与物体恒存性：能否从分钟级做到小时级？
- [ ] 物理准确性：如何独立验证"物理正确"？
- [ ] sim-to-real：在世界模型里训练的机器人策略，到真机上掉多少？
- [ ] 评估：会出现类似 ImageNet / SWE-bench 的公认世界模型基准吗？
- [ ] 路线之争：JEPA 能否拿出可与 Genie 对比的演示？
- [ ] 成本：实时世界生成的推理成本能否降到可大规模训练智能体的水平？

## 8. 什么证据会改变我的判断
- **进展快于预期**：主要实验室公布 sim-to-real 数字且损失很小；有机器人策略主要在世界模型中训练后在真实任务上达到可用水平；一致性达到 10 分钟以上。
- **进展慢于预期**：Genie 5 / Cosmos 4 一致性和物理准确性没有明显提升；AMI Labs 在 2027 年底前仍无可比演示；机器人公司公开表示世界模型生成的数据作用有限。

## 9. 相关预测
见 [predictions.md](../predictions.md)：P-WM-01 至 P-WM-04。
