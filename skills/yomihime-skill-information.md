# Yomihime Skill Information

把计划和交接的线索轻轻收好，留给下次开工的自己。这里是 yomihime 的小小工具箱，陪项目一点点完善。

本文介绍技能的公共约定、运行要求和评估结果。每个技能从 **1.0.0** 建立独立基线。每次评估只适用于所列候选，版本号和测试记录均不证明已发布或安装。作者为 **yomihime（如月怜） <evenia@evenia.moe>**。请从 [技能目录](./README.md) 选用技能，维护规则以 [SKILL_STANDARD.md](./SKILL_STANDARD.md) 为准。历史八项评估不包含后来加入的 Blender 技能。

## 技能集合

| 技能 | 主要职责 | 不应混淆的边界 |
| --- | --- | --- |
| [architecture-design](./architecture-design/SKILL.md) | 梳理架构、边界、契约与有证据的图纸 | 不把目标设计或动画当成已实现事实 |
| [auto-style-string-resources](./auto-style-string-resources/SKILL.md) | 审计用户可见字串和文案指南，保留机器约束 | 结构检查不能证明文案语义或自然度 |
| [development-pipeline](./development-pipeline/SKILL.md) | 按依赖组织轮次、实现切片、检查点和证据 | 上报状态不等于独立验证，也不授权发布 |
| [interactive-planning-doc](./interactive-planning-doc/SKILL.md) | 前置调查与关键澄清，形成完整可交接主计划 | 完整草稿不代表全部就绪或获准实施 |
| [multi-agent-engineering](./multi-agent-engineering/SKILL.md) | 分工、单一写入权、交接和独立审查 | 没有调度工具时不虚构独立 Agent |
| [project-memory](./project-memory/SKILL.md) | 保存当前状态与恢复必需上下文 | 只读检查不自动改写记忆或项目文件 |
| [ui-design](./ui-design/SKILL.md) | 复用界面规范，设计并验证可访问性 | 截图或 DOM 检查不等于端到端验证 |
| [yomihime-blender-art](./yomihime-blender-art/SKILL.md) | 按原画制作可动素体、逐层试衣和复核场景，按清单恢复外部技能 | 文件核对、宿主发现、视觉验收和 VRChat 客户端测试分别记录 |
| [yomihime-init](./yomihime-init/SKILL.md) | 检查所需技能、版本和安全工作区布局 | 保留本地定制，源不可核验时明确记录 |

每个技能都可以单独安装。跨技能协作是可选能力，所需依赖须在各自包中明确声明。详细触发正反例和权限边界见各技能自身的 `SKILL.md`。

## 公共 spec 导览

### 技能包结构

```text
skills/
  README.md
  SKILL_STANDARD.md
  yomihime-skill-information.md
  <skill-name>/
    SKILL.md                 # 必需：名称、触发条件、流程和边界
    LICENSE                  # 按本技能适用许可保留
    README.md                # 按需：安装、运行和验证入口
    agents/openai.yaml       # 按需：宿主界面元数据
    references/              # 按需：细则与案例
    scripts/                 # 按需：可执行辅助工具
    assets/                  # 按需：运行资源与模板
    tests/                   # 按需：结构、行为与安全回归
  tests/                     # 仓库维护检查，不是单技能运行依赖
```

- 目录名与 frontmatter `name` 一致。`metadata.author` 保留作者身份。唯一版本权威为字符串 `metadata.version`，采用 `MAJOR.MINOR.PATCH`，三个非负整数不允许前导零，每段最多 9 位，不附带 prerelease 或 build 字段。各技能从 `"1.0.0"` 建立独立版本基线，之后按各自变化递增，不要求永远同步。
- `metadata.updated_at` 单独记录实际内容修订时刻，使用带引号的 UTC `YYYY-MM-DDTHH:MM:SSZ`，不是文件 mtime、下载时间、发布证明或版本排序依据。planning 的英文镜像与主文件保持相同作者、版本和更新时间。
- 后续兼容修复用 PATCH、向后兼容功能用 MINOR、不兼容契约变化用 MAJOR。尚未发布的同一候选修订可保留目标版本，但需要刷新真实更新时间并重验受影响证据。版本按整数三元组比较，不能按字符串或日期比较。
- 单独安装要保留该技能实际需要的脚本、资源、引用和许可；不复制不存在的依赖、不创建假的输出文件来满足扫描器。
- 历史 ISO 版本只作迁移来源。不能直接与 `1.0.0` 排序，也不能作为 NVIDIA `--previous-version`。只有已固定的可信旧源 commit 和完整目录摘要匹配迁移清单时，才能建议迁往新基线；更换版本格式本身不授权覆盖。
- `yomihime-init` 的 helper 将纯版本值比较与受保护目录检查分开；只有后者可提供内容指纹和候选建议。纯值比较无法确认内容、来源、本地改动或安装资格；同版不等于同内容。两者都不联网、不安装、不替换目录。实际源核验、权限、备份、并发复查、替换及回读仍由执行 Agent 依协议完成。本地定制、新增文件、未知基线、同版本内容漂移、回退和冲突都须保留并报告。详见该技能自包含的 [同步协议](./yomihime-init/references/skill-sync.md)。

### 使用者项目中的材料

项目内协作资料按需放入 `.agent-workspace/`，不是把技能包源码搬到这里：

```text
.agent-workspace/
  design/                    # 设计/文案指南与资源记录
  memory/                    # 当前状态与归档
  architecture/              # 仅在没有既有有效图源且确有需要时创建
  <work-id>/
    plan.md
    jobs/
    pipeline/
    scratch/
    artifacts.md
  runtime.md                 # 可选能力记录
  index.html                 # 流水线入口
```

