# Tabular Contracts

An offline, dependency-free Python CLI and library for checking CSV exports against explicit JSON data contracts. Intended for small data pipelines, inventory exports, and CI jobs that need predictable validation before importing data.

**Status:** early-stage v0.1.0. No adoption or performance claims are made.

## Quick start

Python 3.9+ is required. From a clone of this repository, no installation is needed:

```sh
python -m tabular_contracts examples/inventory.csv examples/inventory.contract.json --json
```

Optional local installation:

```sh
python -m pip install .
tabular-contracts examples/inventory.csv examples/inventory.contract.json
```

The project is not represented as published on PyPI. The package name has not been checked for availability there.

## Contracts

```json
{
  "allow_extra": false,
  "columns": {
    "sku": {"required": true, "unique": true},
    "price": {"type": "decimal", "required": true},
    "status": {"enum": ["active", "archived"]}
  }
}
```

All declared columns must appear in the header, regardless of whether their values are required. Column order may vary. Extra columns are rejected unless `allow_extra` is true. Duplicate or empty headers and rows of the wrong width are rejected. Blank or whitespace-only values are allowed unless `required` is true. Optional blanks skip all other checks.

Supported types: `string` (default), `integer`, `decimal` (finite base-10 values, no exponent), `date` (YYYY-MM-DD), `boolean` (true/false, case insensitive). Unique and enum comparisons use exact strings, not normalized numeric values. CSV is read as UTF-8, with optional BOM; quoted multiline fields are supported.

Use `--delimiter ';'` for semicolon-separated exports. Use `--max-errors 50` to cap the number of detailed errors retained. All detected errors are counted. Exit codes: 0 valid, 1 invalid CSV, 2 invalid contract or unreadable input.

## Library usage

```python
from tabular_contracts import validate

with open('examples/inventory.csv', encoding='utf-8-sig', newline='') as source:
    result = validate(source, {'allow_extra': True, 'columns': {'sku': {'unique': True}}})
print(result)
```

Reports identify physical ending line numbers, column names, and error codes, not cell values. Data stays local; there is no network access or telemetry in the validator. Column names can still be sensitive. Avoid sharing confidential reports. Uniqueness checking retains distinct values in memory, and malformed CSV can stop further validation. This tool is not a sanitizer for spreadsheet formula injection or a full schema engine.

## Development

```sh
python -m unittest discover -s tests -v
```

The GitHub Actions workflow is configured for Linux, Windows and macOS. See CONTRIBUTING.md for proposed improvements. CI results are available only after the repository is published and the workflow runs.

## License

MIT. See LICENSE.
