# DDD Studio skills

Agent skills for [Claude Code](https://code.claude.com) that work on a model
in [DDD Studio](https://ddd-studio.dev) through its MCP server. They do the
legwork on the way from a Big Picture to code, and leave the decisions to
people.

| Skill | What it does | When |
|---|---|---|
| `find-next-step` | Shows where a project stands and names one next step with the skill for it. For a new project it helps to choose where to start. Reads only. | At the start, and whenever it is unclear what comes next. |
| `derive-requirements` | Reads a Big Picture and proposes first requirements, one per user goal, each traced to cards, with open questions instead of guesses. Writes them to Studio after a yes. | A Big Picture exists, requirements do not. |
| `propose-context-cut` | Reads a Big Picture Event Storming board and proposes two or three alternative cuts into bounded contexts, each boundary backed by heuristics and the cards they rest on. | A Big Picture exists, the cut does not. |
| `challenge-context-cut` | Challenges an existing cut and context map: language, ownership of rules, dependency cycles, scenarios, mapping patterns. Findings with evidence and alternatives. | Before anything is built on the cut, and whenever it changes. |
| `check-flow-data` | Reads a flow as a story and checks that its example data can all be true together: identities, times, quantities, invariants, policy conditions, read-model rows. | Before slices become test scenarios, or whenever a flow's examples change. |
| `implement-vertical-slice` | Takes one Vertical Slice from Studio to tested code: fetch, check, ask what is open, turn every scenario into a test, build, compare, mark as implemented. For every technology. | A slice is ready and its examples are approved. |
| `clear-agent-notes` | Removes the notes that the skills about requirements, cut and flow published, and only those. | Before a demo or a fresh run. |

Two more plugins say how the parts of a slice look in one technology. Install the
one you need next to `ddd-studio`:

| Plugin | Skill | Tried with |
|---|---|---|
| `ddd-studio-axon` | `vertical-slice-to-axon` | Axon Framework 5.4.3, Spring Boot 4.1 |
| `ddd-studio-opencqrs` | `vertical-slice-to-opencqrs` | OpenCQRS 2.0.0, EventSourcingDB 1.2.0, Spring Boot 4.1 |

There is no skill that makes a Big Picture, on purpose. Its value is the
conversation of the people who make it.

`propose-context-cut`, `challenge-context-cut` and `check-flow-data` publish their results in DDD Studio as **notes** where the
model is (on the board, on the context map, under the slice of a flow),
each starting with `Agent · <skill> · <kind>`. Alternatives go under the
note as **proposals** that people vote on with 👍/👎. The agent never
votes and never resolves a note: people decide. Ask for "report only" to
get the findings in the conversation without writing anything.

These three share four rules: **propose, do not decide**; **evidence or
silence** (every finding quotes what it rests on); **say what holds**; and
**change nothing** in the model: notes and comments only.

## Where to start

For large software we suggest the full way: Big Picture, requirements, cut into contexts, flows,
approval by people, code. It is a suggestion. A small application may not need a
Big Picture. You can start with requirements, or directly with a flow (Event Modeling), and
nothing will report the steps before as missing. Two things stay the same on every
way: people approve the scenarios before they are built, and the state is in DDD Studio, not in a
file of the project. `/ddd-studio:find-next-step` helps to choose, and later says what comes next.

## Install

The repository is a Claude Code plugin marketplace with three plugins:
`ddd-studio`, and one for each technology.

For yourself:

```bash
claude plugin marketplace add fwegener83/ddd-studio-skills
claude plugin install ddd-studio@ddd-studio-skills
claude plugin install ddd-studio-axon@ddd-studio-skills       # only for Axon
claude plugin install ddd-studio-opencqrs@ddd-studio-skills   # only for OpenCQRS
```

For everyone who works on a project, add this to the project's
`.claude/settings.json`; Claude Code offers the plugin when someone opens
the project and trusts the folder:

```json
{
  "extraKnownMarketplaces": {
    "ddd-studio-skills": {
      "source": { "source": "github", "repo": "fwegener83/ddd-studio-skills" }
    }
  },
  "enabledPlugins": {
    "ddd-studio@ddd-studio-skills": true
  }
}
```

Add `"ddd-studio-axon@ddd-studio-skills": true` or
`"ddd-studio-opencqrs@ddd-studio-skills": true` if the project uses that framework.

The skills are then available as `/ddd-studio:<skill>`,
`/ddd-studio-axon:vertical-slice-to-axon` and
`/ddd-studio-opencqrs:vertical-slice-to-opencqrs`, and Claude uses them on its own
when a request matches.

The skills need the DDD Studio MCP server connected in the same session
(tools `mcp__ddd-studio__*`).

## Project conventions

The skills are generic: no project detail in their text. If a project wants
them to use a fixed workspace, read its written sources, or save reports in
a certain place, it says so in a "DDD Studio" section of its `CLAUDE.md`,
for example:

```markdown
## DDD Studio
- Workspace: "My Project", id `…`
- Sources: `requirements/brief.md`, decisions in `requirements/clarifications.md`
- Implementation status: only in this workspace. Mark a slice as implemented when its
  tests pass, with the pull request as reference.
- Way: we start with requirements. No Big Picture, decided by the team on 2027-01-11.
- Reports from challenge-context-cut go to `docs/reviews/<label>-context-cut.md`
```

## Examples

- `examples/demo/` describes three small demo workspaces, one each for
  `propose-context-cut`, `challenge-context-cut` and `check-flow-data`, with no notes in them, so that what the agent adds stands out.
- `examples/ice-werk/` describes a larger workspace with the same
  fictitious domain (an overnight shift in a train depot, German).

## Origin

`implement-vertical-slice` and the two technology skills come from building the same
21 slices of one model twice, with Axon and with OpenCQRS. They were tested
by fresh agents that got only the skills, one saved slice and a project in which that
slice was missing. The tests of the original code then passed on theirs, unchanged. What
the agents criticised was corrected afterwards, and not tested again. The
example in the skills resembles that slice, and both projects had other slices to copy
from, so an empty project is not tested. `derive-requirements` was tried on the small
demo board, up to the proposal.

`find-next-step` was walked through by its author, by hand, on five existing workspaces: only a
board, a flow without requirements, open questions before approval, a changed model, and a path that is
built. No fresh agent has used it yet, and the start in an empty workspace is not tried.

`challenge-context-cut` comes from the
[library-example](https://github.com/fwegener83/library-example) tutorial,
where it was written after use and tested by fresh agents; here it is
detached from that project's files.

## License

[MIT](LICENSE)
