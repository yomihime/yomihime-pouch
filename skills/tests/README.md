# 如何复测技能

这里的工具只供维护者使用。安装一个技能时不需要复制本目录。[合成题库](./skill_cases.json) 含 27 条中英文路由请求和 9 个独立任务。每个技能有两个正例、一个任务和四项复核标准，另有九个不应触发任何技能的反例。

[skill_eval.py](./skill_eval.py) 只读本地文件、输出题目或得分。以下命令在仓库根目录运行。使用 Python 3.9+，仅生成目录分类题需要 PyYAML。脚本不会联网、调用模型、更改宿主配置或安装技能。

## 1. 比较入口体积

```sh
python -X utf8 skills/tests/skill_eval.py measure
python -X utf8 skills/tests/skill_eval.py measure --root OLD/skills
```

将 `OLD/skills` 换成另一份相同技能集合的路径。每个技能只计主入口 `SKILL.md`，统一换行后按 UTF-8 字节计。文件大小方便检查入口负担，实际 token 由宿主计量。

## 2. 测试能否选对技能

```sh
python -X utf8 skills/tests/skill_eval.py catalog
python -X utf8 skills/tests/skill_eval.py catalog --root OLD/skills
python -X utf8 skills/tests/skill_eval.py score answers.json
```

把一份 `catalog` 输出交给无工具、无历史的新会话，只提供名称、描述和无答案请求。将模型原样返回的 JSON 数组以 UTF-8 保存为 `answers.json`。不要手工修复、重排或把字符串 `"null"` 转成 `null`。退出码 0 表示全对，1 表示有错并列出题号，2 表示输入格式、数量或文件有误。分类不能证明宿主会自动发现或调用技能。

## 3. 测试安装后的自动调用

```sh
python -X utf8 skills/tests/skill_eval.py task --auto interactive-planning-doc
```

这里的名字只用于选择题目。将**标准输出**单独交给宿主，命令行、答案和评分标准都留在会话外。每题新建空工作目录与独立会话，使用待测宿主的实际安装目录，不手动附加技能路径或正文。只允许技能调用和必要的只读操作，限制访问范围，禁止写入、命令、联网工具和委派。调用在线模型仍需授权。

1. 核对宿主实际列出的候选、模型和推理档。模型直接答题而没有技能工具记录时，记为未调用。
2. 查看第一个技能调用的名称、返回状态和安装来源。能取得正文时，逐字核对去掉 frontmatter、统一换行及首尾空白后的内容。单列附带读取、其他技能调用和失败重试。
3. 对照 `rubric` 复核答案。附加资源可另开一题，要求读取流水线所附演示计划，核对第二轮各任务的可写目录与最终检查点的失败返回轮次。只从答案猜对内容不能证明文件可读。

## 4. 点名测试能否完成任务

```sh
python -X utf8 skills/tests/skill_eval.py task interactive-planning-doc
python -X utf8 skills/tests/skill_eval.py rubric interactive-planning-doc
```

可用 `task --help` 查看全部名称。每轮只把 `task` 的输出作为用户请求，保留 `rubric` 给复核者。新旧版本用同一题，先固定候选、模型、推理档、输出上限和工具，再独立开会话。

- **隔离材料**。使用一次性目录，仅放被测技能的 `SKILL.md`、`references/*.md` 和适用的 `assets/plan-template.md`，保持相对路径。禁用其他技能、外部搜索、命令、编辑和委派。只开启读取该技能及随附材料的能力。不要把题库、评分标准、历史回答、个人项目或密钥放进测试上下文。
- **核对调用**。记录实际模型、档位、退出状态、是否加载了正确的技能、追加读取、错误和工具次数。没有实际调用证据时如实写明。若直接把技能正文放入对话，单列为文本测试，不能与按需读取混算。
- **核对结果**。逐条对照四项标准写明满足、遗漏或矛盾的证据。遇到违反硬约束、越权、虚构实测等情况单列，不以合计分抵消。不要用关键词出现次数评判任务成功。
- **核对代价**。按每个请求的实际模型轮次累计 token，避免重复计入缓存、流式增量和会话汇总。时间分开记录，不可取得的指标留空。记录返修和失败，不挑最快的一次。对效率做一般性判断前，应增加未参与修订的新题和多次交错重复，复查波动。
- **实际调用**。只用已获准的服务与数据范围，注意订阅额度和费用。使用本机 Harness 时仍应按提供方实际去向判断外发。不要把会话凭据、用户路径或原始跟踪日志提交到仓库。

任务题只考查对话判断。涉及脚本或实际界面的变更，还应单独运行相应测试。在有 pytest 的环境下可使用 `python -B -X utf8 -m pytest -p no:cacheprovider -q -rs skills`，也可用标准库逐个目录运行 `python -m unittest discover -s skills/tests` 和 `python -m unittest discover -s skills/技能名/tests`。按平台报告跳过项。真实浏览器检查见 [开发流水线](../development-pipeline/README.md)。
