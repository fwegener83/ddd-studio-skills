---
name: setup-implementation
description: Set up a code repository once for building from DDD Studio - which workspace counts, that only Vertical Slices whose GWT scenarios people approved are built, where questions go, when a slice counts as implemented, and where agents write down what they learn - and record it in the project's CLAUDE.md, so that every agent follows it. Use before the first slice is built, when a repository has no "DDD Studio" section yet, when agents build slices nobody approved, or when asked to "set up the implementation", "Rahmen für die Umsetzung festlegen", "richte das Repo für DDD Studio ein".
---

# Set up a repository for building from DDD Studio

DDD Studio is made for this exchange: people model a Vertical Slice and
approve its GWT scenarios, an agent fetches it, builds it, asks back, and
reports the state. An agent that does not know this simply builds, because
nothing stops it. A skill alone does not help, since it works only when it is
loaded. The project's `CLAUDE.md` is read in every session, so the rules
belong there.

Run this once per repository. It changes the project's instructions, adds a template
for findings and, if the user wants it, enables the plugins. It writes no code and
nothing to Studio.

## Steps

### 1. Look before you ask

- Read `CLAUDE.md` and `AGENTS.md`. If there is a "DDD Studio" section, keep
  what it says, and propose only what is missing or contradicts it.
- The workspace: the one the user names, otherwise `list_workspaces` and ask. Then
  `list_vertical_slices`. If its slices are marked as implemented and `ref` points to
  another repository, that status belongs to other code (row "Status" in step 2).
- Which framework does the code use, or shall it use, and is there a skill for it
  (`vertical-slice-to-axon`, `vertical-slice-to-opencqrs`)?
- Is there already a place for findings, or for lessons learned?

If the DDD Studio tools are missing, say that the MCP server has to be
connected, and stop. Do not guess a workspace.

### 2. Propose the rules

Show the whole section from step 3, filled in, in **one** message. Ask only what
you could not find out, and if the user restricts something, whether that holds for
good or only for now. These are the defaults, and why:

| Rule | Default | Why, and what else is possible |
|---|---|---|
| Approval | required, no exceptions | The scenarios become the tests. If nobody has approved them, the code proves only what an agent assumed. An exception names the slices, who decided it, the date, and until when it holds. Explain the default; do not offer an exception that nobody asked for. |
| Status | marked in this workspace | A slice has one implementation status per workspace. If other code is marked there, this repository needs a copy of the workspace, or it does not mark and keeps a list of its own. |
| Questions | as notes at the slice | There the people who model see them. If notes are not wanted: in the message to the user and in the pull request. |
| Implemented | tests pass, with the pull request as `ref` | "After the merge" is stricter, and needs somebody who marks then. |
| Findings | `findings/`, one file each | Any other place works too, such as an issue tracker. It is this one line. |

### 3. Write it down, after a yes

Put this section into the project's `CLAUDE.md`. If the project keeps its
instructions in `AGENTS.md`, put it there, and see that `CLAUDE.md` contains the line
`@AGENTS.md`. Keep it this short: it is loaded in every session.

```markdown
## DDD Studio

The behaviour of this code is modelled in DDD Studio as Vertical Slices. Before you
build or change such behaviour, load the skill `ddd-studio:implement-vertical-slice`
and follow it, also if the request mentions neither Studio nor a slice. If the skill
is missing, say so. If there is no slice for the behaviour, or DDD Studio cannot be
reached, do not build it: it has to be modelled and approved first. Purely technical
work is free. These rules hold either way:

- Workspace: "<name>", id `<id>`
- Approval: required. Build a slice only if `approval.buildable` in the answer of
  `get_vertical_slice` is true. If not, stop and say which scenarios people have to
  approve. "Ready" is not "approved".
- Exceptions from approval: none. If the user knows that the approval is missing and
  decides to build all the same, write it here first: slice, who, date, until when.
- Status: mark a slice as in implementation, then as implemented, in this workspace.
- Implemented means: the tests pass; `ref` is the pull request.
- Questions: what the slice leaves open goes to it as a note.
- Interface contract: `<path to OpenAPI or similar>` or none
- One slice at a time. Never change the model from here.
- Framework: <name>, skill `<plugin>:<skill>`
- Findings about the skills, DDD Studio or the framework: one file each in
  `findings/`, from `findings/TEMPLATE.md`. Never change a skill while building.

Where the skill says something else, this section wins.
```

These lines may differ:

- **Status**, if it is not marked here: "not marked, because <reason>. What is built here
  stands in `implemented-slices.md`: slice, anchor id, digest of the fingerprint, pull
  request or commit, built without approval or not. No file yet: nothing is built. The marks in the workspace say nothing about this code." Then "Implemented
  means: the tests pass, and the slice is in that list."
- **Questions**, if notes are not wanted: "in the message to the user and in the pull request, no notes".
- **Exceptions**: "`take-seat`: built without approval, decided by <name> on
  <date>, until <when or what>". What holds only for now always says until when.

Copy `finding-template.md` from this skill's folder to the place for
findings as `TEMPLATE.md`, unless the project has a template of its own.

If the plugins are not in the project's `.claude/settings.json`, offer to add them, so
that everybody who opens the project is offered the same skills:

```json
{
  "extraKnownMarketplaces": {
    "ddd-studio-skills": {
      "source": { "source": "github", "repo": "fwegener83/ddd-studio-skills" }
    }
  },
  "enabledPlugins": { "ddd-studio@ddd-studio-skills": true }
}
```

and the one for the framework, `ddd-studio-axon@ddd-studio-skills` or
`ddd-studio-opencqrs@ddd-studio-skills`. Leave the files uncommitted, unless the project
or the user says otherwise.

### 4. Show where the project stands

Say which slices can be built now. "Not built" means: not marked as implemented, or, if
the status belongs to other code, not in the list of this repository.
`list_vertical_slices` tells which slices are ready, not which are approved. The cheap
look: `get_requirement` for the requirements the user names, or the first ones; it gives
the approval `state` of each linked GWT scenario, for several slices in one answer. For
slices without a requirement only `get_vertical_slice` tells; its answers are long, so
look at five at most. Name first what needs no other slice. A command that
starts something comes before a read model that shows it.

Do not start to build. That is a request of its own.

## Report

```markdown
Rules written to: <file>; workspace <name>
Different from the default: <none | what, and who decided it>
Can be built now: <slices>
Waiting for approval by people, among those looked at: <slices, number of scenarios>
Not looked at: <number>
Missing: <plugins, connection, copy of the workspace>
```
