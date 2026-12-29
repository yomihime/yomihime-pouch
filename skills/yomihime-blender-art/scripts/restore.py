"""Install or update Blender skills from their upstream GitHub links. Python 3.9+."""

import argparse
import hashlib
from http.client import HTTPException
import io
import json
import os
from pathlib import Path
import posixpath
import re
import stat
import sys
import tempfile
import urllib.request
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SELF = "yomihime-blender-art"
RECEIPT = f".{SELF}.json"
GROUPS = {
    "default": "默认安装",
    "optional": "可选安装 · 动画、VRChat 与角色试光（`--with-optional`）",
    "reference": "仅供参考 · 不安装",
}
ACTIONS = {
    "list": "show names, descriptions and original links without accessing the network",
    "check": "inspect local files and install receipts offline (default)",
    "install": "get missing skills from their original URLs, leaving known copies alone",
    "check-updates": "compare installed skills with upstream without writing",
    "update": "back up and refresh clean external skills, install missing ones",
    "fingerprints": "print current upstream digests without installing",
}
OWN_FILES = {
    "SKILL.md",
    "LICENSE",
    "agents/openai.yaml",
    "external-skills.json",
    "references/restore.md",
    "scripts/restore.py",
}


def safe_path(value):
    """Allow ordinary relative filenames on both Windows and POSIX."""
    for part in value.split("/"):
        if (
            not re.fullmatch(r"[\w.-]+", part)
            or part.endswith(".")
            or part.casefold() == ".git"
        ):
            raise ValueError(f"unsafe package path: {value!r}")
    return value


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key in JSON")
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def source(url):
    """Resolve the archive, directory to copy and skill path within that directory."""
    match = re.fullmatch(
        r"https://github\.com/([\w.-]+/[\w.-]+)(?:/(tree|blob)/([\w.-]+)/([\w./-]+))?",
        url,
    )
    if not match:
        raise ValueError(f"expected a GitHub repository, directory or SKILL.md: {url}")
    repo, kind, branch, path = match.groups()
    ref = "refs/heads/" + safe_path(branch) if branch else "HEAD"
    key = safe_path(repo), ref
    if kind == "blob":
        if not path.endswith("/SKILL.md"):
            raise ValueError(f"expected a nested SKILL.md link: {url}")
        return key, "", safe_path(path)
    return key, safe_path(path) + "/" if path else "", "SKILL.md"


def read_manifest(path):
    entries = read_json(path)
    if not isinstance(entries, list) or not entries:
        raise ValueError("expected a nonempty list of skills")
    names, urls = set(), set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) - {"group", "layout"} != {
            "name",
            "description",
            "url",
        }:
            raise ValueError(
                "expected name, description, url and optional group/layout"
            )
        name, description, url = entry["name"], entry["description"], entry["url"]
        group = entry.get("group", "default")
        if group not in GROUPS:
            raise ValueError(f"unknown group for {name}: {group}")
        if not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", name) or name == SELF:
            raise ValueError(f"invalid skill: {name}")
        if not isinstance(description, str) or not description.strip():
            raise ValueError(f"missing description: {name}")
        if group == "reference":
            if "layout" in entry:
                raise ValueError(f"reference has no install layout: {name}")
            match = re.fullmatch(
                r"https://github\.com/([\w.-]+/[\w.-]+/blob/[\w.-]+/[\w./-]+\.md)", url
            )
            if not match:
                raise ValueError(f"expected a GitHub document link: {url}")
            safe_path(match[1])
        else:
            _, _, entrypoint = source(url)
            layout = "skill" if entrypoint == "SKILL.md" else "repository"
            if entry.get("layout", "skill") != layout:
                raise ValueError(f"link requires layout={layout}: {name}")
        if name in names or url in urls:
            raise ValueError(f"duplicate skill name or URL: {name}")
        names.add(name)
        urls.add(url)
    return entries


