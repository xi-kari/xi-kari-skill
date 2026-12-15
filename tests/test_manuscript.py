"""Observable file protection, merge behavior, and explicit dependency traversal."""

import importlib.util
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "manuscript.py"
SPEC = importlib.util.spec_from_file_location("manuscript", SCRIPT)
manuscript = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = manuscript
SPEC.loader.exec_module(manuscript)


class TextMergeTests(unittest.TestCase):
    def test_independent_edits_and_shared_change(self):
        base = "题目\n第一段\n第二段\n第三段\n"
        current = "新题目\n用户改第一段\n第二段\n第三段\n"
        candidate = "新题目\n第一段\n第二段\n模型改第三段\n"
        # Adjacent shared and separate changes can be represented as overlapping
        # diff hunks; conservatively keep those for human integration.
        merged, conflicts = manuscript.merge_text(base, current, candidate)
        self.assertIsNone(merged)
        self.assertTrue(conflicts)

    def test_parallel_nonoverlapping_edits(self):
        merged, conflicts = manuscript.merge_text(
            "标题\n甲\n乙\n丙\n", "标题\n甲改\n乙\n丙\n", "标题\n甲\n乙\n丙改\n"
        )
        self.assertEqual(merged, "标题\n甲改\n乙\n丙改\n")
        self.assertEqual(conflicts, [])

    def test_adjacent_line_replacements_merge(self):
        merged, conflicts = manuscript.merge_text("a\nb\n", "A\nb\n", "a\nB\n")
        self.assertEqual(merged, "A\nB\n")
        self.assertEqual(conflicts, [])

    def test_identical_edits_are_kept_once(self):
        base = "a\nseparator\nc\nseparator2\ne\n"
        current = "A\nseparator\nC\nseparator2\ne\n"
        candidate = "a\nseparator\nC\nseparator2\nE\n"
        merged, conflicts = manuscript.merge_text(base, current, candidate)
        self.assertEqual(merged, "A\nseparator\nC\nseparator2\nE\n")
        self.assertEqual(conflicts, [])

    def test_identical_versions(self):
        self.assertEqual(manuscript.merge_text("old", "新稿", "新稿"), ("新稿", []))

    def test_one_unchanged_side(self):
        self.assertEqual(manuscript.merge_text("base", "base", "candidate"), ("candidate", []))
        self.assertEqual(manuscript.merge_text("base", "current", "base"), ("current", []))

    def test_conflicting_same_line_changes(self):
        merged, conflicts = manuscript.merge_text("a\nb\n", "a\nuser\n", "a\nmodel\n")
        self.assertIsNone(merged)
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["base_start_line"], 2)
        self.assertEqual(conflicts[0]["current_edit"]["replacement"], "user\n")

    def test_overlapping_deletion_and_modification(self):
        merged, conflicts = manuscript.merge_text("a\nb\nc\n", "a\n", "a\nb\nC\n")
        self.assertIsNone(merged)
        self.assertTrue(conflicts)

    def test_different_insertions_at_same_position_conflict(self):
        merged, conflicts = manuscript.merge_text("a\nb\n", "a\nuser\nb\n", "a\nmodel\nb\n")
        self.assertIsNone(merged)
        self.assertTrue(conflicts)

    def test_identical_insertions(self):
        result = manuscript.merge_text("a\nb\n", "a\nnew\nb\n", "a\nnew\nb\n")
        self.assertEqual(result, ("a\nnew\nb\n", []))

    def test_insertion_on_changed_boundary_conflicts(self):
        merged, conflicts = manuscript.merge_text("a\nb\nc\n", "a\nB\nc\n", "a\nb\ninsert\nc\n")
        self.assertIsNone(merged)
        self.assertTrue(conflicts)

    def test_empty_base_with_conflicting_new_text(self):
        merged, conflicts = manuscript.merge_text("", "user", "model")
        self.assertIsNone(merged)
        self.assertTrue(conflicts)

    def test_bom_crlf_unicode_and_no_final_newline(self):
        merged, conflicts = manuscript.merge_text(
            "\ufeff标题\r\n甲\r\n乙\r\n丙", "\ufeff标题\r\n甲改\r\n乙\r\n丙",
            "\ufeff标题\r\n甲\r\n乙\r\n丙改"
        )
        self.assertEqual(merged.encode("utf-8"), "\ufeff标题\r\n甲改\r\n乙\r\n丙改".encode("utf-8"))
        self.assertEqual(conflicts, [])

    def test_independent_changes_within_one_physical_line_conflict(self):
        for separator in ("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"):
            for ending in ("\n", "\r\n", "\r", ""):
                with self.subTest(separator=separator, ending=ending):
                    prefix = "\ufeffheading\r\n"
                    original = f"left{separator}middle{separator}right{ending}"
                    user = original.replace("left", "USER")
                    model = original.replace("right", "MODEL")
                    merged, conflicts = manuscript.merge_text(prefix + original, prefix + user, prefix + model)
                    self.assertIsNone(merged)
                    self.assertEqual(len(conflicts), 1)
                    conflict = conflicts[0]
                    self.assertEqual((conflict["base_start_line"], conflict["base_end_line_exclusive"]), (2, 3))
                    self.assertEqual(conflict["base_text"], original)
                    self.assertEqual(conflict["current_edit"], {"base_start_line": 2, "base_end_line_exclusive": 3, "replacement": user})
                    self.assertEqual(conflict["candidate_edit"], {"base_start_line": 2, "base_end_line_exclusive": 3, "replacement": model})

    def test_later_conflicts_use_physical_lines_after_inline_separators_and_blank_line(self):
        for separator in ("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"):
            for newline in ("\n", "\r\n", "\r"):
                with self.subTest(separator=separator, newline=newline):
                    prefix = f"\ufeffintro{separator}same line\r\n\r\n"
                    original = "target" + newline
                    user = "USER" + newline
                    model = "MODEL" + newline
                    merged, conflicts = manuscript.merge_text(prefix + original + "tail", prefix + user + "tail", prefix + model + "tail")
                    self.assertIsNone(merged)
                    self.assertEqual(len(conflicts), 1)
                    conflict = conflicts[0]
                    self.assertEqual((conflict["base_start_line"], conflict["base_end_line_exclusive"]), (3, 4))
                    self.assertEqual(conflict["base_text"], original)
                    self.assertEqual(conflict["current_edit"], {"base_start_line": 3, "base_end_line_exclusive": 4, "replacement": user})
                    self.assertEqual(conflict["candidate_edit"], {"base_start_line": 3, "base_end_line_exclusive": 4, "replacement": model})

    def test_nonoverlapping_physical_line_edits_preserve_all_text_bytes(self):
        for separator in ("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"):
            for ending in ("\n", "\r\n", "\r", ""):
                with self.subTest(separator=separator, ending=ending):
                    base = f"\ufefffirst{separator}body\r\nmiddle\runchanged\nlast{separator}body{ending}"
                    current = base.replace("first", "FIRST")
                    candidate = base.replace("last", "LAST")
                    expected = base.replace("first", "FIRST").replace("last", "LAST")
                    merged, conflicts = manuscript.merge_text(base, current, candidate)
                    self.assertEqual(conflicts, [])
                    self.assertEqual(merged.encode("utf-8"), expected.encode("utf-8"))

    def test_identical_and_unchanged_versions_preserve_inline_characters_and_endings(self):
        for separator in ("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"):
            for ending in ("\n", "\r\n", "\r", ""):
                with self.subTest(separator=separator, ending=ending):
                    base = f"\ufefforiginal{separator}text\r\nlast{ending}"
                    changed = base.replace("original", "changed")
                    for current, candidate in ((changed, changed), (base, changed), (changed, base)):
                        merged, conflicts = manuscript.merge_text(base, current, candidate)
                        self.assertEqual(conflicts, [])
                        self.assertEqual(merged.encode("utf-8"), changed.encode("utf-8"))


