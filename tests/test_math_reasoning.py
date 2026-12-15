"""Small exact checks of conditional answers, observable distinctions and arithmetic."""

import json
import random
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "assets/examples"
CLI = ROOT / "scripts/math_reasoning.py"
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import math_reasoning as tool
    from math_bounds import decompose, reading_regions, study
    from math_observations import contrast, mixture, probe
    from math_simplex import maximize
finally:
    sys.path.pop(0)


def sample(name="work"):
    model = json.loads((EXAMPLES / f"math-{name}.json").read_text(encoding="utf-8"), parse_float=Decimal)
    return {k: v for k, v in model.items() if k not in ("schema_version", "fictional", "operator")}


def capacity(vary_demand=True, transferred=0):
    spec = sample("capacity")
    spec["scope"] = (
        "教学模型。每日产出为 min(A,B,D)，初审和复核各取80或100。"
        + ("来件可取80或100。" if vary_demand else "来件固定100。")
        + f"初审新增10，复核减少{transferred}。原产出固定为80。"
    )
    spec["rows"] = []
    if vary_demand:
        spec["signals"]["来件量"] = dict(
            kind="scalar", unit="件/日", usable=True, basis="假设同日来件可完整计数"
        )
        spec["bundles"][0].append("来件量")
    for a, b, d in product((80, 100), (80, 100), (80, 100) if vary_demand else (100,)):
        y = min(a, b, d)
        if y != 80:
            continue
        delta = min(a + 10, b - transferred, d) - y
        obs = {"初审上限": a, "复核上限": b, "再读总量": y}
        if vary_demand:
            obs["来件量"] = d
        spec["rows"].append(dict(id=f"A{a} B{b} D{d}", answer=delta, readings=obs))
    return spec


def path_value(k, d, n):
    k = F(k)
    x = [F(1)]
    for t in range(n):
        x.append(x[t] - k * (x[t - d] if t >= d else F(1)))
    return x


def feedback(k=F(4, 5), error=F(1, 20), times=(1, 2, 3, 20)):
    # For rational 0<k<=1 and d=2, k<(sqrt(5)-1)/2 iff k^2+k<1.
    assert 0 < k <= 1 and error >= 0 and times and min(times) >= 0
    signals = {
        f"第{t}轮": dict(
            kind="scalar",
            unit="无量纲",
            usable=True,
            basis=f"固定时延，读出绝对误差上界 {error}，误差不进入动力",
        )
        for t in times
    }
    rows = []
    for d in (1, 2):
        x = path_value(k, d, max(times))
        stable = (k < 1) if d == 1 else (k * k + k < 1)
        obs = {f"第{t}轮": [x[t] - error, x[t] + error] for t in times}
        rows.append(dict(id=f"延迟{d}", answer="渐近稳定" if stable else "非渐近稳定", readings=obs))
    return dict(
        question="给定固定增益时系统是否渐近稳定？",
        scope=f"教学模型。原文 §6.2.1，历史偏差恒为1，增益 {k}，延迟固定为1或2。",
        target=dict(kind="tag"),
        signals=signals,
        rows=rows,
    )