def show_catalog(entries):
    for group, title in GROUPS.items():
        rows = [e for e in entries if e.get("group", "default") == group]
        if not rows:
            continue
        print(f"## {title}\n")
        print("| 技能名称 | 用途 | 原作者链接 |")
        print("| --- | --- | --- |")
        for entry in rows:
            description = " ".join(entry["description"].splitlines()).replace(
                "|", r"\|"
            )
            print(f"| {entry['name']} | {description} | [GitHub]({entry['url']}) |")
        print()


def selected_links(entries, optional):
    """Omitting the option selects defaults. An empty argument list adds all extras."""
    extras = {e["name"] for e in entries if e.get("group") == "optional"}
    selected = set() if optional is None else set(optional) or extras
    unknown = selected - extras
    if unknown:
        raise ValueError(f"not an optional skill: {', '.join(sorted(unknown))}")
    return {
        e["name"]: e["url"]
        for e in entries
        if e.get("group", "default") == "default" or e["name"] in selected
    }


def read_receipt(path):
    if path.is_symlink():
        raise ValueError(f"linked receipt: {path}")
    records = read_json(path) if path.exists() else {}
    if not isinstance(records, dict):
        raise ValueError(f"expected a JSON object: {path}")
    for name, record in records.items():
        if not isinstance(record, dict) or not re.fullmatch(
            "[0-9a-f]{40}", record.get("commit", "")
        ):
            raise ValueError(f"invalid installation record: {name}")
    return records


def digest(files):
    tree = hashlib.sha256()
    for path, data in sorted(files.items()):
        tree.update(path.encode("utf-8") + b"\0" + hashlib.sha256(data).digest())
    return tree.hexdigest()


def local_files(root, include=None):
    files = {}

    def visit(path):
        info = path.lstat()
        reparse = (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        )
        if stat.S_ISLNK(info.st_mode) or reparse:
            raise ValueError(f"linked path, inspect manually: {path}")
        if stat.S_ISDIR(info.st_mode):
            for child in path.iterdir():
                if child.name.casefold() == ".git" and include is None:
                    raise ValueError(
                        f"keep Git checkout under its own management: {path}"
                    )
                if child.name == "__pycache__":
                    continue
                if include is not None:
                    rel = child.relative_to(root).as_posix()
                    if rel not in include and not any(
                        item.startswith(rel + "/") for item in include
                    ):
                        continue
                visit(child)
        elif stat.S_ISREG(info.st_mode):
            files[path.relative_to(root).as_posix()] = path.read_bytes()
        else:
            raise ValueError(f"unexpected file type: {path}")

    visit(root)
    return files


def fetch(repo, ref):
    url = f"https://codeload.github.com/{repo}/zip/{ref}"
    with urllib.request.urlopen(url, timeout=60) as response:
        return zipfile.ZipFile(io.BytesIO(response.read()))


def package(archive, root, folder, name, entrypoint="SKILL.md"):
    prefix = root + folder
    files = {}
    seen = set()
    for member in archive.infolist():
        if member.is_dir() or not member.filename.startswith(prefix):
            continue
        if member.orig_filename != member.filename:
            raise ValueError(f"noncanonical archive filename: {member.orig_filename!r}")
        rel = safe_path(member.filename[len(prefix) :])
        if rel.casefold() in seen or stat.S_ISLNK(member.external_attr >> 16):
            raise ValueError(f"duplicate or linked file: {rel}")
        if posixpath.basename(rel).casefold() == "skill.md" and rel != entrypoint:
            raise ValueError(f"unexpected skill entry: {rel}")
        seen.add(rel.casefold())
        files[rel] = archive.read(member)
    if "license" not in seen and root + "LICENSE" in archive.namelist():
        license_file = archive.getinfo(root + "LICENSE")
        if stat.S_ISLNK(license_file.external_attr >> 16):
            raise ValueError("linked repository license")
        files["LICENSE"] = archive.read(license_file)
    text = files.get(entrypoint, b"").decode("utf-8-sig")
    metadata = text.splitlines()
    if not metadata or metadata[0] != "---" or "---" not in metadata[1:]:
        raise ValueError(f"missing or mismatched SKILL.md for {name}")
    declared = [
        line[5:].strip().strip("'\"")
        for line in metadata[1 : metadata.index("---", 1)]
        if line.startswith("name:")
    ]
    if declared != [name]:
        raise ValueError(f"mismatched SKILL.md name for {name}")
    if entrypoint != "SKILL.md":
        # Check relative Markdown references against the snapshot, never the host.
        for link in re.findall(r"\]\((\.\.?/[^)#?\s]+\.md)(?:#[^)\s]*)?\)", text):
            target = posixpath.normpath(
                posixpath.join(posixpath.dirname(entrypoint), link)
            )
            if target not in files:
                raise ValueError(f"missing repository document for {name}: {link}")
    return files


