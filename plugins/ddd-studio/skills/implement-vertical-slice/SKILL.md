---
name: implement-vertical-slice
description: Implement one Vertical Slice from DDD Studio in code - fetch it, stop if people have not approved its GWT scenarios, ask what it leaves open, turn the scenarios into tests, build it, compare, and mark it as implemented. Use for every request to build or change behaviour that is modelled in DDD Studio, also if it does not mention a slice, and when asked to "implement the slice", "build <command or read model> from DDD Studio", "setz den Vertical Slice um", "what can I build next", or when Studio shows that code has to follow a changed model. Works for every framework; it never changes the model.
---

# Implement a Vertical Slice

A Vertical Slice is the contract between the people who model and the code.
This skill takes one slice from DDD Studio to tested code, and back: when it
is done, Studio shows what is built and from which state of the model.

It is about the order of work and does not depend on a framework. How a
command, a consistency boundary or a policy looks in code is the job of the
project's own code and of a framework skill, if one is installed (for
example `vertical-slice-to-axon` or `vertical-slice-to-opencqrs`). Load it
before step 4.

## Rules

Where the "DDD Studio" section of the project's instructions says something else, that
section wins, for example about marks and notes.

- **The slice is the input.** Build from what `get_vertical_slice` returns,
  not from memory, not from the requirement text, and not from another
  implementation of the same model. Compare with those afterwards.
- **One slice at a time.** Fetch, build, compare, mark, then the next one.
  Building ten in one go hides from everybody what is in progress. Only the reading
  and the questions come first for all slices of an aggregate, see step 2.
- **Never change the model**, not even where it is plainly wrong. Studio
  does not stop you; this rule does.
- **Do not answer business questions silently.** What the slice leaves open
  goes to the people as a note. If you have to go on without an answer,
  choose the reading that is easiest to turn back and say so in the note and
  in the report.
- **No approval, no code.** Build only what people have approved in Studio:
  `approval.buildable` is true. Ready is not approved, "it is urgent" is not an
  approval, and neither is a request to build. No tool can approve, and you do not
  claim that a scenario is approved. This holds also where the workspace does not
  require approval (`approvalRequired` is false); then Studio does not stop you, this
  rule does. The only exception is one that the project's instructions name for this
  slice. See "Not approved" in step 1.
- **Trial run.** If the user wants one, write nothing to Studio: no marks, no
  notes. Questions then stand in the report only. All other rules stay, the one
  about approval too.
- **Write down what you learn, change no skill.** When a skill, Studio or the
  framework misleads you or leaves you alone, record a finding at once. See
  "Findings".

## Inputs

- The workspace: if the project's `CLAUDE.md` has a "DDD Studio" section, use
  the one it names, otherwise `list_workspaces` and ask. If there is no such section,
  offer `setup-implementation` once, and go on with the rules here. A slice has **one**
  implementation status per workspace. If the same model is built more than
  once, the project must say which workspace belongs to this code. Never mark
  in another one.
- The slice: `list_vertical_slices` gives for each its name, anchor id, `readiness`,
  `buildable` (ready, and people approved every scenario), `openNotes` and status. If the
  user named none, take one that is buildable, not built, and needs no slice that is
  missing; propose it, or build it if the user left the choice to you.
- No slice for the requested behaviour, or DDD Studio cannot be reached: do not build
  that behaviour. Say what is missing: the slice has to be modelled and approved first,
  or the connection made. Purely technical work is free.
- What is built: the marks, if this code is marked in this workspace. If not, the
  list the project names; a list that does not exist yet means that nothing is built.

The answer of `get_vertical_slice` is long, often 30 to 90 KB. When Claude
Code saves it to a file, or when you save it yourself, read it through the
script in this folder:

```bash
python3 <this skill's folder>/scripts/slice_digest.py <file>
```

It leaves out only repeated schemas and replaces ids by names. `same name: a <- b`
is a guess of Studio from equal names, and `<- ?` means that no field of that name
exists, so the value has to come from somewhere else. Read the output on its own, not
together with another long file, or the end may be cut off.

Read `approval` first, near the end: it decides whether you go on. If the script does
not run, or the answer came inline, go on in this order: anchor, main section, `events`,
`scenarios`, then `prose` and `suggestion` of each gap.

## Steps

### 1. Fetch and check

`get_vertical_slice`, and `list_notes` with the `anchorId` (then `get_note`
where people have commented).

**First: whose status is it?** If `implementation` has a `ref` to another repository, or
the project says that it does not mark in this workspace, the marks belong to other code.
Then never mark here, ignore everything under `implementation`, and use the list the
project names. If the project says nothing about it, ask which workspace belongs to this
code.

**Then: may it be built?** In this order:

