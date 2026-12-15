"""Bounds, witnesses and prospective readings in a shared linear model. Python 3.10+."""

from fractions import Fraction as F

from math_observations import check_map, label, number, permitted_sets, require
from math_simplex import maximize


def neg(x):
    return tuple(-t for t in x)


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def limits(vector, low, high):
    out = []
    if low is not None:
        out.append((neg(vector), -low))
    if high is not None:
        out.append((vector, high))
    return out


def reading_regions(spans):
    """Split attainable scalar readings into disjoint yes/no/undecided intervals."""
    edges = sorted({r[k] for r in spans.values() for k in ("low", "high") if r[k] is not None})
    atoms = []
    for a, b in zip([None] + edges, edges + [None]):
        if a is not None and b is not None:
            mid = F(a + b, 2)
        elif b is not None:
            mid = b - 1
        elif a is not None:
            mid = a + 1
        else:
            mid = 0
        atoms.append((a, b, False, mid))
        if b is not None:
            atoms.append((b, b, True, b))

    def includes(v, x):
        lo, hi = v["low"], v["high"]
        return (lo is None or x > lo or (x == lo and v["low_closed"])) and (
            hi is None or x < hi or (x == hi and v["high_closed"])
        )

    out = []
    for lo, hi, closed, x in atoms:
        tags = [k for k, v in spans.items() if includes(v, x)]
        if not tags:
            continue
        status = tags[0] if len(tags) == 1 else "unresolved"
        if (
            out
            and out[-1]["status"] == status
            and out[-1]["high"] == lo
            and (out[-1]["high_closed"] or closed)
        ):
            out[-1].update(high=hi, high_closed=closed)
        else:
            out.append(dict(low=lo, high=hi, low_closed=closed, high_closed=closed, status=status))
    return out


def study(case, *, validate_only=False):
    """One fixed model, one question. No fit to invented priors, samples or defaults."""
    check_map(
        case,
        ["question", "scope", "role", "parameters", "target", "constraints"],
        ["signals", "seen", "bundles"],
    )
    label(case["question"])
    label(case["scope"])
    role, params, target = case["role"], case["parameters"], case["target"]
    require(role in ("shares", "coefficients"), "需声明总体构成或关系系数")
    require(isinstance(params, dict) and 1 <= len(params) <= 6, "须提供 1 至 6 个参数")
    for name, unit in params.items():
        label(name)
        require(len(name) <= 256, "参数名过长")
        label(unit)
        if role == "shares":
            require(unit == "1", "占比参数均须使用单位 1")
    names = tuple(params)

    def vector(d):
        require(isinstance(d, dict) and set(d) <= set(names), "未知的线性项")
        return tuple(number(d.get(k, 0)) for k in names)

    require(isinstance(target, dict), "目标格式错误")
    rule = target.get("rule", "range")
    require(rule in ("range", "at_least", "at_most"), "目标规则错误")
    numeric = rule == "range"
    check_map(
        target,
        ["form", "unit"] + ([] if numeric else ["threshold"]),
        ["rule"] + (["tolerance"] if numeric else []),
    )
    label(target["unit"])
    q = vector(target["form"])
    tol = number(target.get("tolerance", 0))
    require(tol >= 0, "容差不能为负")
    threshold = None if numeric else number(target["threshold"])
    domain = []
    if role == "shares":
        domain.extend(limits((F(1),) * len(names), 1, 1))
        for k in names:
            domain.extend(limits(vector({k: 1}), 0, None))
    evidence = {}
    require(isinstance(case["constraints"], list) and len(case["constraints"]) <= 20, "约束最多 20 条")
    for spec in case["constraints"]:
        check_map(spec, ["id", "form", "unit", "basis"], ["low", "high"])
        key = label(spec["id"])
        require(key not in evidence, "约束 ID 重复")
        label(spec["basis"])
        label(spec["unit"])
        lo, hi = (number(spec[k]) if k in spec else None for k in ("low", "high"))
        require(lo is not None or hi is not None, "约束缺少上下界")
        require(lo is None or hi is None or lo <= hi, "单条约束端点反置")
        evidence[key] = limits(vector(spec["form"]), lo, hi)

    signals, seen = case.get("signals", {}), case.get("seen", {})
    require(isinstance(signals, dict) and len(signals) <= 6, "观察最多 6 项")
    available = {}
    for s, spec in signals.items():
        label(s)
        require(len(s) <= 256, "观察名过长")
        require(s not in evidence, "观察和约束名称不得重复")
        check_map(spec, ["usable", "basis"], ["form", "error", "unit"])
        label(spec["basis"])
        require(type(spec["usable"]) is bool, "须声明可用性")
        if spec["usable"]:
            require("error" in spec and "form" in spec, "请明示读数关系及误差界")
            label(spec.get("unit"))
            error = number(spec["error"])
            require(error >= 0, "读数误差界不能为负")
            available[s] = (vector(spec["form"]), error)
        else:
            check_map(spec, ["usable", "basis"])
    require(isinstance(seen, dict) and set(seen) <= set(available), "已读值须来自可用记录")
    for s, raw in seen.items():
        a, err = available[s]
        v = number(raw)
        evidence[s] = limits(a, v - err, v + err)
    permitted = permitted_sets(case, available, seen, 6)
    if validate_only:
        return

    report = dict(
        used=list(evidence),
        excluded=[s for s in signals if s not in available],
    )
    return _solve(names, domain, evidence, q, rule, tol, threshold, available, permitted, report)


