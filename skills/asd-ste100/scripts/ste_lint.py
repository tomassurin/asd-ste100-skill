#!/usr/bin/env python3
"""Read-only STE checks with explicit coverage limits. No external dependencies."""

import argparse
import json
import re
import sys
from pathlib import Path

from standard import dictionary_uses, reference_dir
from ste_dictionary import candidates
from ste_text import blocks, protected, sentences, word_count


# These patterns identify candidates for review, not complete grammatical forms.
ACTION_NOUN = re.compile(
    r"\b(?:(?:perform|performs|performed|performing|carry out|carries out|carried out|carrying out)"
    r"\s+(?:a|an|the)\s+(?:inspection|test|check)|"
    r"(?:make|makes|made|making)\s+(?:a|an|the)\s+(?:adjustment|connection))\b",
    re.IGNORECASE,
)
COMMAND_START = re.compile(
    r"^(?:please\s+)?(?:do\s+not\s+)?"
    r"(?:check|close|collect|connect|disconnect|examine|install|keep|open|read|"
    r"record|remove|replace|set|start|stop|tighten|use|verify)\b",
    re.IGNORECASE,
)
INLINE_NOTE = re.compile(r"^notes?\s*:\s*", re.IGNORECASE)


def lint(text, mode="description", terms=(), dictionary=None):
    findings = []

    def add(line, rule, severity, message):
        findings.append(
            {"line": line, "rule": rule, "severity": severity, "message": message}
        )

    for line, paragraph in blocks(text):
        clean = protected(paragraph)
        if dictionary is not None:
            for word in candidates(clean, dictionary):
                status = (
                    "has approved and unapproved dictionary uses"
                    if dictionary[word]
                    else "is listed as unapproved in the dictionary"
                )
                add(
                    line,
                    "1.1/1.2/1.3",
                    "review",
                    f"{word!r} {status}. Check its use in context and any technical-term allowance.",
                )
        if ";" in clean:
            add(line, "8.1", "error", "Replace the semicolon in authored prose.")
        if re.search(
            r"\b\w+n['’]t\b|\b\w+['’](?:re|ve|ll)\b|\bI['’]m\b", clean, re.IGNORECASE
        ):
            add(line, "4.2", "error", "Expand the contraction.")
        if re.search(
            r"\b(?:has|have|had)\s+(?:\w+(?:ed|en)|run|done|been|gone|seen)\b",
            clean,
            re.IGNORECASE,
        ):
            add(
                line,
                "3.2/3.4",
                "review",
                "Check this possible complex verb construction without changing its meaning.",
            )
        if re.search(
            r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ed|given|known|seen|done)\b",
            clean,
            re.IGNORECASE,
        ):
            add(
                line,
                "3.6",
                "review",
                "Check possible passive voice. Descriptions permit it only for an unknown actor.",
            )
        if re.search(r"\b\w+ing\b", clean, re.IGNORECASE):
            add(
                line,
                "3.5",
                "review",
                "Check -ing words against approved words and technical terminology.",
            )
        if re.search(
            r"\b(?:spin up|reach out|kick off|circle back|give off|put out)\b",
            clean,
            re.IGNORECASE,
        ):
            add(
                line,
                "9.3",
                "review",
                "Check this possible phrasal verb and its approved meaning.",
            )
        if ACTION_NOUN.search(clean):
            add(
                line,
                "3.7",
                "review",
                "Check this action noun phrase. Use an approved action verb where it preserves the meaning.",
            )
        note = INLINE_NOTE.match(clean)
        note_parts = sentences(clean[note.end() :]) if note else []
        if any(COMMAND_START.match(part) for part in note_parts):
            add(
                line,
                "5.5",
                "review",
                "Check this possible instruction in a note. Put required actions in the procedure.",
            )
        parts = sentences(paragraph)
        if mode == "procedure":
            for part in parts:
                if COMMAND_START.match(part) and re.search(
                    r"\b(?:if|unless|when)\b", part, re.IGNORECASE
                ):
                    add(
                        line,
                        "5.4",
                        "review",
                        "Check this trailing condition. Put it first if the reader must know it before the action.",
                    )
        if mode == "description" and len(parts) > 6:
            add(
                line,
                "6.6",
                "error",
                "Divide this paragraph: it contains more than six sentences.",
            )
        limit = 20 if mode == "procedure" else 25
        for sentence in parts:
            count = word_count(sentence, terms)
            if count > limit:
                add(
                    line,
                    "5.1" if mode == "procedure" else "6.3",
                    "review",
                    f"Counted {count} words; limit is {limit}. Check unlisted titles, names, labels, and units before revising.",
                )
    return {
        "standard": "ASD-STE100 Issue 9 (2025-01-15)",
        "mode": mode,
        "dictionary_checked": dictionary is not None,
        "compliance": "not-established",
        "unchecked": [
            "dictionary meanings and parts of speech",
            "technical-term eligibility",
            "semantic equivalence",
            "complete grammar and rule coverage",
            "unlisted names, titles, labels, and measurement units",
        ],
        "findings": findings,
    }


def load_terms(path):
    if path is None:
        return []
    terms = json.loads(Path(path).read_text())
    if not isinstance(terms, list) or not all(
        isinstance(term, str) and term.strip() for term in terms
    ):
        raise ValueError(
            "terms must be a JSON array of nonempty names, titles, labels, or units"
        )
    return terms


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "files", nargs="*", help="UTF-8 Markdown files; otherwise read stdin"
    )
    parser.add_argument(
        "--mode", choices=("description", "procedure"), default="description"
    )
    parser.add_argument(
        "--terms",
        help="JSON array of rule 8.6 counting units; not a vocabulary approval list",
    )
    parser.add_argument(
        "--dictionary",
        action="store_true",
        help="review listed unapproved uses against the local Issue 9 dictionary",
    )
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--fail-on", choices=("error", "review", "never"), default="error"
    )
    args = parser.parse_args(argv)
    try:
        terms = load_terms(args.terms)
        dictionary = dictionary_uses(reference_dir()) if args.dictionary else None
        inputs = [(name, Path(name).read_text(encoding="utf-8")) for name in args.files]
        if not inputs:
            inputs = [("<stdin>", sys.stdin.read())]
        reports = [
            {"file": name, **lint(text, args.mode, terms, dictionary)}
            for name, text in inputs
        ]
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(2, f"ste-lint: {error}\n")
    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for report in reports:
            for finding in report["findings"]:
                print(
                    f"{report['file']}:{finding['line']}: {finding['severity']} "
                    f"[{finding['rule']}] {finding['message']}"
                )
        print("Coverage is partial. Full ASD-STE100 compliance is not established.")
    return (
        int(
            any(
                f["severity"] == "error" or args.fail_on == "review"
                for report in reports
                for f in report["findings"]
            )
        )
        if args.fail_on != "never"
        else 0
    )


if __name__ == "__main__":
    sys.exit(main())
