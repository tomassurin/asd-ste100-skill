"""Conservative Markdown extraction and STE word counting, not a Markdown parser."""

import html
import re

CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)", re.DOTALL)
LIST_MARKER = re.compile(r"(?:[-+*]|[0-9]{1,9}[.)]) {1,4}(?=\S)")
FENCE_MARKER = re.compile(r"`{3,}|~{3,}")


def protected(text):
    """Replace literal code, quotations, and links with countable opaque words."""
    text = CODE_SPAN.sub(" LITERAL ", text)
    text = re.sub(r'"[^"\n]+"|“[^”\n]+”', " LITERAL ", text)
    text = re.sub(r"\[([^\]]+)\]\([^\n]*?\)", r"\1", text)
    text = re.sub(r"https?://\S+", " URL ", text)
    return html.unescape(text).replace("**", "").replace("__", "")


def word_count(text, terms=()):
    text = protected(text)
    # Rule 8.5: an entire parenthetical element counts as one word.
    while re.search(r"\([^()]*\)", text):
        text = re.sub(r"\([^()]*\)", " PAREN ", text)
    for term in sorted(terms, key=len, reverse=True):
        text = re.sub(r"(?<!\w)" + re.escape(term) + r"(?!\w)", " TERM ", text)
    # Measurements and common time notation in rule 8.6; other units need terms.
    text = re.sub(
        r"\b\d+(?:\.\d+)?\s+(?:degrees?\s+(?:Celsius|Fahrenheit)|"
        r"°[CF]|[kmunpMGT]?\s?(?:m|g|s|A|V|W|Hz|Pa|L)|kg|psi|bar|ohms?|"
        r"kilograms?|meters?|seconds?|a\.m\.|p\.m\.)(?!\w)",
        " MEASUREMENT ",
        text,
    )
    return sum(bool(re.search(r"\w", word)) for word in text.split())


def sentences(text):
    text = protected(text)
    # Keep common abbreviations and decimals from creating false sentences.
    text = re.sub(
        r"\b(?:e\.g\.|i\.e\.|a\.m\.|p\.m\.|Mr\.|Mrs\.|Dr\.|No\.|Fig\.)",
        lambda match: match[0].replace(".", "\ue000"),
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"(?<=\d)\.(?=\d)", "\ue000", text)
    return [
        part.replace("\ue000", ".").strip()
        for part in re.split(r"[.!?]+(?:\s+|$)", text)
        if part.strip()
    ]


def blocks(markdown):
    """Yield (line, prose), excluding recognized code blocks and metadata."""
    pending, list_indents = [], []
    start, fence, frontmatter = 1, None, False
    for number, raw in enumerate(markdown.splitlines(), 1):
        line = raw.expandtabs(4)
        stripped = line.strip()
        indent = len(line) - len(line.lstrip(" "))
        if number == 1 and stripped == "---":
            frontmatter = True
            continue
        if frontmatter:
            if stripped in ("---", "..."):
                frontmatter = False
            continue
        if fence:
            delimiter, scope = fence
            if not stripped or indent >= scope:
                if indent - scope <= 3 and re.fullmatch(
                    re.escape(delimiter[0]) + "{" + str(len(delimiter)) + ",}", stripped
                ):
                    fence = None
                continue
            # A dedent ends a fenced block that belongs to a list item.
            fence = None

        if stripped:
            while list_indents and indent < list_indents[-1]:
                list_indents.pop()
        scope = list_indents[-1] if list_indents else 0
        indented_code = indent - scope >= 4
        separator = bool(
            re.fullmatch(r"(?:-{3,}|_{3,}|\*{3,})", stripped.replace(" ", ""))
        )
        item = LIST_MARKER.match(stripped) if not (indented_code or separator) else None
        if item:
            scope = indent + item.end()
            list_indents.append(scope)
            stripped = stripped[item.end() :]

        marker = FENCE_MARKER.match(stripped) if not indented_code else None
        skip = (
            not stripped
            or indented_code
            or stripped.startswith((">", "#", "<"))
            or bool(marker)
            or separator
        )
        table = stripped.startswith("|")
        if (skip or item or table) and pending:
            # The block ends before the list. A trailing introduction colon
            # therefore needs no special handling inside sentence splitting.
            yield start, " ".join(pending)
            pending = []
        if marker:
            fence = marker[0], scope
        if skip:
            continue
        if table:
            if not re.fullmatch(r"[|:\-\s]+", stripped):
                row = CODE_SPAN.sub(" LITERAL ", stripped)
                for cell in re.split(r"(?<!\\)\|", row):
                    if cell.strip():
                        yield number, cell.strip()
            continue
        if not pending:
            start = number
        pending.append(stripped)
    if pending:
        yield start, " ".join(pending)
