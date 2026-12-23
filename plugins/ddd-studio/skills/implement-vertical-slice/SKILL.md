---
name: implement-vertical-slice
description: Implement one Vertical Slice from DDD Studio in code - fetch it, check that it is ready and approved, ask what it leaves open, turn its GWT scenarios into tests, build it, compare, and mark it as implemented. Use when asked to "implement the slice", "build <command or read model> from DDD Studio", "setz den Vertical Slice um", "what can I build next", or when Studio shows that code has to follow a changed model. Works for every framework; it never changes the model.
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

- **The slice is the input.** Build from what `get_vertical_slice` returns,
  not from memory, not from the requirement text, and not from another
  implementation of the same model. Compare with those afterwards.
- **One slice at a time.** Fetch, build, compare, mark, then the next one.
  Building ten in one go hides from everybody what is in progress, and
  questions to the model come too late.
- **Never change the model**, not even where it is plainly wrong. Studio
  does not stop you; this rule does.
- **Do not answer business questions silently.** What the slice leaves open
  goes to the people as a note. If you have to go on without an answer,
  choose the reading that is easiest to turn back and say so in the note and
  in the report.
- **Only people approve.** No tool can approve a scenario, and you do not
  claim that one is approved.
- **Trial run.** If the user wants one, write nothing to Studio: no marks, no
  notes. Questions then stand in the report only.

## Inputs

- The workspace: if the project's `CLAUDE.md` has a "DDD Studio" section, use
  the one it names, otherwise `list_workspaces` and ask. A slice has **one**
  implementation status per workspace. If the same model is built more than
  once, the project must say which workspace belongs to this code. Never mark
  in another one.
- The slice: `list_vertical_slices` gives name, anchor id, readiness and
  status. If the user named none, propose one that is ready, not built, and
  needs no slice that is missing.

The answer of `get_vertical_slice` is long, often 30 to 90 KB. When Claude
Code saves it to a file, or when you save it yourself, read it through the
script in this folder:

```bash
python3 <this skill's folder>/scripts/slice_digest.py <file>
```

It leaves out only repeated schemas and replaces ids by names. `same name: a <- b`
is a guess of Studio from equal names, and `<- ?` means that no field of that name
exists, so the value has to come from somewhere else. Read the output on its own, not
together with another long file, or the end may be cut off. If the script
does not run, read the file in this order: anchor, main section, `events`,
`scenarios`, then `prose` and `suggestion` of each gap.

## Steps

### 1. Fetch and check

`get_vertical_slice`, and `list_notes` with the `anchorId` (then `get_note`
where people have commented). A resolved note says what was decided: follow it.

| You see | Do |
|---|---|
| no `implementation` | It was never built. Go on. |
| `readiness.ready` is false | Stop. Report the defects; they are repaired in the model. |
| `approval.buildable` is false | Say how many scenarios nobody has approved, and which. Written ones are listed by id only; if they are not all in the same state, `list_features` gives the names to the ids. Its `targetId` is the element that owns the scenarios, for a command its aggregate or boundary and not the anchor; its id is `boundary.id` in the raw answer. Then ask whether to build anyway. If the project or the user has already allowed it, go on and repeat it in the report. |
| `implementation.reconciliation.status` is `model-changed` | Read `changes` first and build only the difference. |
| status is `not-comparable` or `weak-hint` | Compare the code with the slice, correct it if needed, mark again. |
| status is `renamed` | Follow the new names, mark again. |
| status is `remove-code` | Delete the code, then mark as `removed`. |
| an open note that changes the behaviour | Ask before you build. |

Keep the fingerprint exactly as it came. You need it in step 7, also if the
model has moved on by then.

### 2. Mark as in implementation

`mark_vertical_slice` with `in-implementation` and the fingerprint, so that
others see it. Not for a slice that is already implemented: Studio refuses
that.

### 3. Find the open questions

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
- Where do ids, dates and numbers come from that nobody types in?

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

Look for the answer in the scenarios, in the notes, in the requirements
(`get_requirement` for those the slice belongs to), and in the project's interface
contract, if there is one. If the contract contradicts the slice, the slice wins,
and the contradiction is a question. A rule that stands only in the contract is
missing in the model: follow it, and say so. What is still open goes into Studio as one note per question: `create_note` with canvas
`{ view: "vertical-slices", anchorId }`, first line
`Agent · implement-vertical-slice · question` (or `assumption`, if you went on
with a reading), then the question, the scenario or rule it is about, and what
you assumed. Check `list_notes` first, so that nothing is asked twice.

Ask the user directly only where a wrong guess would be expensive: stored
events, their names and identities, or money.

### 4. Look at the project

Read one slice of the same kind that already exists, with its test, and follow
its structure, names and helpers. If there is none, agree on the structure with
the user, since every later slice will copy it. Load the framework skill.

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
- A refusal is tested by the invariant it names, not only by "it fails". If several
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
take away what protects the decision until the write, if the framework lets you. See
a test fail each time, and undo it. If no scenario fails, write a test for it and ask
for an example in the model. These are the mistakes that report nothing.

If a business question comes up, go back to step 3. If the model is changed
because of it, fetch the slice again.

### 7. Compare, review, mark

1. Compare every scenario name with the test names. None may be missing.
2. Compare every rule, criterion and projection of the slice with the code,
   sentence by sentence. A half sentence without code is a finding.
3. If the user or the project asks for a review by an agent, give it to a fresh
   one with the slice and the code, without your reasoning.
4. `mark_vertical_slice` with `implemented`, the fingerprint you built from, and
   as `ref` the link to the pull request. Mark when the code is there and the
   tests pass. If the project wants it only after the merge, follow the project.
5. Read the answer: the status must be `current`. If it is `model-changed`, the
   model moved while you worked. Say so.

## Report

```markdown
# <slice> (<kind>, <context>)
Built from: workspace <name>, fingerprint digest <digest>; marked: <state, or "trial run">
Approved by people: <all | which scenarios are not>

| Scenario | Test |
|---|---|

Tests not from the model: <list>
Result: <tests run, failures>; code: <packages, endpoint>
Broken on purpose to see a test fail: <what, which test>

## Questions for the people who own the model
1. <question> — assumed: <reading> — note: <created | report only>
```

## Not in scope

- Modelling or correcting the slice. That happens in DDD Studio, by people or at
  their request.
- Which framework to choose, and how the project is set up.
