<div align="center">

<img src="assets/banner.svg" alt="SpecimenTraceMap · One specimen, two instruments" width="100%">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/SpecimenTraceMap/actions/workflows/ci.yml)

</div>

**Trace spectra back to collection and specimen IDs to find label conflicts, duplicate spectra and train/test leakage across instruments.**

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

## One-minute demo

In [splits.csv](examples/splits.csv), spectra `x` and `y` use different instruments and IDs. Both belong to specimen 1 in collection A, but one is in train and the other in test.

From the checkout with Python 3.11 or later

```bash
python specimentracemap.py examples/splits.json --json
```

[Input](examples/splits.json) → [Full report](examples/splits.report.json) · `REVIEW` · exit `1`.

<details>
<summary>Inspect the JSON example</summary>

Input

```json
{"csv":"splits.csv","aliases":{"Qtz":"Quartz"},"split_column":"partition"}
```

Reported `summary`

```json
{"specimens":2,"unique_spectra":3,"label_conflicts":0,"duplicate_spectra":0,"split_conflicts":1}
```

</details>

<img src="assets/concept.svg" alt="Spectra x and y use different instruments but share specimen A/1. One is in train and the other in test. B/1 is separate." width="100%">

> Review the partition at specimen level. The Qtz alias resolves to Quartz, so this finding concerns the split, not the material label.

## Choose the unit of separation

Set `split_column` to the exact CSV header for the partition, distinct from the five identity columns. Every row must then have a nonblank split. The checker trims surrounding whitespace, compares labels case-sensitively and reports one entry per shared `(collection, specimen)` in `details.split_conflicts`.

Spectra of the same specimen may use different instruments inside a split. Specimen 1 in collection B is independent of specimen 1 in A. Material aliases do not merge specimen identities. Omit the option when a study deliberately splits by spectrum. The tool cannot link one physical object across unrelated IDs.

## Why SpecimenTraceMap?

- An alias looks like a new material.
- A spectrum ID repeats.
- One specimen receives conflicting labels.

## How it works

Read CSV records, group by collection + specimen ID (not spectrum ID), report inconsistent canonical material labels, repeated spectrum IDs and conflicting physical sample metadata; map aliases explicitly.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python specimentracemap.py examples/clean.json
python -m pip install .
specimentracemap examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
specimentracemap examples/flagged.json
```

<img src="assets/demo.svg" alt="SpecimenTraceMap terminal runs, clean.json exits 0 and flagged.json exits 1" width="100%">

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from specimentracemap import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["csv"] = "flagged.csv"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "specimens": 2,
  "unique_spectra": 2,
  "label_conflicts": 1,
  "duplicate_spectra": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
specimentracemap examples/clean.json --json > report.json
```

## Input and output

csv relative path, aliases mapping exact raw material strings to canonical labels; columns collection,specimen,spectrum,material,instrument. Missing identifiers rejected.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `csv` | `clean.csv` | `flagged.csv` |
| `aliases` | object (1) | object (1) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `specimens` | `2` | `2` |
| `unique_spectra` | `3` | `2` |
| `label_conflicts` | `0` | `1` |
| `duplicate_spectra` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
specimentracemap [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Does not infer specimen equivalence from similar spectra, or identify material. Instrument variation alone is legal. IDs are collection-scoped.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, standard library, v0.1.0, 0BSD" width="490">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
