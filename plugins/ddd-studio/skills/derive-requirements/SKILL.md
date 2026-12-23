---
name: derive-requirements
description: Derive the first requirements from a Big Picture Event Storming board in DDD Studio - one requirement per user goal with its main scenario, alternatives and exceptions, each traced to cards, and open questions listed instead of guessed. Use when people have made a Big Picture and ask for "first requirements", "use cases from the board", "erste Anforderungen aus dem Big Picture" or "what do people want to achieve here". Proposes a list first and writes to Studio only after a yes. It does not create a Big Picture.
---

# Derive first requirements from a Big Picture

A Big Picture tells what happens in the business. A requirement says what
somebody wants to achieve. This skill reads the first and proposes the second,
coarse enough that the cut into contexts stays open.

The Big Picture itself is made by people, together. Its value is their
conversation. If there is no board yet, say so and stop: do not make one from a
document.

## Rules

- **One requirement per user goal**, not per event, per card or per rule. "At
  most five reservations" is an exception of *Reserve a copy*.
- **Coarse on purpose.** The cut comes later, and a detailed requirement
  decides it without anybody noticing. No contexts, no aggregates, no screens,
  no fields.
- **Do not decide who owns a rule.** If the board shows two groups that both
  claim it, that is an open question.
- **Take over the words of the board**, also if two words seem to mean the same.
  Do not clean up: that difference is a signal for the cut. One word with two
  meanings is a question.
- **Every scenario names its cards.** What comes from your own knowledge of the
  domain is marked `[inferred]`, however obvious it is: a whole scenario, or the one
  sentence in it.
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
   | a note, a conflict, a hotspot | a question |

   The test for alternative or exception is the goal, not how bad it is. Studio
   does not let you change the role later.
4. **Check both ways.** Every event, and every responsibility written on an actor's
   card, is in a scenario or on the list "not covered", with a reason. Every scenario has a card or is marked `[inferred]`.
5. **Show the proposal** (format below) and ask for three things: goals that are
   missing or not real, inferred scenarios to keep or drop, and answers to the
   questions. Stop here until the user answers.
6. **Write to Studio** what was agreed. Read `explain_model` with topic
   `requirements` first.
   - `create_requirement` with title, one sentence of who wants what and why, and
     the main scenario; leave out the key, Studio numbers it. No prefix per area:
     that would be a hidden cut.
   - `add_requirement_scenario` for the others.
   - `link_requirement` from each scenario to the board, or to the area on it. A
     single card cannot be linked, so put the card texts in quotes at the end of
     the scenario text: `(board: "Book reported lost")`.
   - one note per open question at its requirement: `create_note` with canvas
     `{ view: "requirement", requirement }`, first line
     `Agent · derive-requirements · question`. Check `list_notes` first.
7. **Say what comes next.** The people read the requirements and answer the
   questions. Then the cut: `propose-context-cut` on the same board.

## Proposal format

In the language of the user's request; the headings may be translated.

```markdown
# First requirements: <board name>
Input: workspace <name>, board <name>, <n> events, <n> notes in Studio, read <date>
Reading: <how the order was taken>

## Goals
| # | Who | Wants to | Events |
|---|---|---|---|
Close calls: <step that could be a goal of its own, and why it is not>

## 1. <goal, as a verb phrase>
- Main: <what happens, in two to five sentences> — cards: "<text>", …
- Alternative: … — cards: …
- Exception: … — cards: … (or `[inferred]`)

## Not covered
- "<event>" — <why>

## Questions (most important first)
1. <question> — because of "<card>" and "<card>" — concerns goal <n>
```

## Not in scope

- Making or tidying up the Big Picture.
- Contexts and who owns a rule: `propose-context-cut`, `challenge-context-cut`.
- Examples with data. They come with the flows, after the cut.