def upstream(links, needed):
    groups = {}
    for name, url in links.items():
        if name in needed:
            key, folder, entrypoint = source(url)
            groups.setdefault(key, {})[name] = (folder, entrypoint)
    for (repo, ref), folders in groups.items():
        with fetch(repo, ref) as archive:
            # GitHub records the resolved revision in the archive's ZIP comment.
            commit = archive.comment.decode("ascii")
            if not re.fullmatch("[0-9a-f]{40}", commit):
                raise ValueError(f"missing archive revision for {repo}")
            root = repo.split("/")[1] + "-" + ref.split("/")[-1] + "/"
            print(f"upstream   https://github.com/{repo}/commit/{commit}")
            for name, (folder, entrypoint) in folders.items():
                yield name, package(archive, root, folder, name, entrypoint), commit


def publish(dest, pending, current, previous, records):
    """Stage the whole batch first. Keep changed originals in a recovery ZIP."""
    dest.mkdir(parents=True, exist_ok=True)
    receipt = dest / RECEIPT
    with tempfile.TemporaryDirectory(dir=dest, prefix=".blender-restore-") as temp:
        stage = Path(temp)
        for name, files in pending.items():
            for rel, data in files.items():
                target = stage / "new" / name / safe_path(rel)
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as stream:
                    stream.write(data)
        if records != previous:
            (stage / RECEIPT).write_text(
                json.dumps(records, indent=2) + "\n", encoding="utf-8"
            )
        changes = [name for name in pending if name in current]
        if changes:
            backup = dest / (stage.name + ".zip")
            with zipfile.ZipFile(backup, "x", zipfile.ZIP_DEFLATED) as archive:
                archive.write(receipt, RECEIPT)
                for name in changes:
                    for path, data in local_files(dest / name).items():
                        archive.writestr(name + "/" + path, data)
            print(f"backup     {backup}")
        (stage / "old").mkdir()
        installed = []
        try:
            for name, files in pending.items():
                target = dest / name
                if name in changes:
                    if digest(local_files(target)) != current[name]:
                        raise ValueError(f"modified during update: {target}")
                    target.rename(stage / "old" / name)
                if os.path.lexists(target):
                    raise FileExistsError(
                        f"destination appeared during restore: {target}"
                    )
                (stage / "new" / name).rename(target)
                installed.append(name)
                if digest(local_files(target)) != digest(files):
                    raise ValueError(f"post-install mismatch: {name}")
            if records != previous:
                if read_receipt(receipt) != previous:
                    raise ValueError("installation record changed during restore")
                (stage / RECEIPT).replace(receipt)
        except BaseException:
            for name in reversed(installed):
                (dest / name).rename(stage / "new" / name)
            for old in (stage / "old").iterdir():
                old.rename(dest / old.name)
            raise
        for name in installed:
            print(f"{'updated' if name in changes else 'installed':<11}{name}")


