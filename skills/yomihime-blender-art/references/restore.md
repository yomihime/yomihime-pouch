# 从原作者恢复和更新

[外部清单](../external-skills.json)按建模顺序列出名称、中文用途和原作者链接。在本包目录运行 `python -B -X utf8 scripts/restore.py --list` 可离线查看表格。GitHub 仓库首页跟随默认分支，目录链接跟随链接中指定的分支。首次安装获取当时的内容，日常建模不自动联网。

## 安装或重装

> 请安装 yomihime-blender-art，并按包内原作者链接一起恢复默认配套 Skill，保留已有修改，核对宿主发现结果。

取得可信的本包完整目录。可以从仓库 `skills/yomihime-blender-art`、解压的个人备份或已经安装的目录运行。通用安装器只复制自有包，负责安装的 Agent 还要执行恢复。若用户只想安装自有部分，尊重其范围。

用 Python 3.9+ 在自有包目录执行以下命令。脚本只用标准库。默认目标是 `$CODEX_HOME/skills`，未设置时用 `~/.codex/skills`。其他位置用 `--dest "实际的 skills 目录"`，例如 `--dest "~/.agents/skills"`。如已通过宿主安装本包，按宿主现有位置选择目标，避免重复安装。

```sh
python -B -X utf8 scripts/restore.py --install
python -B -X utf8 scripts/restore.py --check
```

## 可选安装

普通重装只恢复默认组。根据用户要求，在默认组上加选指定技能或整组。

```sh
# 仅加选 Anime LookDev，也可用空格分隔多个名称
python -B -X utf8 scripts/restore.py --install --with-optional blender-anime-npr-pbr-lookdev
python -B -X utf8 scripts/restore.py --check --with-optional blender-anime-npr-pbr-lookdev

# 加选整组，包含 Anime LookDev、动画、贴图烘焙、实时优化和导出
python -B -X utf8 scripts/restore.py --install --with-optional
python -B -X utf8 scripts/restore.py --check --with-optional
```

`--list` 始终展示全部分组。`--install` 和 `--fingerprints` 默认只处理常用项。`--check`、`--check-updates` 和 `--update` 默认还会处理有安装记录且目录仍存在的选装项，未安装或自行移除的选装项不会自动补装。显式指定 `--with-optional` 时，范围为默认组加本次选定的项。不带名称表示全部选装项。

## Anime LookDev

`blender-anime-npr-pbr-lookdev` 的[清单](../external-skills.json)条目指向原作者的 `SKILL.md`。选装时下载该分支的完整源码快照，保留所有文件和相对路径，不含 Git 历史。宿主直接发现原始入口。以技能安装父目录为起点，目录结构如下。

```text
blender-anime-npr-pbr-lookdev/
  skills/blender-anime-npr-pbr-lookdev/SKILL.md
  docs/WORKFLOW.md
  docs/JINSHI_RESPONSIBILITY_CASE_STUDY.md
  research/validation-framework_EN.md
  …
```

从该入口可离线打开[工作流](https://github.com/Andy294753951/stylized-character-rendering-rnd/blob/main/docs/WORKFLOW.md)、[案例](https://github.com/Andy294753951/stylized-character-rendering-rnd/blob/main/docs/JINSHI_RESPONSIBILITY_CASE_STUDY.md)与[验证框架](https://github.com/Andy294753951/stylized-character-rendering-rnd/blob/main/research/validation-framework_EN.md)。核对宿主时检查这个嵌套路径。无需在顶层复制入口或创建链接。

选装后照常用 `--check-updates` 和 `--update`。按整仓内容判断变化，即使上游只修订文档也会发现。更新前校验声明的唯一技能入口和入口中的相对 Markdown 文档引用。上游缺文档、出现额外技能入口或仓库内有本地改动时，保留现有安装并报告。日常使用不会后台拉取更新。

## 检查或更新

| 用户意图 | 使用的参数 | 行为 |
| --- | --- | --- |
| 离线查缺项或本地改动 | `--check` 或不带参数 | 只读本地，无法判断上游是否有新内容 |
| 安装并补齐 | `--install` | 从原链接安装缺少的组件，已核对的现有组件不升级 |
| 看看作者有无更新 | `--check-updates` | 联网比对各技能目录，列出有变化的名称和提交号，不写入 |
| 更新配套技能 | `--update` | 按原链接补齐缺项，先备份再替换未被本地修改的有变化目录，保留自有包 |

例如，用户说“更新 Blender 外部 Skill”时，执行 `python -B -X utf8 scripts/restore.py --update`，随后离线检查并复核宿主。只询问是否有更新时止于 `--check-updates`。退出码 `0` 表示完成，`1` 表示检查发现缺项、待核对的目录或可用更新，`2` 表示冲突或错误。

## 核对与异常处理

- 每个仓库的同一分支共用一次下载。常规条目只取指定目录和适用的仓库根许可，整仓条目保留仓库快照。核对入口名称，脚本不执行下载的代码。原作者的许可与说明仍然适用。Blender、MCP、Unity、VRChat SDK 和模型另行管理。
- `skills/.yomihime-blender-art.json` 由脚本在本机生成，记录实际安装的原链接、提交号及目录摘要。无需提交或手改。按每个目录的相对路径与字节比较，忽略 `__pycache__`。其他目录更新不会让本项重复安装。`--fingerprints` 可只读查看上游摘要。
- 本地内容已改、来源变化或检测到 Git 工作副本时保留原件，报告冲突。没有安装记录的同名目录只有与上游完全一致才会补记。自有包更新独立处理，直接用已安装目录运行时本地自有包就是比较基准。
- 更新自有包时，先核对本机完整目录与原安装提交，保留本地定制。将新提交的完整自有包下载到临时目录并核对，备份旧包和安装记录后再替换自有包。从更新后的包运行 `--install`、`--check` 补齐新增默认项并检查。只想补缺时无需 `--update`。
- 更新前会在目标目录创建 `.blender-restore-*.zip`，包含待替换的旧目录和更新前的安装记录。下载或核验失败不安装，写入失败尝试回滚。需要手工恢复时先检查备份和当前文件，只复原受影响的目录与对应记录，保留无关改动。
- 刷新宿主或重开会话，检查技能名称与来源。按需在技能父目录运行 `python -B blender-core/scripts/run_in_blender.py --list`。分别报告文件核对、宿主发现、工具运行和真实工程验收。

## 调整选用范围

只编辑 `external-skills.json`。每一项填写 `name`（与上游 `SKILL.md` 一致）、`description`（中文用途）和 `url`（原作者链接）。省略 `group` 时默认安装，`"group": "optional"` 表示可选安装，`"group": "reference"` 仅显示 GitHub 原文链接。

入口在根目录时用仓库首页。只安装子目录时用 `https://github.com/作者/仓库/tree/main/目录`。嵌套入口依赖仓库上层文件时，显式指定 `"layout": "repository"`，并用 `https://github.com/作者/仓库/blob/main/目录/SKILL.md` 作为入口。先核对所需文件、同级依赖和使用许可。上游日常更新无需改清单。移除条目不会删除本地文件。
