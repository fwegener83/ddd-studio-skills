---
name: derive-requirements
description: Derive the first requirements from a Big Picture Event Storming board in DDD Studio - one requirement per user goal with its main scenario, alternatives and exceptions, each traced to cards, each with its deadline and who has to be told, and open questions listed instead of guessed. Reads Domain Stories and an existing cut as further sources if there are any. Use when people have made a Big Picture and ask for "first requirements", "use cases from the board", "erste Anforderungen aus dem Big Picture" or "what do people want to achieve here". Proposes a list first and writes to Studio only after a yes. It does not create a Big Picture.
---

# Derive first requirements from a Big Picture

A Big Picture tells what happens in the business. A requirement says what
somebody wants to achieve. This skill reads the first and proposes the second,
coarse enough that the cut into contexts stays open.

The Big Picture itself is made by people, together. Its value is their
conversation. If there is no board yet, say so and stop: do not make one from a
document, and do not take a Domain Story for one. A story tells a single case.

## Rules

- **One requirement per user goal**, not per event, per card or per rule. "At
  most five reservations" is an exception of *Reserve a copy*.
- **Coarse on purpose.** The cut usually comes later, and a detailed requirement
  decides it without anybody noticing. No contexts, no aggregates, no screens,
  no fields. This also holds if a cut exists: it can still change, and what
  somebody wants to achieve does not change with it.
- **Do not decide who owns a rule.** If the board shows two groups that both
  claim it, that is an open question.
- **Take over the words of the board**, also if two words seem to mean the same.
  Do not clean up: that difference is a signal for the cut. One word with two
  meanings is a question.
- **Every scenario answers two questions: By when? Who has to be told?** Each answer
  is either quoted from a source, or "none" because a source or a person said so, or a
  question. That you found nothing is a question, not a "none". If only a part is known,
  quote that part and ask for the rest.
- **Every scenario names its cards**, or the sentences of the story. What comes from
  your own knowledge of the domain is marked `[inferred]`, however obvious it is: a
  whole scenario, or the one sentence in it.
- **Ask, do not fill in.** A number nobody named, or two cards that contradict
  each other, is a question. In a text, a plausible answer reads as settled, and
  nobody will look at it again.
- **Propose, then write.** Show the list. Create requirements in Studio only
  after the user has agreed. Never change or delete a card or an existing
  requirement.

## Inputs

From DDD Studio (MCP tools `mcp__ddd-studio__*`):

- the workspace: the one in the "DDD Studio" section of the project's
  `CLAUDE.md`, otherwise `list_workspaces` and ask,
- the board: `list_sketch_boards`, `get_sketch_board`, and `list_notes` with the
  `boardId`,
- what exists: `list_requirements`. Extend instead of writing a second one for
  the same goal.

If the project has written sources (interviews, a brief), read them too. The
board may have lost a conflict that is still in the notes of an interview.

A decided note is an answer: quote its decision like a card. An open one is a question. If
a note has comments, read them with `get_note`; the answer may already stand there.

Two more sources, if they exist. Neither is needed to start:

- **Domain Stories.** `list_sketch_boards` lists them next to the other boards without
  saying which is which. If the name does not tell, `get_domain_story` does: on any other
  board its `sentences` are empty. Read the `reading` of each sentence, the description in
  `settings`, and the notes with `list_notes`: people often settled a deadline there.
- **An existing cut.** Bounded contexts in `get_model_overview`, their words with
  `get_node`, their relationships with `list_mappings`.

## Steps

1. **Read the board as a story.** Take the order of the events from tags and
   connections; the tool returns neither positions nor a reliable order. Say
   where you inferred it.
2. **Find the goals.** For each actor ask: what do they want to have when they
   are done? Several events usually belong to one goal. An event nobody wants (a
   card expires, a book is lost) is not a goal: it starts one, or it is an
   exception of another. Having an own actor does not make a step a goal. The test:
   would this person be satisfied if only their step happened and the rest did not? If
   not, they take part in somebody else's goal. Show close calls in the proposal
   instead of settling them. For goals of the business itself, such as a daily run or
   a report, name who needs the result.
   A Domain Story shows one case from start to end and often passes through several
   goals, so it is not one requirement. Its sentences fill the main scenario of each goal
   it touches, or the alternative or exception whose case it tells. Its amounts and names
   belong to that case and are not rules. If `pointInTime` is `as-is`, it tells how it is
   done today; ask whether it should stay so. Where story and board contradict each other,
   that is a question.
3. **Sort the rest of the cards.** A Big Picture often tells one story in which the
   trouble is part of the timeline. Take it out of the main scenario: that one is
   the shortest way to the goal without trouble. If you cannot tell what is normal,
   ask. An event may appear under two goals.

   | On the board | In the requirement |
   |---|---|
   | events on the way to the goal | main scenario, told in words |
   | another way that still reaches the goal | alternative |
   | the goal is not reached, a rule refuses | exception |
   | "whenever X, then Y" | the scenario in which X happens; if Y serves another goal, also a scenario there |
   | a read model | what somebody looks at in the scenario, in words |
   | an external system | named where it takes part |
   | text on a card | read all of it: definitions go into the words you use, limits and contradictions are treated like the cards below |
   | a limit or a condition | an exception, if the board says what happens when it is broken; otherwise a question |
   | an open note, a conflict, a hotspot | a question |

   The test for alternative or exception is the goal, not how bad it is. Studio
   does not let you change the role later. If the role hangs on an open question, say so,
   and do not write that scenario to Studio before it is answered.