def run(dest, action="check", optional=None):
    if action not in ACTIONS:
        raise ValueError(f"unknown restore action: {action}")
    entries = read_manifest(ROOT / "external-skills.json")
    if action == "list":
        show_catalog(entries)
        return 0
    links = selected_links(entries, optional)
    if action == "fingerprints":
        for name, files, _ in upstream(links, links):
            print(name, digest(files))
        return 0

    own = local_files(ROOT, OWN_FILES)
    if (
        own.keys() != OWN_FILES
        or f"name: {SELF}".encode() not in own["SKILL.md"].splitlines()
    ):
        raise ValueError("incomplete local skill")
    if dest.is_relative_to(ROOT):
        raise ValueError("choose the parent skills directory, outside the source skill")
    print(f"skills directory: {dest}")
    receipt = dest / RECEIPT
    previous = read_receipt(receipt)
    if optional is None and action in {"check", "check-updates", "update"}:
        # Follow installed extras without discovering or reinstalling unselected ones.
        for entry in entries:
            name = entry["name"]
            if (
                entry.get("group") == "optional"
                and name in previous
                and os.path.lexists(dest / name)
            ):
                links[name] = entry["url"]
    records = previous.copy()
    current = {}
    missing = set()
    unknown = set()
    conflicts = []
    for name in [SELF, *links]:
        target = dest / name
        if not os.path.lexists(target):
            print(f"missing    {name}")
            missing.add(name)
            continue
        current[name] = digest(local_files(target))
        if name == SELF:
            clean = current[name] == digest(own)
        elif name not in previous:
            print(f"untracked  {name}")
            unknown.add(name)
            continue
        else:
            entry = previous[name]
            clean = entry["url"] == links[name] and entry["sha256"] == current[name]
        if not clean:
            print(f"conflict   {name}")
            conflicts.append(name)
        elif action in {"check", "install"} or name == SELF:
            print(f"present    {name}")
    if conflicts:
        raise ValueError(
            "local differences or source changes preserved, nothing written"
        )
    if action == "check":
        return int(bool(missing or unknown))

    needed = missing | unknown if action == "install" else set(links)
    pending = {SELF: own} if SELF in missing else {}
    for name, files, commit in upstream(links, needed):
        checksum = digest(files)
        if name in unknown and checksum != current[name]:
            raise ValueError(
                f"untracked local copy differs from upstream, preserved: {name}"
            )
        if current.get(name) != checksum:
            pending[name] = files
            if name in current:
                print(
                    f"available  {name}  {previous[name]['commit'][:10]} -> {commit[:10]}  {links[name]}"
                )
        elif name in unknown:
            print(f"identical  {name} (no receipt)")
        else:
            print(f"current    {name}")
            continue
        records[name] = {"url": links[name], "commit": commit, "sha256": checksum}

    if action == "check-updates":
        return int(bool(pending or unknown))
    if pending or records != previous:
        publish(dest, pending, current, previous, records)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    actions = parser.add_mutually_exclusive_group()
    for action, help_text in ACTIONS.items():
        actions.add_argument(
            "--" + action,
            dest="action",
            action="store_const",
            const=action,
            help=help_text,
        )
    parser.set_defaults(action="check")
    parser.add_argument(
        "--with-optional",
        nargs="*",
        metavar="NAME",
        help=(
            "include all extras or just the named ones alongside defaults. "
            "Without this option, checks and updates follow already installed, "
            "recorded extras. New installs use defaults only."
        ),
    )
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    parser.add_argument(
        "--dest",
        type=Path,
        default=home / "skills",
        help="parent directory of installed skills",
    )
    args = parser.parse_args()
    try:
        return run(args.dest.expanduser().resolve(), args.action, args.with_optional)
    except (
        KeyError,
        TypeError,
        ValueError,
        OSError,
        HTTPException,
        zipfile.BadZipFile,
    ) as error:
        print(f"restore failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
