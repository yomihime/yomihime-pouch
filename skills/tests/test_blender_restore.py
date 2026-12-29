"""Offline restoration checks using small, synthetic upstream archives."""

from contextlib import ExitStack, redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile


SKILL = Path(__file__).resolve().parents[1] / "yomihime-blender-art"
SPEC = importlib.util.spec_from_file_location(
    "restore_blender", SKILL / "scripts/restore.py"
)
restore = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(restore)


class RestoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.dest = self.home / "skills"
        self.local = self.home / "source"
        shutil.copytree(SKILL, self.local)
        self.manifest = self.local / "external-skills.json"
        self.links = {
            "actor": "https://github.com/demo/actor",
            "core": "https://github.com/demo/tools/tree/main/skills/core",
            "cloth": "https://github.com/demo/tools/tree/main/skills/cloth",
        }
        self.entries = [
            {"name": name, "description": f"{name} 用途示例", "url": url}
            for name, url in self.links.items()
        ]
        self.manifest.write_text(json.dumps(self.entries), encoding="utf-8")
        self.revisions = {"demo/actor": "a" * 40, "demo/tools": "b" * 40}
        self.archives = {
            "demo/actor": {},
            "demo/tools": {
                "LICENSE": b"upstream license",
                "skills/excluded/SKILL.md": b"not selected",
            },
        }
        for name in self.links:
            repo, prefix = (
                ("demo/actor", "")
                if name == "actor"
                else ("demo/tools", f"skills/{name}/")
            )
            self.archives[repo][prefix + "SKILL.md"] = (
                f"---\nname: {name}\n---\n".encode()
            )
            self.archives[repo][prefix + "scripts/tool.py"] = (
                b"raise AssertionError('must not execute')\n"
            )
        self.receipt = self.dest / restore.RECEIPT
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.object(restore, "ROOT", self.local))
        stack.enter_context(patch.dict(os.environ, {"CODEX_HOME": str(self.home)}))
        self.downloads = stack.enter_context(
            patch.object(restore.urllib.request, "urlopen", side_effect=self.download)
        )

    def download(self, url, timeout):
        self.assertGreater(timeout, 0)
        prefix = "https://codeload.github.com/"
        self.assertTrue(url.startswith(prefix))
        repo, branch = url[len(prefix) :].split("/zip/")
        self.assertEqual(branch, "HEAD" if repo == "demo/actor" else "refs/heads/main")
        data = io.BytesIO()
        with zipfile.ZipFile(data, "w") as archive:
            archive.comment = self.revisions[repo].encode()
            for rel, content in self.archives[repo].items():
                # Preserve the test input even when ZipInfo normalizes Windows separators.
                member = zipfile.ZipInfo()
                member.filename = f"{repo.split('/')[1]}-{branch.split('/')[-1]}/{rel}"
                archive.writestr(member, content)
        data.seek(0)
        return data

    def cli(self, *args, status=0):
        output = io.StringIO()
        with (
            patch.object(sys, "argv", ["restore.py", *args]),
            redirect_stdout(output),
            redirect_stderr(output),
        ):
            self.assertEqual(restore.main(), status, output.getvalue())
        return output.getvalue()

    def grouped_catalog(self):
        entries = [
            item if item["name"] == "core" else dict(item, group="optional")
            for item in self.entries
        ]
        entries.append(
            {
                "group": "reference",
                "name": "lookdev",
                "description": "仅查原文",
                "url": "https://github.com/demo/notes/blob/main/skills/lookdev/SKILL.md",
            }
        )
        self.manifest.write_text(json.dumps(entries), encoding="utf-8")
        return entries

    def repository_catalog(self):
        entries = self.grouped_catalog()
        entries[-1].update(group="optional", layout="repository")
        self.manifest.write_text(json.dumps(entries), encoding="utf-8")
        self.revisions["demo/notes"] = "c" * 40
        self.archives["demo/notes"] = {
            "skills/lookdev/SKILL.md": (
                b"---\nname: lookdev\n---\n[Guide](../../docs/guide.md#start)\n"
                b"[Checks](../../research/checks.md)\n"
            ),
            "docs/guide.md": b"guide v1",
            "research/checks.md": b"checks v1",
            ".gitignore": b"temp",
            "LICENSE": b"author license",
            "examples/.gitkeep": b"",
        }
        return entries

    def test_real_catalog_has_no_bundled_external_skills(self):
        entries = restore.read_manifest(SKILL / "external-skills.json")
        names = {entry["name"] for entry in entries}
        self.assertIn("blender-clothing", names)
        self.assertIn("anime-character-3d", names)
        defaults = set(restore.selected_links(entries, None))
        self.assertTrue(
            {"blender-simulation", "blender-lighting-lookdev", "blender-geometry-nodes"}
            <= defaults
        )
        all_installs = set(restore.selected_links(entries, []))
        self.assertEqual(
            all_installs - defaults,
            {
                "blender-animation",
                "blender-texture-baking",
                "blender-game-optimization",
                "blender-export-pipelines",
                "blender-anime-npr-pbr-lookdev",
            },
        )
        self.assertEqual(names, all_installs)
        [lookdev] = [e for e in entries if e.get("layout") == "repository"]
        self.assertEqual(lookdev["name"], "blender-anime-npr-pbr-lookdev")
        self.assertTrue(lookdev["url"].endswith(f"/skills/{lookdev['name']}/SKILL.md"))
        self.assertEqual(restore.local_files(SKILL).keys(), restore.OWN_FILES)
        workflow = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        referenced = set(
            re.findall(r"`(blender-[a-z0-9-]+|anime-character-3d)`", workflow)
        )
        self.assertTrue(referenced.issubset(names), referenced - names)
        self.assertEqual(list(SKILL.rglob("SKILL.md")), [SKILL / "SKILL.md"])
        for entry in entries:
            url = entry["url"]
            self.assertRegex(entry["description"], r"[\u4e00-\u9fff]")
            self.assertTrue(url.startswith("https://github.com/"))
            self.assertNotRegex(url, r"[0-9a-f]{40}")

    def test_list_shows_every_description_and_link_without_installing(self):
        before = self.manifest.read_bytes()
        result = self.cli("--list")
        for item in self.entries:
            self.assertIn(
                f"| {item['name']} | {item['description']} | [GitHub]({item['url']}) |",
                result,
            )
        self.assertEqual(self.manifest.read_bytes(), before)
        self.downloads.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_list_groups_defaults_extras_and_original_reference_offline(self):
        entries = self.grouped_catalog()
        result = self.cli("--list")
        defaults, optional, reference = result.split("## ")[1:]
        self.assertIn("默认安装", defaults)
        self.assertIn("| core |", defaults)
        self.assertIn("可选安装", optional)
        self.assertIn("| cloth |", optional)
        self.assertIn("| actor |", optional)
        self.assertIn("仅供参考", reference)
        self.assertIn(entries[-1]["url"], reference)
        self.downloads.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_default_actions_exclude_optional_skills_and_references(self):
        self.grouped_catalog()
        self.cli("--install")
        self.assertEqual(self.cli("--check").count("present"), 2)
        self.cli("--check-updates")
        self.cli("--update")
        self.assertNotIn("cloth", self.cli("--fingerprints"))
        self.assertTrue(
            all(
                "/demo/tools/zip/" in call.args[0]
                for call in self.downloads.call_args_list
            )
        )
        self.assertEqual(set(restore.read_receipt(self.receipt)), {"core"})
        self.assertEqual(
            {p.name for p in self.dest.iterdir() if p.is_dir()}, {restore.SELF, "core"}
        )

    def test_add_one_or_all_extras_and_retain_unselected_receipts(self):
        self.grouped_catalog()
        self.cli("--install", "--with-optional", "cloth")
        self.assertEqual(self.downloads.call_count, 1)
        self.cli("--check", "--with-optional", "cloth")
        result = self.cli("--check", "--with-optional", status=1)
        self.assertIn("missing    actor", result)
        self.assertNotIn("lookdev", result)
        before = restore.read_receipt(self.receipt)
        self.assertEqual(set(before), {"core", "cloth"})
        self.cli("--install", "--with-optional")
        self.assertEqual(self.downloads.call_count, 2)
        self.cli("--check", "--with-optional", "actor", "cloth")
        self.assertEqual(set(restore.read_receipt(self.receipt)), set(self.links))
        self.assertFalse((self.dest / "lookdev").exists())
        self.archives["demo/tools"]["skills/cloth/extra.md"] = b"new file"
        self.assertIn("available  cloth", self.cli("--check-updates", status=1))
        self.cli("--check-updates", "--with-optional", "actor")
        self.cli("--update", "--with-optional", "actor")
        self.assertEqual(restore.read_receipt(self.receipt)["cloth"], before["cloth"])
        self.assertFalse((self.dest / "cloth/extra.md").exists())
        self.cli("--check-updates", "--with-optional", "cloth", status=1)
        self.cli("--update", "--with-optional", "cloth")
        self.assertEqual((self.dest / "cloth/extra.md").read_bytes(), b"new file")
        self.cli("--check", "--with-optional")

    def test_repository_keeps_original_layout_and_follows_document_only_updates(self):
        entries = self.repository_catalog()
        self.cli("--install")
        self.assertEqual(self.downloads.call_count, 1)
        self.cli("--install", "--with-optional", "lookdev")
        self.assertEqual(self.downloads.call_count, 2)
        repo = self.dest / "lookdev"
        self.assertEqual(restore.local_files(repo), self.archives["demo/notes"])
        self.assertFalse((self.dest / "docs").exists())
        entry = repo / "skills/lookdev/SKILL.md"
        self.assertEqual(
            (entry.parent / "../../docs/guide.md").read_bytes(), b"guide v1"
        )
        self.assertIn("present    lookdev", self.cli("--check"))
        before = restore.local_files(self.dest)
        self.revisions["demo/notes"] = "d" * 40
        self.archives["demo/notes"]["docs/guide.md"] = b"guide v2"
        self.cli("--install", "--with-optional", "lookdev")
        self.assertIn("available  lookdev", self.cli("--check-updates", status=1))
        self.assertEqual(restore.local_files(self.dest), before)
        self.assertIn("updated    lookdev", self.cli("--update"))
        self.assertEqual(restore.local_files(repo), self.archives["demo/notes"])
        updated = restore.read_receipt(self.receipt)
        self.assertEqual(set(updated), {"core", "lookdev"})
        self.assertEqual(updated["lookdev"]["commit"], "d" * 40)
        self.assertEqual(updated["lookdev"]["url"], entries[-1]["url"])
        [backup] = self.dest.glob(".blender-restore-*.zip")
        with zipfile.ZipFile(backup) as archive:
            self.assertEqual(archive.read("lookdev/docs/guide.md"), b"guide v1")
            self.assertEqual(archive.read(restore.RECEIPT), before[restore.RECEIPT])
        self.cli("--check-updates")
        self.cli("--check")

    def test_untracked_or_removed_optional_repository_is_not_implicitly_restored(self):
        self.repository_catalog()
        self.cli("--install", "--with-optional", "lookdev")
        repo = self.dest / "lookdev"
        repo.rename(self.home / "removed")
        self.downloads.reset_mock()
        self.cli("--update")
        self.assertFalse(repo.exists())
        self.assertEqual(self.downloads.call_count, 1)
        self.cli("--check", "--with-optional", "lookdev", status=1)
        self.receipt.write_text(
            json.dumps({"core": restore.read_receipt(self.receipt)["core"]}),
            encoding="utf-8",
        )
        repo.mkdir()
        (repo / "notes.txt").write_bytes(b"my own folder")
        self.downloads.reset_mock()
        self.cli("--update")
        self.assertEqual(self.downloads.call_count, 1)
        self.assertEqual(restore.local_files(repo), {"notes.txt": b"my own folder"})

    def test_repository_rejects_lost_documents_or_extra_skills_before_replacement(self):
        self.repository_catalog()
        self.cli("--install", "--with-optional", "lookdev")
        before = restore.local_files(self.dest)
        notes = self.archives["demo/notes"]
        key = "skills/lookdev/SKILL.md"
        for changes in (
            {"SKILL.md": notes[key]},
            {"skills/other/SKILL.md": notes[key]},
            {"../escape": b"outside"},
            {key: b"---\nname: another\n---\n"},
            {key: notes[key] + b"[outside](../../../docs/outside.md)"},
        ):
            with self.subTest(changes=changes), patch.dict(notes, changes):
                self.cli("--update", status=2)
                self.assertEqual(restore.local_files(self.dest), before)
        del notes["docs/guide.md"]
        self.assertIn("missing repository document", self.cli("--update", status=2))
        self.assertEqual(restore.local_files(self.dest), before)

    def test_repository_local_edits_in_research_are_preserved(self):
        self.repository_catalog()
        self.cli("--install", "--with-optional", "lookdev")
        (self.dest / "lookdev/research/checks.md").write_bytes(b"private annotation")
        before = restore.local_files(self.dest)
        self.downloads.reset_mock()
        self.assertIn("conflict   lookdev", self.cli("--update", status=2))
        self.assertEqual(restore.local_files(self.dest), before)
        self.downloads.assert_not_called()

    def test_whole_repository_requires_explicit_layout_and_entrypoint(self):
        lookdev = self.repository_catalog()[-1]
        for changed in (
            {"group": "reference"},
            {"layout": "skill"},
            {"layout": "repo"},
            {"url": self.links["core"]},
            {"url": self.links["actor"]},
            {"url": lookdev["url"].replace("SKILL.md", "README.md")},
            {"url": lookdev["url"].replace("skills/", "../")},
        ):
            with self.subTest(changed=changed):
                self.manifest.write_text(
                    json.dumps([dict(lookdev, **changed)]), encoding="utf-8"
                )
                self.cli("--install", "--with-optional", status=2)
        self.downloads.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_never_treat_reference_default_or_typo_as_optional(self):
        self.grouped_catalog()
        for name in ("lookdev", "core", "clot"):
            with self.subTest(name=name):
                self.assertIn(
                    "not an optional skill",
                    self.cli("--install", "--with-optional", "cloth", name, status=2),
                )
        self.downloads.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_invalid_group_and_reference_do_not_fall_back_to_install(self):
        entries = self.grouped_catalog()
        for item in (
            dict(entries[0], group="optionl"),
            dict(entries[0], group="reference"),
            dict(entries[-1], url="https://github.com/demo/notes/blob/main/../read.md"),
            dict(
                entries[-1], url="https://github.com.example/demo/notes/blob/main/a.md"
            ),
        ):
            with self.subTest(item=item):
                self.manifest.write_text(json.dumps([item]), encoding="utf-8")
                self.cli("--install", "--with-optional", status=2)
        self.downloads.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_invalid_catalog_stops_before_network_or_writes(self):
        item = self.entries[0]
        for entries in (
            [],
            self.links,
            [{"name": item["name"], "url": item["url"]}],
            [dict(item, description="   ")],
            [item, dict(item, name="another")],
            [item, dict(item, url=self.links["core"])],
        ):
            with self.subTest(entries=entries):
                self.manifest.write_text(json.dumps(entries), encoding="utf-8")
                self.cli("--install", status=2)
        self.downloads.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_check_only_missing_does_not_create_or_connect(self):
        self.assertEqual(self.cli(status=1).count("missing"), 4)
        self.cli("--check", status=1)
        self.downloads.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_copy_only_own_resources_and_preserve_unrelated_skills(self):
        extra = self.local / "notes.txt"
        extra.write_bytes(b"private draft")
        other = self.dest / "other" / "SKILL.md"
        other.parent.mkdir(parents=True)
        other.write_bytes(b"existing unrelated skill")
        self.cli("--install")
        self.assertFalse((self.dest / restore.SELF / extra.name).exists())
        self.assertEqual(other.read_bytes(), b"existing unrelated skill")
        self.assertEqual(extra.read_bytes(), b"private draft")

    def test_missing_own_file_or_duplicate_manifest_key_prevents_install(self):
        resource = self.local / "references/restore.md"
        resource.rename(self.home / "outside.md")
        self.assertIn("incomplete", self.cli("--install", status=2))
        self.manifest.write_text('{"sources": [], "sources": []}', encoding="utf-8")
        self.assertIn("duplicate key", self.cli("--install", status=2))
        self.downloads.assert_not_called()
        self.assertFalse(self.dest.exists())

    def test_clean_restore_uses_one_archive_per_source_and_skips_existing(self):
        self.cli("--install")
        self.assertEqual(self.downloads.call_count, 2)
        self.assertEqual(
            {p.name for p in self.dest.iterdir() if p.is_dir()},
            {restore.SELF, "core", "cloth", "actor"},
        )
        self.assertEqual((self.dest / "core/LICENSE").read_bytes(), b"upstream license")
        installed = restore.read_json(self.receipt)
        self.assertEqual(installed["actor"]["commit"], "a" * 40)
        self.assertEqual(installed["core"]["url"], self.links["core"])
        self.assertEqual(installed["core"]["commit"], "b" * 40)
        self.assertFalse((self.dest / "actor/LICENSE").exists())
        self.assertTrue((self.dest / restore.SELF / "scripts/restore.py").is_file())
        cache = self.dest / "actor/scripts/__pycache__"
        cache.mkdir()
        (cache / "generated.pyc").write_bytes(b"local")
        self.downloads.reset_mock()
        self.assertEqual(self.cli("--check").count("present"), 4)
        self.cli("--install")
        self.downloads.assert_not_called()

    def test_install_from_own_installed_copy_with_one_companion_missing(self):
        self.cli("--install")
        self.downloads.reset_mock()
        old = self.dest / "actor"
        old.rename(self.home / "old-actor")
        with patch.object(restore, "ROOT", self.dest / restore.SELF):
            self.cli("--install")
            self.cli("--check")
        self.assertEqual(self.downloads.call_count, 1)
        self.assertIn("/demo/actor/zip/", self.downloads.call_args.args[0])

    def test_explicit_destination_and_preservation_of_local_changes(self):
        other = self.home / "custom skills"
        self.cli("--install", "--dest", str(other))
        self.assertFalse(self.dest.exists())
        custom = other / "cloth/scripts/tool.py"
        custom.write_bytes(b"local edit")
        self.downloads.reset_mock()
        self.assertIn("conflict", self.cli("--install", "--dest", str(other), status=2))
        self.assertEqual(custom.read_bytes(), b"local edit")
        self.downloads.assert_not_called()

    def test_download_failure_or_wrong_skill_publishes_nothing(self):
        self.archives["demo/tools"]["skills/core/SKILL.md"] = b"not a skill"
        self.assertIn("SKILL.md", self.cli("--install", status=2))
        self.assertFalse(self.dest.exists())
        self.downloads.side_effect = OSError("offline")
        self.assertIn("offline", self.cli("--install", status=2))
        self.assertFalse(self.dest.exists())

    def test_refuses_traversal_nested_skills_and_linked_files(self):
        actor = self.archives["demo/actor"]
        link = zipfile.ZipInfo("actor-HEAD/scripts/link")
        link.external_attr = 0o120777 << 16
        for rel in (
            "../escape",
            "C:/outside",
            "a\\outside",
            "extra/SKILL.md",
            "skill.MD",
        ):
            with self.subTest(rel=rel):
                actor[rel] = b"untrusted"
                self.cli("--install", status=2)
                self.assertFalse(self.dest.exists())
                del actor[rel]
        with zipfile.ZipFile(io.BytesIO(), "w") as archive:
            archive.writestr(link, "elsewhere")
            with self.assertRaisesRegex(ValueError, "linked"):
                restore.package(archive, "actor-HEAD/", "", "actor")

    def test_rejects_invalid_original_links_before_connecting(self):
        for url in [
            "https://github.com.example/demo/tools",
            "https://github.com/demo/tools/tree/main/../elsewhere",
            "https://github.com/demo/tools/blob/main/skills/core/SKILL.md",
            "https://github.com/demo/tools/tree/../skills/core",
            "file:///tmp/skill",
        ]:
            with self.subTest(url=url):
                self.manifest.write_text(
                    json.dumps([dict(self.entries[1], url=url)]), encoding="utf-8"
                )
                self.cli("--install", status=2)
        self.downloads.assert_not_called()

    def test_fingerprints_are_review_only(self):
        before = self.manifest.read_bytes()
        result = self.cli("--fingerprints")
        self.assertRegex(result, r"cloth [a-f0-9]{64}")
        self.assertEqual(self.manifest.read_bytes(), before)
        self.assertFalse(self.dest.exists())

    def test_updates_only_the_changed_folder_and_keeps_a_backup(self):
        self.cli("--install")
        before = restore.local_files(self.dest)
        old_receipt = restore.read_json(self.receipt)
        self.revisions["demo/tools"] = "c" * 40
        self.archives["demo/tools"]["skills/cloth/scripts/tool.py"] = b"new cloth"
        self.cli("--install")
        result = self.cli("--check-updates", status=1)
        self.assertIn("available  cloth", result)
        self.assertIn("current    core", result)
        self.assertEqual(restore.local_files(self.dest), before)
        result = self.cli("--update")
        self.assertEqual(result.count("updated "), 1)
        self.assertEqual(
            (self.dest / "cloth/scripts/tool.py").read_bytes(), b"new cloth"
        )
        after = restore.read_json(self.receipt)
        self.assertEqual(after["core"], old_receipt["core"])
        self.assertEqual(after["cloth"]["commit"], "c" * 40)
        [backup] = list(self.dest.glob(".blender-restore-*.zip"))
        with zipfile.ZipFile(backup) as archive:
            self.assertEqual(
                archive.read("cloth/scripts/tool.py"), before["cloth/scripts/tool.py"]
            )
            self.assertEqual(archive.read(restore.RECEIPT), before[restore.RECEIPT])
        self.cli("--check")
        self.cli("--check-updates")
        self.cli("--update")
        self.assertEqual(list(self.dest.glob(".blender-restore-*.zip")), [backup])

    def test_fresh_install_follows_upstream_without_editing_the_catalog(self):
        self.cli("--install")
        original = self.manifest.read_bytes()
        self.revisions["demo/actor"] = "d" * 40
        self.archives["demo/actor"]["new.md"] = b"revision two"
        alternative = self.home / "new install"
        self.cli("--install", "--dest", str(alternative))
        self.assertEqual((alternative / "actor/new.md").read_bytes(), b"revision two")
        self.assertEqual(self.manifest.read_bytes(), original)
        self.assertFalse((self.dest / "actor/new.md").exists())

    def test_unrelated_upstream_commit_is_not_a_skill_update(self):
        self.cli("--install")
        self.revisions["demo/tools"] = "d" * 40
        self.archives["demo/tools"]["notes.md"] = b"unrelated change"
        before = self.receipt.read_bytes()
        self.cli("--check-updates")
        self.cli("--update")
        self.assertEqual(self.receipt.read_bytes(), before)
        self.assertFalse(list(self.dest.glob("*.zip")))

    def test_untracked_files_require_full_match_while_local_changes_are_protected(self):
        self.cli("--install")
        self.receipt.rename(self.home / "moved-record")
        self.assertIn("untracked", self.cli("--check", status=1))
        self.cli("--check-updates", status=1)
        self.assertFalse(self.receipt.exists())
        self.cli("--install")
        self.cli("--check")
        extra = self.dest / "core/local.txt"
        extra.write_bytes(b"keep")
        self.downloads.reset_mock()
        self.cli("--update", status=2)
        self.downloads.assert_not_called()
        self.receipt.rename(self.home / "second-record")
        self.assertIn("untracked local copy differs", self.cli("--update", status=2))
        self.assertEqual(extra.read_bytes(), b"keep")
        self.assertFalse(self.receipt.exists())

    def test_rejects_unexpected_source_change_and_git_checkout(self):
        self.cli("--install")
        original = self.receipt.read_bytes()
        records = restore.read_json(self.receipt)
        records["core"]["url"] = "https://github.com/demo/something-else"
        self.receipt.write_text(json.dumps(records), encoding="utf-8")
        self.assertIn("conflict", self.cli("--update", status=2))
        self.receipt.write_bytes(original)
        (self.dest / "core/.git").mkdir()
        self.assertIn("Git checkout", self.cli("--update", status=2))

    def test_write_failure_restores_originals(self):
        self.cli("--install")
        before = restore.local_files(self.dest)
        self.archives["demo/tools"]["skills/core/extra.md"] = b"new file"
        self.archives["demo/tools"]["skills/cloth/extra.md"] = b"new file"
        with patch.object(Path, "replace", side_effect=OSError("receipt write failed")):
            self.assertIn("receipt write failed", self.cli("--update", status=2))
        for path, data in before.items():
            self.assertEqual((self.dest / path).read_bytes(), data)
        self.assertFalse((self.dest / "core/extra.md").exists())
        self.assertFalse((self.dest / "cloth/extra.md").exists())
        self.cli("--check")

    def test_missing_revision_fails_before_publish(self):
        self.revisions["demo/tools"] = ""
        self.assertIn("missing archive revision", self.cli("--install", status=2))
        self.assertFalse(self.dest.exists())

    def test_preserves_a_receipt_changed_while_downloading(self):
        self.cli("--install")
        replacement = restore.read_json(self.receipt)
        replacement["core"]["commit"] = "c" * 40
        self.archives["demo/tools"]["skills/cloth/new.md"] = b"new"

        def simultaneous_change(url, timeout):
            self.receipt.write_text(json.dumps(replacement), encoding="utf-8")
            return self.download(url, timeout)

        self.downloads.side_effect = simultaneous_change
        self.assertIn("record changed", self.cli("--update", status=2))
        self.assertFalse((self.dest / "cloth/new.md").exists())
        self.assertEqual(restore.read_json(self.receipt), replacement)
