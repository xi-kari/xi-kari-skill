"""Conditional contrasts and finite identification checks. Python 3.10+, stdlib."""

from __future__ import annotations

import re
from decimal import Decimal
from fractions import Fraction
from itertools import combinations


def number(v):
    """Use exact arithmetic for short decimal text, integers and rational numbers."""
    if type(v) is int and v.bit_length() <= 256:
        return Fraction(v)
    if isinstance(v, Fraction):
        return v
    if (
        isinstance(v, Decimal)
        and v.is_finite()
        and abs(v.adjusted()) <= 120
        and abs(v.as_tuple().exponent) <= 120
    ):
        v = format(v, "f")
    if (
        isinstance(v, str)
        and len(v) <= 128
        and re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+|[0-9]+/[0-9]+)", v)
    ):
        try:
            return Fraction(v)
        except ZeroDivisionError:
            pass
    raise ValueError("数值须为有限的短整数、小数或分数字符串。Python 调用请避免 float。")


def contrast(y00, y10, y01, y11):
    """Four outputs of the same model; None propagates only where needed."""
    a, b, c, d = [None if x is None else number(x) for x in (y00, y10, y01, y11)]

    def diff(x, y):
        return None if x is None or y is None else x - y

    return {
        "A": diff(b, a),
        "B": diff(c, a),
        "both": diff(d, a),
        "A_after_B": diff(d, c),
        "B_after_A": diff(d, b),
        "interaction": diff(diff(d, c), diff(b, a)),
    }


def mixture(a, b, low=0, high=1):
    """Range and zero of p*a+(1-p)*b over a closed interval of composition weights."""
    a, b, lo, hi = map(number, (a, b, low, high))
    if not 0 <= lo <= hi <= 1:
        raise ValueError("占比区间须在 [0,1] 内，且下界不大于上界")
    values = [b + p * (a - b) for p in (lo, hi)]
    root = None if a == b else b / (b - a)
    return {
        "range": sorted(values),
        "zero": "all" if a == b == 0 else root if root is not None and lo <= root <= hi else None,
        "both_signs": min(values) < 0 < max(values),
    }


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_map(obj, required, optional=()):
    require(isinstance(obj, dict), "应为 JSON 对象")
    missing = set(required) - set(obj)
    extra = set(obj) - set(required) - set(optional)
    require(not missing and not extra, f"缺字段 {sorted(missing)}，额外字段 {sorted(extra)}")


def label(v):
    require(
        isinstance(v, str) and v.strip() and len(v) <= 4000,
        "名称、依据、类别须为 1 至 4000 个字符的非空字符串",
    )
    return v


def band(kind, v):
    if v is None:
        return None
    if kind == "tag":
        if isinstance(v, list):
            require(1 <= len(v) <= 256, "类别记录须列出 1 至 256 个标签")
            tags = frozenset(map(label, v))
            require(len(tags) == len(v), "候选标签重复")
            return tags
        return frozenset([label(v)])
    if isinstance(v, list):
        require(len(v) == 2, "读数区间须为两个端点")
        a, b = map(number, v)
        require(a <= b, "读数区间端点反置")
        return (a, b)
    x = number(v)
    return (x, x)


def apart(kind, a, b):
    if a is None or b is None:
        return False
    if kind == "tag":
        return a.isdisjoint(b)
    return a[1] < b[0] or b[1] < a[0]


def permitted_sets(task, usable, seen, max_signals):
    """Only declared combinations of available, not-yet-observed signals."""
    bundles = task.get("bundles", [[s] for s in usable])
    require(isinstance(bundles, list) and len(bundles) <= 2**max_signals, "组合清单格式或大小错误")
    remaining = set(usable) - set(seen)
    permitted = set()
    expanded = set()
    for group in bundles:
        require(
            isinstance(group, list)
            and all(isinstance(k, str) for k in group)
            and len(set(group)) == len(group)
            and set(group) <= set(usable),
            "观察组合包含重复、未声明或禁用项",
        )
        items = tuple(k for k in usable if k in remaining and k in group)
        if items in expanded:
            continue
        expanded.add(items)
        for size in range(1, len(items) + 1):
            permitted.update(combinations(items, size))
    return sorted(permitted, key=lambda ss: (len(ss), ss))


