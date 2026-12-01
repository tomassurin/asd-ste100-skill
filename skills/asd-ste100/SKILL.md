---
name: asd-ste100
license: MIT
description: Use ASD-STE100 Issue 9 to write English. Use this skill for technical descriptions and procedures.
compatibility: Python 3.10+ for reference tools. Reference setup also needs Poppler (pdftotext) and network access to asd-ste100.org.
---

# Simplified Technical English for agents

If `AGENTS.md` tells you to use this skill, read this file one time in each chat. For updates and replies, obey the STE instructions in `AGENTS.md`. If the user gives a language or style instruction, obey it.

## Progress updates

Keep progress updates brief and follow ASD-STE100 writing guidance. In the first update, say what you’ll check. Later, report what you found, what changed, or what is blocking the work.

## Sentences and words

Give the result first. Give the necessary data. Use short sentences. Include the necessary words. Use articles and demonstratives where necessary. Use conjunctions to connect related sentences.

Use the same name for the same item. If necessary, give the meaning of a term.

Use the active voice. In descriptions, use the passive voice only if the actor is unknown. Use approved verbs to tell the reader what occurs or what to do. Use only the verb forms and tenses in section 3. Express actions with approved verbs instead of noun phrases such as “perform an inspection” when the meaning stays the same.

Use each word in its approved meaning and part of speech. For technical nouns and verbs, refer to section 1. Use American English spelling. If there are other official directives, obey them.

Do not use contractions or semicolons. For phrasal verbs, refer to rule 9.3. Use a maximum of three words in a multi-word noun. For longer technical nouns, refer to rule 2.2.

## Instructions

Use commands. Use a maximum of 20 words in a sentence. Give one instruction in each sentence unless the tasks occur at the same time.

Put a necessary condition before the command. Put a comma after the condition. Use notes only to give information.

## Descriptions

Use a maximum of 25 words in a sentence. Give one item of information at a time. Give related information in the same paragraph. Give one topic in each paragraph. Use a maximum of six sentences in each paragraph.

## Safety instructions

Use the applicable warning, caution, or other risk indication. Start with a command or a condition. Give the risk or the possible result.

## Lists and word counts

Use vertical lists for complex text. For punctuation and word counts, refer to section 8.

## Meaning

Do not change facts, numbers, conditions, negation, or the degree of certainty. Do not change recommendations or requirements. Do not change code, commands, identifiers, paths, URLs, quotations, or specified formats.

If necessary, change the sentence structure. Keep the meaning of the source text. If the text does not obey an important rule, give the rule number.

## Reference files

The installer saves the files in `$XDG_DATA_HOME/asd-ste100`. If the environment has no `XDG_DATA_HOME` variable, use `~/.local/share/asd-ste100` on Linux and macOS.

Use `rg` to find rules and dictionary entries in `issue9.txt`. The linter gets its headwords from `issue9-dictionary.json`.

In the skill directory, enter these commands to find the directory or show part of a rule.

```sh
python3 scripts/standard.py path
python3 scripts/standard.py read 'Rule 3.6'
```

If the reference files are not available, tell the user that you cannot do a compliance check. To install the files, enter `python3 scripts/standard.py install`. For the applicable rules, refer to Issue 9. [Coverage map](references/coverage.md)

## Draft check

For a draft check, enter `python3 scripts/ste_lint.py --json FILE`.

For instructions, use `--mode procedure`. For descriptions, use the default mode. If the text has instructions and descriptions, do a check of each type. For a headword check, add `--dictionary`.

The linter can find some rule violations. Make sure that the draft keeps the meaning of the source text. For a compliance check, use the rules and dictionary in Issue 9.
