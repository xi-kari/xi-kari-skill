#!/usr/bin/env python3
"""Check what supplied observations establish under a declared mathematical model."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

# Run directly from a copied, read-only installation, including with python -I.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from finite_tools import _encode_report, write_result
    from math_bounds import decompose, study
    from math_observations import check_map, contrast, label, mixture, probe, require
    from xikari_paths import require_external_output
finally:
    sys.path.pop(0)

FORMAT = "xikari-math-reasoning-1"
NOTICE = "仅核算所给关系和范围。来源、单位、现实因果、概率与采集权限须另核。"
MAX_INPUT_BYTES = 512 * 1024


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, "JSON 字段重复")
        obj[key] = value
    return obj


def _invalid_number(_):
    raise ValueError("数值必须有限")


def read_model(path: Path):
    """Read a bounded model with the same numeric precision for all callers."""
    with path.open("rb") as stream:
        raw = stream.read(MAX_INPUT_BYTES + 1)
    require(len(raw) <= MAX_INPUT_BYTES, "输入超过 512 KiB")
    model = json.loads(
        raw.decode("utf-8-sig"),
        object_pairs_hook=_unique,
        parse_float=Decimal,
        parse_constant=_invalid_number,
    )
    return model, {"path": str(path.resolve()), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _serializable(value):
    """Preserve exact decimals and non-integer fractions as strings in JSON."""
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else str(value)
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, dict):
        return {k: _serializable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serializable(v) for v in value]
    return value


def evaluate(model, *, validate_only=False):
    """Validate the declared question and return the model-specific result."""
    require(isinstance(model, dict), "模型应为 JSON 对象")
    task = model.copy()
    version = task.pop("schema_version", None)
    require(type(version) is int and version == 1, "schema_version 须为整数 1")
    require(type(task.pop("fictional", None)) is bool, "须明示是否为教学构造")
    operator = label(task.pop("operator", None))
    if operator == "bounds":
        return study(task, validate_only=validate_only)
    if operator == "observations":
        return probe(task, validate_only=validate_only)

    # Descriptive arithmetic keeps its original units and declared comparison.
    check_map(task, ["question", "scope", "unit", "input"])
    for key in ("question", "scope", "unit"):
        label(task[key])
    functions = {
        "contrast": (contrast, ("y00", "y10", "y01", "y11")),
        "mixture": (mixture, ("a", "b", "low", "high")),
        "decompose": (decompose, ("before", "after", "shares_before", "shares_after")),
    }
    require(operator in functions, "未知的计算方法")
    function, keys = functions[operator]
    check_map(task["input"], keys)
    result = function(**task["input"])
    if not validate_only:
        return result


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--model", type=Path, required=True)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("validate", help="Check the mathematical input without searching for solutions")
    compute = commands.add_parser("compute", help="Return conditional results in JSON")
    compute.add_argument("--output", type=Path, help="New external JSON file (default: stdout)")
    args = cli.parse_args(argv)
    try:
        if args.command == "compute" and args.output is not None:
            require_external_output(args.output, __file__)
            require(not args.output.is_symlink() and not args.output.exists(), "请使用安装目录外的新文件名")
        model, source = read_model(args.model)
        result = evaluate(model, validate_only=args.command == "validate")
        report = {
            "format": FORMAT,
            "notice": NOTICE,
            "input_file": source,
            "operator": model["operator"],
            "fictional": model["fictional"],
        }
        if args.command == "validate":
            report["status"] = "valid_model"
        else:
            report.update(status="computed", model=_serializable(model), result=_serializable(result))
            if args.output is not None:
                target = write_result(report, args.output)
                report = {"output": str(target), "format": FORMAT, "notice": NOTICE}
        sys.stdout.write(_encode_report(report).decode("utf-8"))
    except (ValueError, ArithmeticError, OSError, RecursionError) as exc:
        print(
            json.dumps({"format": FORMAT, "status": "error", "error": str(exc)}, ensure_ascii=False),
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
