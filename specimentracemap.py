"""Local-first project analysis and CLI."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "SpecimenTraceMap"
TAGLINE = "Detect contradictory physical-specimen provenance before spectroscopy analysis."


def analyze(data, base_dir):
    import csv
    from collections import defaultdict

    aliases = data["aliases"]
    if not isinstance(aliases, dict) or any(
        not isinstance(v, str) or not v for v in aliases.values()
    ):
        raise ValueError("aliases")
    p = (base_dir / data["csv"]).resolve()
    if not p.is_relative_to(base_dir.resolve()) or p.stat().st_size > 10_000_000:
        raise ValueError("path/size")
    groups = defaultdict(list)
    seen = {}
    dupes = []
    with p.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = ["collection", "specimen", "spectrum", "material", "instrument"]
        if reader.fieldnames is None or not set(fields) <= set(reader.fieldnames):
            raise ValueError("columns")
        for r in reader:
            if any(not r[k] for k in fields):
                raise ValueError("empty identity field")
            c, s, z, m, i = [r[k].strip() for k in fields]
            if not all((c, s, z, m, i)):
                raise ValueError("blank identity")
            m = aliases.get(m, m)
            key = (c, z)
            if key in seen:
                dupes.append(
                    {"collection": c, "spectrum": z, "conflicting": seen[key] != (s, m, i)}
                )
            else:
                seen[key] = (s, m, i)
            groups[c, s].append((z, m, i))
    conflicts = []
    out = []
    for (c, s), rr in sorted(groups.items()):
        labels = sorted({m for _, m, _ in rr})
        inst = sorted({i for _, _, i in rr})
        row = {
            "collection": c,
            "specimen": s,
            "materials": labels,
            "instruments": inst,
            "spectra": len({z for z, _, _ in rr}),
        }
        out.append(row)
        if len(labels) > 1:
            conflicts.append(row)
    return report(
        bool(groups) and not (conflicts or dupes),
        {
            "specimens": len(groups),
            "unique_spectra": len(seen),
            "label_conflicts": len(conflicts),
            "duplicate_spectra": len(dupes),
        },
        {"specimens": out, "conflicts": conflicts, "duplicates": dupes},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
