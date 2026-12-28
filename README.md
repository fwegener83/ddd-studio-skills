# DDD Studio skills

Agent skills for [Claude Code](https://code.claude.com) that work on a model
in [DDD Studio](https://ddd-studio.dev) through its MCP server. They do the
legwork on the way from a Big Picture to code, and leave the decisions to
people.

| Skill | What it does | When |
|---|---|---|
| `derive-requirements` | Reads a Big Picture and proposes first requirements, one per user goal, each traced to cards, with open questions instead of guesses. Writes them to Studio after a yes. | A Big Picture exists, requirements do not. |
| `propose-context-cut` | Reads a Big Picture Event Storming board and proposes two or three alternative cuts into bounded contexts, each boundary backed by heuristics and the cards they rest on. | A Big Picture exists, the cut does not. |
| `challenge-context-cut` | Challenges an existing cut and context map: language, ownership of rules, dependency cycles, scenarios, mapping patterns. Findings with evidence and alternatives. | Before anything is built on the cut, and whenever it changes. |
| `model-requirement` | Turns one requirement scenario at a time into aggregates, commands, read models and a flow with data. Asks for each command when it is refused, what happens the second time, what must have happened before, and where the person sees the result. What has no answer becomes a question. Writes after a yes. Also works decided feedback into an existing flow. | Requirements and contexts exist, the flow does not, or feedback on it is decided. |
| `check-flow-data` | Reads a flow as a story and checks that its example data can all be true together: identities, times, quantities, invariants, policy conditions, read-model rows. Also asks what is missing, for example what happens if a payment is sent twice. | Before slices become test scenarios, or whenever a flow's examples change. |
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

`model-requirement` and `check-flow-data` ask the same questions about what is missing, one while
the flow is made and one afterwards. The list stands once, in
`plugins/ddd-studio/shared/what-is-missing.md`.

`propose-context-cut`, `challenge-context-cut` and `check-flow-data` share four rules: **propose, do not decide**; **evidence or
silence** (every finding quotes what it rests on); **say what holds**; and
**change nothing** in the model: notes and comments only.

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

`model-requirement` and the questions about what is missing come from a trial run with agents in
every role, in which domain experts found gaps that no check had reported. They were tried
by two fresh agents on small made-up cases. One checked a flow in which an approved deposit could be paid
out twice, and found it. The other modelled a requirement over two contexts and asked the
expensive questions, but also turned two glossary definitions into rules. What went wrong was corrected
afterwards, and not tested again. A large requirement and the conversation about the
proposal are not tested.

`challenge-context-cut` comes from the
[library-example](https://github.com/fwegener83/library-example) tutorial,
where it was written after use and tested by fresh agents; here it is
detached from that project's files.

## License

[MIT](LICENSE)
