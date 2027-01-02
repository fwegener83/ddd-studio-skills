---
name: find-next-step
description: Show where a project stands in DDD Studio and what comes next, or find the right place to start. Suggests the full way for large software (Big Picture, requirements, cut, flows, approval, code) and accepts a shorter one, such as starting with requirements or with a flow. Use when somebody asks "what is next", "where do we stand", "how do we start", "do we need an Event Storming", "wie geht es weiter", "wo stehen wir", "womit fangen wir an", or opens a workspace without saying what to do. Reads only. It names one next step and the skill for it, and leaves the work to that skill.
---

# Find the next step

There is one recommended way and more than one good way. This skill reads what is in
DDD Studio, says where the project stands, and names **one** next step.

## Rules

- **Left out is not missing.** Studio has no status for exploration: nothing in it says that
  a Big Picture was made, or that one is needed, and nothing ever will. An empty board
  list is therefore no finding. If later work exists, the earlier steps are behind the
  project, whether they took place or not. Do not suggest catching up on them.
- **The state is in Studio, not here.** Read it anew each time. Never write a status file, and
  never keep a list of finished steps in the project.
- **People choose the way.** Recommend once, with a reason. If they choose another entry, say in one
  sentence what they give up, and go on. Do not bring it up again without new evidence.
- **Two things stay, on every way.** The order from the model to the code, which Studio computes, and
  the approval of the GWT scenarios by a person. A short way leaves out exploration, not approval.
  If somebody wants to build without it, `implement-vertical-slice` says how such
  an exception is decided and recorded.
- **Open questions count, also where Studio does not count them.** Stage, `next`, readiness and
  approval ignore notes. Read them yourself.
- **Read only.** This skill changes nothing in Studio. The only thing it may write is the
  short record under "Keep the choice", after a yes.

## The ways

| Entry | Fits when | First step | Given up |
|---|---|---|---|
| **Big Picture** (recommended for large software) | several departments or teams take part, the same word means different things, nobody knows the whole process, or it is unclear who decides a rule | People make a Big Picture on a sketch board, with a Domain Story if one case needs detail. No skill does this for them. Then `derive-requirements`. | nothing, but it costs the time of the people who know the business |
| **Requirements** | the goals are known, or already written down; one or two people know the business | Write them down with the people, see "Without the step before" | conflicts between departments show up later, in the flows |
| **Flow** (Event Modeling) | one process, and somebody can tell it from start to end; or an existing application gets one more function | `model-requirement`, see "Without the step before" | no list of goals: nothing shows which cases nobody has told yet |

From the entry on, everybody walks the same way:

requirements → cut into contexts → model one scenario as a flow → check it → people approve →
build slice by slice → play the whole path → people accept the application

After the entry **Flow** it begins at "model". The cut can be small too: one bounded context is a
valid cut for a small application, and `propose-context-cut` needs a board. Without a board, ask the
people for the contexts, and suggest `challenge-context-cut` once there are two or more.

A workspace can mix the ways: a large part with a Big Picture, a small addition straight as a flow.
The entry belongs to the piece of work, not to the project.

## Steps

### 1. Read

The "DDD Studio" section of the project's `CLAUDE.md` names the workspace and perhaps a way
that was chosen. Without it, `list_workspaces` and ask which one. If there is none yet, go to step 2.

Then, in the workspace:

- `list_requirements`: stage and `nextSteps` for each requirement scenario
- `list_vertical_slices`: `readiness`, `buildable`, `implementation`, `approvalRequired`. The answer
  can be very long. If it was saved to a file, filter it by these fields instead of reading it whole.
  `openNotesElsewhere` counts open notes about the slice that `openNotes` does not. `missingBefore` names what has to be
  built before it makes sense.
- `list_notes` with `status: "open"`, over the whole workspace. `openNotes` at a requirement or a Vertical
  Slice leaves out the notes at a flow, on the context map and on a board. Long notes come shortened;
  `get_note` has the rest.
- `list_flows`; `get_model_overview` for the bounded contexts; `list_sketch_boards`

### 2. Nothing there yet: find the entry

"Nothing" means no requirement, no flow, no board with content and no bounded context. A new workspace
already contains a domain; that alone is still nothing.

If the user has already named an entry ("I want to start with a flow"), take it. Do not ask why,
and do not offer the other entries again.

Otherwise ask one question, unless the user has already answered it: *What is to be built, and who knows the business: one person, or
several departments that see it differently?* The answer decides between the rows above. Recommend one entry
with the reason, name the other two in one line, and let the user choose. If you cannot
tell, recommend the Big Picture for something large and requirements for the rest. Say in plain words what each
entry means; the names tell a layperson nothing. The format of step 4 is not for this case: say what you recommend, and ask
for what the first step needs in the same message.

### 3. Something there: find the position

Go through the table from top to bottom and take the **first** row that applies to what the user works on.
What is nearly finished comes before something new. If the user named a requirement,
a flow or a slice, look only at that.

