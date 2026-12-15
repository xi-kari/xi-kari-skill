"""Small rational LP. Maximise c*x subject to Ax <= b, all x free. No network or dependencies."""

from fractions import Fraction as F

ZERO, ONE = F(0), F(1)


def _pivot(rows, basis, leaving, entering):
    base = rows[leaving]
    denom = base[entering]
    base = rows[leaving] = [v / denom for v in base]
    nz = [(i, x) for i, x in enumerate(base) if x]
    for k, row in enumerate(rows):
        if k == leaving or not row[entering]:
            continue
        x = row[entering]
        for i, val in nz:
            row[i] -= x * val
    basis[leaving] = entering


def _phase(rows, basis, cost):
    # Each row is in equality form. Its basic coefficient is one.
    objective = [-v for v in cost] + [ZERO]
    for b, row in zip(basis, rows):
        if cost[b]:
            objective = [a + cost[b] * v for a, v in zip(objective, row)]
    rows.append(objective)
    for _ in range(5000):
        # Bland's rule for both entering and leaving variables avoids cycling.
        j = next((k for k, value in enumerate(objective[:-1]) if value < 0), None)
        if j is None:
            return rows.pop()[-1]
        choices = ((r[-1] / r[j], basis[i], i) for i, r in enumerate(rows[:-1]) if r[j] > 0)
        leave = min(choices, default=None)
        if leave is None:
            rows.pop()
            return None
        _pivot(rows, basis, leave[2], j)
    raise ValueError("本次线性求解超过计算预算，未作结论")


def maximize(c, inequalities):
    """Returns (status, maximum, point). Inputs must be integers or Fractions."""
    m, n = len(inequalities), len(c)
    if any(len(a) != n for a, _ in inequalities):
        raise ValueError("系数维数不一致")
    # Represent each free parameter by the difference of two nonnegative variables.
    main = 2 * n + m
    na = sum(b < 0 for _, b in inequalities)
    rows, basis = [], []
    art = main
    for i, (a, b) in enumerate(inequalities):
        sign = ONE if b >= 0 else -ONE
        a = [sign * v for v in a]
        row = a + [-v for v in a] + [ZERO] * (m + na) + [sign * b]
        row[2 * n + i] = sign
        if b < 0:
            row[art] = ONE
            basis.append(art)
            art += 1
        else:
            basis.append(2 * n + i)
        rows.append(row)
    if na:
        if _phase(rows, basis, [ZERO] * main + [-ONE] * na) != 0:
            return ("infeasible", None, None)
        # Zero artificial basics can be pivoted out, or the row is redundant.
        for i in reversed(range(len(basis))):
            if basis[i] < main:
                continue
            j = next((k for k in range(main) if rows[i][k]), None)
            if j is None:
                rows.pop(i)
                basis.pop(i)
            else:
                _pivot(rows, basis, i, j)
        rows = [r[:main] + r[-1:] for r in rows]
    value = _phase(rows, basis, list(map(F, c)) + [-F(v) for v in c] + [ZERO] * m)
    if value is None:
        return ("unbounded", None, None)
    x = [ZERO] * main
    for b, row in zip(basis, rows):
        x[b] = row[-1]
    point = tuple(x[j] - x[j + n] for j in range(n))
    if value != sum(v * w for v, w in zip(c, point)) or any(
        sum(v * w for v, w in zip(a, point)) > b for a, b in inequalities
    ):
        raise ArithmeticError("证据点复核失败")
    return ("optimal", value, point)
