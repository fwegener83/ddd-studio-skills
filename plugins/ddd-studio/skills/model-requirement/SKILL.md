---
name: model-requirement
description: Turn requirement scenarios into a model in DDD Studio - one scenario at a time to aggregates, commands, events, read models and a flow with example data, asking for each command when it is refused, what happens the second time, what must have happened before, and where the person sees the result. Also works feedback and decided notes into an existing flow. Use when requirements and bounded contexts exist and somebody asks to "model UC-001", "make a flow from the requirement", "modellier die Anforderung", "mach daraus einen Flow", or "work the feedback into the flow". Proposes first and writes after a yes. It does not cut contexts, approve scenarios or write code.
---

# Model a requirement

A requirement says what somebody wants to achieve. A flow shows how the business does
it, step by step, with data. Between them lies the largest part of the modelling, and
what goes wrong there is rarely a mistake one can see. It is a question that nobody asked.

The questions are in `${CLAUDE_PLUGIN_ROOT}/shared/what-is-missing.md` (from this skill's
folder: `../../shared/what-is-missing.md`). Read that file first. `check-flow-data` asks the
same ones afterwards.

How Studio works is not repeated here. Read `explain_model` without a topic, then
`flows-and-slices` and `static-view`; before scenarios
`features-and-scenarios`. When the open question is which shape fits, `explain_concept`
and the section "Which shape for a decision" in `flows-and-slices` answer it.

## Rules

- **One requirement scenario at a time.** The main one first, then those that branch off
  it. Ten at once is a model nobody has read.
- **No answer, no rule.** What the source does not say becomes a question. Never
  write a rule, a limit or a deadline because it is usual in such businesses.
- **Take over the numbers of the source**, exactly. Values you have to add, such
  as a time of day, are named as invented in the description of the step.
- **Take over the words of the context** (`ubiquitousLanguage`). A new word is a question.
- **Every decision keeps its source**: in brackets behind the rule, who decided and when,
  by role, or the requirement scenario it comes from.
- **Propose, then write.** Show the proposal and wait for a yes. If the user said to go ahead without asking,
  write, and show it afterwards.
- **Do not move the cut.** If a rule needs facts of two contexts, take one of the shapes Studio
  explains. If none fits without bending, that is a finding about the cut: say it and
  point to `challenge-context-cut`.
- **People approve.** You never say that a scenario is approved. A change to a step
  can set an approved scenario back, so name those before you write.

## Inputs

- The workspace: the one in the "DDD Studio" section of the project's `CLAUDE.md`,
  otherwise `list_workspaces` and ask.
- The requirement scenario: `get_requirement` gives its text, links, `next`, and the open and
  decided notes. If the user named none, `list_requirements`, and **ask** which one.
  This skill has no rule for the order.
- What exists: `get_model_overview`, `list_flows`, `list_slices`; `get_node` for each
  aggregate, read model and policy the scenario touches. Reuse them. A second
  aggregate for the same thing is the most expensive mistake here.
- The project's written sources, if it names any.

Stop and say what is missing if there is no bounded context (`propose-context-cut`) or
no requirement (`derive-requirements`). An open note that the scenario hangs on: model
the rest, leave that part out, and say so.

## Steps

### 1. Tell the scenario as steps

Write the text as a row of *who sees what, who decides what, what happened then*. Mark
each place where the text jumps ("is then paid out"): who does that, and on what grounds?

### 2. For each decision, four names

**The decision, the aggregate that makes it, the command, the event.** Say in one sentence why
this aggregate: which facts does the rule need, and who has them? Put the numbers of the
example on command and event at once. A name without data hides that a field is missing.

### 3. Ask the questions about each command

Questions 1 to 5 of the list, for **every** command, also those a policy or a system actor sends.
Put the result in the table of the proposal, one row per command. An empty cell is not
allowed: it holds an answer with its source, or a question.

From an answer follow
- a rule at the aggregate, and the command's decision about **each** rule of
  that aggregate (`invariantDecisions`: checks, ensures, not affected),
- an example that breaks the rule: a refused step where the story can go on after it,
  otherwise a GWT scenario or a flow of its own.

### 4. Read models