| You see | Next step | Who |
|---|---|---|
| a marked slice whose `reconciliation.status` is not `current`, or an entry in `markingsWithoutAnchor` | the code follows the model: `implement-vertical-slice`. If a changed slice is not `buildable`, people approve it first; one with `remove-code` needs no approval. | person, then agent |
| a slice `in-implementation` | finish it, or ask whoever began it | agent |
| an open question at something that is about to be approved or built | answer it, then work the answer into the model with `model-requirement` | person, then agent |
| a slice that is `buildable` and not marked | `implement-vertical-slice`. If the repository has no rules for building yet, `setup-implementation` first. | agent |
| a slice that is ready and not `buildable` | if nobody has checked the flow, `check-flow-data`; then people read and approve the scenarios in the web app | person |
| a flow whose slices have `readiness.defects`, often because no step is marked as a test case yet | `check-flow-data` first, because a wrong value in a marked step becomes a wrong test. Then mark the steps and repair the rest with `model-requirement`, step 8 | agent |
| a requirement scenario that is `modeled`, `specified` or `approved` with `nextSteps` above 0 | `get_requirement`, and take the first entry of `next`. It says who does it. | as `by` says |
| all slices of a flow implemented and `current` | play the whole path (`implement-vertical-slice`, step 8). If that is done, people click through the application and accept it. Then choose the next scenario. | agent, then person |
| requirement scenarios, but no bounded context | `propose-context-cut` if there is a board; otherwise propose the first context yourself, see "Without the step before" | agent, then person |
| contexts somebody has just cut, nothing modeled on them | `challenge-context-cut`, if there are two or more | agent |
| requirement scenarios that are only `described` or `sketched` | people choose **one**, then `model-requirement` | person, then agent |
| a board or a Domain Story, and nothing else | open questions on the board first, then `derive-requirements` for a Big Picture. A Domain Story alone is a single case: it can become a flow. | person, then agent |

Read with judgement:

- **`described` and `sketched` do not mean behind.** Most scenarios wait because nobody chose them yet.
  Studio has no state for "postponed", so give their number in one line and do not list them as open work.
- **Not every open note blocks.** Some are hints, some say themselves that they can wait, and
  some have their answer in the comments (`get_note`). A note counts as an open question only if its
  answer could change what is approved or built next. Name the one whose wrong answer costs most, and only the
  number of the rest. If the people cannot answer it yet, say what waits for it, and go on with the questions they can answer
  and with the slices that no open question touches.
- **A defect at a slice nobody works on** is one line, not the next step. If everything around it is built, it was
  probably left for later: ask, do not repair it.
- **`current` speaks only of the model.** Before you call a path finished, look at the notes resolved after
  `implementation.at`: an answer that differs from what was assumed still has to be built.
- **Marks can belong to other code.** If `implementation.ref` points to another repository, they
  say nothing about this one.
- **What Studio does not know, ask:** whether the path was played, whether somebody accepted the application,
  and which scenarios belong to the first version. Do not conclude it.
- **A left-out step can become worth it.** Say so only with evidence from the model, such as one word with two
  meanings in two flows, or a rule that needs facts of two contexts, and then for that spot only:
  a talk about these two words, not a Big Picture of everything.

### 4. Answer

```markdown
**Next:** <one step, in words of the business> — <who does it, and the skill or the place in Studio>
Why this: <the evidence, one sentence>

Where it stands: <one or two sentences, with numbers from Studio>
Blocked by a question: <the question, and where it is> (leave out if there is none)
Also possible: <at most two other steps>
```

If the next step is a person's, name under "Also possible" what an agent can do in the meantime.

Give the `studioUrl` from `list_workspaces` when a person has to do something in the web app. If the step is an agent's, offer to begin, and after a yes load that skill
and follow it. If the user asked in the first place to go on with the work, begin at once. If the
skill is not installed, say which one is missing.

## Without the step before

Some skills stop when the earlier step is missing. If the user **chose** to begin here, that
stop does not apply. All their other rules do.

**Requirements without a board.** Use the rules, the questions and the proposal format of `derive-requirements`,
with what people say or a document they name as the source instead of the cards. Quote it where the skill
quotes a card, and leave out `link_requirement`. What neither says is a question. Do not make a board out of it afterwards.
Three things a board would have shown, so ask for them:
- how it goes today, from start to end, and what goes wrong,
- what shall be different with the application: who does what themselves from then on,
- where the things come from that the story takes for granted, such as the tools that can be borrowed.

Then the first context. For a small application propose **one**, with a name from the business, and say in plain words
what it is. After the yes, `model-requirement` creates it together with the first flow. Recommend the main scenario
of the most important goal to begin with. Open questions that do not touch this scenario do not hold it back.

**A flow without a requirement.** Use `model-requirement`, with the story the user tells in place of the
requirement scenario. Ask for one concrete case from start to end in which all goes well, with real values, and keep the user's words in
the description of the flow: they are the source. Leave out `link_requirement`; put notes that would go to the requirement under the
step of the flow. If there is no bounded context, propose the name of one and create it after the yes.
The questions about each command are more important here, not less, because no
earlier step has asked any of them.

Requirements can be added later, one at a time, and linked to the flow that is there. Studio then shows
their stage. The code does not need them: `list_vertical_slices` shows approval and state without any requirement.

## Keep the choice

If the project differs from the recommended way for good, offer once to put it into the "DDD Studio" section of its
`CLAUDE.md`, so that nobody is asked again. A good moment is when the first requirements or the first flow stand. Only these lines, and only the ones that differ:

```markdown
- Way: we start with <requirements | a flow>. No Big Picture, decided by <who> on <date>.
- Open questions before approval: only name them, do not stop. (Default: stop.)
```

The first is a decision, not a status: do not note there what has been done. The second only concerns what this
skill recommends; what happens to open questions while building is up to `implement-vertical-slice`. Which skill builds stands in the line "Framework" that `setup-implementation` writes.

Own steps and an own order cannot be configured. That would be a second state next to the one in Studio.

## Not in scope

- Doing the step: that is the work of the skill it names.
- Leading a Big Picture or a Domain Story. That is a conversation between people.
- Choosing the scenarios of the first version. The skill says that a choice is due, people make it.
- Operating the application. The way ends when people have accepted it.
