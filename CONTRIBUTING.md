# Contributing

Real-world CSV edge cases, reproducible bug reports, and documentation improvements are welcome. Use synthetic data, never confidential exports. Open an issue describing the problem before large changes. For a pull request, add a regression test, run `python -m unittest discover -s tests -v`, and describe the expected behavior.

## Suggested tasks

- Add a configurable numeric range rule with tests.
- Add a configurable maximum field length with clear error reporting.
- Document integration with common CI/data import workflows.
- Investigate memory-bounded uniqueness checks for large files.

These are proposed tasks, not implemented features or existing community activity.
