import argparse
import json
import sys
from .core import validate


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate CSV against a JSON contract")
    parser.add_argument("csv_file")
    parser.add_argument("contract")
    parser.add_argument("--delimiter", default=",")
    parser.add_argument("--max-errors", type=int, default=100)
    parser.add_argument("--json", action="store_true", help="Emit a JSON report")
    args = parser.parse_args(argv)
    try:
        with open(args.contract, encoding="utf-8-sig") as schema:
            contract = json.load(schema)
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            result = validate(stream, contract, delimiter=args.delimiter, max_errors=args.max_errors)
    except (OSError, ValueError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{'PASS' if result['valid'] else 'FAIL'}: {result['rows']} rows, {result['error_count']} errors")
        for error in result['errors']:
            print(f"Line {error['line']}, {error['column'] or '-'}: {error['code']}")
        if result['truncated']:
            print("Additional errors omitted")
    return 0 if result['valid'] else 1


if __name__ == "__main__":
    sys.exit(main())
