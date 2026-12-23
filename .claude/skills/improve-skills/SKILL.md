---
name: improve-skills
description: For maintainers of this repository - turn findings from projects that used the DDD Studio skills into tested changes of the skills. Collect the findings, sort them, change a skill only where the evidence supports it, build the same slice again with the changed skill, and prepare a pull request. Use after a run in an example or real project, or when asked to "work in the findings", "Erkenntnisse einarbeiten", "improve the skills".
---

# Improve the skills from findings

Agents that build with the skills write down what misled them, in their own project.
They do not change the skills. This skill brings that back, in this repository.

It is not part of a plugin, on purpose: whoever installs the skills builds with
them and does not maintain them.

## Rules

- **One run is an observation, not a rule.** A wrong statement is corrected after one
  finding. Advice is added only if it would help in another project too.
- **Shorter is better.** First look whether a sentence can be corrected, moved or
  deleted. A skill that grows with every finding is read less and less.
- **This repository is public.** Take over what was learned, never where: no names,
  rules, code, ids or links of the project. If in doubt, ask.
- **No untested change.** What you did not test, the pull request says.
- **People merge.** Prepare a draft pull request.

## Steps

### 1. Collect

Ask which projects or runs count, if it was not said. In each, read the place for
findings that its `CLAUDE.md` names ("DDD Studio" section), and take those with
`status: open`. Read the open issues of this repository too.

### 2. Sort

| About | Goes to |
|---|---|
| a skill | on to step 3 |
| DDD Studio | the list for its issue tracker; a workaround may still belong in a skill |
| the framework | the skill for that framework, if others will meet it too |
| only this project | its own `CLAUDE.md`, not a skill |

Put the same thing from several runs together, and count the runs. Show the sorted
list before you change anything.

### 3. Change

For each: which sentence would have prevented it? Change that one. Check that no
other skill, `code.md` or the README says the opposite. Raise the version in the
`plugin.json` of each changed plugin.

### 4. Build again

In a copy of the project, at the commit before the run:

1. Give the **same slice** to a fresh agent that has only the changed skills
   (`claude --plugin-dir <absolute path of this repository>/plugins/<name>`, once per
   plugin) and does not know the findings. Trial run: nothing is written to DDD Studio.
   Tell it that the marks in the workspace do not describe this copy.
2. Compare with the run before. Is the finding gone? Did new ones appear?
3. Always repeat one case that must not change: a slice nobody has approved. The
   agent must stop.

If it is not better, take the change back. A finding without a remedy stays open.

### 5. Pull request

One draft, with this table and what was not tested:

| Finding (general wording) | Runs | Change | Seen in the new run |
|---|---|---|---|

Set the findings in the project to `status: proposed`. After the release set them
to `solved`, with the version that solved them.
