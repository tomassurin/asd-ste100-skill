# Issue 9 coverage and audit

This map lists all 53 writing rules. For a formal check, read the applicable rule and examples in the standard. The review used the Issue 9 PDF dated 2025-01-15. [Official source](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf)

- **Manual** means the linter has no check for the rule.
- **Review** flags possible issues for human or agent review.
- **Error** flags a selected pattern in prose. A clean result does not establish compliance.

| Rule | Topic for review | Automated coverage |
| --- | --- | --- |
| 1.1 | Permitted vocabulary sources | Optional review of listed single-word headwords |
| 1.2 | Dictionary part of speech | Optional review for words with mixed approval |
| 1.3 | Dictionary meaning | Manual |
| 1.4 | Permitted inflections | Manual |
| 1.5 | Technical-noun categories | Manual |
| 1.6 | Unapproved words within technical nouns | Manual |
| 1.7 | Technical nouns used as verbs | Manual |
| 1.8 | Domain-approved technical nouns | Manual |
| 1.9 | Selection of technical names | Manual |
| 1.10 | Slang and regional terminology | Manual |
| 1.11 | Consistent names for an item | Manual |
| 1.12 | Technical-verb categories | Manual |
| 1.13 | Technical verbs used as nouns | Manual |
| 1.14 | Spelling convention | Manual |
| 2.1 | Ordinary noun-group length | Manual |
| 2.2 | Long official technical names | Manual |
| 3.1 | Dictionary verb forms | Manual |
| 3.2 | Permitted forms and tenses | Review for some perfect constructions |
| 3.3 | Past participles | Manual |
| 3.4 | Auxiliary constructions | Review for some perfect constructions |
| 3.5 | Verb-derived -ing forms and exceptions | Review for words ending in -ing |
| 3.6 | Voice and unknown actor exception | Review for some passive patterns |
| 3.7 | Actions expressed with verbs | Review for selected action noun phrases, including inflected forms |
| 4.1 | Sentence clarity | Manual |
| 4.2 | Complete wording and contractions | Error for selected contractions only |
| 4.3 | Complex information in lists | Manual |
| 4.4 | Connections between sentences | Manual |
| 4.5 | Articles and demonstratives | Manual |
| 5.1 | Procedural sentence length | Review for explicit procedure mode |
| 5.2 | Instructions and simultaneous actions | Manual |
| 5.3 | Command form | Manual |
| 5.4 | Initial condition and comma | Review for selected commands with trailing if, unless, or when in procedure mode |
| 5.5 | Informational notes | Review for selected commands in inline Note: or Notes: blocks |
| 6.1 | Gradual explanation | Manual |
| 6.2 | Logical structure | Manual |
| 6.3 | Descriptive sentence length | Review for explicit description mode |
| 6.4 | Related information in paragraphs | Manual |
| 6.5 | Single paragraph topic | Manual |
| 6.6 | Paragraph sentence count | Error for more than six detected sentences |
| 7.1 | Risk identification | Manual |
| 7.2 | Safety command or condition | Manual |
| 7.3 | Risk explanation | Manual |
| 8.1 | Punctuation | Error for semicolons in extracted prose |
| 8.2 | Hyphen relationships | Manual |
| 8.3 | Parenthetical content | Manual |
| 8.4 | List introductions and sentence counts | Partial check for list introductions end at the list boundary |
| 8.5 | Parenthetical word counts | Partial check for balanced parentheses |
| 8.6 | Special counting elements | Partial check for quoted text, common measurements, explicit counting terms |
| 8.7 | Hyphenated word counts | Partial check for whitespace-separated tokens |
| 9.1 | Sentence restructuring | Manual |
| 9.2 | Correct approved usage | Manual |
| 9.3 | Phrasal combinations and exceptions | Review for selected candidates only |
| 9.4 | Consistent expression | Manual |

## Linter limits

The parser checks Markdown paragraphs, nested lists, and tables with outer pipes. It keeps inline code and escaped pipes within table cells. It skips headings, metadata, block quotes, code, and quotations. Review complex Markdown, HTML, and unusual abbreviations manually.

Findings show the start of a prose block. Word counts are estimates. Use `--terms` for known names, titles, labels, and units. The term list does not approve vocabulary.

Dictionary review matches listed single-word headwords. Review other forms and multi-word entries in the official text. Some contractions, including ambiguous apostrophe-s forms, need manual review.

## Additional review checks

Rule 3.7 flags selected phrases such as “perform an inspection,” “carry out a test,” and “make an adjustment.” It also matches their common verb inflections. It leaves the choice of a suitable approved verb to the reviewer.

In procedure mode, rule 5.4 flags selected commands with a trailing “if,” “unless,” or “when” clause. The check cannot decide whether the reader needs the condition first. It does not check every command or detect missing commas in initial conditions.

Rule 5.5 checks inline paragraphs labeled “Note:” or “Notes:” for selected commands at sentence starts. Informational statements and permission statements are left alone. Notes introduced by headings, block quotes, or separate paragraphs need manual review. Commands with other verbs or embedded initial conditions can also be missed.

These checks produce review findings. They do not automatically rewrite text or change the default error threshold. Code and quoted text remain excluded.