class ObservationTests(unittest.TestCase):
    def test_single_signal_can_be_decisive_partial_or_redundant(self):
        case = sample("capacity")
        r = probe(case)
        self.assertEqual(r["minimal_sets"], [["复核上限"]])
        self.assertTrue(r["single"]["初审上限"]["separates_some_conflict"])
        self.assertEqual(r["single"]["初审上限"]["radius"], 5)
        self.assertFalse(r["single"]["再读总量"]["separates_some_conflict"])
        self.assertNotIn("员工明细", r["single"])
        self.assertEqual(r["known_answers"], probe(capacity(False))["known_answers"])

    def test_complement(self):
        r = probe(capacity())
        self.assertEqual(r["minimal_sets"], [["复核上限", "来件量"]])
        self.assertTrue(all(s["diameter"] == 10 for s in r["single"].values()))
        self.assertEqual(probe(capacity(transferred=5))["known_answers"], [-5, 0, 10])

    def test_forbidden_combination(self):
        c = capacity()
        del c["bundles"]
        self.assertEqual(probe(c)["minimal_sets"], [])
        c["bundles"] = [["来件量", "员工明细"]]
        with self.assertRaises(ValueError):
            probe(c)

    def test_update(self):
        c = capacity()
        c["seen"] = {"来件量": 80}
        self.assertEqual(probe(c)["known_answers"], [0])
        c["seen"]["复核上限"] = 90
        self.assertEqual(probe(c)["status"], "inconsistent")

    def test_tags(self):
        c = sample("records")
        self.assertEqual(probe(c)["minimal_sets"], [["执行版本"]])
        c["seen"]["执行版本"] = "新版"
        r = probe(c)
        self.assertEqual(r["status"], "identified")
        self.assertEqual(len(r["retained"]), 2)
        c["rows"][-1]["answer"] = "另一类"
        self.assertEqual(probe(c)["status"], "unresolved")

    def test_optional_unit_on_tag_must_be_text(self):
        c = sample("records")
        c["signals"]["执行版本"]["unit"] = Decimal("1e-9000")
        with self.assertRaises(ValueError):
            probe(c)

    def test_missing(self):
        c = sample("capacity")
        c["rows"][0]["readings"]["复核上限"] = None
        self.assertEqual(probe(c)["minimal_sets"], [])
        c["rows"][0]["answer"] = None
        r = probe(c)
        self.assertEqual(r["status"], "incomplete")
        self.assertEqual(r["known_answers"], [0])

    def test_time(self):
        self.assertEqual(probe(feedback())["minimal_sets"], [["第3轮"]])
        self.assertEqual(probe(feedback(F(3, 5)))["status"], "identified")
        self.assertEqual(probe(feedback(F(1)))["known_answers"], ["非渐近稳定"])
        self.assertEqual(probe(feedback(error=F("0.32")))["minimal_sets"], [])
        self.assertEqual(path_value(F(4, 5), 2, 20)[-1] - path_value(F(4, 5), 1, 20)[-1], F("0.0056590336"))

    def test_numeric_tolerance(self):
        c = capacity()
        c["target"]["tolerance"] = "5"
        r = probe(c)
        self.assertEqual(r["status"], "within_tolerance")
        self.assertTrue(r["current"]["sufficient"])
        self.assertIsNotNone(r["current"]["pair"])
        self.assertEqual(r["current"]["radius"], 5)
        c["target"]["tolerance"] = "4.99999"
        self.assertEqual(probe(c)["status"], "unresolved")

    def test_partial_gain(self):
        c = sample("capacity")
        c["rows"][-1]["answer"] = 3
        self.assertEqual(probe(c)["best_numeric_sets"], [])
        del c["bundles"]
        r = probe(c)["best_numeric_sets"]
        self.assertEqual(r[0]["signals"], ["复核上限"])
        self.assertEqual(r[0]["radius"], F(3, 2))

    def test_four_cells(self):
        self.assertEqual(contrast(80, 80, 80, 90)["interaction"], 10)
        self.assertEqual(contrast(80, 90, 90, 95)["interaction"], -5)
        self.assertIsNone(contrast(80, 90, None, 95)["interaction"])
        self.assertEqual(contrast(80, 90, None, 95)["A"], 10)

    def test_mix(self):
        r = mixture(-2, 3, "1/2", "7/10")
        self.assertEqual(r["range"], [F(-1, 2), F(1, 2)])
        self.assertEqual(r["zero"], F(3, 5))
        self.assertTrue(r["both_signs"])
        self.assertFalse(mixture(-2, 3, 0, "3/5")["both_signs"])
        self.assertEqual(mixture(0, 0)["zero"], "all")
        with self.assertRaises(ValueError):
            mixture(1, 1, 0, 2)

    def test_reject(self):
        for val in (True, "NaN", "1/0", "x", [1, 2]):
            c = sample("capacity")
            c["rows"][0]["answer"] = val
            with self.assertRaises(ValueError):
                probe(c)

    def test_bottleneck_identity_on_integer_capacity_grid(self):
        for a, b, d in product(range(80, 102), repeat=3):
            if min(a, b, d) == 80:
                self.assertEqual(min(a + 10, b, d) - 80, min(10, min(b, d) - 80))

    def test_exhaustive_readings(self):
        # Independent check. Group explicit observations instead of using pair masks.
        rng = random.Random(612)
        names = ("甲", "乙", "丙")
        for _ in range(150):
            rows = [
                {
                    "id": str(i),
                    "answer": rng.randrange(4),
                    "readings": {s: rng.choice(["a", "b", ["a", "b"]]) for s in names},
                }
                for i in range(6)
            ]
            c = dict(
                question="有限检查",
                scope="人工构造",
                target=dict(kind="scalar", unit="件"),
                signals={s: dict(kind="tag", usable=True, basis="假设") for s in names},
                rows=rows,
                bundles=[list(names)],
            )
            r = probe(c)
            minimal = []
            for n in range(4):
                for ss in combinations(names, n):
                    if any(set(p) <= set(ss) for p in minimal):
                        continue
                    buckets = {}
                    for row in rows:
                        for key in product(*(row["readings"][s] for s in ss)):
                            buckets.setdefault(key, set()).add(row["answer"])
                    if all(len(answers) == 1 for answers in buckets.values()):
                        minimal.append(ss)
            self.assertEqual({frozenset(p) for p in r["minimal_sets"]}, {frozenset(p) for p in minimal if p})
            self.assertEqual(r["status"] == "identified", () in minimal)


