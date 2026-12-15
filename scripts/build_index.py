#!/usr/bin/env python3
"""Validate entries/ and build data/directory.json for the frontend.

Usage:
    python3 scripts/build_index.py            # validate + write data/directory.json
    python3 scripts/build_index.py --check    # validate only, write nothing (CI)

Each file in entries/ is YAML front matter (validated against
schema/entry.schema.json) followed by free-form markdown. The build emits one
JSON file holding every entry's front matter plus its rendered body source, so
a static wiki frontend can be built from a single fetch.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date, datetime
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
ENTRIES = ROOT / "entries"
SCHEMA = ROOT / "schema" / "entry.schema.json"
OUT = ROOT / "data" / "directory.json"


def stringify_dates(value):
    """YAML parses bare ISO dates into date objects; the schema and JSON want strings."""
    if isinstance(value, dict):
        return {k: stringify_dates(v) for k, v in value.items()}
    if isinstance(value, list):
        return [stringify_dates(v) for v in value]
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return value


def split_front_matter(text: str, path: Path) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise ValueError(f"{path.name}: file must open with a '---' front matter fence")
    end = text.find("\n---\n", 3)
    if end == -1:
        raise ValueError(f"{path.name}: front matter is not closed with '---'")
    meta = yaml.safe_load(text[4:end]) or {}
    body = text[end + 5 :].lstrip("\n")
    if not isinstance(meta, dict):
        raise ValueError(f"{path.name}: front matter must be a mapping")
    return stringify_dates(meta), body


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate only; do not write")
    args = ap.parse_args()

    validator = Draft202012Validator(json.loads(SCHEMA.read_text()))
    entries: list[dict] = []
    errors: list[str] = []

    for path in sorted(ENTRIES.glob("*.md")):
        try:
            meta, body = split_front_matter(path.read_text(), path)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        for err in sorted(validator.iter_errors(meta), key=lambda e: list(e.path)):
            loc = "/".join(str(p) for p in err.path) or "(root)"
            errors.append(f"{path.name}: {loc}: {err.message}")

        if meta.get("slug") != path.stem:
            errors.append(f"{path.name}: slug '{meta.get('slug')}' does not match filename stem")

        cap = (meta.get("source") or {}).get("capture_file")
        cap_hash = (meta.get("source") or {}).get("capture_sha256")
        if cap:
            cap_path = ROOT / cap
            if not cap_path.exists():
                errors.append(f"{path.name}: capture_file '{cap}' is missing from the repo")
            elif cap_hash:
                actual = hashlib.sha256(cap_path.read_bytes()).hexdigest()
                if actual != cap_hash:
                    errors.append(
                        f"{path.name}: capture_sha256 mismatch for '{cap}' "
                        f"(recorded {cap_hash}, file is {actual})"
                    )

        entries.append({**meta, "body_markdown": body, "entry_path": f"entries/{path.name}"})

    slugs = [e.get("slug") for e in entries]
    for slug in {s for s in slugs if slugs.count(s) > 1}:
        errors.append(f"duplicate slug: {slug}")

    known = set(slugs)
    for entry in entries:
        for ref in list(entry.get("see_also") or []) + (
            [entry["parent"]] if entry.get("parent") else []
        ):
            if ref not in known:
                errors.append(f"{entry.get('slug')}: references unknown slug '{ref}'")

    if errors:
        for e in errors:
            print(f"ERROR {e}", file=sys.stderr)
        print(f"\n{len(errors)} problem(s) in {len(entries)} entr(ies).", file=sys.stderr)
        return 1

    print(f"OK: {len(entries)} entr(ies) validated.")
    if args.check:
        return 0

    tags: dict[str, list[str]] = {}
    for entry in entries:
        for tag in entry.get("tags") or []:
            tags.setdefault(tag, []).append(entry["slug"])

    # No build timestamp: the index must be byte-identical for identical inputs,
    # or CI cannot tell a stale index from a fresh rebuild. Freshness comes from
    # the entries themselves and from git.
    payload = {
        "schema": "schema/entry.schema.json",
        "latest_verified": max((e["last_verified"] for e in entries), default=None),
        "oldest_verified": min((e["last_verified"] for e in entries), default=None),
        "count": len(entries),
        "tags": {k: sorted(v) for k, v in sorted(tags.items())},
        "entries": entries,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=False) + "\n")
    print(f"Wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
