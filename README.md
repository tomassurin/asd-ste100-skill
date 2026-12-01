# ASD-STE100 for agents

Give your agent a shared set of writing rules for runbooks, technical replies, and handoffs. The skill helps the reader find who acts, when to act, and which steps are required. It tells the agent to keep conditions, uncertainty, and exact technical terms.

> Before: “In the event of a failed deployment, examination of the logs is required before a retry.”
>
> After: “If the deployment fails, examine the logs before you retry.”

## What is ASD-STE100?

ASD-STE100 Simplified Technical English is a controlled form of English for technical documentation. It was developed for aerospace maintenance, where readers need to understand instructions accurately, often in a second language. The standard combines writing rules with a dictionary of approved words. [Official ASD-STE100 website](https://www.asd-ste100.org/)

The rules guide sentence structure, instructions, descriptions, and warnings. They favor direct actions, clear conditions, short sentences, and consistent names. The dictionary specifies the approved meanings and parts of speech for each word. The standard also permits technical names and verbs under defined rules, so writers can retain the terms their field requires.

This skill applies Issue 9 guidance to agent replies, runbooks, and handoffs. The aim is to make the next action easier to find while keeping the original meaning. For example, an optional action must remain optional after a rewrite. The agent can consult the locally installed standard when it needs the detailed rules or dictionary entries.

### Research

- Shubert et al. found that Simplified English helped readers understand complex maintenance procedures and find information. Completion times were similar. [The Comprehensibility of Simplified English in Procedures](https://doi.org/10.2190/WG69-D74B-4DLL-2WBK)
- Wang and Friginal found trade-offs between simpler language and features that help readers connect ideas. [Simplified Technical English in Aviation](https://animorepository.dlsu.edu.ph/jeal/vol4/iss2/1/)
- Ellinger and Groh found that general requests for simpler language made ambiguous references harder for the tested models to handle. [It Depends](https://aclanthology.org/2025.uncertainlp-main.20/)

These studies did not measure this skill’s effect on agent accuracy, time, or token use.

## Install

In Codex on Linux or macOS, paste this prompt:

> Install the ASD-STE100 skill from https://github.com/tomassurin/asd-ste100-skill. Set up the official Issue 9 reference.

Codex can follow the setup steps below. It checks the tools, fetches the reference, and registers the skill.

## Use the skill

In a new Codex chat, try this on an existing runbook:

> $asd-ste100 Rewrite this runbook.

For regular use in a project, add this to its `AGENTS.md`:

> Use the asd-ste100 skill for technical replies, procedures, and handoffs.

[Skill instructions](skills/asd-ste100/SKILL.md) · [Rule coverage](skills/asd-ste100/references/coverage.md)

## Reference files

ASD limits redistribution of Issue 9, so the setup fetches the reference directly from ASD. The extracted text and dictionary stay in `$XDG_DATA_HOME/asd-ste100`, or `~/.local/share/asd-ste100` by default. They are available for local rule and vocabulary lookups after installation. [ASD’s copyright notice](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf#page=2)

Use the install prompt again to refresh the local reference. If ASD changes the PDF, review the new document before you update the pinned digest. Use the applicable rules and dictionary in Issue 9 for a formal compliance check.

## Setup steps for Codex

1. Clone this repository to a persistent local directory, or reuse an existing checkout. Resolve the absolute path to [the skill directory](skills/asd-ste100/). The default destination is `~/.agents/skills/asd-ste100`. If the user selects another skill directory, use that destination instead. Reuse an existing link to this checkout. If another file, directory, or link occupies the destination, report the conflict and stop. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
2. Check for Python 3.10 or later and Poppler’s `pdftotext`. Use the system package manager to install missing tools if permitted. If you need approval, request it before making system changes. Check both tools again before you continue.
3. From the repository root, run `python3 skills/asd-ste100/scripts/standard.py install`. The helper downloads Issue 9 from ASD, verifies the pinned SHA-256 digest, and extracts the reference and dictionary locally. If it fails, report the error and stop.
4. If the destination is absent, create its parent directory. Use Python’s `Path.symlink_to` to link the destination to the absolute skill path. If another installation appears during setup, report the conflict. Keep this checkout at its current path while the link is in use.
5. Verify that the destination contains `SKILL.md`. Check for `issue9.txt` and `issue9-dictionary.json` in the directory printed by the helper. Report both locations and tell the user to open a new Codex chat.

## License and independent-project notice

The original code and documentation in this repository are available under the [MIT license](LICENSE).

This project is independently maintained and has no affiliation with or endorsement from ASD. The skill and its checks do not certify compliance with ASD-STE100.

ASD owns the copyright in the ASD-STE100 standard and the registered ASD-STE100 Simplified Technical English trademark. The MIT license covers only this project’s original material. The official standard and its extracted reference text and dictionary remain subject to ASD’s terms. [ASD copyright and usage terms](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf#page=2)
