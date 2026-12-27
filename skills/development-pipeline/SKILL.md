---
name: development-pipeline
description: 将多步骤开发、重构或修复按依赖分轮实施到指定候选，跟踪运行、处理失败并按检查点验收（pipeline / execution gates）。仅写计划、单点问答或已定位的小修改不必启动。
metadata:
  tags: "engineering-workflow"
  author: "yomihime（如月怜） <evenia@evenia.moe>"
  version: "1.2.0"
  updated_at: "2026-12-26T08:10:14Z"
---

# 开发流水线 / Development Pipeline

主对话推进到已获准的终点。先判断是在**解释已有运行**、**接续工作**还是**创建新运行**。解释状态用下表，已有 run 按身份接续。没有实际执行需求时不创建目录、改事件或启动 Agent。

## 触发示例与运行要求

“分轮实现导入并验收到本地候选”适用。“先只写方案”止于计划。单一 Agent 可按依赖顺序工作，不能声称有独立复审。需要静态观察器时使用 [scripts/pipeline.py](scripts/pipeline.py) 和随附 assets，Python 3.9+ 标准库，页面需 JavaScript。本地文件锁使用 POSIX flock 或 Windows msvcrt，不能推断网络共享的锁语义。工具只记录，不自动执行、测试或发布。

## 先判断下一步

| 当前 run | 可做的事 | 不能做的事 |
| --- | --- | --- |
| draft | 补齐或替换计划，准入验证后 start | 把计划当成已运行 |
| running | 当前轮已就绪且不冲突的任务可并行。任务都结束后依次过检查点 | 越轮、并发写同一范围、把局部通过当整体通过 |
| needs_decision / consulting / blocked | 接收原 running 节点的真实 passed 或 failed，保留 attempt、候选与证据 | 启动任何新工作、跳过 pending、放行下游，或因收到结果解除失败和决策状态 |
| completed | 核对最终候选、证据和报告 | 用完成标记替代验收或扩大授权 |

任一任务或检查点失败立即进入 needs_decision。先收齐已完成结果，协调在途写入。主调度者可请顾问、阻塞或返回当前/更早轮次。blocked 只能通过 return 恢复。确实已停止或交接却仍有 running 记录时才声明 `--quiesced`。return 增加 attempt，重置目标轮及下游节点，保留历史，不回滚代码、不终止进程、不改拓扑。

**计划有变**时先核对 owner、在途操作与证据。只改说明或验收就更新主计划、input-version 和备注，未解决失败继续生效。增删节点或调整轮次需保存停止点、接收真实结果，再为剩余范围建独立 run，引用旧运行和适用证据。旧运行保留真实状态，不强标 completed，新运行不继承 passed，不绕过未解决风险、权限或预算。

## 从需求到验收

1. **基准**。核对用户目标、非目标、允许动作、真实 checkout 与相关 staged/unstaged/untracked 内容。沿用主计划路径、修订和可执行范围。采用项目记忆时主调度者完整恢复 current.md。完整计划本身不授权实施。
2. **切片**。按 `REQ → 里程碑 M → 可独立检查的切片 SL → 任务 JOB` 追溯。先写每项的输入契约、可见结果、直接依赖、唯一写入范围和一条失败断言。优先贯穿入口到结果。依赖层次描述先后关系，执行轮次另按资源安排。串行依赖分轮，同轮共享资源互斥。复杂拆分查 [切片与轮次](references/slicing.md)。
3. **分派**。主调度者负责分派和结果接收，指定每个 JOB 的 owner、产物接收者与验收职责。执行者只在获配任务和写入/动作范围内交付，记忆维护职责只归并已接收事实。主 checkout 分文件写，公共接口先定 owner。可用 task-handoff-v1 和 knowledge-extract-v1 传本切片的目标、完整约束、入口、候选、run/attempt、检查与停止条件，不默认复制全计划。
4. **实现与集成**。核对实际入口再动手。每个切片先用最小用例验证正常和失败行为，基础契约指明谁做集成验收。重大架构、数据或并发变更先核实边界、恢复与兼容。原位引用唯一图源，长期源和证据不随任务清理。方案、实现、自检与独立审查分开。
5. **验收**。按风险选 [验证层次](references/quality.md)。把命令、环境、断言和原始证据绑定到同一个稳定候选。新候选只复用有适用依据的证据。必需项 failed / skipped / unrun 或 Blocker / Important 未闭合时不交付该候选。失败按原因回原范围，缺权限或环境不能靠换模型解决。
6. **交付**。说明达到的终点、实际修订或包、通过项与未验项、保留的证据和下一步。交接写入权和资源后回收实例。包、PR、安装、发布或证据有变化时按 [交付与变化](references/delivery.md) 核对。保留用户改动和私有材料，提交、推送、清理等按实际授权执行。

## 使用观察器时

实际多轮实施默认使用 `.agent-workspace/<work-id>/pipeline/`，新运行用独立工作目录。先确认身份、保留名与权限。无法落盘时在对话记录同样的状态和证据，明确没有观察页。`events.jsonl` 是唯一机器事件源，`.agent-workspace/index.html` 是项目入口。默认静态页面无端口，完成后生成 report.html。首次建运行和修复投影查 [操作说明](references/observer.md)，编写 JSON 或核对事件字段查 [观察器契约](references/observer-contract.md)。只做状态判断时不用加载这两份手册。

从技能目录执行，换成实际解释器及文件、运行路径。前一条只校验完整计划，不建运行。后一条只读现有运行状态，沿用运行锁，不追加事件。

```sh
python scripts/pipeline.py check-plan --file assets/demo-plan.json
python scripts/pipeline.py status RUN_DIR --next
```

`--next` 只给当前轮互不冲突的一批建议 tasks 或下一个 gate，以及 running、failed 和因写入/资源冲突暂缓的 deferred。先核对 run_id、demo、revision、attempt 与权限，变化后重查。建议不预占资源，也不证明外部依赖已满足。需要候选、备注或证据时再查 `status RUN_DIR --json`。

按实际事件简报结构变化、开始、结果、检查点与决策。passed 要有真实 `--candidate` 和 `--evidence` 文件，failed 及可选项 skipped 需说明原因。事件已落盘但页面生成失败时用 view 重建，索引失败用 index，不能重复上报。日志损坏保留现场。页面只展示上报事实，不证明进程存活或真实验收。
