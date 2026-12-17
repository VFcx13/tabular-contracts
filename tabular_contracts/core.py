import csv
import re
from datetime import date
from decimal import Decimal, InvalidOperation


class ContractError(ValueError):
    """The contract itself is invalid."""


def _check_contract(contract):
    if not isinstance(contract, dict) or set(contract) - {"columns", "allow_extra"}:
        raise ContractError("Expected columns and optional allow_extra")
    columns = contract.get("columns")
    if not isinstance(columns, dict) or not columns:
        raise ContractError("columns must be a nonempty object")
    if type(contract.get("allow_extra", False)) is not bool:
        raise ContractError("allow_extra must be boolean")
    for name, rule in columns.items():
        if not isinstance(name, str) or not name or not isinstance(rule, dict):
            raise ContractError("Invalid column definition")
        if set(rule) - {"type", "required", "unique", "enum"}:
            raise ContractError(f"Unknown rule for {name}")
        if rule.get("type", "string") not in ("string", "integer", "decimal", "date", "boolean"):
            raise ContractError(f"Unknown type for {name}")
        for flag in ("required", "unique"):
            if type(rule.get(flag, False)) is not bool:
                raise ContractError(f"{flag} must be boolean for {name}")
        if "enum" in rule and (not isinstance(rule["enum"], list) or not rule["enum"] or not all(isinstance(v, str) for v in rule["enum"])):
            raise ContractError(f"enum must be a nonempty list of strings for {name}")
    return columns


def _valid(value, kind):
    if kind == "string":
        return True
    if kind == "integer":
        return re.fullmatch(r"[+-]?[0-9]+", value) is not None
    if kind == "decimal":
        if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", value):
            return False
        try:
            return Decimal(value).is_finite()
        except InvalidOperation:
            return False
    if kind == "date":
        try:
            return bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value)) and date.fromisoformat(value) is not None
        except ValueError:
            return False
    return value.lower() in ("true", "false")


def validate(stream, contract, *, delimiter=",", max_errors=100):
    """Validate a text stream. Return a bounded, JSON-serializable report.

    Row numbers are physical ending line numbers (including multiline fields).
    Unique and enum constraints compare exact, nonempty strings.
    """
    columns = _check_contract(contract)
    if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter in '\r\n\x00"':
        raise ValueError("delimiter must be one character other than quote, NUL or newline")
    if type(max_errors) is not int or max_errors < 1:
        raise ValueError("max_errors must be a positive integer")
    errors = []
    total = rows = 0

    def add(line, column, code):
        nonlocal total
        total += 1
        if len(errors) < max_errors:
            errors.append({"line": line, "column": column, "code": code})

    def report():
        return {"valid": total == 0, "rows": rows, "error_count": total,
                "errors": errors, "truncated": total > len(errors)}

    reader = csv.reader(stream, delimiter=delimiter, strict=True)
    try:
        header = next(reader, None)
        if not header:
            add(1, None, "missing_header")
            return report()
        positions = {}
        for i, name in enumerate(header):
            if not name:
                add(reader.line_num, None, "empty_header")
            if name in positions:
                add(reader.line_num, name, "duplicate_header")
            positions[name] = i
            if name not in columns and not contract.get("allow_extra", False):
                add(reader.line_num, name, "unexpected_column")
        for name in columns:
            if name not in positions:
                add(reader.line_num, name, "missing_column")
        if total:
            return report()
        seen = {name: set() for name, rule in columns.items() if rule.get("unique")}
        for row in reader:
            rows += 1
            line = reader.line_num
            if len(row) != len(header):
                add(line, None, "wrong_width")
                continue
            for name, rule in columns.items():
                value = row[positions[name]]
                if not value.strip():
                    if rule.get("required"):
                        add(line, name, "required")
                    continue
                if not _valid(value, rule.get("type", "string")):
                    add(line, name, "invalid_type")
                if "enum" in rule and value not in rule["enum"]:
                    add(line, name, "invalid_enum")
                if name in seen:
                    if value in seen[name]:
                        add(line, name, "duplicate_value")
                    seen[name].add(value)
    except csv.Error:
        add(reader.line_num, None, "malformed_csv")
    return report()
