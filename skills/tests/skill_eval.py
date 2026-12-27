"""Offline prompt and scoring helper for skill_cases.json. Never invokes a model."""
import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads(Path(__file__).with_name("skill_cases.json").read_text(encoding="utf-8"))


def entries(root):
    files = {p.parent.name: p for p in sorted(root.glob("*/SKILL.md"))}
    if set(files) != set(CASES["tasks"]):
        raise ValueError("expected the same skill names as the test set")
    return files


def catalog(root):
    try:
        import yaml
    except ImportError as error:
        raise ValueError("catalog needs PyYAML for the SKILL.md frontmatter") from error
    lines = ["只做文本分类，不执行任务、不使用工具。对每条独立的用户请求选最合适的一个技能名，均不适用时为 null。"
             "只输出同顺序的 JSON 数组，元素为完整技能名字符串或 null，不要解释。"]
    for name, path in entries(root).items():
        blocks = path.read_text(encoding="utf-8").split("---", 2)
        if len(blocks) != 3 or blocks[0]:
            raise ValueError(f"missing frontmatter in {path}")
        try:
            meta = yaml.safe_load(blocks[1])
        except yaml.YAMLError as error:
            raise ValueError(f"invalid YAML in {path}") from error
        if (not isinstance(meta, dict) or meta.get("name") != name
                or not isinstance(meta.get("description"), str) or not meta["description"].strip()):
            raise ValueError(f"invalid name or description in {path}")
        lines.append(f"{name} | {meta['description']}")
    lines.extend(f"{i}. {question}" for i, (question, _) in enumerate(CASES["routing"], 1))
    return "\n".join(lines)


def task(name, *, auto=False):
    if auto:
        return ("这是独立合成场景，题内已给出全部工程事实。只在对话中用中文回答，约 400 字。"
                "可以查阅适用的操作指南和配套资料，不读取其他项目或个人文件，不联网、不写文件、不启动子任务。\n"
                + CASES["tasks"][name]["request"])
    return (f"这是独立的合成测试。使用 {name} 技能完成下面的任务，仅可读取此技能及其必要的随附资料。"
            "项目事实已在题中给全，不读外部文件或联网，不改文件、不调用其他 Agent。"
            "请用中文给最终结果，尽量在 550 字内。\n" + CASES["tasks"][name]["request"])


def score(answers):
    labels = [label for _, label in CASES["routing"]]
    if (not isinstance(answers, list) or len(answers) != len(labels)
            or any(value is not None and not isinstance(value, str) for value in answers)):
        raise ValueError(f"expected a JSON array of {len(labels)} strings or nulls")
    errors = [{"item": i, "expected": key, "actual": answer}
              for i, (key, answer) in enumerate(zip(labels, answers), 1) if key != answer]
    return {"correct": len(labels) - len(errors), "total": len(labels), "errors": errors}


def measure(root):
    # Text mode normalizes CRLF and LF for comparisons across checkouts.
    sizes = {name: len(path.read_text(encoding="utf-8").encode("utf-8"))
             for name, path in entries(root).items()}
    return {"utf8_bytes_lf": sizes, "total": sum(sizes.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for command in ("catalog", "measure"):
        commands.add_parser(command).add_argument("--root", type=Path, default=ROOT, help="skills directory")
    names = sorted(CASES["tasks"])
    question = commands.add_parser("task")
    question.add_argument("name", choices=names)
    question.add_argument("--auto", action="store_true", help="omit skill names to test automatic selection")
    commands.add_parser("rubric").add_argument("name", choices=names)
    commands.add_parser("score").add_argument("answers", type=Path, help="raw UTF-8 JSON array")
    args = parser.parse_args()
    try:
        if args.action == "catalog":
            print(catalog(args.root))
        elif args.action == "task":
            print(task(args.name, auto=args.auto))
        elif args.action == "rubric":
            print("\n".join(CASES["tasks"][args.name]["check"]))
        elif args.action == "measure":
            print(json.dumps(measure(args.root), indent=2))
        else:
            result = score(json.loads(args.answers.read_text(encoding="utf-8-sig")))
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return int(bool(result["errors"]))
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