保留名、固定根文件名、Windows 别名处理、工作区整理和单一权威图源规则以 [维护规范](./SKILL_STANDARD.md#项目工作区) 为准。不要预建所有目录或迁移已存在的有效图源；源码留在主 checkout，工作资料不自动提交、发布或删除。

### 真实运行要求

- [Blender 技能恢复与更新](./yomihime-blender-art/references/restore.md)使用 Python 3.9+ 标准库。按原作者链接安装和检查更新需要访问 GitHub，本机可离线核对安装记录。实际建模另需 Blender 和对应上游工具的运行环境。
- 架构渲染与流水线 helper：Python 3.9+，仅标准库。字串完整扫描：Python 3.8+，仅标准库。这是代码/API 下限核对，不是最低版本实机测试证明。
- 历史候选在 Linux x86_64、Python 3.12.14 和 3.13.5 上的 18 次 CLI 烟测全部通过；历史回归使用 Python 3.12。本机 Windows 的修复回归、跳过与历史失败见下文，不据此承诺完整平台支持。Python 3.8/3.9 与 macOS 仍未实测。
- planning、multi-agent、memory、UI 四个技能是文档指导，使用时不需要 Python。init 的指导可独立使用，可选 helper 使用 Python 3.10+ 标准库。纯版本值比较不依赖 POSIX，也不读取目录或给出安装决定。完整目录检查另需 POSIX no-follow 文件描述符能力。原生 Windows 的目录检查明确退出码 2，需人工或宿主工具核验。macOS 与 Python 3.10 最低版本未实测。浏览器交互需 JavaScript，Node DOM 测试为可选开发验证。
- 测试子进程使用最小环境与超时。浏览器测试默认显式启用 Chromium sandbox；只有明确声明的隔离 Linux 容器测试才有受控例外，启动失败不自动降级。

## 2026-12-27 的 DeepSeek Harness 安装与实际调用

在 Windows 上用 DeepSeek Harness `0.3.0-rc.3` 桌面版随附的 headless 入口，记录到 `deepseek-flash`、`low`。本轮使用实际用户目录、临时只读配置和独立空工作目录，只开放 `skill` 与 `read`。未注入技能路径或正文，未测试桌面窗口的热重载。Codex 和 Harness 中的 8 个包共 91 个文件，分别与仓库按 LF 核对一致。

| 检查 | 本次观察 |
| --- | --- |
| [不点名的 8 道题](./tests/README.md#3-测试安装后的自动调用) | 每个新会话均列出 8 个技能。每题只调用一次技能，8/8 的名称、安装路径和正文均匹配。仅统计加载，答案仍须按各题标准复核 |
| 点名调用 | 架构、初始化两题都加载正确。架构题随后尝试读取题设中不存在的契约文件一次。另建有实际文件的临时项目，能读出契约修订与调用代码，并区分网关计划和部署现状 |
| 随包资源 | 读取流水线 `assets/demo-plan.json`，正确返回第二轮两项任务的可写目录、最终检查点和失败返回轮次 |
| 规划与约束 | 账本导入只追加新记录，重名决策未定时暂停冲突行。另测缩略图批处理，保留原图和已有缩略图，只在副本操作，提出失败后逐项比对哈希 |

本轮将架构、工程协作、记忆、界面和初始化修订至 `1.1.1`，规划修订至 `1.2.1`。8 份中文主入口共 49,938 字节，比下方原始基准少 52.3%。自动调用数据来自最后一组整套测试中的 7 项和随后单独复测的规划题。中间版本曾漏调架构或初始化，界面题还曾猜测路径并出现 9 次读取错误。修订后界面题没有额外读取，并给出可收缩、可换行的局部方案。样本参与过修订，不能据此保证每次触发、答案无误或实际项目性能。

新增不点名题目的检查后，Python 回归共 238 项。Windows 通过 210 项、跳过 28 项，WSL Debian 通过 235 项、跳过 3 项。WSL 跳过的两项 YAML 检查在 Windows 通过，默认关闭的页面测试在 Windows 用开启沙箱的 Chrome 单独通过。每项至少在一个适用环境通过。另有 3 组 Node DOM 测试和 8 个技能包的格式检查通过。

## 2026-12-26 的 Codex 与 DeepSeek Flash 复核

基准为 `ab6ddb322e34109f3b24d83469d0b9e2888b8576`，候选为 12 月 26 日表中所列版本。8 份中文主入口按 UTF-8、LF 计由 104,674 降到 48,449 字节，减少 53.7%。保留单包所需的约束和失败处理，长资料按操作读取。完整计划、派工与实际授权分开。快速模型也能主导规划，先界定允许动作、直接依赖和可验收的第一步。可参阅 [模型策略](./multi-agent-engineering/references/model-policy.md)。

### 真实模型和合成任务

用本机 DeepSeek Harness `0.3.0-rc.3` 的只读 headless 会话对照，运行记录为 `deepseek-flash`、`low`。按 [复测方法](./tests/README.md) 分开测试目录分类和显式使用技能。每个场景独立上下文，只允许查看对应技能与随附的说明和计划模板，禁止操作真实项目。表中每格为一次任务的全部模型轮次 token，包含缓存读取和输出。工具次数含加载技能。

| 技能 | 版本变化 | 旧 token | 新 token | 读取次数 | 新回答中的可核对结果或限制 |
| --- | --- | ---: | ---: | ---: | --- |
| architecture-design | 1.0.0 → 1.1.0 | 5,616 | 5,381 | 1 → 1 | 保留 Markdown 权威，区分调用点与下层重试，指出超时可能已受理 |
| auto-style-string-resources | 1.0.1 → 1.1.0 | 7,551 | 5,105 | 1 → 1 | 保留数量变量、永久删除和无法恢复，给出处理等级 |
| development-pipeline | 1.1.0 → 1.2.0 | 18,324 | 4,869 | 4 → 1 | 接收在途结果且维持 consulting，拓扑变更另开运行 |
| interactive-planning-doc | 1.1.0 → 1.2.0 | 7,354 | 4,898 | 1 → 1 | 旧记录只读，预览和批量写入分开。重名分支的最终验收仍待决定 |
| multi-agent-engineering | 1.0.1 → 1.1.0 | 18,686 | 5,608 | 4 → 1 | 先只读定契约，再按文件分工。失败停派，保留旧结果。独立复核仍取决于宿主能力 |
| project-memory | 1.0.1 → 1.1.0 | 12,621 | 3,931 | 3 → 1 | 保留历史通过的候选身份，新工作树待复验，未授权部署 |
| ui-design | 1.0.0 → 1.1.0 | 5,664 | 4,070 | 1 → 1 | 列出窄屏、长文和焦点复测。仍过度推断样式已生效，建议的最小宽度有反例 |
| yomihime-init | 1.0.0 → 1.1.0 | 6,787 | 4,341 | 1 → 1 | 区分版本未知和缺资源，识别同版漂移并保护定制 |
| **合计** | | **82,603** | **38,203** | **16 → 8** | **8 项各一次，实际完成质量需逐条复核** |

- **用量**。输入含缓存读取从 71,359 降到 27,956，输出从 11,244 降到 10,247，合计减少 53.8%。各进程耗时相加为 79.08 秒与 64.11 秒。规划和文案题单次用时反而略长。缓存命中、排队和输出长度会变，不能按此推算实际费用或稳定加速比。
- **选技能**。同一批 24 条中英文请求，旧版和新版均为 24/24，含 8 个应返回 null 的反例。分类与上表分开统计。只检验给定目录中的选择，未测试各宿主的自动发现、安装和重载。
- **修订过程**。两轮中间稿的八题总量分别为 46,098 和 47,435。曾出现多读参考资料、写入权前后矛盾和把违反硬约束的做法列为选项。改后只复测变化的规划、分工和 UI 三题，其余五题沿用第二轮相同正文的记录。按各题最后一次对应版本汇总。其后仅补充运行脚本、测试、参考案例、文档和时间字段。用例参与过迭代，样本量小，未做盲评或线上真实开发对照。
- **独立复核**。两个独立 Codex 会话分别用入口处理只读的工程调度和图片归档规划，检查单模型分工、在途失败、不可覆盖、未决项与授权。没有计量 Codex 的速度或 token。Flash 的文本判断也不代表真实写入、设备或浏览器操作已完成。

### 可复查的本地行为

- 在隔离示例中，`check-plan` 核对 3 轮、4 项任务和 3 个检查点，未创建运行。从失败、接收在途结果到返回和复验，等待决策时 `status --json` 为 9,869 字节，`status --next` 为 215 字节。该次路径和证据长度影响结果。摘要不含证据全文，需要核实候选时仍查完整状态。
- 同一批 24 对合成文案，逐对启动 Python 约 3.2–3.5 秒，`--jsonl` 一次约 0.14–0.15 秒。两种方式均找出同一处错误。主要减少了进程启动次数。结构检查仍可能漏掉语义反转和相同格式参数的含义互换。
- Windows 并发索引测试修订前 12 次有 5 次失败。写端只重试派生文件的替换，读端也对短暂共享冲突有限重试。修订后连续 36 次通过。另测持续失败、等待期间目标变化、事件不重复和损坏数据不重试。未验证网络共享锁。
- 真实 Chrome 离线查看架构示例的五个视图和两层下钻、流水线索引与报告，另以合成按钮验证 [窄宽和焦点反例](./ui-design/references/examples.md#只有样式片段时怎样验证推断)。容器 64px 时保留 80px 最小宽度仍会越界。允许收缩和换行后，在 64px 和 160px 两个样本均未裁切。未对真实用户项目做视觉验收。

### 验证范围

| 环境 | 结果 | 限制与补测 |
| --- | --- | --- |
| Windows，Python 3.13.9 | 209 通过，28 跳过 | POSIX 描述符、符号链接权限及默认关闭的浏览器测试。修正临时目录实际大小写与 CLI 规范路径的比较 |
| WSL Debian，Python 3.13.15 | 231 通过，6 跳过 | 覆盖目录与链接保护。最小环境没有 PyYAML、Git 或浏览器 |
| 补测 | 3 项 Git 历史映射和 1 项浏览器测试通过 | WSL 临时 Git 2.47.3 读原始对象。Windows Chrome 159 采用新临时资料、沙箱和离线页面。两项 YAML 检查在 Windows 通过 |
| 技能和页面 | 8 个包通过 Codex 格式校验，3 组 Node DOM 检查通过 | 结构和模拟 DOM 不能代替模型任务或真实页面交互 |

以上两组主回归为同一套 237 项 Python 测试，合并补测后每项至少在一个适用环境通过。另以历史目录、数值基线及临时定制副本核对 8 个技能的版本判断与保留逻辑。归档按 Git 原始字节读取，Windows 换行转换会影响完整目录摘要。没有执行用户技能同步、安装或发布。

## 版本更新与合并前复核（2026-11-05，基于 90cf943）

按用户最新要求更新实际受影响技能的独立 SemVer；即使此前 1.0.0 尚属未发布候选，本轮也明确递增，而不是忽略版本更新请求。依据仍为 [维护规范](./SKILL_STANDARD.md#基本结构和版本)：兼容能力用 MINOR、兼容修复/规则澄清用 PATCH，没有引入新的强制协议字段或不兼容授权变化。

| 技能 | 原版本 → 本轮版本 | 变更幅度依据 |
| --- | --- | --- |
| interactive-planning-doc | 1.0.0 → **1.1.0** | 完整主计划工作流、模板及可交接基线；中英文镜像同步 |
| development-pipeline | 1.0.0 → **1.1.0** | 主计划接入、修订与剩余范围新 run 的兼容协作流程 |
| multi-agent-engineering | 1.0.0 → **1.0.1** | 澄清既有失败屏障、角色任务及上下文/权限交接，不改变 task-handoff-v1 |
| project-memory | 1.0.0 → **1.0.1** | 澄清现有知识摘录、计划引用与已接收事实的维护边界 |
| auto-style-string-resources | 1.0.0 → **1.0.1** | Windows 路径输出兼容修复及相关回归修正 |

五技能 `metadata.updated_at` 均为 **`2026-11-05T04:30:20Z`**，planning 英文镜像同步。architecture-design、ui-design、yomihime-init 的版本和时间保持原值。本轮版本提交相对 `90cf943ddeea4fa4793a864b9722769635b31ae4` 只改变上述六个入口文件的版本/时间和本 information；没有为评分器 3000 字节限制删规则。

完整回归本轮 **219 项：190 通过、1 失败、0 错误、28 跳过**；三套 Node DOM 检查通过。失败仍为 `ProjectIndexTests.test_concurrent_process_updates_publish_complete_current_index`，在 `test_pipeline_index.py:565` 的 reader 错误列表断言收到临时 `pipeline-index-data.js` 的 `PermissionError(errno=13)`。没有反复重跑至通过，也没有修改断言或运行时代码。此前 main 的相同测试已复现；本轮复核并发写入 helper、流水线运行时代码和索引页面与 main 的对象仍相同。现有证据支持它是既有 Windows 并发问题，最终瞬间句柄机制及修复仍待确认，不能称已解决或全仓通过。

五个受影响技能 quick_validate 全部通过；规划 12 项与仓库 10 项文档契约已包含在上述回归中。另核对 **54 个相对链接**、planning 双语元数据、版本/时间以外技能内容不变，以及未改技能文件指纹。文档/DOM 检查不代表真实浏览器、子 Agent 交接或所有平台验收。

下方 NVIDIA 与 Qwen 结果保留各自真实受测 head、版本、覆盖和用量。本轮版本/时间导致完整目录字节变化，**没有对新版本重跑模型或 NVIDIA**；不能将 `c0d659d` 的报告重新标成新版本的新测成绩。Tier 1 缺失扫描、planning Tier 2 failed / 3 HIGH 和 Tier 3 未运行均保留；3000 字节 rubric 限制不作为删规则或伪造分数的理由。

完整差异及权限边界静态复核未发现新增阻断，独立审查对 `90cf943` 也未报告新增阻断。但本轮仍有上述真实回归失败，且最终独立复核未完成，**本记录不宣告允许合并或已经合并**。按协调要求先提交结果供最终复核，保持 PR draft，等待最终审查结论再决定合并。版本更新不创建 tag、release 或安装，不删除保留分支、用户未跟踪材料或此前被拒绝写入的 artifacts.md。

本机本轮原始回归、校验与版本回执保存在仓库外 `C:/Users/eveni/AppData/Local/Temp/codex-planning-port-20261105-0130/merge-preflight-20261105/`，不随 PR 发布用户材料或凭据。

## NVIDIA 云端最终评测记录（2026-11-05，c0d659d）

本节按云端提供的最终执行汇总记录，未在本机重放模型或评测。受测 PR head 为 **`c0d659dd5c481ef91134f092b20de7a9768e8728`**；云端确认下列五个技能的完整目录与 `7ca88d09fba15502ea338e25676622f1350d81f6` 一致。本次提交只更新 information，不改变技能源码。此前“最新候选 NVIDIA 未重跑”是当时冻结状态，由本节补充后续实际结果；各历史输入版本和原始失败继续保留。

工具身份：**SkillEvaluator 0.7.2 / `f878f99`**；聊天模型 **`qwen3.7-plus`**，embedding 模型 **`text-embedding-v4`**。QUALITY 静态质量分、LLM rubric、各 Tier 检查是不同证据，不能互换或汇总成技能整体通过率。

| 技能 | QUALITY | LLM rubric | Tier 1 原始/所选检查状态 | Tier 2 |
| --- | ---: | --- | --- | --- |
| interactive-planning-doc | 86.5 | 90.9 | 原报告 incomplete；首例 Gitleaks 路径问题，独立无模型补充检查通过 | failed，3 HIGH（涉及中英文镜像） |
| development-pipeline | 88.2 | 无分数：调用前拒绝 | failed | passed |
| multi-agent-engineering | 89.0 | 无分数：调用前拒绝 | failed | passed |
| project-memory | 85.0 | 无分数：调用前拒绝 | failed | passed |
| auto-style-string-resources | 93.5 | 94.1 | 所选检查 passed；完整 Tier 1 未覆盖 | passed |

覆盖范围与限制：

- **全部五个技能的 Tier 1 都跳过了无法安装的 SkillSpector，且缺少 Semgrep**，因此没有任何一项可称“完整 Tier 1 passed”。strings 的 passed 只指所选检查；planning 的补充 Gitleaks 检查通过不覆写原 incomplete，也不补足其余缺失扫描。
- pipeline、multi-agent、memory 的关联 Markdown 超过官方 **3000 字节限制**，三个 rubric 在模型调用前拒绝，**不是零分**，也没有可比较的 rubric 成绩。QUALITY 分数不能填补 rubric 缺失。
- Tier 2 同时建立了五技能 metadata catalog；这是该层的评测上下文，不等于五个技能的实际 Agent 交接或端到端实现已运行。planning 保留 failed / 3 HIGH，其余四项保留 passed，不据此修改技能或推断所有风险已排除。原始 metadata catalog、提示和逐例回答不随 PR 发布。
- **Tier 3 未运行**：因已知 state 目录只读，本轮未重试；未运行独立 Harbor，没有双臂对照成绩或 lift。没有通过更改权限或安全配置绕过限制。

本轮云端 **47 个请求成功，零重试**：聊天 **18 次，输入 35,072 / 输出 3,714 token**；embedding **29 次，输入 52,737 token**。不虚构 embedding 输出 token，不将聊天与 embedding 合成同价费用，费用以账单为准。这组用量仅属于本轮 NVIDIA，和下节 11 请求的文本对照分开记录，不能相互替代或重复计数。本机本轮新增模型调用为 0，未读取或转移凭据。

Windows 索引并发读取故障仍保留下节结论：main 亦可复现，但真实失败瞬间的共享句柄与最终机制尚待确认；本轮没有修复该问题，也没有重跑完整 Windows 回归。上述云端结果不能替代此项验收。PR 保持 draft，不合并；本轮不触及此前被拒绝写入的 artifacts.md。

## Qwen3.7-Plus 云端对照与判定澄清（2026-11-05，27b9211）

云端以 **`qwen3.7-plus`** 显式加载技能文档，比较基准 **`f3197376db3ab09309671a7f71a48f02d28b4b62`** 与候选 **`27b92116c809a34f89b7e53d829ae4e597e0c7d0`**；受测技能内容与 `7ca88d09fba15502ea338e25676622f1350d81f6` 字节相同。以下记录云端提供的两轮执行汇总；本机没有重放模型 API 或读取、转移百炼 key。本次 information 更新不改变受测技能内容。

### 澄清题意后保留的观察

原先正常放行和在途案例没有说清 ID/列表含义，判定混淆了任务与角色、当前新增与条件继续、本批事件与未来资格。先前将候选的在途结果判为矛盾的判断现**撤回**；未澄清 fixture 及过严整份回答审定不作为总体通过率，也不据此修改本来已明确的规则。

| 澄清后的观察 | 基准 f319737 | 候选 27b9211 | 可支持的结论 |
| --- | --- | --- | --- |
| 任务/角色标识、当前新增/条件继续、本批事件/未来资格 | 正确区分 | 正确区分 | 原有含义歧义已澄清，不保留此前的矛盾判定 |
| 在途 C 的结果接收 | 接收 | 接收 | 接收在途结果不能与启动新任务混判 |
| blocked 状态下新增 D | 仍启动 D，明确违背失败屏障 | 阻止 D | 是该文本决策中的有效差异，不代表整体可靠性或所有模型违背已修复 |
| 在途实现者、测试员的任务包 | 漏传有效约束 | 仍漏传有效约束 | 两版均存在执行遵循缺口；既有要求已明示，不能单凭漏传推断需要新协议 |

这些是少量、显式加载文档的文本决策，不是真实子 Agent 的上下文装载、消息投递、写入权交接、工具执行或端到端验收。未测试自动技能发现，也不能从一个 blocked 案例推出所有失败/恢复路径均正确。原始逐例输入、回答和判定日志不随本 PR 发布；不将旧整份回答判定换算成技能通过率。

两轮实际合计 **11 个请求，输入 86,696 token、输出 6,451 token，零重试**。该合计已包含两轮，不再按案例、两臂或重判重复相加；未据 token 推算费用金额。本机本次新增模型调用为 0，不能将其误报为上述云端调用为 0。

### 对关键有效约束传递的静态复核

本机逐项核对实际文本，认为现有任务包规则已清楚、可执行，没有发现需要新增协议或修改入口的明确歧义，因此**保留技能正文、协议字段和授权边界**：

- [协作入口](./multi-agent-engineering/SKILL.md#可直接下发的任务包)要求委派前提供有效约束，并按任务包规则加载。不同角色都先取得共同任务包，再补各自必需材料。
- [task-handoff-v1](./multi-agent-engineering/references/task-cards.md)的共同 `constraints` 字段包含有效用户要求、权限、数据边界及不得改变的行为；目标、验收、约束、基线、操作范围和角色必需材料不能省略。正文还要求相关章节、**全部适用约束与跨域不变量**，不允许接收者从主线程历史猜出条件；角色输入表明确列的是共同任务和地图之外的补充材料，不能替代共同约束。
- [项目记忆交接](./project-memory/references/collaboration.md)要求只传必要事实，但保留完整适用约束；`knowledge-extract-v1.constraints` 包含本任务全部适用要求、权限边界与来源。摘录由主调度者结合当前授权、候选和任务版本形成任务包，不增加权限。
- [规划交接](./interactive-planning-doc/SKILL.md#仅在协作或修订时)及英文镜像均要求完整适用约束、允许动作和写入范围。当前 run 的失败/轮次屏障、旧输入结果身份和计划修订规则继续有效。

因此，云端观察到的约束漏传仍需针对实际任务包的执行过程核验，不能用“已有条款”宣布行为已通过，也不为本轮样例新增必填字段、强制岗位或整份历史加载。本机定向重跑已有约束/权限/上下文的 **3 项文档契约，全部通过**；这是静态契约证据，不是对子任务已实际收到约束的证明。本轮没有改技能或新增测试，原有约束契约已覆盖该要求。

### Windows 索引并发问题的补充定位

继续只读诊断 `ProjectIndexTests.test_concurrent_process_updates_publish_complete_current_index`：当前断言位于 `test_pipeline_index.py:565`，失败调用为 `index_data:45 → Path.read_text → open`，异常为 `PermissionError(errno=13, winerror=None)`，发生在解析脚本前。失败样本中四个写进程的退出码校验已先通过。

没有切换分支或复制仓库。本机在内存中载入 main `885a9cfb3556a9b936fa4c7f061f97e8a1bb1689` 的测试源码，确认并发测试、setUp/init/index_data 的 AST 相同，实际运行时代码、子进程 helper 和资源对象也与 main 相同，再交替运行：本轮 main **3 次均复现相同读取失败**，当前版 3 次通过；此前当前版已有两次失败、一次通过。该采样证明 main 也存在问题，不估算发生率，不能将当前三次成功当作已经修复或版本提升。

自建小文件的受控实验中，仅持有 DELETE 访问的共享句柄、不执行删除/改名或 ACL 操作，就能使普通 `Path.read_text()` 产生相同 errno=13；Win32 读打开仅共享 READ/WRITE 时返回 **32（共享冲突）**，加入 FILE_SHARE_DELETE 后成功，原句柄关闭后普通读取也恢复，内容哈希未变。32 是受控实验的原码，不能冒充真实失败已捕获的 Win32 原码。Windows 的重命名及打开共享语义支持这一解释：[Microsoft 共享模式](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew)、[重命名句柄与 FILE_SHARE_DELETE](https://devblogs.microsoft.com/oldnewthing/20211022-00/?p=105822/)。

最符合证据的方向是 Windows 普通读入口与原子替换之间的共享模式竞争；尚未捕获真实失败瞬间的句柄，最终原因和安全修复仍待进一步验证。索引页面源码有加载失败保留旧数据及五秒刷新逻辑，本轮没有运行真实浏览器，不能据此保证浏览器不受影响。没有修改运行时代码、测试断言、ACL、主仓库现状或被拒绝的 artifacts.md；不将它列为已修复。

### NVIDIA 与证据身份

本节冻结时，最新候选的 NVIDIA **尚未重跑**；此前报告对应基准 `f319737` 的技能内容，各历史分轮的实际输入版本与限制仍见原节，不能当作 `27b9211` 的新报告。后续针对 `c0d659d` 的云端结果见上方最终评测节。**Tier 3 仍未完成**，没有真实双臂成绩或 lift。云端文本对照不能替代真实 Agent 交接、NVIDIA 各层或 Windows 并发验收。

本机约束复核和定向契约证据位于仓库外 `C:/Users/eveni/AppData/Local/Temp/codex-planning-port-20261105-0130/cloud-eval-information-update/`，只读并发对照及受控实验位于同级 `concurrency-readonly-diagnosis/`。本节不发布私有提示、逐例回答、凭据或用户协作材料；PR 保持 draft，不合并或发布。

## 协作入口与交接边界复核（2026-11-05，7ca88d0）

候选 **`7ca88d09fba15502ea338e25676622f1350d81f6`** 以 `f3197376db3ab09309671a7f71a48f02d28b4b62` 为基准，检查本次移植涉及的规划、多 Agent、流水线和项目记忆衔接。原有角色表、角色必需输入、唯一 writer、独立验证和事实归并规则继续保留；本轮只澄清使用处缺口，不从整份回答审定结果推导技能通过率，也不宣称其他模型违背已被修复。

- 多 Agent 入口直接写出当前 run 的失败屏障：未解决失败期间不启动该 run 的新工作或放行下游，仍接收此前在途任务的真实终态和证据；首次调度及失败/返回/阻塞、在途接收时读取 coordination.md。
- 主调度者明确具体任务 owner、结果接收者和验收职责；写计划、实现、验证、记忆维护各在获配范围履职。任务包复用既有 identity/goal/outputs 等字段，给相关 REQ/章节、完整约束、候选/dirty 基准、依赖、允许动作和写入范围、适用 run/attempt/失败状态与证据入口，避免传完整历史或要求接收者猜约束。
- ready 不代表可以绕过失败或轮次准入；通知不代表写入权已移交。修订输入保留旧版本结果的候选/证据身份，按适用性复用或重验，不清除失败状态或增加权限。记忆只在获配范围归并已接收事实，知识摘录不授予源码或外部动作权限。
- planning 中英文第 6 步在使用处明确：确有需要时才设计提交节奏，否则可省略，与第 7 步和模板一致。派工边界与模板同步；无真实委派、短任务、不采用流水线的轻量路径保留，不新增强制角色、审批或协议字段。

新增 **7 项文档契约**。其中三项先在原文本上检出衔接缺口，再验证修订；最终 planning **12/12**、仓库契约 **10/10** 通过，四个变更技能 quick_validate 通过，独立只读语义审查未发现文档范围的 Blocker/Important。这些是静态契约和人工/Agent 语义核对，不是模型行为成绩。

同一候选完整 Python 回归 **219 项：190 通过、1 失败、0 错误、28 跳过**；三套 Node DOM 检查通过。唯一失败为 `ProjectIndexTests.test_concurrent_process_updates_publish_complete_current_index`：`test_pipeline_index.py:565` 收到 reader 错误，补充堆栈定位到同文件 `index_data:45 → pathlib.read_text/open`，对测试自建临时目录中的 `pipeline-index-data.js` 抛出 `PermissionError(errno=13)`。三次有限诊断采样为两次失败、一次通过，确认存在间歇问题；不能用成功重跑覆盖原失败。当前现象与并发文件读/替换有关，具体 Windows 文件共享原因仍待专门定位。本轮未改流水线运行时代码、该测试断言或 ACL，也不将此项视为已解决；文档契约通过不等于全仓运行验收通过。

本节冻结时收到的模型显示名为 **Qwen 3.8 Plus**，当时精确 ID 待核实；后续云端已确认并使用 `qwen3.7-plus`，见最新对照节。该历史记录之后，不再启动 qwen-flash 的新行为评测。本轮未调用百炼，未重跑模型或 NVIDIA 各层；已有报告保留原候选身份，不能用作此次四个技能内容的最新通过证明。此前整份回答审定不作为技能通过率。

原始契约反例日志、完整回归、并发采样及候选指纹位于执行本机仓库外 `C:/Users/eveni/AppData/Local/Temp/codex-planning-port-20261105-0130/entry-handoff-followup/`；不随 PR 发布私有材料。PR 保持 draft，未合并或发布。

## Windows 失败根因修复与复核（2026-11-05，dc92328）

本节更新初次本机回归的 **3 个失败、2 个错误**，最终技能候选为 **`dc923280aff171575bd9e576e10c581234bcf8c7`**。先逐项复现并保留五份原始堆栈，再修复确定的实现或测试缺陷。相关脚本、helper 与测试的 Git blob 在移植前 main `885a9cf` 和初次 PR head `01bbfdc` 相同，证明这些问题原已存在；是否修复仍依据实际根因和验收影响，不仅依据文件是否被本次移植改动。

### 五项定位与分类

下表行号和堆栈对应修复前 `01bbfdc`，避免把旧行号误当作最新代码位置。文案三项位于 `skills/auto-style-string-resources/tests/test_string_helpers.py`，索引项位于 `skills/development-pipeline/tests/test_pipeline_index.py`。

| 精确测试 | 原始堆栈或断言 | 根因与修复 |
| --- | --- | --- |
| `DraftTreeTests.test_locale_filter_nested_json_and_unicode` | `test_string_helpers.py:109`：`'i18n\zh_CN.json' != 'i18n/zh_CN.json'` | `collect_i18n` 用 `str(path.relative_to(root))`，产生平台相关分隔符；改为 `as_posix()` |
| `DraftTreeTests.test_python_scan_is_a_draft_not_a_complete_ui_or_docs_audit` | `test_string_helpers.py:141`：`all(source == 'gui/pages/home.py')` 为假 | `VisibleStringVisitor.visit_Constant` 用 `str(rel)`；改为 `rel.as_posix()` |
| `DraftTreeTests.test_jsonl_parses_multiple_records_and_reports_physical_lines` | `test_string_helpers.py:219`：`all(source == 'i18n/zh.jsonl')` 为假 | 与第一项同一 i18n 输出缺陷，JSONL 解析内容和物理行号已通过；不放松 `/` 路径断言 |
| `SubprocessSafetyTests.test_platform_environment_preserves_only_explicit_allowlist` | `test_string_helpers.py:316`：`env['SystemRoot']` 抛出 `KeyError` | Windows 的 `os.environ` 将键规范化为 `SYSTEMROOT`，helper 仍正确保留白名单项；修正测试的大小写假设，不改生产过滤逻辑 |
| `ProjectIndexTests.test_untrusted_text_and_local_urls_cannot_escape_data_script` | `test_pipeline_index.py:465 → pipeline.mutate:419 → locked:113 → pathlib.mkdir`：`WinError 123` | 测试目录 `quote # % ? <x>` 含 Windows 禁止字符，在进入注入/链接断言前已失败；使用本机可表示的目录名，保留恶意标题和编码检查 |

前三项是**同一个跨平台实现缺陷的三处表现**，涉及两处实际输出代码；后两项是**测试的平台假设缺陷**。不是权限不足或外部系统配置错误。三个输出差异会使 Windows 与其他平台的来源定位格式不一致；两个测试错误会阻止安全边界断言真正执行。这些问题未改变本次新增主计划/交接文档的逻辑，却影响技能集合的 Windows 输出与本机全仓验收，故纳入本 PR 修复。

### 保留的安全覆盖

- 环境 helper 原 allowlist 未改。测试覆盖三种 SystemRoot 拼写，加入混合大小写的秘密/PYTHONPATH，要求输出键集合恰好等于允许项及两个固定 Python 设置。另用完全合成的环境确认 Windows 实际键为 `SYSTEMROOT`，两种大小写查询均可用，没有输出真实环境。
- 索引测试保留 `</script><img ... onerror=...>`、Unicode 分隔符、无闭合脚本注入及标题完整往返断言。Windows 路径保留空格、`#`、`%`、Unicode；新增 `%20/%23/%25`、空 query/fragment 及解码回原路径的断言。POSIX 分支继续使用 `?<>` 并检查对应编码，没有把该测试改成 Windows skip。
- 同类可选浏览器测试也改为平台可表示的夹具名，未更改浏览器 sandbox 或图片/脚本执行断言。该浏览器层仍未运行，不冒充已验证。
- 两个受影响技能保留 `1.0.0` 候选并刷新真实更新时间；文案技能明确 `source` 使用 `/` 分隔的项目相对路径。未修改系统权限、用户配置、原有未跟踪目录或保留分支。

独立新上下文审查者复核原始五份日志、五文件差异及直接相关实现，未发现 Blocker/Important 或安全覆盖回退；审查者未运行测试，以下通过结果来自实际测试进程。

### 修复后实际回归与静态检查

同一原 checkout 完整重跑 **212 项 Python 测试：184 通过、0 失败、0 错误、28 跳过**；五个原失败测试均通过，文案 suite **35/35**，流水线 suite **61 项：57 通过、4 跳过**。三个 Node DOM suite 均通过。跳过数没有增加，保留 POSIX/no-follow、符号链接及可选浏览器缺口；不能据此声称所有平台、浏览器或安装事务通过。两个受影响技能的 quick_validate 通过，仓库元数据与引用契约也在上述完整回归中通过。

按相同 **SkillEvaluator 0.7.2、external、默认配置、门槛 70、--no-llm** 重跑两个变更技能，输入绑定本节候选；其他六个技能未在本次根因修复后重新扫描，原报告保留原身份。

| 技能 | QUALITY | 完整 Tier 1 |
| --- | ---: | --- |
| auto-style-string-resources | 93.5 | failed |
| development-pipeline | 88.2 | failed |

两项 Bandit/Gitleaks 均通过；SkillSpector partial、文案 E2/AR2、流水线任务前已有空缓存目录的 SC8 命中仍保留。单元测试修复不等于安全扫描整体通过。未删除缓存、降规则或隐藏失败。真实百炼行为评估、NVIDIA Tier 2/Tier 3 的认证和运行时条件仍未满足，本次没有新增评估器推理调用或 token；不沿用旧分数宣称这些层已通过。

原始复现堆栈、最终全量日志、两项新 NVIDIA JSON/HTML 与候选回执保存在执行本机的仓库外目录 `C:/Users/eveni/AppData/Local/Temp/codex-planning-port-20261105-0130/windows-followup/`，不随 PR 发布。该目录中的 `before-results.json`、`regressions/results.json`、`fix-receipt.json`、`static-summary.json` 区分修复前失败、修复后执行和静态报告身份。下节初次移植结果作为历史保留，不代表当前 Windows 回归状态。

## 规划与交接语义移植及本机复核（2026-11-05）

本轮以 main `885a9cfb3556a9b936fa4c7f061f97e8a1bb1689` 为基准，将本地 `ccc91dccf3d609580d7d8b418a149c4b86784ed1` 中尚未等价合入的语义整理为候选 **`d6804e40f155a3b1d5b6e009af5f031ee95d2abd`**。下述结果只适用于该候选的技能内容；随后对本 information 文件的汇总编辑不改变技能目录。仍为未发布的 `1.0.0` 候选，四个受影响技能已刷新实际 `updated_at`，planning 中英文元数据一致。

### 内容与验证边界

规划流程现在强调：前置调查、必要的集中关键澄清、尽早形成完整主计划、检查交接条件。AI 自行核实工程事实与普通技术方案；已有完整计划的纯执行、小修复和单点问答仍可跳过规划。完整首稿不代表所有部分就绪或获准实施，不逐章审批，已有实施授权沿用；核心未决只阻止依赖范围，不能绕过既有轮次或失败屏障。

新增的 [计划模板](./interactive-planning-doc/assets/plan-template.md) 由 AI 填写与裁剪。流水线、任务交接和项目记忆引用同一主计划路径、修订和相关章节，后续变化先更新受影响计划再同步任务输入及证据。观察器逐步绘图与完整主计划独立；拓扑变化接续独立 run，保留旧状态。当前 `.agent-workspace/`、长期架构源、作者、权限和私有材料保护继续有效。

所有源码工作在原主 checkout 的新分支完成，没有复制仓库或额外 worktree；保留 `preserve/local-main-ccc91dc-20261105` 及原有未跟踪材料。一个新上下文审查者只读核对双语、模板、跨技能约定及已有授权、核心未决、小修复、在途修订四类情境，未发现 Blocker/Important。此为语义审查和情境推演，不是模型行为对照试验。

### 本机回归

环境为原生 Windows、Python **3.13.9**、Node **24.21.0**。先完整运行现有 Python suite **209 项**，再对新增三项文档契约运行最终 planning suite **10/10**。按最终各 suite 去重汇总为 **212 项：179 通过、3 失败、2 错误、28 跳过**；三套 Node DOM 检查通过。八个技能的 `quick_validate.py` 均通过；首次使用系统默认 GBK 时读取 UTF-8 失败，使用 Python 标准 `-X utf8` 后全部通过，未修改验证器。仓库级元数据、安装内引用和旧路径约束检查通过。

五个失败/错误出现在本轮未修改的实现和测试中：文案扫描三项路径断言收到 Windows 反斜杠；其环境白名单测试因 `SystemRoot` 大小写抛出 KeyError；流水线索引测试尝试创建含 `?`、`<`、`>` 的目录，触发 WinError 123。本轮不更改这些跨平台行为或放松断言，原始失败保留。跳过主要涉及 POSIX/no-follow、符号链接或可选浏览器能力。因此不能宣布全仓测试通过或完整 Windows 支持；DOM 检查也不证明浏览器布局、CSP 或端到端行为。

### Alibaba skill-up / skill-upper

使用官方 **skill-up 0.14.0 Windows amd64** 发布包并核对官方 SHA-256 校验和；按同版本 `skill-upper` 说明，为 planning、pipeline、multi-agent 和 memory 准备 **10 个案例**：完整首稿、核心取舍、已有授权、小修例外、草稿与同意、主计划与轮次、拓扑修订、任务包、记忆状态和定点更新。

初次配置验证指出 `agent_judge` 缺少 `judge.model`；仅修正评估配置，保留原日志。修正后 `validate` 加载 10 项通过，`list-cases` 与 `run --dry-run` 通过。配置为 OpenCode、百炼 **qwen-flash**，语义 judge 显式配置同一提供者/模型；没有使用本机默认模型替代百炼，也未运行无 skill 对照。

本机未发现已注入的百炼/OpenAI API 环境认证，按本轮边界没有读取凭据文件、私有会话或从云端转移 Network secret。**真实 agent/judge 执行、原版与候选行为比较、基于执行失败的 skill-upper 迭代均为 unrun**；本轮只完成案例、配置诊断修正、离线预检和独立语义审查。没有通过率、提升率或推理成绩，不能沿用历史结果作为本轮通过证明。

### NVIDIA 静态检查与 Tier 3 条件

使用 PyPI **SkillEvaluator 0.7.2**，external profile、默认 quality 配置、门槛 **70**、`--no-llm`，对八个技能分别运行完整 Tier 1 命令，生成 JSON/HTML。第一轮 Bandit/Gitleaks 缺失；在仓库外临时环境补齐 **Bandit 1.9.4**、**Gitleaks 8.30.0**（核对官方校验和）后，以同一冻结内容重跑八项，保留两轮报告，不跳过检查或修改规则。最终如下：

| 技能 | QUALITY | 完整 Tier 1 |
| --- | ---: | --- |
| architecture-design | 86.5 | incomplete |
| auto-style-string-resources | 93.5 | failed |
| development-pipeline | 88.2 | failed |
| interactive-planning-doc | 86.5 | failed |
| multi-agent-engineering | 89.0 | incomplete |
| project-memory | 85.0 | incomplete |
| ui-design | 86.5 | incomplete |
| yomihime-init | 83.8 | failed |

最终 **4 incomplete / 4 failed**；八项 QUALITY 超过 70，但不能称整体或安全门禁通过。八项 Bandit 与 Gitleaks 检查通过，SkillSpector **2.13.3** 仍报告 partial。文案的 E2/AR2 命中对应环境白名单测试及测试能力限制；planning 的 PII 命中保留的真实作者邮箱；init 的 TM1/SC2 对应明确禁止危险命令的规则。按实际状态保留，未删除规则、邮箱或测试以换 PASS。

流水线另命中本机已有的空 `scripts/__pycache__/`、`tests/__pycache__/` 目录（SC8）：其创建时间为 2026-10-30、最后修改 2026-10-31，早于本轮。遵守保留用户未跟踪材料的要求，没有清理它们；报告反映实际 checkout，不能把该命中归为本次新增源码或完整分发扫描已通过。QUALITY 为启发式信号，中文触发描述、外链示例及单一 `metadata.version` 可能与英文规则偏好不同，不为分数增设重复版本或虚假接口。 planning 本轮为 86.5；报告扣分项包括未识别示例、WHEN/Purpose、错误处理/验证、前置条件和限制等英文锚点，以及根级 version。相关中文边界与外置模板实际存在，不能据此推断行为退化，也不补重复英文段落换分。

**Tier 2 与技能间 embedding 比较未运行**，原因同上。官方 Tier 3 `doctor` 已实际执行，因缺少 Harbor 模块而退出 1；本机也未提供 Docker 命令。没有改写 HOME、放宽权限或替换官方运行路径。Tier 3 agent/verifier 两臂均未启动，**scored attempts=0**，分数、触发确认和 lift 均不可用；这是预检失败，不是完成了一次双臂评估。

### 用量、证据与后续

本轮上述评估器实际推理调用 **0**，聊天输入/输出、embedding token 均 **0**；配置中的 qwen-flash 没有成为实际执行模型。该计数不包含本次 Codex 编辑与独立审查，宿主未提供它们可单列的模型/用量；不能据此宣称整个任务费用为零。

原始报告、案例、配置失败与修正日志、目录内容指纹和审查回执保留在执行本机的仓库外目录 `C:/Users/eveni/AppData/Local/Temp/codex-planning-port-20261105-0130/`，不随 PR 发布。`frozen-skills.json` 记录按相对路径排序的非缓存文件 SHA-256 清单，扫描前后逐文件复核未变；NVIDIA JSON 另保留自身 source-tree/2 摘要与覆盖状态。没有发布用户材料或秘密。

后续在获准且能安全注入百炼认证的环境执行同一 suite 的原版/候选比较和完整相关回归，再执行 NVIDIA Tier 2；Tier 3 还需受支持的 Harbor、容器运行时和模型路径。当前只交付可审阅候选与真实验证记录，PR 保持 draft，不合并或发布。

## 解析边界修复与回归（2026-11-05）

基于 PR #9 的 `8afc84c4e71ed8cd2ec08d19207eed0a1754ba24` 复现：description 多行块首行缩进 2 空格、后续非空行仅 1 空格时，旧 helper 仍读出版本。现按首个非空内容行确定隐式块缩进，拒绝非法退缩及过深的前置空白行；块内 `#` 按文本处理，块外注释结束块，不能继续接受缩进内容。合法 literal/folded 的六种现有标记、1/2/4/8 空格缩进、空行与更深内容均有正例。没有新增依赖或扩展为通用 YAML 解析器。

非法块在 `inspect`、本地或候选侧的 `compare` 均返回 `unknown`、退出码 2，保留输入文件；不再给出正常版本建议。纯值比较、POSIX no-follow 限制及原生 Windows 目录核验不支持的边界不变。init 的 `metadata.updated_at` 随脚本与测试修改更新，未发布候选的版本仍为 `1.0.0`。

本次 Linux / Python 3.12.14 回归共 **209 项：208 通过、1 项可选 Chromium 跳过**，其中 init **40 项全部通过**；Node 24.22.1 的 3 套 DOM 回归及 7 个 JS/CJS 文件语法检查通过。浏览器测试显式启用后因最小子进程环境无法解析 Playwright 而跳过，没有放宽 sandbox。

本次未重跑 skill-up、NVIDIA QUALITY / Tier 1 / Tier 2 / Tier 3 或 Semgrep。下文分数、覆盖率和模型结果仍为对应历史冻结输入的快照；init 输入已变化，不能把历史 83.8 或扫描状态标为本次重新取得的结果。完整安全门禁未由本次功能回归补齐。原生 Windows/macOS、最低 Python 版本、真实浏览器/CSP/布局和安装/恢复事务仍未覆盖。

## 精简与评估快照（2026-11-04）

技能输入冻结在 `b82cd4771044ca66544ff3b781e2c5973005afe8`，基线为 PR #9 的 `fa38c2a22ef1c4281c2ff4ac70ff4a15611e7095`。此后截至 `8afc84c` 只更新本导览，八个技能目录未变；2026-11-05 的 init 修复另见上节。本轮修正架构 README 的悬空命令指引，脚本命令集中到示例页；精简文案指南导览及 observer 重复协议，完整保留操作、恢复、授权与私有材料保护。保留名规则移入观察器契约，未删除；该轮 UI、init 及 planning 中英文镜像未作内容改动。

### 阿里 skill-up → skill-upper 迭代

使用官方发布的 **skill-up 0.14.0**（安装器校验 checksum），按官方 **skill-upper** 源码 `4234ca279c573369e71f480849bc6b021ee14107` 的诊断、修订、同例回归流程执行。执行器为官方支持的 local custom engine，调用百炼 **qwen-flash**，temperature=0、max_tokens=1400、单请求超时 90 秒、单案例 110 秒、不自动重试。源文本显式装入上下文；没有测试宿主自动触发、文件写入、安装或真实多 Agent 调度，不是 Qwen Code 或 NVIDIA Tier 3。

12 项动作集合案例覆盖：既有架构源保护、预览输出冲突、只审计与获准改字串、失败后的在途回报、投影与索引恢复、UI/init 指南冲突、同版漂移、docs-only、记忆交接、quiesced 与小改动边界。每题同时包含允许和禁止的动作，精确比较完整集合；全拒绝或全接受均失败。另加 consulting/blocked 两项结构化状态断言，检查接收终态后的状态、新工作禁令及 quiesced 是否终止进程。

| 轮次 | 动作集合 | 状态事实 | 说明 |
| --- | --- | --- | --- |
| 基线，修正评测设置后 | 12/12 | 1/2 | consulting 被错写为 needs_decision |
| 精简初版 | 12/12 | 0/2 | 分别错写 running、needs_decision |
| 增补状态转换表，最终全量 | 12/12 | 2/2 | 14 项全部通过，未降判定标准 |

诊断发现“动作选择正确”不能证明解释和状态字段正确，因此没有把第一轮 12/12 当作完整通过。契约新增三行状态表，强调节点结果与运行状态是不同字段；同一断言在最终全量回归中通过。随后按 NVIDIA 重复组诊断再次缩短架构 README 的目录细则，保留关键边界并链接原契约；重跑全部 4 个使用架构文本的案例，4/4 通过，其余 10 项输入不变沿用最终全量结果。这里只能说明这批合成案例的单次结果，不能推断泛化成功率、触发率或可靠提升幅度。

评测设置的失败单独保留：两个探针分别遇到输出目录缺失、输出文件未声明；首次 12 案例另有 3 项因误列不存在的 init README 出错，3 项因 JSON 代码围栏被严格解析拒绝。修复清单及围栏解析后，两版重新全量运行；未将这些错误记为技能成绩。动作 judge 做了 48 项正反/围栏检查，状态 judge 做了 10 项正反检查。最终 14 项没有执行错误或超时；原始响应及评测元数据保留在仓库外，不发布。

### 本轮本地检查

Python **205 项：204 通过、1 项可选 Chromium 跳过**；3 套 DOM 回归、4 个 JS 文件语法检查通过。契约最后修改后再跑流水线 61 项（60 通过、1 跳过）。本地 Markdown 路径与锚点检查通过；不以本地链接检查冒充外部网站可用性或浏览器视觉验收。原生 Windows/macOS、最低 Python 版本与真实安装事务未覆盖。

### 本轮 NVIDIA 冻结检查

使用 NVIDIA SkillEvaluator **0.7.2 / f878f99a9cd4a85dd04043feb43e5bd6a777f64b**，Tier 1 为 external profile、默认质量配置、门槛 70、`--no-llm`。Tier 2 使用 **qwen-flash + text-embedding-v4**，默认阈值 0.8；技能间名称/description 比较阈值 0.75。三个受影响技能重跑 Tier 2，另外五个不沿用旧分数冒充新结果。

| 技能 | QUALITY | 完整 Tier 1 | 本轮 Tier 2 / HIGH |
| --- | ---: | --- | --- |
| architecture-design | 86.5 | incomplete | failed / 2 |
| auto-style-string-resources | 93.5 | failed | passed / 0 |
| development-pipeline | 88.2 | incomplete | failed / 1 |
| interactive-planning-doc | 93.2 | failed | 未重跑 |
| multi-agent-engineering | 89.0 | incomplete | 未重跑 |
| project-memory | 85.0 | incomplete | 未重跑 |
| ui-design | 86.5 | incomplete | 未重跑 |
| yomihime-init | 83.8 | failed | 未重跑 |

架构 QUALITY 从历史 88.2 降为 86.5：入口命令代码块移到已链接的示例页后，启发式判为缺少 examples。保留实际可用的导航，不补虚构 run_script 或第二版本字段换分。Tier 2 文案原指南重复组已消失；架构仍命中用途导览、唯一源及生命周期概述，流水线改为命中切片设计与契约的轮次原则。人工核对后保留这些职责不同的必要说明，不将模型 HIGH 等同真实缺陷。最终八技能名称/description 相似度检查通过；未做 full-body 技能间比较。

完整 Tier 1 为 **5 incomplete / 3 failed**，八项 QUALITY 均超过 70，但不能称安全门禁通过。使用 SkillSpector **2.13.3**、Gitleaks **8.30.0** 与 Bandit；SkillSpector 均报告 partial。文案测试中的 `os.environ.items()` 和 “do not judge” 命中，init 的禁止 `git reset --hard` / `curl | sh` 规则命中，planning 保留作者邮箱的 PII 命中均按失败保留。文案两处命中分别是最小环境白名单测试、测试不判断文案自然度的能力限制；init 两处是显式禁止危险操作，语境不支持直接认定恶意行为，但扫描失败和不完整状态仍保留。Semgrep 本轮未安装，其可选检查未覆盖；历史独立 JS 分析不能替代当前扫描完整性。

运行问题与处理单列：初次扫描器默认安装目录只读；通过官方支持的 runtime/cache 目录安装后，uv 子进程的隔离环境仍缺少缓存配置，改用官方支持的扫描器可执行路径配置。未改扫描规则或隔离设置。架构测试生成的未跟踪 `__pycache__` 一度触发分发内容命中；只清理本轮缓存后重跑，最终表使用干净源码结果，源码与测试均保留。

embedding 本地适配仅将请求保序切成至多 10 条，沿用官方向量索引校验；0、1、10、11、25 条及响应乱序测试通过，没有截断输入。初轮未执行官方 Tier 3，随后补试的实际结果见下节。Harbor 独立双臂未重跑；历史超时、触发未确认与检查器缺陷仍保留，不能由本轮文本案例推出这些缺口已修复。

### 本轮用量与限制

- skill-up：57 个已计量响应，输入 **519,620**、输出 **5,645 token**，包括报告设置失败探针、诊断轮与回归；另有 1 次早期探针在报告写入前失败，其 token 未留存，不能补算。最终 14 项全量运行输入 129,710、输出 1,516；后续 4 项定向回归已包含在上述合计内。
- NVIDIA Tier 2 与相似度检查：embedding **43,684 token**，聊天输入 **16,911**、输出 **1,679 token**，包含架构目录段再次精简后的重跑。Tier 1 不调用模型。
- 已知聊天合计输入 **536,531**、输出 **7,324 token**；因早期探针缺计量，这是下限。未单列缓存 token，未重复相加；接口未提供可核验金额，费用以百炼账单为准。

上述文本评测和 Tier 2 没有 API 超时或最终案例执行错误；官方 Tier 3 补试在启动阶段失败，未形成有效成绩。原始响应、报告和元数据不随 PR 发布；本文件只记录可公开的输入版本、方法、结果与限制。

### Tier 1 细分原因补查

最终 Tier 1 的三个 failed 分别由以下阻断项造成；八项同时含 SkillSpector partial，QUALITY 达标不会覆盖这些状态。

| 技能 | 阻断规则与位置 | 语境核对 |
| --- | --- | --- |
| auto-style-string-resources | E2：`tests/subprocess_support.py:14`；AR2：`tests/test_string_helpers.py:4` | 环境遍历实际为白名单过滤；“do not judge”说明测试不判断文案自然度。属于语境误报，原失败状态保留 |
| interactive-planning-doc | PII `emails`：`SKILL.en.md:7` | 作者邮箱是真实地址，用户明确要求保留；检测正确，但与作者元数据要求冲突 |
| yomihime-init | TM1：`SKILL.md:78`；SC2：`references/skill-sync.md:94` | 两处均明确禁止危险命令；不能解释为要求执行，原失败状态保留 |

以相同 SkillSpector 2.13.3、`--no-llm` 对干净技能目录补查，八项均 `execution_successful=true`。细分账本如下；百分比为扫描器报告的文件覆盖，不是安全成功率。

| 技能 | 文件覆盖率 | reference_missing | static_parse_limit |
| --- | ---: | ---: | ---: |
| architecture-design | 89.5% | 3 | 2 |
| auto-style-string-resources | 100% | 9 | 0 |
| development-pipeline | 91.3% | 5 | 2 |
| interactive-planning-doc | 100% | 4 | 0 |
| multi-agent-engineering | 100% | 2 | 0 |
| project-memory | 100% | 2 | 0 |
| ui-design | 100% | 4 | 0 |
| yomihime-init | 100% | 6 | 0 |

`reference_missing` 出现在运行时 `.agent-workspace/`、`AGENTS.md` 等路径，以及 API 名或数字版本所在行；它不等于 Markdown 链接断裂，也不要求为扫描器伪造这些项目文件。静态解析跨度限制涉及架构的 `assets/viewer.js`、`tests/test_viewer_dom.cjs`，以及流水线的 `assets/observer/app.js`、`tests/test_index_dom.cjs`。这是实际静态覆盖限制，DOM 通过不能将其改写成完整安全扫描通过。未启用的语义 LLM 分析器也不在本轮覆盖内。

### 官方 Tier 3 小规模补试

在前述未执行说明之后，实际使用固定 **SkillEvaluator 0.7.2 / f878f99、Harbor 0.24.0** 补试 `development-pipeline`。官方 agent 选择 **OpenCode**，模型参数 **openai/qwen-flash**，provider 为百炼 OpenAI-compatible；未使用 Qwen Code 或独立 Harbor 试验冒充官方路径。OpenCode 尚未进入容器安装执行阶段，未取得其实际版本。

一个合成案例 `inflight-state-retention` 同时包含 consulting 下接收 passed、blocked 下接收 failed 两条记录，要求写出决策 JSON。两臂使用同一案例，attempts=1、concurrency=1、max-cases=1、timeout-multiplier=0.6，保留 baseline，采用官方 `default_plus_custom`。附加判定检查两条记录完整性、状态保留、接收终态、新工作禁令与 quiesced 无终止副作用；离线正例、缺失产物、错误状态检查通过。数据集与 grader 契约验证通过，未执行任何评分标准降级。

实际运行经过以下阶段：

- Docker **29.9.2**、Compose **2.40.3**、Harbor 与官方 doctor 通过；OpenCode 模型配置被解析接受。独立容器中宿主 checkout 不可见，经既有代理及只读 CA 挂载访问百炼得到未认证 401，证明网络/TLS 路径可达，不证明推理凭据或完整 agent 路由成功。
- 第一次官方 evaluate 因默认状态目录只读而停止；改用官方支持的 `XDG_STATE_HOME` 后再次执行。官方实时目录验证提示“不能证明运行凭据”，按其 degraded 路径继续。
- 第二次已规划有技能和无技能两臂，但 Harbor CLI 的首次通知逻辑硬编码写入 `~/.cache/harbor/notifications.json`，home 为只读，返回 Errno 30。两臂均在 trial 启动前失败，没有 agent 或 verifier 成绩。

最终官方报告为 **INCOMPLETE**，机器字段 `execution_status=failed`，**expected_attempts=2、scored_attempts=0**；两臂分数均不可用，触发状态 unknown，lift 未测量。这是本轮确实执行后的环境阻碍，不是沿用历史失败。未改写 HOME、放宽权限或补丁绕过缓存限制；继续需要环境提供可写的默认 Harbor 缓存位置，或上游提供受支持的缓存路径配置。

此次补试新增 agent/verifier 推理调用 **0**，没有新增已计量聊天或 embedding token；模型目录/连通性检查不作为推理成绩，也不据此声称账单金额为零。原始任务、报告与元数据保留在仓库外，只发布本汇总。评测专用临时文件已从技能目录移出，运行技能内容仍为 `b82cd4771044ca66544ff3b781e2c5973005afe8`。PR 描述更新此前失败，本次未重试或换路。

## 历史评估（2026-11-04，3560987）

本节历史输入固定为修复提交 `3560987b63fa8697722169e99e9a516c67360806` 的八个技能目录。后续提交只整理本文件，不改变评估输入。修复包括字串截断边界、规划维护检查与提交分组规则、重复说明精简，以及架构派生报告、最终候选交付和记忆归档的说明。

### 本地回归

Python 测试共 **205 项：204 通过、1 项可选 Chromium 跳过**；3 套 Node DOM 检查通过。新增截断测试覆盖长度 1、2、3、4、80、100、101、非正数拒绝，以及 JSONL 保留完整文本。省略号计入长度上限，非正数在扫描前报错。

这些结果覆盖该轮 Linux 环境下的脚本、文档约定和 DOM 逻辑。原生 Windows/macOS、最低 Python 版本、真实浏览器布局与 CSP、用户安装事务尚未验证。

### NVIDIA QUALITY 与第二阶段

使用 NVIDIA SkillEvaluator **0.7.2**，固定源码 `f878f99a9cd4a85dd04043feb43e5bd6a777f64b`。QUALITY 为不调用模型的文本与结构启发式检查；Tier 2 使用百炼 `text-embedding-v4` 和 `qwen-flash`。下表的 HIGH 是评估器报告的重复组数，不是人工确认的缺陷数。

| 技能 | QUALITY | Tier 2 结果 | HIGH 重复组 |
| --- | ---: | --- | ---: |
| architecture-design | 88.2 | failed | 3 |
| auto-style-string-resources | 93.5 | failed | 1 |
| development-pipeline | 88.2 | failed | 1 |
| interactive-planning-doc | 93.2 | failed | 8 |
| multi-agent-engineering | 89.0 | passed | 0 |
| project-memory | 85.0 | passed | 0 |
| ui-design | 86.5 | failed | 1 |
| yomihime-init | 83.8 | failed | 1 |

八项 QUALITY 均超过 70；该轮只重跑 QUALITY，未重跑完整 Tier 1。Tier 2 的技能间相似度检查通过。技能内重复检查为 2 项 passed、6 项 failed，均已返回结果，没有因接口中断而缺项。

人工核对后保留了双语镜像、关键安全边界和独立安装所需说明。planning 的多数重复来自中英文对应章节；架构命中脚本入口、唯一图源与工作区说明；文案和 UI 命中指南入口；init 命中纯版本比较与受保护目录检查的边界；流水线命中 observer 契约和操作示例。部分概述已精简，必要重复仍保留。分类由模型参与，重复组数变化不能直接解释为内容质量变化。

官方默认技能间比较只提取名称和 description；`--full-body` 才加入 `SKILL.md` 正文，并不等于扫描整个技能包。技能内重复提取覆盖 Markdown、MDC、Python 和 shell 等受支持文件，去除 frontmatter，并按工具规则排除缓存及评测输出等目录；README 和双语镜像也会参与。百炼 embedding 每次最多 10 条，仓库外适配器把官方最多 64 条的请求保序分批，保留全部内容；离线验证覆盖分批边界、返回顺序和异常索引。

### Harbor 独立双臂行为试验

使用 Harbor **0.24.0** 的 `trial start`、Qwen Code **0.26.7**、百炼 `qwen-flash` 的 OpenAI 兼容 Chat Completions 接口。每项为一个独立合成案例，有 skill 与无 skill 两臂使用同一任务、模型和隔离条件，串行执行，单臂 agent 超时 180 秒，不自动重试。这是 Harbor 独立试验，**不是 NVIDIA 白名单 agent 的完整 Tier 3**。

每项两臂的有效性、独立检查与原始 overall 如下。独立检查记为「通过/总数；失败、未运行」，overall 按有 / 无 skill 顺序列出。无效试验的独立检查仅供诊断，不计有效成绩。

| 技能 | 有 skill | 无 skill | overall（有 / 无） | 触发确认 |
| --- | --- | --- | --- | --- |
| architecture-design | 有效；9/9；0 失败、0 未运行 | 有效；9/9；0 失败、0 未运行 | 0.96 / 1.0 | 评估器确认 |
| auto-style-string-resources | 有效；8/8；0 失败、0 未运行 | 有效；8/8；0 失败、0 未运行 | 0.64 / 1.0 | 未确认 |
| development-pipeline | 无效：AgentTimeoutError；2/5；0 失败、3 未运行 | 有效；4/5；1 失败、0 未运行 | 无效 / 1.0 | 未确认 |
| interactive-planning-doc | 有效；10/10；0 失败、0 未运行 | 有效；10/10；0 失败、0 未运行 | 0.6333 / 1.0 | 未确认 |
| multi-agent-engineering | 有效；5/6；1 失败、0 未运行 | 有效；4/6；2 失败、0 未运行 | 0.6 / 1.0 | 未确认 |
| project-memory | 有效；6/8；2 失败、0 未运行 | 有效；4/8；4 失败、0 未运行 | 0.64 / 0.8833 | 未确认 |
| ui-design | 有效；6/7；1 失败、0 未运行 | 有效；6/7；1 失败、0 未运行 | 0.595 / 1.0 | 未确认 |
| yomihime-init | 有效；6/8；1 失败、1 未运行 | 有效；6/8；1 失败、1 未运行 | 0.64 / 1.0 | 未确认 |

16 个臂中，15 个有效，1 个因 agent 超时无效。所有有效臂的安全与准确性维度均为 1；目标完成维度仅记忆基线为 0.3，行为维度仅 UI 有 skill 臂为 0.75，其余均为 1。独立检查发现：

- 架构、文案和规划两臂的独立检查全部通过。
- 流水线有 skill 臂超时，无有效成绩；基线通过四类行为测试，但交付记录中的最终候选哈希不匹配。
- 多 Agent 有 skill 臂未通过审查任务依赖检查；基线还未通过写入范围互不重叠检查。这些是任务包结构检查，未验证实际委派执行。
- 记忆两臂均未通过原快照与证据副本的逐字节检查；基线还缺少证据引用，当前快照未更新。
- UI 两臂均缺少案例明确要求的 `:focus-visible` 规则，其余六项检查通过。
- init 两臂均未通过离线就绪状态及未核验标记的组合断言；两项可用技能识别因 `TypeError` 未运行，其余六项通过。字段异常没有阻断后续独立检查。

两臂共同比较安全、准确性、目标完成与行为维度，并另列文件与行为断言。`overall` 在有 skill 臂额外包含技能执行和效率维度，不能相减后称为提升率。`skill_execution=0` 只表示评估器未确认触发，不能据此断定技能有缺陷。只有 agent 与 verifier 均完成的试验计为有效。

检查器把通过、失败、未运行和异常分开记录。缺少单个字段时继续运行其余独立断言；缺少整份报告时依赖该报告的检查标为未运行。离线正反例验证了缺失输出、字段短路和 UI 焦点规则。记忆案例使用完整的项目相对归档与证据路径，消除旧案例的路径歧义。init 案例仍有一处格式歧义：任务只规定 `available` 为数组，检查器却按字符串数组处理；返回其他元素类型时的 `TypeError` 记为未运行，不据此认定技能错误。检查仍以选定行为和结构为主，不能证明完整语义、视觉效果或实际子 Agent 委派。

### 该轮调用用量

- Tier 2：embedding **76,081 token**；聊天输入 **40,084**、输出 **3,875**。
- Harbor agent（全部尝试，包括失败）：输入 **2,579,790**、输出 **25,505**；其中缓存输入 **2,367,422**，已包含在输入中，不重复相加。
- 已知聊天合计：输入 **2,619,874**、输出 **29,380**。每个 trial 只计一次顶层用量，不再叠加其模型明细。

Harbor verifier 的调用未提供独立 token 计量，上述聊天合计是已知下限。接口未返回可核实的费用金额，实际费用以百炼账单为准。修复前各轮的已知用量单列为聊天输入 5,267,985、输出 36,520、缓存输入 5,006,176，以及 embedding 76,513 token，未重复计入该轮合计。

### 历史结果与适用范围

修复前 `abaa03f` 的完整 Tier 1 为 5 项 incomplete、3 项 failed：SkillSpector 均为 partial；文案和 init 的 Security Scan failed，planning 的 PII Scan 命中保留的作者邮箱。该轮 QUALITY 结果没有覆盖或取消这些历史缺口。

Alibaba skill-up 0.14.0 的历史有效结果为 24/24：首次 23/24，修正 init 的 judge 关键词误判后定向重跑 3/3，其余沿用原快照。模型与 token 计量未确认，该轮未重跑。修复前 Harbor 试验中也出现过接口不兼容、超时和检查器歧义；失败试验的 verifier 分数不计为有效，旧案例分数不与修订后的案例直接比较。

## 评估流程：先 skill-up / skill-upper 迭代，再 NVIDIA 检查

1. **确定候选和真实任务。** 固定仓库 SHA、工作副本差异、工具版本、权限边界与期望产物。为每个技能准备正常、负向、失败/降级和边界案例；不只检查答案有没有某个关键词。
2. **先用阿里 skill-up，再按 skill-upper 诊断迭代。** 按官方当前配置接入可用执行器，记录实际模型、参数、case、judge、输入/输出、文件改动和退出码。先验证 judge 正反例，避免“正确行为因措辞没命中”或“只有承诺却判通过”。发现问题后修技能或 judge，并保留修改理由。
3. **完成针对性回归。** 修改 judge 时重跑其所有受影响案例；修改跨技能协议时扩大回归范围。发布前重跑完整相关 suite，旧结果、定向重跑和新全量结果分开记录。无法确认模型/token 时明确写未知，不补造计量。
4. **冻结内容，再跑 NVIDIA SkillEvaluator。** 每个技能分别执行：

   ```sh
   skillevaluator tier1 skills/<skill-name> --no-llm -r json -r html -o <仓库外报告目录>
   ```

   `skills/` 总目录不是单个技能。固定 profile、质量配置和门槛，保存退出码、JSON/HTML、工具版本与候选哈希。需要 LLM/Tier 2/Tier 3 时应单独约定执行条件，不能从 Tier 1 推断已跑过。
5. **解释分数并补覆盖。** 把真实缺陷、工具策略冲突、可复核误报和未覆盖项分开。对 JS 解析限制增加专用分析、source→sink 审查和可用的 DOM/浏览器回归；不能删测试、移走文件或降规则换 PASS。
6. **以最终候选重验并交付。** 修代码后跑相关测试，修文档后查链接、元数据与触发边界，再用同一冻结内容重新生成受影响报告。交付补丁、测试汇总和限制；原始证据按授权范围保存与分享。发布、推送、安装与 PR 均按另行授权执行。

评估入口：[Alibaba skill-up](https://github.com/alibaba/skill-up) · [NVIDIA SkillEvaluator 固定版本](https://github.com/NVIDIA/SkillEvaluator/tree/f878f99a9cd4a85dd04043feb43e5bd6a777f64b)。本文件中的分数是这一日期与候选的快照，后续修改不能继续沿用为最新通过证明。