Question 6 for each one, over all events of the model and not only those of
this flow. Write a projection rule for every event that counts. If this scenario adds an
event, go through the **existing** read models too: one of them may now be out of date.

### 5. Connect, and follow to the end

Connect contexts through a policy, or the shape Studio explains for the case. Then question
8, from the first event to the last. For each policy, process manager, event handler and
system actor say who absorbs a message that arrives twice.

### 6. Show the proposal

In the format below. Ask for two things: a yes to the steps, and answers to the
questions. Answers change the proposal; open questions do not stop the rest.

### 7. Write

1. `save_version` if the model is not empty.
2. Aggregates with their rules, events, commands with data and decisions, read models with
   projection rules, queries, actors, policies.
3. The flow, step by step from left to right, each with description and example data.
   For a command that depends on what happened before, name those earlier events
   (`consulted`), Studio does not choose them. Without them the test case starts
   from nothing: it then says that a payment nobody approved goes through.
   Continue an existing flow only if it is the same story; another outcome is another flow.
4. `link_requirement` from the requirement scenario to the steps that tell it.
5. One note per open question, on the canvas where the answer belongs: at the requirement if the
   source is silent, under the step of the flow if it is about one step. First line
   `Agent · model-requirement · question`, then the question, why it matters, and what
   is left out until it is answered. At most about 600 characters. Check `list_notes` first.
6. `validate_model` until nothing is left that you caused.

### 8. Check, then mark

Run `check-flow-data` on the flow, as a report. Repair what is your own mistake, and turn the rest into questions.
Then mark the deciding steps as test cases (`setAsScenario`), not every repetition. A clean
`validate_model` is not enough after that. Look at three places:

- `notDerived` in `validate_model`: marked steps that yield no scenario,
- `hints` of the scenarios in `list_features`: `history-not-chosen` means that `consulted` is missing,
- `readiness.defects` in `list_vertical_slices`: a rule the command has not decided about
  (`invariant-undecided`), or one that no example breaks (`guard-without-rejection`).

Report what was written, which commands still have open questions, and that people now read and approve the
scenarios in Studio.

## Working in feedback

The same steps, on a flow that exists. Read the notes at the flow, its steps and the
requirement, with their comments (`get_note`).

| The note is | Do |
|---|---|
| decided, adopted | Work it in, everywhere it belongs (below). |
| decided, dismissed | Nothing. Do not raise it again. |
| open, with an answer in the comments | Show the answer, and ask whether it is decided. |
| open | Not yours to answer. Name it in the report. |

**A decision has up to four places**: the rule at the aggregate, the glossary of the context, the
example that shows it, and the projection rule of a view. One that stands in
only one of them gets lost: a rule without an example is not tested, an example without a
rule cannot be explained. Say for each place what changes, or that nothing does.
If the text of the requirement says something else now, propose the new text.

Then ask the questions again for each command you touched, and question 6 for each event
you added or changed. Corrections open new gaps more often than first
drafts do. Before you write, name the approved scenarios that this will set back.

Leave the notes as they are. Resolving is a person's, unless the user asks you to.

## Proposal format

In the language of the model; the headings may be translated.

```markdown
# <requirement scenario>: <title>
Workspace <name>, contexts <names>, read <date>

## The story
| # | Step | Context | Who | Command → event, or view | Key values |
|---|---|---|---|---|---|
Invented values: <list, or none>

## The four questions
| Command | Refused when | Second time | Before it | Result seen in |
|---|---|---|---|---|
| <name> | <rule> (<source>) | Question 1 | <rule> (<source>) | <view>, by <actor> |

## Views
| View | Row appears | Changes | Goes away | Does not listen to, because |
|---|---|---|---|---|

## New and changed
- New: … Reused: … Changed: … Approved scenarios set back: …

## Questions (most damage first)
1. <question> — because <what happens without an answer> — left out until then: <what>
```

## Not in scope

- Which scenario to model first, or a thin path through all contexts: the user says so.
- The cut: `propose-context-cut`, `challenge-context-cut`.
- How a screen looks. The skill says **what** a person must see, not how.
- Helping people to approve. It ends when the scenarios are ready to be read.
- Code: `implement-vertical-slice`.
