#!/usr/bin/env python3
"""Install a pinned official reference outside repositories or read a bounded section."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from ste_dictionary import headword_lists

DICTIONARY_FILE = "issue9-dictionary.json"
URL = "https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf"
SHA256 = "d1f4ea9e7cd6e46b47aa9057209f99e78c0e9cfc4e27a5b07895b05c1a166431"


def reference_dir():
    return (
        Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local/share")))
        / "asd-ste100"
    )


def verify(data):
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(
            "Issue 9 digest differs from the audited source; review the source before updating"
        )


def install(directory):
    # A user invokes this explicitly. The linter has no network path.
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as source:
        data = source.read(10_000_001)
    verify(data)
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as temporary:
        pdf = Path(temporary) / "issue9.pdf"
        text = Path(temporary) / "issue9.txt"
        pdf.write_bytes(data)
        subprocess.run(
            ["pdftotext", "-layout", str(pdf), str(text)],
            check=True,
            capture_output=True,
        )
        entries = headword_lists(text.read_text(encoding="utf-8"))
        dictionary = Path(temporary) / DICTIONARY_FILE
        dictionary.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
        text.replace(directory / "issue9.txt")
        dictionary.replace(directory / DICTIONARY_FILE)
    print(directory)


def dictionary_uses(directory):
    path = directory / DICTIONARY_FILE
    if not path.is_file():
        raise ValueError("local dictionary is missing. Run standard.py install")
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, dict) or any(
        not isinstance(words, list)
        or not words
        or not all(isinstance(word, str) and word for word in words)
        for words in (entries.get("approved"), entries.get("unapproved"))
    ):
        raise ValueError(
            "local dictionary has invalid headword lists. Run standard.py install"
        )
    approved = set(entries["approved"])
    return {word: word in approved for word in entries["unapproved"]}


def reference_text(directory):
    path = directory / "issue9.txt"
    if not path.is_file():
        raise ValueError("local reference text is missing; run standard.py install")
    return path.read_text(encoding="utf-8")


def excerpt(directory, query, context):
    lines = reference_text(directory).splitlines()
    query = " ".join(query.casefold().split())
    hits = [
        i for i, line in enumerate(lines) if query in " ".join(line.casefold().split())
    ]
    if not hits:
        raise ValueError(f"no reference match for {query!r}")
    for i in hits[:5]:
        print(f"--- reference line {i + 1} ---")
        print("\n".join(lines[max(0, i - 2) : i + context + 1]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("install", "read", "path"))
    parser.add_argument("query", nargs="?")
    parser.add_argument("--context", type=int, default=15)
    args = parser.parse_args(argv)
    if args.command == "read" and (not args.query or not 0 <= args.context <= 80):
        parser.error("read requires a query and context between 0 and 80")
    try:
        directory = reference_dir()
        if args.command == "install":
            install(directory)
        elif args.command == "read":
            excerpt(directory, args.query, args.context)
        else:
            print(directory)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"ste-standard: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