| You see | Do |
|---|---|
| your own mark has the status `remove-code` | People withdrew the slice. Delete the code, mark as `removed`, done. This needs no approval. If the anchor is gone, `get_vertical_slice` refuses it; the entry with its `anchorId` stands in `markingsWithoutAnchor` of `list_vertical_slices`. |
| `readiness.ready` is false | Stop. Report the defects; they are repaired in the model. |
| `approval.buildable` is false | Stop, see "Not approved" below. |
| an open note that changes the behaviour | Ask before you build. |

**Then: what is there to build?**

| You see | Do |
|---|---|
| no mark of your own, and not in the project's list | It was never built. Build all of it. |
| `state` is `in-implementation` | Begun, not built. If you or this branch began it, build all of it from today's slice. If somebody else did, ask. |
| implemented, status `current` | It is built, but `current` speaks only of the model. Read the notes resolved after `implementation.at`: an answer that differs from what was assumed has to be built. If there is none, say so and stop, unless the code is missing in this repository. |
| implemented, status `model-changed` | Read `changes` first and build only the difference. |
| implemented, status `not-comparable` or `weak-hint` | Compare the code with the slice, correct it if needed, mark again. |
| implemented, status `renamed` | Follow the new names, mark again. |
| in the project's list, with the same digest | It is built. |
| in the project's list, with another digest | Compare the whole slice with the code and build the difference. |

**Not approved.** Write no code, no tests and no "preparation", and do not mark.
Look into the project's instructions: do they name an exception that covers this
slice and has not run out? Then go on, and repeat the exception in the report. If not,
look for the open questions (step 2) and end with a message that says:

- the scenarios that lack an approval, by name, with their state: `open` (never
  approved), `incomplete` (something is missing in it; nobody can approve it before that
  is repaired), `changed` (the scenario has changed since), `rule-changed` (a rule behind
  it has changed since), `not-comparable` (approve again). The answer gives keys;
  `get_requirement` and the script give names. If a name is still missing,
  `list_features` has it, with the element that owns the scenarios as `targetId`: for a
  command its aggregate or boundary (`aggregate.id` or `boundary.id` in the raw answer).
- the same for slices this one cannot do without, such as the command whose
  event it reads, if they are not built here. Otherwise people approve, and you stop again.
  One step back is enough; say that there may be more behind it.
- that a person approves them in the web app of DDD Studio, and that you go on then.
- the open questions. This is the best moment for them: whoever approves sees
  what the examples do not show. Put them at the slice as notes; if the project wants
  no notes, they stand here. People change the model **first** and approve afterwards,
  because a changed rule takes the approval away again.
- where the same behaviour exists already, if the mark points to another repository.
- another slice that is approved, but only if it helps with what the user wants, or if they
  asked what else can be built. For that `list_vertical_slices` is enough.

Order it for somebody in a hurry: first that nothing is built and why, then the questions
whose answer would change the model, to be answered before anybody approves, then what to
approve, the rest in one line. Say of code elsewhere that you have
not tried it. A finding may still be recorded.

Do not ask "shall I build it anyway?". If the user knows that the approval is missing
and decides to build all the same, in the first message or later, do not argue. Write the
exception into the project's instructions first, so that everybody sees it: slice, who
decided it, date, and until when it holds. Then build with all other steps. A plain
request, "it is urgent" or "the model is finished" is not such a decision.

An exception does not count where the workspace itself requires approval
(`approval.required` is true): Studio then refuses the mark `in-implementation`, and you do
not go around that. Say that people have to approve the scenarios, or the owner of the
workspace has to change the setting, both in the web app.

The rule is about behaviour. Code that already does what its slice says may be
cleaned up without a new approval.

Keep `fingerprint.digest`. It names the state you build from. You need it in step 7, also
if the model has moved on by then.

### 2. Find the open questions

Ready means that Studio misses nothing it can detect. It does not mean
complete. Go through the gaps, then through this list, and write down every
question the slice does not answer.

For every slice:
- **Which wrong code would still pass all scenarios?** This is the most
  useful question. A search whose example finds the only row there is also
  passes with code that returns everything. Go through it mechanically: for each
  event the decision reads, would a scenario fail if the code ignored it? A copy
  that is on loan **and** lost is refused either way, so that example does not show
  the rule about losses.
- Which values are possible for each field a person fills in, and which
  spellings mean the same (hyphens, upper and lower case, spaces)?
- Which numbers appear only in the examples and in no rule, such as a period
  between two dates? Derive them from **all** examples and ask for the rule.
- Where do ids, dates and numbers come from that nobody types in? A suggested source
  can be wrong: a command that creates something finds no state to take a value from.
- Does another command in the same context have a rule for a field of the same name,
  such as how a number is written? If so, does it hold here too? `get_vertical_slice` of
  those commands shows it under `constraints`.
- Does the requirement refuse something at this step for which the slice has no rule?

