"""Offline checks for the comparison harness and its inputs, not LLM judgments."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import skill_eval as ev


HAS_YAML = importlib.util.find_spec("yaml") is not None


class EvalTests(unittest.TestCase):
    def test_every_skill_has_a_separate_task_and_routing_controls(self):
        files = ev.entries(ev.ROOT)
        questions, labels = zip(*ev.CASES["routing"])
        self.assertEqual(len(set(questions)), len(questions))
        self.assertEqual(set(labels), set(files) | {None})
        self.assertGreaterEqual(labels.count(None), len(files))
        for name in files:
            with self.subTest(skill=name):
                self.assertGreaterEqual(labels.count(name), 2)
                prompt = ev.task(name)
                sample = ev.CASES["tasks"][name]
                self.assertIn(name, prompt)
                self.assertTrue(prompt.endswith(sample["request"]))
                self.assertEqual(len(set(sample["check"])), 4)
                for criterion in sample["check"]:
                    self.assertNotIn(criterion, prompt)

    def test_auto_task_keeps_the_request_without_names_or_rubrics(self):
        for name, sample in ev.CASES["tasks"].items():
            with self.subTest(skill=name):
                prompt = ev.task(name, auto=True)
                self.assertTrue(prompt.endswith(sample["request"]))
                for label in ev.CASES["tasks"]:
                    self.assertNotIn(label, prompt)
                for criterion in sample["check"]:
                    self.assertNotIn(criterion, prompt)
                self.assertIn("不写文件", prompt)

    @unittest.skipUnless(HAS_YAML, "catalog needs PyYAML")
    def test_catalog_contains_only_metadata_and_unlabelled_requests(self):
        import yaml

        lines = ev.catalog(ev.ROOT).splitlines()[1:]
        files = ev.entries(ev.ROOT)
        for name, file in files.items():
            front = yaml.safe_load(file.read_text(encoding="utf-8").split("---", 2)[1])
            self.assertEqual(lines.pop(0), f"{name} | {front['description']}")
            agent = yaml.safe_load((file.parent / "agents/openai.yaml").read_text(encoding="utf-8"))
            interface = agent["interface"]
            self.assertIn("$" + name, interface["default_prompt"])
            for key in ("short_description", "display_name"):
                self.assertTrue(interface[key].strip())
        self.assertEqual(lines, [f"{i}. {q}" for i, (q, _) in enumerate(ev.CASES["routing"], 1)])

    def test_exact_scoring_preserves_order_and_negative_controls(self):
        labels = [key for _, key in ev.CASES["routing"]]
        self.assertEqual(ev.score(labels), {"correct": len(labels), "total": len(labels), "errors": []})
        negative = labels.index(None)
        labels[negative] = "null"
        labels[0] = "missing"
        result = ev.score(labels)
        self.assertEqual(result["correct"], len(labels) - 2)
        self.assertEqual([e["item"] for e in result["errors"]], [1, negative + 1])
        for bad in (None, {}, labels[:-1], labels + [None], [False] + labels[1:]):
            with self.assertRaises(ValueError):
                ev.score(bad)

    def test_measure_requires_complete_set_and_normalizes_line_endings(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(ValueError):
                ev.measure(root)
            for name in ev.CASES["tasks"]:
                (root / name).mkdir()
                (root / name / "SKILL.md").write_bytes("中\r\n".encode())
                (root / name / "README.md").write_bytes(b"not in the entry")
            self.assertEqual(ev.measure(root)["total"], 4 * len(ev.CASES["tasks"]))

    def test_score_exit_codes(self):
        labels = [label for _, label in ev.CASES["routing"]]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "answers.json"
            for value, status in ((labels, 0), ([None] * len(labels), 1), (labels[:-1], 2)):
                path.write_text(json.dumps(value), encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, "-I", "-B", str(Path(ev.__file__).resolve()), "score", str(path)],
                    capture_output=True, timeout=15, cwd=temp, env={})
                self.assertEqual(result.returncode, status, result.stderr)
                if status != 2:
                    self.assertEqual(json.loads(result.stdout), ev.score(value))
                else:
                    self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
