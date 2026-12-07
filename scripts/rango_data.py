#!/usr/bin/env python3
"""Zero-dependency CLI helper for importing/exporting Rango JSON data via the REST API.

Examples:
  python scripts/rango_data.py import docs/sample-import.json --dry-run
  python scripts/rango_data.py import docs/sample-import.json --url http://localhost:8000
  python scripts/rango_data.py import my-kitchen.json --update
  python scripts/rango_data.py export backup.json --url http://localhost:8000
  python scripts/rango_data.py template starter.json
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path


def _request_json(url: str, method: str = "GET", payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code} error from {url}:\n{body}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"Could not connect to {url}: {exc.reason}", file=sys.stderr)
        sys.exit(1)


def cmd_import(args: argparse.Namespace) -> None:
    path = Path(args.file)
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        sys.exit(1)

    try:
        raw_data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON in {path}: {exc}", file=sys.stderr)
        sys.exit(1)

    base = args.url.rstrip("/")
    result = _request_json(
        f"{base}/api/data/import",
        method="POST",
        payload={
            "data": raw_data,
            "on_conflict": "update" if args.update else "skip",
            "missing_ingredient_status": args.missing_status,
            "dry_run": args.dry_run,
        },
    )

    mode = "DRY RUN (no changes saved)" if result.get("dry_run") else "IMPORTED"
    print(f"=== {mode} ===")
    for key in ("stores", "staples", "family_members", "tags", "pantry", "recipes", "freezer"):
        counts = result.get(key, {})
        print(
            f"  {key:<15} +{counts.get('created', 0)} new, "
            f"~{counts.get('updated', 0)} updated, "
            f"={counts.get('skipped', 0)} skipped"
        )

    warnings = result.get("warnings") or []
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  - {w}")


def cmd_export(args: argparse.Namespace) -> None:
    base = args.url.rstrip("/")
    data = _request_json(f"{base}/api/data/export")
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if args.file == "-":
        sys.stdout.write(text)
    else:
        out_path = Path(args.file)
        out_path.write_text(text, encoding="utf-8")
        print(f"Exported Rango data to {out_path}")


def cmd_template(args: argparse.Namespace) -> None:
    base = args.url.rstrip("/")
    data = _request_json(f"{base}/api/data/template")
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if args.file == "-":
        sys.stdout.write(text)
    else:
        out_path = Path(args.file)
        out_path.write_text(text, encoding="utf-8")
        print(f"Wrote starter template to {out_path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import or export Rango kitchen data as JSON.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_imp = sub.add_parser("import", help="Import a JSON file into Rango")
    p_imp.add_argument("file", help="Path to JSON file")
    p_imp.add_argument("--url", default="http://localhost:8000", help="Rango base URL")
    p_imp.add_argument("--update", action="store_true", help="Update existing items instead of skipping")
    p_imp.add_argument(
        "--missing-status",
        choices=["out_of_stock", "in_stock", "running_low"],
        default="out_of_stock",
        help="Status for recipe ingredients not listed in pantry (default: out_of_stock)",
    )
    p_imp.add_argument("--dry-run", action="store_true", help="Preview counts without saving changes")
    p_imp.set_defaults(func=cmd_import)

    p_exp = sub.add_parser("export", help="Export all Rango data to JSON")
    p_exp.add_argument("file", help="Output path (or '-' for stdout)")
    p_exp.add_argument("--url", default="http://localhost:8000", help="Rango base URL")
    p_exp.set_defaults(func=cmd_export)

    p_tpl = sub.add_parser("template", help="Fetch the starter JSON template")
    p_tpl.add_argument("file", help="Output path (or '-' for stdout)")
    p_tpl.add_argument("--url", default="http://localhost:8000", help="Rango base URL")
    p_tpl.set_defaults(func=cmd_template)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