def _solve(names, domain, evidence, q, rule, tol, threshold, available, permitted, report):
    """Bound one question before spending effort on future observations."""
    zero = (F(0),) * len(names)
    numeric = rule == "range"

    def solution(x):
        return dict(zip(names, x)) if x is not None else None

    def constraints(ids):
        return domain + [row for key in ids for row in evidence[key]]

    rows = constraints(evidence)
    state, negative_min, x = maximize(neg(q), rows)
    if state == "infeasible":
        core = list(evidence)
        for key in list(core):
            trial = [t for t in core if t != key]
            if maximize(zero, constraints(trial))[0] == "infeasible":
                core = trial
        return dict(**report, status="inconsistent", conflict=core)
    lo = -negative_min if negative_min is not None else None
    _, hi, y = maximize(q, rows)
    report.update(
        lower=lo,
        upper=hi,
        lower_at=solution(x),
        upper_at=solution(y),
        unbounded=[side for side, v in (("below", lo), ("above", hi)) if v is None],
    )
    if numeric:
        definite = lo is not None and hi is not None and hi - lo <= 2 * tol
        status = ("identified" if lo == hi else "within_tolerance") if definite else "unresolved"
    else:
        yes = (
            (lo is not None and lo >= threshold)
            if rule == "at_least"
            else (hi is not None and hi <= threshold)
        )
        no = (
            (hi is not None and hi < threshold) if rule == "at_least" else (lo is not None and lo > threshold)
        )
        definite = yes or no
        status = "yes" if yes else "no" if no else "unresolved"
        if (lo is None or lo <= threshold) and (hi is None or hi >= threshold):
            report["boundary_at"] = solution(maximize(zero, rows + limits(q, threshold, threshold))[2])
    report.update(status=status, minimal_sets=[], checks=[])
    if definite or not permitted:
        return report

    report["checks"], report["minimal_sets"] = _check_observations(
        names, rows, q, rule, tol, threshold, available, permitted
    )
    return report