class TemporaryFiles(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def file(self, name, content):
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
        return target

    def trio(self):
        return self.file("base.md", "a\nb\nc\n"), self.file("current.md", "A\nb\nc\n"), self.file("candidate.md", "a\nb\nC\n")


class FileTests(TemporaryFiles):
    def test_merge_never_changes_inputs(self):
        inputs = self.trio()
        before = [path.read_bytes() for path in inputs]
        output = self.root / "merged.md"
        result = manuscript.merge(*inputs, output)
        self.assertEqual(result["status"], "merged")
        self.assertEqual(output.read_bytes(), b"A\nb\nC\n")
        self.assertEqual([path.read_bytes() for path in inputs], before)

    def test_existing_output_and_input_as_output_rejected(self):
        inputs = self.trio()
        existing = self.file("existing.md", "DO NOT CHANGE")
        for output in (existing, inputs[1]):
            before = output.read_bytes()
            with self.assertRaises(ValueError):
                manuscript.merge(*inputs, output)
            self.assertEqual(output.read_bytes(), before)

    def test_conflicts_do_not_write_manuscript(self):
        base, current, candidate = self.trio()
        candidate.write_bytes(b"OTHER\nb\nc\n")
        output, conflicts = self.root / "merged.md", self.root / "conflicts.json"
        result = manuscript.merge(base, current, candidate, output, conflicts)
        self.assertEqual(result["status"], "conflict")
        self.assertFalse(output.exists())
        self.assertFalse(json.loads(conflicts.read_text(encoding="utf-8"))["merged_output_written"])

    def test_conflict_report_cannot_overwrite_or_mimic_output(self):
        inputs = self.trio()
        output = self.root / "merged.md"
        existing = self.file("report.json", "original")
        for report in (existing, output, inputs[0]):
            with self.assertRaises(ValueError):
                manuscript.merge(*inputs, output, report)
        self.assertFalse(output.exists())
        self.assertEqual(existing.read_text(), "original")

    def test_snapshot_selected_files_and_relative_assets_only(self):
        source = self.root / "project"
        self.file("project/正文.md", b"\xef\xbb\xbftext\r\n")
        self.file("project/images/plot.svg", "<svg/>\n")
        self.file("project/unselected.md", "private")
        output = self.root / "branch"
        result = manuscript.snapshot(source, ["正文.md", "images/plot.svg"], output)
        self.assertEqual(result["files"], 2)
        self.assertEqual((output / "正文.md").read_bytes(), (source / "正文.md").read_bytes())
        self.assertEqual((output / "images/plot.svg").read_bytes(), b"<svg/>\n")
        self.assertFalse((output / "unselected.md").exists())
        self.assertTrue((output / manuscript.SNAPSHOT_INDEX).is_file())

    def test_snapshot_rejects_existing_destination(self):
        self.file("正文.md", "original")
        target = self.root / "branch"
        target.mkdir()
        sentinel = target / "user.txt"
        sentinel.write_text("user")
        with self.assertRaises(ValueError):
            manuscript.snapshot(self.root, ["正文.md"], target)
        self.assertEqual(sentinel.read_text(), "user")

    def test_snapshot_rejects_path_escape_missing_and_duplicates(self):
        source = self.root / "project"
        self.file("project/a.md", "a")
        self.file("outside.md", "outside")
        for selected in (["../outside.md"], [str(self.root / "outside.md")], ["a.md", "a.md"], ["missing.md"]):
            with self.assertRaises((ValueError, FileNotFoundError)):
                manuscript.snapshot(source, selected, self.root / "branch")
            self.assertFalse((self.root / "branch").exists())

    def test_compare_contains_changes_and_missing_newline_marker(self):
        current, candidate = self.file("current.md", "旧"), self.file("candidate.md", "新")
        output = self.root / "comparison.diff"
        manuscript.compare(current, candidate, output)
        value = output.read_text(encoding="utf-8")
        self.assertIn("-旧\n", value)
        self.assertIn("+新\n", value)
        self.assertEqual(value.count("\\ No newline at end of file"), 2)
        with self.assertRaises(ValueError):
            manuscript.compare(current, candidate, output)

    def test_compare_uses_physical_hunks_and_only_marks_missing_physical_terminators(self):
        for separator_index, separator in enumerate(("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029")):
            for ending_index, ending in enumerate(("\n", "\r\n", "\r", "", separator)):
                with self.subTest(separator=separator, ending=ending):
                    left = f"\ufeffleft{separator}middle{separator}tail{ending}"
                    right = left.replace("left", "RIGHT")
                    current = self.file("current.md", left)
                    candidate = self.file("candidate.md", right)
                    before = [current.read_bytes(), candidate.read_bytes()]
                    output = self.root / f"comparison-{separator_index}-{ending_index}.diff"
                    result = manuscript.compare(current, candidate, output)
                    diff = output.read_bytes()
                    self.assertTrue(result["different"])
                    self.assertEqual([current.read_bytes(), candidate.read_bytes()], before)
                    with self.subTest(check="physical_hunk"):
                        self.assertIn(b"@@ -1 +1 @@\n", diff)
                    with self.subTest(check="missing_terminator"):
                        self.assertEqual(diff.count(b"\\ No newline at end of file"), 0 if ending in ("\n", "\r\n", "\r") else 2)
                    with self.subTest(check="literal_content"):
                        self.assertIn(("-" + left).encode("utf-8"), diff)
                        self.assertIn(("+" + right).encode("utf-8"), diff)

    def test_cli_inline_edits_conflict_without_writing_manuscript(self):
        base_text = "\ufeffheading\r\nleft\u2028middle\u2028right\r"
        base = self.file("base.md", base_text)
        current = self.file("current.md", base_text.replace("left", "USER"))
        candidate = self.file("candidate.md", base_text.replace("right", "MODEL"))
        inputs = (base, current, candidate)
        before = [path.read_bytes() for path in inputs]
        output = self.root / "merged.md"
        report = self.root / "conflicts.json"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "merge", "--base", str(base), "--current", str(current),
             "--candidate", str(candidate), "--output", str(output), "--conflicts", str(report)],
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual([path.read_bytes() for path in inputs], before)
        self.assertEqual(result.returncode, 2, result.stderr or result.stdout)
        self.assertFalse(output.exists())
        status = json.loads(result.stdout)
        saved = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(status["status"], "conflict")
        self.assertFalse(saved["merged_output_written"])
        self.assertEqual(status["conflicts"], saved["conflicts"])
        self.assertEqual((saved["conflicts"][0]["base_start_line"], saved["conflicts"][0]["base_end_line_exclusive"]), (2, 3))

    def test_cli_compare_reports_physical_line_counts_and_real_missing_final_newline(self):
        left = "\ufeffheading\vinside\r\nseparator\r旧\u2029尾"
        right = "\ufeffheading\vinside\r\nseparator\r新\u2029尾"
        current, candidate = self.file("current.md", left), self.file("candidate.md", right)
        before = [current.read_bytes(), candidate.read_bytes()]
        output = self.root / "physical.diff"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "compare", "--current", str(current), "--candidate", str(candidate), "--output", str(output)],
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["different"])
        self.assertEqual([current.read_bytes(), candidate.read_bytes()], before)
        diff = output.read_bytes()
        self.assertIn(b"@@ -1,3 +1,3 @@\n", diff)
        self.assertIn(" \ufeffheading\vinside\r\n separator\r".encode("utf-8"), diff)
        self.assertIn("-旧\u2029尾\n\\ No newline at end of file\n".encode("utf-8"), diff)
        self.assertIn("+新\u2029尾\n\\ No newline at end of file\n".encode("utf-8"), diff)
        self.assertEqual(diff.count(b"\\ No newline at end of file"), 2)

    def test_cli_nonoverlapping_physical_lines_preserve_bom_and_mixed_ending_bytes(self):
        text = "\ufefffirst\fbody\r\nmiddle\runchanged\nlast\u2028body"
        base = self.file("base.md", text)
        current = self.file("current.md", text.replace("first", "FIRST"))
        candidate = self.file("candidate.md", text.replace("last", "LAST"))
        inputs = (base, current, candidate)
        before = [path.read_bytes() for path in inputs]
        output = self.root / "merged.md"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "merge", "--base", str(base), "--current", str(current),
             "--candidate", str(candidate), "--output", str(output)], capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "merged")
        self.assertEqual(output.read_bytes(), text.replace("first", "FIRST").replace("last", "LAST").encode("utf-8"))
        self.assertEqual([path.read_bytes() for path in inputs], before)

    def test_invalid_utf8_fails_without_output(self):
        inputs = list(self.trio())
        inputs[0].write_bytes(b"\xff")
        output = self.root / "merged.md"
        with self.assertRaises(UnicodeDecodeError):
            manuscript.merge(*inputs, output)
        self.assertFalse(output.exists())

    def test_cli_conflict_exit_code(self):
        base, current, candidate = self.trio()
        candidate.write_bytes(b"OTHER\nb\nc\n")
        output = self.root / "merged.md"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "merge", "--base", str(base), "--current", str(current),
             "--candidate", str(candidate), "--output", str(output)], capture_output=True, encoding="utf-8"
        )
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "conflict")
        self.assertFalse(output.exists())