4. **Ask each scenario: By when? Who has to be told?** Go through all of them, the
   alternatives and exceptions too. Domain experts miss these two first.
   - **By when** has two sides: until when somebody can still do it, and how soon the
     others have to answer or act. Say from which moment it counts, if a source does. What
     happens when the time is over is a scenario of its own if a source tells it,
     otherwise part of the question.
   - **Who has to be told**: people, departments or external systems that have to learn
     of it to do their part or to stop doing it, also those who do not appear in the
     scenario. Think of the refusal: who was already waiting? Somebody who looks it up in
     a read model is not told. In a story, look for sentences that hand something to
     another actor ("reports the complaint to Accounting"). A card that says "reported"
     without saying to whom is a question.
   - What the main scenario says does not hold for the others by itself. If the source
     covers them, say it there too; if you cannot tell, ask. In the proposal, what holds for
     every scenario of a goal may stand once above them. In Studio each text repeats it.
   - Do not ask the same thing per scenario. One question per goal and subject, with
     the scenarios it is about.
5. **Hold it against the cut**, if there is one. Where it draws a boundary answers nothing
   here. What people wrote into it, a definition or the description of a relationship, can
   be quoted, marked `(cut)`. If no card and no story says the same, ask whether it holds.
   - A relationship says who needs something from whom. If no scenario tells them, ask
     whether they have to be told. Name the people or the department, not the context.
   - A context that no goal touches: ask whether a goal is missing.
   - A word that the cut defines differently from the board: ask.

   Do not sort the requirements by context, and do not name contexts in them.
6. **Check both ways.** Every event, every sentence of a story, and every responsibility
   written on an actor's card, is in a scenario or on the list "not covered", with a
   reason. Every scenario has a card or a sentence, or is marked `[inferred]`. Every
   scenario has both answers, "By when" and "To be told", its own or the one above all
   scenarios of the goal, and each "open" has its question in the list. If the user asked
   for a part of the board only, the rest needs no more than its line in the goals table.
7. **Show the proposal** (format below) and ask for three things: goals that are
   missing or not real, inferred scenarios to keep or drop, and answers to the
   questions. Name the few questions that have to be answered before you write, because a
   goal or a role hangs on them; the others can become notes. Stop here until the user
   answers.
8. **Write to Studio** what was agreed. Read `explain_model` with topic
   `requirements` first.
   - `create_requirement` with title, one sentence of who wants what and why, and
     the main scenario; leave out the key, Studio numbers it. No prefix per area:
     that would be a hidden cut.
   - `add_requirement_scenario` for the others.
   - `link_requirement` from each scenario to the board, or to the area on it. A
     single card cannot be linked, so put the card texts in quotes at the end of
     the scenario text: `(board: "Book reported lost")`. A Domain Story is a board
     too: link it the same way, and quote it as `(story "<name>", sentence 3)`.
   - The deadline and who is told go into the scenario text as plain sentences, also a
     "none" that somebody confirmed: "There is no deadline." Without it the next reader
     asks again. What is open stays out of the text and becomes a note.
   - one note per open question at its requirement: `create_note` with canvas
     `{ view: "requirement", requirement }`, first line
     `Agent · derive-requirements · question`, and as targets the scenarios it is about
     (`{ kind: "requirement-scenario", id: "UC-001.E1" }`). Check `list_notes` first.
   - A requirement that was there before and leaves the two questions open gets a note
     as well, not a new text.
9. **Say what comes next.** The people read the requirements and answer the
   questions. Then the cut: `propose-context-cut` on the same board, or
   `challenge-context-cut` if there is a cut already.

## Proposal format

In the language of the user's request; the headings may be translated.

```markdown
# First requirements: <board name>
Input: workspace <name>, board <name>, <n> events, <n> notes in Studio, read <date>
Also read: <Domain Stories, cut, written sources, or "nothing else">
Reading: <how the order was taken>

## Goals
| # | Who | Wants to | Events |
|---|---|---|---|
Close calls: <step that could be a goal of its own, and why it is not>

## 1. <goal, as a verb phrase>
Holds for all scenarios: <deadline or who is told, with the source; leave out if nothing does>
- Main: <what happens, in two to five sentences> — cards: "<text>", … — story "<name>": 3, 4
  - By when: <deadline, and from when it counts> — "<source>"
  - To be told: <who, of what> — "<source>"
- Alternative: … — cards: …
  - By when: none — <the source or person who says so>
  - To be told: open, question 2
- Exception: … — cards: … (or `[inferred]`)
  - By when: … / To be told: …

## Not covered
- "<event>" — <why>

## Questions (most important first)
1. <question> — because of "<card>" and "<card>" — concerns goal <n>, <scenarios>
```

## Not in scope

- Making or tidying up the Big Picture.
- Contexts and who owns a rule: `propose-context-cut`, `challenge-context-cut`.
- Examples with data. They come with the flows, after the cut.
