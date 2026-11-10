# ASD-STE100 for agents

Give your agent a shared set of writing rules for runbooks, technical replies, and handoffs. The skill helps the reader find who acts, when to act, and which steps are required. It tells the agent to keep conditions, uncertainty, and exact technical terms.

> Before: “In the event of a failed deployment, examination of the logs is required before a retry.”
>
> After: “If the deployment fails, examine the logs before you retry.”

## Install

On Linux or macOS, make sure you have Python 3.10 or later and Poppler’s `pdftotext`. Download or clone this repository. From the repository directory, run:

```sh
./install.sh
```

The installer downloads ASD-STE100 Issue 9 from ASD, checks the PDF’s SHA-256 digest, and extracts the reference and dictionary on your computer. It then links the skill into `~/.agents/skills`, a Codex skill location. Keep the repository at its current path while you use the link. To use another agent’s skill directory, pass `--skills-dir PATH`. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## Use the skill

In a new Codex chat, try this on an existing runbook:

> $asd-ste100 Rewrite this runbook. Keep every condition and requirement.

For regular use in a project, add this to its `AGENTS.md`:

> Use the asd-ste100 skill for technical replies, procedures, and handoffs. Keep the meaning, uncertainty, requirement strength, and exact technical identifiers.

[Skill instructions](skills/asd-ste100/SKILL.md) · [Rule coverage](skills/asd-ste100/references/coverage.md)

## Reference files

ASD limits redistribution of Issue 9, so the installer fetches the reference directly from ASD. The extracted text and dictionary stay in `$XDG_DATA_HOME/asd-ste100`, or `~/.local/share/asd-ste100` by default. They are available for local rule and vocabulary lookups after installation. [ASD’s copyright notice](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf#page=2)

Run `./install.sh` again to refresh the local reference. If ASD changes the PDF, review the new document before you update the pinned digest. Use the applicable rules and dictionary in Issue 9 for a formal compliance check.

## Research

- Shubert et al. found that Simplified English helped readers understand complex maintenance procedures and find information. Completion times were similar. [The Comprehensibility of Simplified English in Procedures](https://doi.org/10.2190/WG69-D74B-4DLL-2WBK)
- Wang and Friginal found trade-offs between simpler language and features that help readers connect ideas. [Simplified Technical English in Aviation](https://animorepository.dlsu.edu.ph/jeal/vol4/iss2/1/)
- Ellinger and Groh found that general requests for simpler language made ambiguous references harder for the tested models to handle. [It Depends](https://aclanthology.org/2025.uncertainlp-main.20/)

These studies did not measure this skill’s effect on agent accuracy, time, or token use.

## Tests

```sh
python3 -m unittest discover -s skills/asd-ste100/tests -v
```