def probe(task, *, validate_only=False):
    """All claims are conditional on the listed rows and declared observation model."""
    check_map(task, ["question", "scope", "target", "signals", "rows"], ["seen", "bundles"])
    label(task["question"])
    label(task["scope"])
    target, signals, rows = task["target"], task["signals"], task["rows"]
    require(isinstance(target, dict) and target.get("kind") in ("scalar", "tag"), "目标类型错误")
    numeric = target["kind"] == "scalar"
    check_map(target, ["kind", "unit"] if numeric else ["kind"], ["tolerance"] if numeric else [])
    if numeric:
        label(target["unit"])
    tol = number(target.get("tolerance", 0))
    require(tol >= 0, "容差不能小于 0")
    require(isinstance(signals, dict) and len(signals) <= 12, "最多 12 项观察")
    names = []
    for name, spec in signals.items():
        label(name)
        require(len(name) <= 256, "观察名过长")
        check_map(spec, ["kind", "usable", "basis"], ["unit"])
        require(spec["kind"] in ("scalar", "tag"), "观察类型错误")
        label(spec["basis"])
        require(type(spec["usable"]) is bool, "须明确声明该观察是否可用")
        if spec["kind"] == "scalar" or "unit" in spec:
            label(spec.get("unit"))
        if spec["usable"]:
            names.append(name)
    kinds = {s: signals[s]["kind"] for s in names}
    seen = task.get("seen", {})
    require(isinstance(seen, dict) and set(seen) <= set(names), "记录仅限已声明的可用项")
    given = {}
    for s, v in seen.items():
        require(v is not None and not isinstance(v, list), "已取得的记录应为单个读数或类别")
        given[s] = band(kinds[s], v)
    candidates = [s for s in names if s not in seen]
    permitted = permitted_sets(task, names, seen, 12)
    require(isinstance(rows, list) and 1 <= len(rows) <= 256, "须列 1 到 256 个情形")
    ids, kept, removed = set(), [], {}
    for row in rows:
        check_map(row, ["id", "answer", "readings"])
        rid = label(row["id"])
        require(len(rid) <= 256, "情形标识过长")
        require(rid not in ids, "情形标识重复")
        ids.add(rid)
        answer = row["answer"]
        if answer is not None:
            answer = number(answer) if numeric else label(answer)
        check_map(row["readings"], names)
        readings = {s: band(kinds[s], row["readings"][s]) for s in names}
        conflicts = [s for s in given if apart(kinds[s], readings[s], given[s])]
        if conflicts:
            removed[rid] = conflicts
        else:
            kept.append((rid, answer, readings))
    if validate_only:
        return
    result = {
        "retained": [r[0] for r in kept],
        "excluded_by": removed,
        "untested_signals": [s for s in signals if s not in names],
        "unknown_answers": [r[0] for r in kept if r[1] is None],
        "unknown_readings": {
            r[0]: [s for s in names if r[2][s] is None] for r in kept if None in r[2].values()
        },
    }
    if not kept:
        return {**result, "status": "inconsistent"}
    known = [r for r in kept if r[1] is not None]
    vals = sorted(set(r[1] for r in known))
    result["known_answers"] = vals
    if numeric and vals:
        result["known_bounds"] = [vals[0], vals[-1]]
    if len(known) < len(kept):
        # Missing answers prevent certification, but cannot undo a counterexample
        # already witnessed among the known answers.
        witness = None
        if len(vals) > 1 and (not numeric or vals[-1] - vals[0] > 2 * tol):
            witness = [next(r[0] for r in known if r[1] == v) for v in (vals[0], vals[-1])]
        return {**result, "status": "incomplete", "known_conflict": witness}

    return _compare(known, kinds, numeric, tol, candidates, permitted, result)


def _compare(known, kinds, numeric, tol, candidates, permitted, result):
    # Index possible collisions by the bit mask of individually separating readings.
    # For each mask retain a worst remaining pair and a witness. No pair frequencies.
    masks = {s: 1 << i for i, s in enumerate(candidates)}
    worst = {}
    for (i, a, left), (j, b, right) in combinations(known, 2):
        if a == b:
            continue
        gap = abs(a - b) if numeric else 1
        mask = sum(masks[s] for s in candidates if apart(kinds[s], left[s], right[s]))
        if mask not in worst or gap > worst[mask][0]:
            worst[mask] = (gap, [i, j])

    def residual(bundle):
        mask = sum(masks[s] for s in bundle)
        value, witness = max(
            (v for m, v in worst.items() if (m & mask) == 0), key=lambda v: v[0], default=(0, None)
        )
        info = {"sufficient": value <= 2 * tol, "pair": witness}
        if numeric:
            info.update(diameter=value, radius=Fraction(value, 2))
        return info

    base = residual(())
    result.update(current=base, minimal_sets=[], single={}, best_numeric_sets=[])
    if base["sufficient"]:
        result["status"] = "identified" if not worst else "within_tolerance"
        return result
    best = base.get("diameter")
    for subset in permitted:
        if len(subset) > 1 and any(set(s) <= set(subset) for s in result["minimal_sets"]):
            continue
        item = residual(subset)
        if len(subset) == 1:
            item["separates_some_conflict"] = any(
                m & masks[subset[0]] and w[0] > 2 * tol for m, w in worst.items()
            )
            result["single"][subset[0]] = item
        if item["sufficient"]:
            result["minimal_sets"].append(list(subset))
        elif numeric and item["diameter"] < base["diameter"] and item["diameter"] <= best:
            if item["diameter"] < best:
                best = item["diameter"]
                result["best_numeric_sets"] = []
            if not any(set(r["signals"]) <= set(subset) for r in result["best_numeric_sets"]):
                result["best_numeric_sets"].append({"signals": list(subset), **item})
    if result["minimal_sets"]:
        result["best_numeric_sets"] = []
    result["status"] = "unresolved"
    return result