def _check_observations(names, rows, q, rule, tol, threshold, available, permitted):
    n = len(names)
    zero = (F(0),) * n
    numeric = rule == "range"
    # Two independent parameter vectors must both respect the same evidence.
    # Equal possible readings intersect exactly when their centres are <= 2*error apart.
    copies = [(a + zero, b) for a, b in rows] + [(zero + a, b) for a, b in rows]
    sign = -1 if rule == "at_most" else 1
    score = tuple(sign * t for t in q)
    boundary = sign * threshold if not numeric else None
    if not numeric:
        copies += limits(score + zero, boundary, None)

    def projection(name, passed):
        # The possible readings of one scalar are an interval. On the strict
        # (failed) side use the closure to find bounds, then test endpoint
        # attainability on the original open half-space. Both sides exist here.
        a, err = available[name]
        section = rows + (limits(score, boundary, None) if passed else limits(score, None, boundary))
        ends = {}
        for side, orientation in (("low", -1), ("high", 1)):
            _, limit, _ = maximize(tuple(orientation * u for u in a), section)
            val, closed = None, False
            if limit is not None:
                val = orientation * (limit + err)
                closed = True
                if not passed:
                    face = rows + limits(a, val - err, val + err)
                    state, opp, _ = maximize(neg(score), face)
                    if state == "infeasible":
                        raise ArithmeticError("投影端点不可达")
                    closed = state == "unbounded" or -opp < boundary
            ends[side] = val
            ends[side + "_closed"] = closed
        return ends

    def separation(group):
        conditions = list(copies)
        for name in group:
            a, e = available[name]
            conditions += limits(a + neg(a), -2 * e, 2 * e)
        if numeric:
            state, width, pair = maximize(q + neg(q), conditions)
            ok = width is not None and width <= 2 * tol
            info = dict(worst_diameter=width, unbounded=state == "unbounded")
            if state == "unbounded":
                pair = maximize(zero + zero, conditions + limits(q + neg(q), 2 * tol + 1, None))[2]
        else:
            state, bottom, pair = maximize(zero + neg(score), conditions)
            ok = bottom is not None and -bottom >= boundary
            info = {}
            if state == "unbounded":
                pair = maximize(zero + zero, conditions + limits(zero + score, None, boundary - 1))[2]
        if not numeric and len(group) == 1:
            info["possible_readings"] = {"yes": projection(group[0], True), "no": projection(group[0], False)}
            info["reading_regions"] = reading_regions(info["possible_readings"])
        if state == "infeasible" or (not ok and pair is None):
            raise ArithmeticError("成对情形复核失败")
        if not ok:
            left, right = pair[:n], pair[n:]
            shared = {s: (dot(available[s][0], left) + dot(available[s][0], right)) / 2 for s in group}
            info["counterexample"] = dict(
                first=dict(zip(names, left)),
                second=dict(zip(names, right)),
                answers=[dot(q, left), dot(q, right)],
                same_readings=shared,
            )
        return dict(signals=list(group), sufficient=ok, **info)

    checks, minimal = [], []
    for group in permitted:
        if any(set(k) <= set(group) for k in minimal):
            continue
        outcome = separation(group)
        checks.append(outcome)
        if outcome["sufficient"]:
            minimal.append(list(group))
    return checks, minimal


def decompose(before, after, shares_before, shares_after):
    """Symmetric arithmetic decomposition on the same strata in two periods."""
    maps = (before, after, shares_before, shares_after)
    require(
        all(isinstance(d, dict) and 1 <= len(d) <= 256 for d in maps)
        and all(set(d) == set(before) for d in maps),
        "前后须使用相同的 1 至 256 个组别",
    )
    for k in before:
        label(k)
    v, w, p, r = (tuple(number(d[k]) for k in before) for d in maps)
    require(sum(p) == sum(r) == 1 and min(p + r) >= 0, "各期占比须非负，合计精确为 1")
    within = sum((a + b) * (y - x) for a, b, x, y in zip(p, r, v, w)) / 2
    mix = sum((b - a) * (x + y) for a, b, x, y in zip(p, r, v, w)) / 2
    return dict(
        before=dot(p, v),
        after=dot(r, w),
        change=dot(r, w) - dot(p, v),
        within=within,
        composition=mix,
        standardized_before=dot(p, w) - dot(p, v),
        standardized_after=dot(r, w) - dot(r, v),
    )
