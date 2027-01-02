# What is missing: the shared questions

Two skills use this list. `model-requirement` asks the questions while a flow is made,
`check-flow-data` asks them of a flow that is there. Change them here, not in a skill.

A model that contradicts itself can be found by reading it. What nobody thought of
cannot: every value fits, `validate_model` is clean, and the payment goes out twice.

## How to use the list

- **Look before you ask.** A flow tells one storyline, so a refusal that is not in it
  may be elsewhere. The answer can stand in the rules (invariants) of the aggregate or
  consistency boundary, in the command's constraints and `invariantDecisions`, in
  another flow, in a GWT scenario (`list_features`), in the linked requirement, or in a
  decided note. A dismissed note is an answer too: do not ask again.
- **"Always allowed" and "nobody needs to see it" are answers**, if a person or a source
  says so. Your own guess is none, however obvious it is.
- **An open question becomes a note, never a rule.** A plausible rule reads as settled,
  and nobody looks at it again.
- **Damage first.** Begin with money, messages to people, and whatever cannot be undone
  or concerns safety. For a step without damage, one question about several steps is enough.

## For each command

| Question | An answer looks like | Not an answer |
|---|---|---|
| **1. When is it refused?** | a rule the command checks, with an example that breaks it; or "never", said by somebody | a rule that no command checks |
| **2. What happens the second time?** | "refused" or "nothing second happens", as a rule about this step; or "allowed, it counts again" | the button is gone afterwards |
| **3. What must have happened before?** | a rule that names the earlier step, with an example in which that step is missing | the order of the steps in the flow |
| **4. Where does the person see the result?** | a read model that listens to the event, with a query this person may ask | the event itself; a view of somebody else |

About 2: two different things come twice.
- **Somebody does it again**: a second click, a colleague, the next Monday. That is a
  decision of the business and needs a rule.
- **The same message is delivered again** to a policy, a system actor or an event handler. That
  is said there, in `idempotency`. It needs no rule of its own. With `owner: none`, or
  "at least once" to a system that does not absorb it, money or mail goes out twice.

An id that is new each time does not help: then the second time is a second thing, and
the question is whether there may be two.

About 3: ask it of the step itself, also when the step before is the only way to get
there today. A step that was asked for is not a step that was done: "collection requested" is
not "collected".

About 4: ask also after the person's own step. Work that leaves the list of
open things when somebody accepts it must turn up in another list, or that person
cannot find it again. For a command that no person sends, ask who waits for the result.

## Before a person decides

**5. Does the person see everything they need?** Compare what the decision depends on
(the rules the command checks, and what binds the person afterwards: price, date, limit)
with the fields of the view before it. A value the person has to type in although no view shows it is a sign.

## For each read model

**6. Do all events that change it reach it?** Take each field, above all a status. Go
through **all** events of the model about the same thing, also of other contexts and
other flows, and say for each: it changes the view, or it does not, because … Ask what
makes a row appear, what changes it, and what makes it go away. A view that misses one event does
not look wrong, it looks old.

If **no** event supplies a field, such as the rooms and their seats, ask who enters and changes it. "It is fixed" is an
answer. Otherwise a command is missing.

## For each rule

**7. Does an example break it?** A rule that no scenario breaks is not tested, and code
without it passes. If the command cannot fail because of the rule (it computes so that the rule
holds), one example at the edge takes its place. `list_vertical_slices` names such rules
under `readiness.defects`; `validate_model` does not. Ask this only
once there are scenarios; before that, one sentence for the whole flow is enough.

## For the path

**8. Does the path have an end?** Follow each event: something reacts to it, a view shows it, or it
is the end. Where the story waits for a person or another system, ask what happens
if nothing comes. Do not invent the deadline.
