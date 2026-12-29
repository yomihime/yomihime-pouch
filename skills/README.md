# AI 技能

这里收纳可复用的 Codex / AI 技能。每个技能一个子目录，目录名和 `SKILL.md` 里的 `name` 保持一致。

维护者请参阅 [技能维护规范](./SKILL_STANDARD.md)；单独安装的技能应自包含运行所需内容。

集合介绍、验证范围和实测用量见 [评估记录](./yomihime-skill-information.md)。维护时可用 [离线评测说明](./tests/README.md) 生成同一组题目再比较。

## 本地安装与核对

保留所选技能的完整目录，包括脚本、模板、参考资料和许可。以本次验证过的用户目录为例，Codex 的入口为 `~/.codex/skills/<name>/SKILL.md`，DeepSeek Harness 为 `~/.dsh/skills/<name>/SKILL.md`。自定义目录以宿主实际配置为准。同名目录已存在时先核对来源和本地改动，备份后再按授权更新。仓库的 `skills/tests/` 仅供复测，不作为技能安装。

新建会话，描述想做的事，查看技能工具实际加载的名称和来源。若模型直接回答，可点名重试，例如“使用 interactive-planning-doc，为本地导出写一份只读计划”。[自动调用复测](./tests/README.md#3-测试安装后的自动调用)还会核对正文和附带资源。

### 重装或更新 Blender 建模技能

> 从 yomihime/yomihime-pouch 安装 yomihime-blender-art，按包内 external-skills.json 一起恢复默认配套 Skill，保留同名本地修改并核对宿主发现结果。

安装这套技能时，由 Agent 按[恢复说明](./yomihime-blender-art/references/restore.md)运行随包脚本。也可以在仓库根目录直接执行以下命令。通用安装器只复制自有包，需要接着运行恢复脚本。普通建模任务不会下载依赖。

```sh
python -B -X utf8 skills/yomihime-blender-art/scripts/restore.py --install
```

[外部清单](./yomihime-blender-art/external-skills.json)按默认安装和可选安装列出名称、中文用途和原作者链接。默认含布料模拟、几何节点和棚拍试光。选装 [Anime NPR/PBR LookDev](./yomihime-blender-art/references/restore.md#anime-lookdev) 时加 `--with-optional blender-anime-npr-pbr-lookdev`，保留完整的上游仓库目录。`--install --with-optional` 不带名称会加装整组，包含动画与 VRChat 工具。

把 `--install` 换成 `--list` 可离线查看全部分组，`--check` 核对本地安装，`--check-updates` 联网只读检查，`--update` 备份并更新有变化的外部技能。常规检查和更新自动包含已登记且仍在本机的选装项。首次安装获取链接所指分支的当前内容，保留本地定制。外部内容按各自上游的许可与说明使用。

## 如何选用

先选能交付当前结果的一个技能。Codex 和 DeepSeek Flash 都可先读该包的 `SKILL.md`。只有涉及的操作需要细则时，再查对应的参考文件。保留任务的硬约束、实际证据和未决项，主调度者恢复项目记忆时仍应读完当前快照。

| 这一步希望拿到什么 | 建议入口 | 交给下一步 |
| --- | --- | --- |
| 确定做什么、哪些部分可先做 | [工程计划](./interactive-planning-doc/SKILL.md) | 约束、直接依赖、第一项可验证结果、需用户决定的范围 |
| 确定模块边界、接口和数据归属 | [架构设计](./architecture-design/SKILL.md) | 现状证据、建议契约、失败恢复与验收样例 |
| 分配模型、文件和验收人 | [工程协作](./multi-agent-engineering/SKILL.md) | 任务包、唯一写入范围、可接受的结果 |
| 按计划实施或接续已有运行 | [开发流水线](./development-pipeline/SKILL.md) | 本轮允许动作、候选和证据、下一检查点 |

只用一个模型也能规划和执行。比如让 Flash 为导出增加取消功能，可先这样提出需求。

> 使用 $interactive-planning-doc。导出取消后必须保留原文件。本轮只给计划，说明允许改动什么，哪一步之后无法取消，如何验证中断和重试。

实际实施另按已有授权推进。共享接口先定契约，写入范围分开后再并行。没有独立复审条件时标明自检。需要选模型时查 [按能力分工与计量](./multi-agent-engineering/references/model-policy.md)。

## 🌸 已收录

| 技能名称 | 用途 | 目录 |
| :--- | :--- | :--- |
| `architecture-design` | 选择架构形态，逐步形成有证据的可实施图纸。 | [architecture-design](./architecture-design/) |
| `auto-style-string-resources` | 审计和改进用户可见文字及项目文案指南。 | [auto-style-string-resources](./auto-style-string-resources/) |
| `interactive-planning-doc` | 把交互式讨论整理成可执行计划文档。 | [interactive-planning-doc](./interactive-planning-doc/) |
| `development-pipeline` | 预检计划、分轮实施、查看可启动的任务和检查点、处理失败。 | [development-pipeline](./development-pipeline/) |
| `multi-agent-engineering` | 单模型分步工作或多模型分工，协调写入、交接与复审。 | [multi-agent-engineering](./multi-agent-engineering/) |
| `project-memory` | 完整读取本地当前状态快照，改写前归档历史，用短入口恢复工作。 | [project-memory](./project-memory/) |
| `ui-design` | 提取现有界面规范，设计和验证一致、可访问的界面。 | [ui-design](./ui-design/) |
| `yomihime-blender-art` | 按原画制作素体、逐层试衣、复核场景，并恢复配套技能。 | [yomihime-blender-art](./yomihime-blender-art/SKILL.md) |
| `yomihime-init` | 检查技能可用性与版本，安全整理项目工作区。 | [yomihime-init](./yomihime-init/) |