def bound(a, low, high, name="aux"):
    return dict(id=name, form=a, low=low, high=high, basis="构造", unit="1")


def line():
    return dict(
        question="数值范围",
        scope="构造",
        parameters={"x": "1"},
        role="coefficients",
        constraints=[],
        target={"form": {"x": 1}, "unit": "1"},
        signals={
            "有误差": dict(form={"x": 1}, error="1/10", unit="1", basis="设定", usable=True),
            "精确": dict(form={"x": 1}, error=0, unit="1", basis="设定", usable=True),
        },
    )


class ContinuousTests(unittest.TestCase):
    def test_marginal_and_separate_effect(self):
        t = sample()
        orig = deepcopy(t)
        r = study(t)
        self.assertEqual(t, orig)
        self.assertEqual((r["lower"], r["upper"]), (-2, 6))
        self.assertEqual(r["minimal_sets"], [["单做甲的原始时长"]])
        self.assertEqual(r["boundary_at"], dict(a=5, b=4, h=1))
        self.assertEqual(r["excluded"], ["个人身份"])
        for key in ("lower_at", "upper_at", "boundary_at"):
            a, b, h = map(r[key].get, ("a", "b", "h"))
            self.assertEqual((a + b + h, 2 * a + b + 2 * h), (10, 16))
        t["target"] = dict(form={"a": 1, "h": 1}, unit="小时")
        self.assertEqual(study(t)["lower"], 6)
        self.assertEqual(study(t)["status"], "identified")

    def test_flip(self):
        for v, ans in ((3, "no"), (5, "unresolved"), (7, "yes"), (12, "inconsistent")):
            self.assertEqual(study(dict(sample(), seen={"单做甲的约数": v}))["status"], ans)

    def test_same_readings_cross_threshold(self):
        for c in (sample(), sample("groups")):
            r = study(c)
            for item in r["checks"]:
                if item["sufficient"]:
                    continue
                pair = item["counterexample"]
                inputs = dict(c, seen=pair["same_readings"])
                self.assertEqual(study(inputs)["status"], "unresolved")
                for s, y in pair["same_readings"].items():
                    sig = c["signals"][s]
                    for pos in ("first", "second"):
                        pred = sum(v * pair[pos][k] for k, v in sig["form"].items())
                        self.assertLessEqual(abs(pred - y), F(sig["error"]))

    def test_shares(self):
        c = sample("groups")
        data = study(c)
        self.assertEqual((data["lower"], data["upper"]), (-1, 2))
        self.assertEqual(
            {frozenset(v) for v in data["minimal_sets"]},
            {frozenset(["甲占比", "丙占比"]), frozenset(["两组占比差"])},
        )
        for x, s in (("0.24", "yes"), ("0.20", "unresolved"), ("0.16", "no")):
            self.assertEqual(study(dict(c, seen={"有误差的差额": x}))["status"], s)
        self.assertEqual(study(dict(c, seen={"两组占比差": "1/5"}))["status"], "yes")

    def test_bounds_update_and_conflict(self):
        c = sample("groups")
        for item, limits in (
            (bound({"a": 1, "b": 1}, "3/5", "3/4", "ab"), (F(-1, 4), 2)),
            (bound({"a": 1}, "2/5", 1, "a"), (F(-1, 4), 1)),
            (bound({"c": 1}, 0, "13/50", "c"), (F(-1, 4), F(3, 10))),
        ):
            c["constraints"].append(item)
            r = study(c)
            self.assertEqual((r["lower"], r["upper"]), limits)
        c["constraints"].append(bound({"c": 1}, 0, "1/5", "c2"))
        r = study(c)
        self.assertEqual(r["status"], "inconsistent")
        self.assertEqual(set(r["conflict"]), {"ab", "c2"})
        for drop in r["conflict"]:
            reduced = [row for row in c["constraints"] if row["id"] in r["conflict"] and row["id"] != drop]
            self.assertNotEqual(study(dict(c, constraints=reduced))["status"], "inconsistent")

    def test_unbounded(self):
        c = line()
        r = study(c)
        self.assertEqual(r["unbounded"], ["below", "above"])
        self.assertEqual(r["minimal_sets"], [["精确"]])
        self.assertEqual(next(s["worst_diameter"] for s in r["checks"] if not s["sufficient"]), F(1, 5))
        c["constraints"] = [dict(id="非负", form={"x": 1}, low=0, basis="假设", unit="1")]
        self.assertEqual(study(c)["unbounded"], ["above"])
        c["target"].update(rule="at_least", threshold=0)
        self.assertEqual(study(c)["status"], "yes")

    def test_tolerance_and_boundary(self):
        c = line()
        c["target"]["tolerance"] = "1/10"
        self.assertEqual(len(study(c)["minimal_sets"]), 2)
        c["constraints"] = [bound({"x": 1}, "-1/10", "1/10")]
        self.assertEqual(study(c)["status"], "within_tolerance")
        del c["target"]["tolerance"]
        c["target"].update(rule="at_most", threshold="-1/10")
        self.assertEqual(study(c)["status"], "unresolved")
        c["target"]["threshold"] = "1/10"
        self.assertEqual(study(c)["status"], "yes")

    def test_unbounded_pair(self):
        c = line()
        c["parameters"]["y"] = "1"
        c["signals"] = {"无关": dict(form={"y": 1}, usable=True, error=0, basis="构造", unit="1")}
        r = study(c)["checks"][0]
        self.assertTrue(r["unbounded"])
        self.assertNotEqual(*r["counterexample"]["answers"])
        for rule in ("at_least", "at_most"):
            c["target"].update(rule=rule, threshold=10)
            p = study(c)["checks"][0]["counterexample"]
            a, b = p["answers"]
            self.assertTrue(a >= 10 > b if rule == "at_least" else a <= 10 < b)

    def test_stop_intervals(self):
        r = study(sample())
        span = next(v["possible_readings"] for v in r["checks"] if v["signals"] == ["单做甲的约数"])
        self.assertEqual(span["yes"], dict(low=F("4.75"), high=F("10.25"), low_closed=True, high_closed=True))
        self.assertEqual(span["no"], dict(low=F("1.75"), high=F("5.25"), low_closed=True, high_closed=False))
        regions = next(v["reading_regions"] for v in r["checks"] if v["signals"] == ["单做甲的约数"])
        self.assertEqual([r["status"] for r in regions], ["no", "unresolved", "yes"])
        self.assertEqual(
            regions[1],
            dict(low=F("4.75"), high=F("5.25"), low_closed=True, high_closed=False, status="unresolved"),
        )
        for value, status in (
            ("1.74", "inconsistent"),
            ("1.75", "no"),
            ("4.749", "no"),
            ("4.75", "unresolved"),
            ("5.249", "unresolved"),
            ("5.25", "yes"),
            ("10.25", "yes"),
            ("10.26", "inconsistent"),
        ):
            self.assertEqual(study(dict(sample(), seen={"单做甲的约数": value}))["status"], status)

    def test_projections_against_recalculation(self):
        for template in (sample(), sample("groups")):
            r = study(template)
            for check in r["checks"]:
                if len(check["signals"]) > 1:
                    continue
                s = check["signals"][0]
                spans = check["possible_readings"]
                for x in {
                    v[k] + step
                    for v in spans.values()
                    for k in ("low", "high")
                    for step in (F("-0.001"), F(0), F("0.001"))
                }:
                    allowed = {
                        tag
                        for tag, b in spans.items()
                        if (x > b["low"] or x == b["low"] and b["low_closed"])
                        and (x < b["high"] or x == b["high"] and b["high_closed"])
                    }
                    status = (
                        "inconsistent"
                        if not allowed
                        else next(iter(allowed))
                        if len(allowed) == 1
                        else "unresolved"
                    )
                    match = [
                        b["status"]
                        for b in check["reading_regions"]
                        if (x > b["low"] or x == b["low"] and b["low_closed"])
                        and (x < b["high"] or x == b["high"] and b["high_closed"])
                    ]
                    self.assertEqual(match, [] if status == "inconsistent" else [status])
                    t = dict(template, seen={s: x}, bundles=[])
                    self.assertEqual(study(t)["status"], status)

    def test_open_unbounded_projection(self):
        c = line()
        c["target"].update(rule="at_most", threshold=0)
        r = study(c)
        v = next(s for s in r["checks"] if s["signals"] == ["精确"])["possible_readings"]
        self.assertIsNone(v["yes"]["low"])
        self.assertTrue(v["yes"]["high_closed"])
        self.assertIsNone(v["no"]["high"])
        self.assertFalse(v["no"]["low_closed"])

    def test_unknown_keeps_countersample(self):
        task = sample("capacity")
        task["rows"][-1]["answer"] = None
        r = probe(task)
        self.assertEqual(r["status"], "incomplete")
        self.assertEqual(set(r["known_conflict"]), {"仅初审受限", "仅复核受限"})

    def test_joint_permission(self):
        c = sample("groups")
        c["bundles"] = [["甲占比"], ["丙占比"]]
        self.assertEqual(study(c)["minimal_sets"], [])
        c["bundles"] = []
        self.assertEqual(study(c)["checks"], [])
        with self.assertRaises(ValueError):
            study(dict(sample(), seen={"个人身份": "x"}))
        with self.assertRaises(ValueError):
            study(dict(sample(), bundles=[["个人身份"]]))

    def test_inputs(self):
        for key, bad in (
            ("role", "preference"),
            ("target", {"form": {"z": 1}, "unit": "1"}),
            ("seen", {"精确": True}),
            ("bundles", [["精确", "精确"]]),
        ):
            with self.assertRaises(ValueError):
                study(dict(line(), **{key: bad}))
        c = line()
        c["signals"]["有误差"]["error"] = "-0.1"
        with self.assertRaises(ValueError):
            study(c)

    def test_decomposition(self):
        d = decompose(dict(a=4, b=14), dict(b=12, a=3), dict(a="4/5", b="1/5"), dict(b="4/5", a="1/5"))
        self.assertEqual((d["before"], d["after"]), (6, F("10.2")))
        self.assertEqual((d["within"], d["composition"]), (F("-1.5"), F("5.7")))
        self.assertEqual((d["standardized_before"], d["standardized_after"]), (F("-1.2"), F("-1.8")))
        self.assertEqual(d["change"], d["within"] + d["composition"])
        with self.assertRaises(ValueError):
            decompose({"a": 1}, {"a": 2}, {"a": "1/2"}, {"a": 1})

    def test_solver_degenerate(self):
        self.assertEqual(maximize((1,), [((1,), 1), ((-1,), -1), ((-2,), -2), ((0,), 0)])[1], 1)
        self.assertEqual(maximize((0,), [((0,), -1)])[0], "infeasible")
        self.assertEqual(maximize((-1,), [((1,), 2)])[0], "unbounded")
        # A degenerate cycling example with nonnegative variables.
        A = [(1, -11, -5, 18), (1, -3, -1, 2), (1, 0, 0, 0)]
        rows = list(zip(A, (0, 0, 1))) + [(tuple(-int(i == j) for i in range(4)), 0) for j in range(4)]
        self.assertEqual(maximize((10, -57, -9, -24), rows)[1], 1)

    def test_solver_exhaustive_rectangle(self):
        for a, b in product(range(-3, 4), repeat=2):
            status, val, _ = maximize((a, b), [((1, 0), 3), ((-1, 0), -1), ((0, 1), 5), ((0, -1), 3)])
            self.assertEqual(status, "optimal")
            self.assertEqual(val, max(a * x + b * y for x, y in product((1, 3), (-3, 5))))

    def test_adjacent_large_endpoints_are_distinct(self):
        n = 2**53
        spans = {
            "yes": dict(low=None, low_closed=False, high=n + 1, high_closed=True),
            "no": dict(low=n, low_closed=False, high=None, high_closed=False),
        }
        self.assertEqual(
            reading_regions(spans)[1],
            dict(low=n, low_closed=False, high=n + 1, high_closed=True, status="unresolved"),
        )

    def test_shared_error_is_not_two_independent_observations(self):
        # Two readings share the same additive offset. Their difference cancels it.
        c = line()
        c["parameters"]["bias"] = "1"
        c["signals"] = {
            k: dict(form=f, error=0, basis="设定", unit="1", usable=True)
            for k, f in (("表", {"x": 1, "bias": 1}), ("校准", {"bias": 1}))
        }
        c["bundles"] = [["表", "校准"]]
        self.assertEqual(study(c)["minimal_sets"], [["表", "校准"]])
        r = study(dict(c, seen={"表": 10, "校准": 3}))
        self.assertEqual((r["lower"], r["upper"]), (7, 7))

    def test_replacing_an_assumption_keeps_a_recorded_difference(self):
        c = sample()
        c["constraints"].pop()
        c["parameters"]["setup"] = "小时"
        for row in c["constraints"]:
            row["form"]["setup"] = 1
        c["signals"] = {}
        c["target"] = dict(form={"b": 1}, unit="小时")
        self.assertEqual(study(c)["unbounded"], ["below", "above"])
        c["target"]["form"] = {"a": 1, "h": 1}
        r = study(c)
        self.assertEqual((r["lower"], r["upper"]), (6, 6))


