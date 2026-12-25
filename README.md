# SpecimenTraceMap

**Detect contradictory physical-specimen provenance before spectroscopy analysis.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Read CSV records, group by collection + specimen ID (not spectrum ID), report inconsistent canonical material labels, repeated spectrum IDs and conflicting physical sample metadata; map aliases explicitly.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
specimentracemap examples/clean.json
specimentracemap examples/flagged.json --json
```

Or run without installing: `python specimentracemap.py examples/clean.json`.

## Input contract

csv relative path, aliases mapping exact raw material strings to canonical labels; columns collection,specimen,spectrum,material,instrument. Missing identifiers rejected. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from specimentracemap import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
specimens: 2
unique_spectra: 3
label_conflicts: 0
duplicate_spectra: 0
exit: 0
```
### Flagged fixture

```text
specimens: 2
unique_spectra: 2
label_conflicts: 1
duplicate_spectra: 1
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Does not infer specimen equivalence from similar spectra, or identify material. Instrument variation alone is legal. IDs are collection-scoped.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