For a command:
- Which refusal comes first if two rules are broken? The order of the list of
  invariants is **not** a decision.
- What if the thing is not there at all?
- What if the same command comes twice (gap `outcome`)? Look at `emittedBy`:
  whatever a policy sends can arrive twice. If a person sends it and the id is new
  each time, a rule usually refuses the second one, and that is fine.
- For a consistency boundary: which events does each `consults` criterion
  select? The prose decides. The suggested pairs of equal names are candidates
  only. If "every loan of the copy" is suggested with barcode **and** member,
  reading by both would miss the loans of everybody else.

For a read model: what does an empty answer look like, in which order do rows
come, and what happens if an event arrives twice?

For a policy, an event handler or a system actor: must the order of messages be
kept, what happens if the command is refused or the other system does not
answer, and when does it run?

**Look for the answer before you ask.** Many questions have one already, and not at the
slice:

| Where | How |
|---|---|
| the slice | its scenarios, rules and descriptions |
| notes, resolved ones too | `list_notes` once with `view: "vertical-slices"` and once with `view: "flow"` and `view: "static"`. Look in them for your slice (`anchorId`, `targets`, or the `sliceId` that the script prints), and for its neighbours: the same aggregate, whoever sends the command, whoever writes the events it reads. `list_notes` with your `anchorId` alone, and `openNotes`, miss what was decided at a step of a flow or at a neighbour. |
| the glossary | `get_node` of the bounded context, `ubiquitousLanguage`. A definition often holds a period, a limit or an order that no rule has. |
| the requirement the slice belongs to | the slice does not name it: find it in `list_requirements`, then `get_requirement`, with its notes |
| the project's interface contract, if there is one | |

A resolved note says what was decided: follow it, unless it says that it is for later. If
one of these contradicts the slice, the slice wins, and the contradiction is a question. A
rule that stands only in the interface contract is missing in the model: follow it, and say
so in the report. A rule that stands only in the glossary or a requirement may be meant for
later, and nobody has approved an example of it: ask, and do not build it on your own.

**Then ask, before you build.** What is still open goes to the slice, all of it now: one
note for each question, also when several came up together, so that people can answer them
one by one. "I assumed three things" is three notes. `create_note` with canvas
`{ view: "vertical-slices", anchorId }`:

```
Agent · implement-vertical-slice · question
May a member return a book on behalf of somebody else?

Example: Ms Hill brings back the book that Mr Ford borrowed.
I assumed: yes, whoever brings it. Nothing is recorded about who it was.

Technical: command return-copy, no scenario shows it
```

- Write for somebody who knows the business and not the code, in the language of the model,
  with the words of its glossary and an example. Words such as command, event or
  idempotent, and names of scenarios, stand only in the last line.
- "I assumed" is the most useful line: many answers are then only a yes. Choose the reading
  that is easiest to turn back.
- Wait for the answer only if your assumption, should it be wrong, stores something that
  is hard to change (an event, its name, its identity), lets money out, or cannot be undone.
  Ask the user directly, and do not begin this slice until it is answered. An assumption
  that only refuses more than needed is safe: go on.
- A question about two slices is one note, with the other command as a target, so that it is
  found from there too.

**Several slices of one aggregate or boundary?** Read all you are to build before you
build the first: they share one state, and a later one can ask for something that the
first one has to store. `get_model_overview` shows which commands belong together. Read the
first slice whole and the others with `slice_digest.py --short`, which leaves out what
they share: state, events, and how the state changes. Collect the questions of all of them
and ask them together. Then build one after the other.

### 3. Mark as in implementation

`mark_vertical_slice` with `in-implementation` and the digest, so that others see it. Not
for a slice that is already implemented: Studio refuses that. If it refuses for another
reason, do not begin: go back to step 1.

### 4. Look at the project

Read one slice of the same kind that already exists, with its test, and follow
its structure, names and helpers. Load the framework skill.

If there is none, the structure is a decision that every later slice will copy. What the
user or the project has named is decided; propose the rest. If nobody answers, take what
the project's instructions and the framework
skill say, build only what this slice needs, and list the structure in the report as
something to confirm. Do not build shared helpers in advance.

A slice reaches from the interface to the stored event. If an actor is a person,
look for the contract (OpenAPI or similar) and build the endpoint too: which input
is malformed, which refusal has which name, and where ids and dates are made. A
helper that exists but lacks something is extended, not doubled.

Events that exist already are used as they are. If the slice wants a field that
a stored event does not have, that is a question, not an edit.

### 5. Tests first

In a compiled language, write the messages, the refusals and an empty handler
first. Otherwise a test fails only because it does not compile.

- **Every GWT scenario becomes one test with the scenario's name**, unchanged,
  as its display name, with the values from the scenario. A failing test then
  leads back to the model. Two scenarios with the same content may share a
  test that carries both names.