class DependencyTests(TemporaryFiles):
    def graph(self, nodes, links, routes=None):
        document = {
            "nodes": [{"id": key, "label": key, "location": {"path": "xi-kari-answer.md", "heading": key}} for key in nodes],
            "links": [{"source": left, "dependent": right} for left, right in links],
        }
        for node in document["nodes"]:
            if routes and node["id"] in routes:
                node["support_routes"] = routes[node["id"]]
        return self.file("links.json", json.dumps(document))

    def test_all_source_losses_with_shared_prerequisite_and_independent_result(self):
        sources = ["log", "audit", "key", "trial", "payment"]
        routes = {
            "both": [["used", "paid"]], "summary": [["used"]], "effect": [["trial"]],
            "paid": [["payment", "key"]], "used": [["log", "key"], ["audit", "key"]],
        }
        path = self.graph([*routes, *sources], [], routes)
        for n in range(len(sources) + 1):
            for lost in combinations(sources, n):
                with self.subTest(lost=lost):
                    live = set(sources).difference(lost)
                    used = "key" in live and bool({"log", "audit"} & live)
                    paid = {"payment", "key"} <= live
                    expected = {
                        "used": (used, sources[:3]), "summary": (used, sources[:3]),
                        "paid": (paid, ["payment", "key"]), "effect": ("trial" in live, ["trial"]),
                        "both": (used and paid, ["log", "audit", "key", "payment"]),
                    }
                    result = manuscript.affected(path, [], lost=list(lost))["support_review"]
                    self.assertEqual(set(result), set(expected))
                    for key, (available, scope) in expected.items():
                        mark = "review_with_route" if set(lost).intersection(scope) else "unaffected"
                        self.assertEqual(result[key]["mark"], mark if available else "review_no_route")
                        if key != "used":
                            self.assertEqual(result[key]["available_routes"], [1] if available else [])
                    alternatives = [i for i, source in enumerate(sources[:2], 1) if {source, "key"} <= live]
                    self.assertEqual(result["used"]["available_routes"], alternatives)

    def test_edits_and_ordinary_cycles_never_withdraw_prerequisites(self):
        path = self.graph(["a", "b", "claim", "caption", "other"],
                          [("a", "claim"), ("claim", "caption"), ("caption", "a"), ("caption", "other")],
                          {"claim": [["a"], ["b"]], "other": [["b"]]})
        old = manuscript.affected(path, ["b"])
        self.assertEqual(set(old), {"scope", "changed", "affected", "note"})
        self.assertEqual(old["affected"][1]["reached_by"], [{"changed": "b", "path": ["b", "claim"]}])
        self.assertEqual(manuscript.load_links(path)[1]["a"], ["claim"])
        result = manuscript.affected(path, ["b"], lost=["a", "a"])
        self.assertEqual(result["lost"], ["a"])
        self.assertEqual(result["support_review"], {
            "claim": {"mark": "review_with_route", "available_routes": [2]},
            "caption": {"mark": "review_only", "available_routes": None},
            "other": {"mark": "review_only", "available_routes": [1]},
        })

    def test_bad_support_declarations_and_invalid_loss_rejected(self):
        for routes in (None, [], [[]], "a", ["a"], [[1]], [[{}]], [["missing"]], [["c"]],
                       [["a", "a"]], [["a", "b"], ["b", "a"]], [["a"], ["d"]]):
            with self.subTest(routes=routes), self.assertRaises(ValueError):
                path = self.graph(["a", "b", "c", "d"], [], {"c": routes, "d": [["c"]]})
                manuscript.affected(path, ["a"])
        path = self.graph(["a", "b"], [], {"b": [["a"]]})
        for lost in (None, ["missing"], ["b"]):
            with self.subTest(lost=lost), self.assertRaises(ValueError):
                manuscript.affected(path, [], lost=lost)
        path = self.file("bad.json", '{"nodes":[],"nodes":[],"links":[]}')
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            manuscript.affected(path, [], lost=[])

    def test_node_lists_do_not_coerce_strings_or_false_values(self):
        path = self.graph(["a", "b", "ab", "claim"], [], {"claim": [["a"], ["b"]]})
        for invalid in ("ab", "", False, 0, {}, {"a"}, [True], [[]], [" "]):
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(ValueError, "lost"):
                    manuscript.affected(path, ["ab"], lost=invalid)
                with self.assertRaisesRegex(ValueError, "changed"):
                    manuscript.affected(path, invalid, lost=["ab"])
        self.assertEqual(manuscript.affected(path, ("ab",), lost=("a",)),
                         manuscript.affected(path, ["ab"], lost=["a"]))

    def test_deep_support_chain_needs_no_recursion(self):
        ids = [str(i) for i in range(1500)]
        path = self.graph(ids[::-1], [], {b: [[a]] for a, b in zip(ids, ids[1:])})
        result = manuscript.affected(path, [], lost=[ids[0]])
        self.assertEqual(result["support_review"][ids[-1]]["mark"], "review_no_route")

    def test_path_growth_and_invalid_json_report_stop_before_writing(self):
        path = self.graph(["a", "b", "c"], [], {"b": [["a"]], "c": [["b"]]})
        with patch.object(manuscript, "MAX_OUTPUT_BYTES", 48), self.assertRaisesRegex(ValueError, "paths"):
            manuscript.affected(path, [], lost=["a"])
        path.write_text(path.read_text(encoding="utf-8").replace('"id": "b"', '"id": "b", "weight": 1e999'),
                        encoding="utf-8")
        output = self.root / "invalid.json"
        run = subprocess.run([sys.executable, "-I", str(SCRIPT), "affected", "--links", str(path),
                              "--lost", "a", "--output", str(output)], capture_output=True)
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(run.stdout, b"")
        self.assertFalse(output.exists())

    def test_cli_lost_with_new_report_only(self):
        path = self.graph(["a", "b", "claim"], [], {"claim": [["a"], ["b"]]})
        before = path.read_bytes()
        report = self.root / "review.json"
        command = [sys.executable, str(SCRIPT), "affected", "--links", str(path),
                   "--lost", "a", "--lost", "b", "--output"]
        result = subprocess.run([*command, str(report)], capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        saved = json.loads(report.read_bytes())
        self.assertEqual(json.loads(result.stdout), saved)
        self.assertEqual(saved["support_review"]["claim"]["mark"], "review_no_route")
        for target in (path, report):
            failed = subprocess.run([*command, str(target)], capture_output=True)
            self.assertEqual(failed.returncode, 1)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(json.loads(report.read_bytes()), saved)

    def test_transitive_cycle_terminates_and_unrelated_node_omitted(self):
        path = self.graph(["A", "B", "C", "D"], [("A", "B"), ("B", "C"), ("C", "A")])
        result = manuscript.affected(path, ["A"])
        self.assertEqual([node["id"] for node in result["affected"]], ["B", "C"])
        self.assertEqual(result["affected"][1]["reached_by"][0]["path"], ["A", "B", "C"])

    def test_multiple_origins_and_duplicate_links(self):
        path = self.graph(["A", "B", "C", "D"], [("A", "C"), ("B", "C"), ("A", "C"), ("C", "D")])
        result = manuscript.affected(path, ["A", "B", "A"])
        self.assertEqual([node["id"] for node in result["changed"]], ["A", "B"])
        self.assertEqual(len(result["affected"]), 2)
        self.assertEqual([row["changed"] for row in result["affected"][1]["reached_by"]], ["A", "B"])

    def test_self_loop(self):
        path = self.graph(["A"], [("A", "A")])
        self.assertEqual(manuscript.affected(path, ["A"])["affected"], [])

    def test_unknown_edge_endpoint_and_changed_id_rejected(self):
        path = self.graph(["A"], [("A", "missing")])
        with self.assertRaises(ValueError):
            manuscript.affected(path, ["A"])
        path = self.graph(["A"], [])
        with self.assertRaises(ValueError):
            manuscript.affected(path, ["missing"])

    def test_duplicate_node_and_bad_locator_rejected(self):
        path = self.graph(["A", "A"], [])
        with self.assertRaises(ValueError):
            manuscript.affected(path, ["A"])
        for location in ({}, {"path": "a.md", "line": 0}, {"path": "a.md", "line": True}):
            path = self.file("links.json", json.dumps({"nodes": [{"id": "A", "location": location}], "links": []}))
            with self.assertRaises(ValueError):
                manuscript.affected(path, ["A"])


if __name__ == "__main__":
    unittest.main()