class CommandTests(unittest.TestCase):
    def run_model(self, path, *args):
        return subprocess.run(
            [sys.executable, "-I", str(CLI), "--model", str(path), *map(str, args)],
            capture_output=True,
            encoding="utf-8",
            timeout=15,
        )

    def test_shipped_examples(self):
        for case in ("capacity", "records", "feedback", "groups", "work", "composition"):
            path = EXAMPLES / f"math-{case}.json"
            with self.subTest(case=case):
                validation = self.run_model(path, "validate")
                self.assertEqual(validation.returncode, 0, validation.stderr)
                self.assertEqual(json.loads(validation.stdout)["status"], "valid_model")
                proc = self.run_model(path, "compute")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                d = json.loads(proc.stdout)
                self.assertTrue(d["fictional"])
                self.assertEqual(d["status"], "computed")
                self.assertEqual(d["input_file"]["bytes"], path.stat().st_size)
                if case == "composition":
                    self.assertEqual(d["result"]["change"], "21/5")
                if case == "work":
                    self.assertEqual(d["result"]["minimal_sets"], [["单做甲的原始时长"]])
                if case == "feedback":
                    self.assertEqual(d["result"]["minimal_sets"], [["第3轮"]])
                    for i, row in enumerate(d["model"]["rows"]):
                        for name, reading in row["readings"].items():
                            t = int(name[1:-1])
                            center = path_value(F(4, 5), i + 1, t)[-1]
                            self.assertEqual(list(map(F, reading)), [center - F("0.05"), center + F("0.05")])

    def test_report_model_can_be_replayed_with_small_decimals(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "model.json"
            text = (EXAMPLES / "math-groups.json").read_text(encoding="utf-8")
            p.write_text(text.replace('"1/5"', "1e-7"), encoding="utf-8")
            first = self.run_model(p, "compute")
            self.assertEqual(first.returncode, 0, first.stderr)
            report = json.loads(first.stdout)
            self.assertIn('"0.0000001"', json.dumps(report["model"]))
            p.write_text(json.dumps(report["model"]), encoding="utf-8")
            second = self.run_model(p, "compute")
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(json.loads(second.stdout)["result"], report["result"])

    def test_error_no_truncated_result_or_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "模型.json"
            out = Path(tmp) / "结果.json"
            text = (EXAMPLES / "math-groups.json").read_text(encoding="utf-8")
            for raw in (
                '{"a":0,"a":1}',
                text.replace('"1/5"', "NaN"),
                text.replace('"1/5"', "1e-6000000"),
                text.replace('"1/5"', "true"),
                text.replace('"constraints"', '"constraint"'),
                text.replace('"1/5"', '"1/0"'),
                "[" * 3000,
                " " * (tool.MAX_INPUT_BYTES + 1),
            ):
                p.write_text(raw, encoding="utf8")
                r = self.run_model(p, "compute", "--output", out)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertEqual(r.stdout, "")
                self.assertEqual(json.loads(r.stderr)["status"], "error")
                self.assertFalse(out.exists())
            p.write_text(text, encoding="utf-8-sig")
            out.write_text("keep", encoding="utf8")
            self.assertEqual(self.run_model(p, "compute", "--output", out).returncode, 2)
            self.assertEqual(out.read_text(encoding="utf8"), "keep")
            self.assertEqual(self.run_model(p, "compute", "--output", p).returncode, 2)
            self.assertEqual(p.read_text(encoding="utf-8-sig"), text)

    def test_operator_dispatch(self):
        m = dict(schema_version=1, fictional=True, question="测试", scope="示例", unit="小时")
        c = dict(m, operator="contrast", input=dict(y00=1, y10=1, y01=1, y11=3))
        self.assertEqual(tool.evaluate(c)["interaction"], 2)
        z = dict(m, operator="mixture", input=dict(a=-1, b=2, low=0, high=1))
        self.assertEqual(tool.evaluate(z)["zero"], F(2, 3))
        for field, v in (("schema_version", True), ("fictional", None), ("operator", "x"), ("input", {})):
            with self.assertRaises(ValueError):
                tool.evaluate({**c, field: v})


if __name__ == "__main__":
    unittest.main()