- A refusal is tested by the invariant it names, not only by "it fails". If the model
  has no rule for a refusal you need, give it a name and mark it as an assumption. If several
  causes share one invariant (unknown, on loan, lost), the test must tell them apart.
- **Add what the model cannot give you**, and say in the name of the test that it is
  not from the model:
  - a part of a rule that no scenario shows,
  - an event that does *not* belong to the decision does not get in the way,
  - for every rule that depends on earlier events: two commands that decide at
    the same moment, in front of the real store. Exactly one may succeed.
  - for a policy or a read model: the same event twice.
- Run them and see them fail for the right reason.

### 6. Build

Write the state, then the decision, until the tests pass. The
name of an invariant stays the name of the refusal, up to the interface, so
that a refusal leads back to the model.

Then **test the tests**. Ignore each event the decision reads, one at a time, and
take away what protects the decision until the write, if the framework lets you. If it
reads none, break what it
writes: a value of the event, what the event is found by, each check of the input. See
a test fail each time, and undo it; commit or stage before you begin. If no scenario
fails, write a test for it and ask
for an example in the model. These are the mistakes that report nothing.

If a business question comes up, go back to step 2. If the model is changed because of it,
fetch the slice again and go back to step 1: a changed rule or scenario needs a new
approval, and until then you stop, unless a written exception still covers the slice.

### 7. Compare, review, mark

1. Compare every scenario name with the test names. None may be missing.
2. Compare every rule, criterion and projection of the slice with the code,
   sentence by sentence. A half sentence without code is a finding.
3. If the user or the project asks for a review by an agent, give it to a fresh
   one with the slice and the code, without your reasoning.
4. Read the notes of the slice again; people may have answered while you built. An answer
   that differs from your assumption changes the code and its tests first. An
   assumption nobody has answered does not hold you back, but the report names it. Do not
   resolve a note yourself.
5. `mark_vertical_slice` with `implemented`, the digest you built from, and as `ref` the
   link to the pull request. Mark when the code is there and the tests pass. If the project
   wants it only after the merge, follow the project.
   If the project keeps a list instead of marks, add a row there: slice, anchor id,
   digest, pull request or commit, and whether it was built without approval.
6. After a mark, read the answer: the status must be `current`. If it is `model-changed`, the
   model moved while you worked. Say so.

### 8. After the last slice of a flow: play the whole path

Slices that pass on their own can still fail together. `list_slices` with the `flowId`
gives the steps and their `order`. When all are built, except steps that only tell what
happened before (put their data in), start the application with its real store and go
through the flow once:

1. Take the steps in order, with the values of the flow, through the interface that people
   and other systems use. Policies do their part themselves; do not send their commands.
2. Stop the application at least once where a policy or another system still has to
   act, start it again, and go on. If the store keeps events only in memory, say that this
   could not be tried.
3. After each step, compare what the read models show with the flow. After a
   restart they show the same, and nothing was sent or paid a second time.

Make an automated test of it if the project has a place for one. What fails is
repaired like any other mistake. This check is technical: it shows that the parts work
together, not that people accept the result. Do not report it as an acceptance.

## Findings

What you learn while building helps the next one who builds, if it reaches them.
Write it down **when it happens**, also when you found a way around it:

- **Where:** the place the project names in its instructions, with its template.
  If it names none, put the findings at the end of the report.
- **What:** a sentence in a skill that was wrong, missing or easy to misread; something
  Studio did not say; a trap of the framework; also what worked surprisingly well.
- **With:** skill and step (or tool, or class), version, what happened, what helped,
  what would have helped before. The version of this plugin is in
  `.claude-plugin/plugin.json`, two folders above the folder of this skill.
- One finding per file. If it is there already, add to it.

A question about the business is not a finding; it goes to the slice as a note. And do
not change a skill now, not even an obvious mistake: whether a change helps shows only
when somebody else builds with it.

## Report

```markdown
# <slice> (<kind>, <context>)
Built from: workspace <name>, digest <digest>; marked: <state, or "trial run">
Approved by people: <all | which are not, and the exception that allows it>

| Scenario | Test |
|---|---|

Tests not from the model: <list>
Result: <tests run, failures>; code: <packages, endpoint>
Broken on purpose to see a test fail: <what, which test>

## Open assumptions in this code
1. <question, in words of the business> — assumed: <reading> — note: <created | report only>

(or: none. Every slice marked as implemented names here what nobody has answered yet.)

## Answers followed that are not in the slice
- <answer> — <note, glossary, requirement or contract>

## Whole path
<flow, steps, where restarted, result | not yet: <slices that are missing>>

## Findings
- <title> — <file, or the finding itself> (or: none)
```

## Not in scope

- Modelling or correcting the slice. That happens in DDD Studio, by people or at
  their request.
- Which framework to choose, and how the project is set up.
