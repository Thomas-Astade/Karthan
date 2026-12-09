#!/usr/bin/env python3
"""Temporary build entry point for the Karthan author website."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
VERSION = "0.1.0-dummy"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--require-production", action="store_true",
                        help="Fail unless a deployable production build is available.")
    args = parser.parse_args()
    if args.require_production:
        print("Production build not available: dummy generator.", file=sys.stderr)
        return 2
    output = ROOT / "dist"
    marker = output / "build-info.json"
    # Never overwrite an existing website or follow output symlinks.
    if output.is_symlink() or (output.exists() and not output.is_dir()):
        print("Unsafe dist path; build aborted.", file=sys.stderr)
        return 1
    if output.exists() and any(output.iterdir()):
        try:
            if marker.is_symlink() or json.loads(marker.read_text(encoding="utf-8"))["mode"] != "dummy":
                raise ValueError("Not a dummy build")
            if any(p.is_symlink() or not p.is_file() or p.name not in {"index.html", "build-info.json"}
                   for p in output.iterdir()):
                raise ValueError("Unexpected output files")
        except (OSError, ValueError, KeyError, TypeError):
            print("Existing dist is not a recognised dummy build; nothing overwritten.", file=sys.stderr)
            return 1
    output.mkdir(exist_ok=True)
    # Write the non-publishable marker first, so an interrupted run is safe.
    marker.write_text(json.dumps({"schema_version": 1, "generator_version": VERSION,
                                 "mode": "dummy", "publishable": False}, indent=2) + "\n", encoding="utf-8")
    (output / "index.html").write_text("""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<title>Karthan – Build-Test</title></head><body><h1>Karthan – Build-Test</h1>
<p>Nur Testausgabe. Keine produktive Autorenwebsite.</p>
<p lang="en">Test output only. Not a production website.</p></body></html>
""", encoding="utf-8")
    print("DUMMY: dist/index.html and dist/build-info.json generated; NOT publishable.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
