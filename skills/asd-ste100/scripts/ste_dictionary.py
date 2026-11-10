"""Read single-word headwords from the Issue 9 dictionary table."""

import re

# Issue 9 prints approved headwords in uppercase and unapproved ones in lowercase.
# Match the first column only. Alternatives and examples occupy later columns.
HEADWORD = re.compile(
    r"^([A-Za-z]+(?:-[A-Za-z]+)*) \((?:adj|adv|art|conj|n|prep|pron|v)\)[, ]*$"
)
TOKEN = re.compile(r"\b[A-Za-z]+(?:[-'’][A-Za-z]+)*\b")


def headword_lists(text):
    approved, unapproved = set(), set()
    for page in text.split("\f"):
        if not re.search(r"(?m)^Word +Approved meaning/", page):
            continue
        for line in page.splitlines():
            if match := HEADWORD.fullmatch(re.split(r" {2,}", line, maxsplit=1)[0]):
                word = match[1]
                if word.isupper():
                    approved.add(word.lower())
                elif word.islower():
                    unapproved.add(word)
    if not approved or not unapproved:
        raise ValueError(
            "cannot find approved and unapproved headwords in the local Issue 9 dictionary"
        )
    return {"approved": sorted(approved), "unapproved": sorted(unapproved)}


def candidates(text, entries):
    words = {
        word.lower() for word in TOKEN.findall(text) if word not in {"LITERAL", "URL"}
    }
    return sorted(words & entries.keys())
