---
name: vertical-slice-to-axon
description: How the parts of a Vertical Slice from DDD Studio become code with Axon Framework 5 - tags and consistency boundaries, state per slice, policies, read models, tests with AxonTestFixture, and the mistakes that report nothing. Use together with implement-vertical-slice when a slice is built in an Axon project, or when asked how an aggregate, a dynamic consistency boundary, a policy or a GWT scenario looks in Axon 5. Not for Axon 4.
---

# From the Vertical Slice to Axon Framework 5

This skill says **how** each part of a slice looks in Axon 5. The order of work
(fetch, ask, test, build, mark) is in `implement-vertical-slice` of the plugin
`ddd-studio`. If the project already has slices, their style wins over the
examples here, but not over the traps.

`code.md` in this folder has classes with imports that compile. Read it
before you write code: packages and names differ from Axon 4, and most examples
you remember are Axon 4.

Tried with Axon Framework 5.4.3, open source modules, events in memory, Java 21,
Spring Boot 4.1. With another version, check names against its sources first.

## Only in a new project: the event store

The event store decides which slices can be built as they are modelled. A
dynamic consistency boundary (anchor kind `dcb-command`) needs a store that
checks conflicts by type **and** tags:

| Store | Such a boundary | Licence |
|---|---|---|
| in memory | yes, everything is lost on restart | open source |
| JPA | no, it refuses events with more than one tag | open source |
| Axon Server, PostgreSQL | yes | commercial, `io.axoniq.framework` |

Look into the project's instructions and its README first. If it is not decided, ask. It is a decision about cost, not a
detail. Read in December 2026; licences change, so check again.

## What becomes what

| In the slice | In Axon 5 |
|---|---|
| command | a record; `@TargetEntityId` on the field, or on a method that returns a record of several |
| event | a record in the context's package for events; `@EventTag` on every field that a decision selects by |
| aggregate with its state (gaps `evolve`) | a private state class inside the slice with only the fields this decision needs; one `@EventSourcingHandler` per event, which assigns and never decides |
| consistency boundary (gaps `select`) | `@EventCriteriaBuilder` on that state class: tags **and** types, one branch of `either` per instance |
| invariant that is checked (gap `guard`) | an `if` in the `@CommandHandler`, before `append`; the exception carries the invariant's name |
| nothing to do (gap `outcome`) | return without appending |
| published event (gap `emit`) | `eventAppender.append(…)`; the handler never changes the state itself |
| read model and projection rule | `@EventHandler` per event, one row per key, written so that a repetition changes nothing |
| query | `@QueryHandler` |
| policy | `@EventHandler` that sends a command |
| system actor on a schedule | an ordinary scheduled method that asks the query and sends one command per row |
| event handler that calls another system | `@EventHandler` with the call; protect it against a replay with `@DisallowReplay` (read, not tried) |

**Does the state exist before the first event?** The rule decides, not the model: an
aggregate can have a state and `evolve` gaps although this command needs none of it.

| The decision needs | Declare |
|---|---|
| only whether it exists | `@InjectEntity Optional<…>`, and `@EntityCreator` with the first event |
| a state that starts empty, and always if it is built from several instances | `@ForcedEntityCreator` on the constructor without parameters |
| nothing | no entity: a `@CommandHandler` with the command and the `EventAppender`, no `@TargetEntityId`. Nothing to test for two commands at once either |
| something that must exist | `@EntityCreator` with the first event; without events Axon throws `EntityNotFoundException` |

## Traps

These report nothing, or point somewhere else:

- **A boundary that selects nothing.** A wrong type name or tag matches no event,
  and the rule simply does not apply. Use `new QualifiedName(Event.class)`, never
  `getName()`, and the constant of the tag. The test that must exist: the rule
  refuses.
- **An event without the tag.** If you select by a field that is not tagged in the
  event, nothing is found. Tag the field that identifies the aggregate from the first
  event on, also if no decision selects by it yet. Adding a tag to an existing event does not reach events
  that are stored already.
- **`@EntityCreator` without parameters** looks like a state that starts empty. It
  is not: without events the command fails with `EntityNotFoundException`.
- **The slower of two commands** gets `AppendEventsTransactionRejectedException`,
  which says nothing to a person. Send commands through one class that decides
  again a few times (`Commands` in `code.md`); then the rule answers.
- **The first `@EventHandler`** makes the start fail without a `TokenStore` bean.
- **The update check** sends data such as the name of the operating system
  account to AxonIQ. Tests do not show it. Decide it once per project.
- **A second `@SpringBootTest`** can fail with
  `DuplicateQueryHandlerSubscriptionException`, because Spring pauses the first
  context. See `spring.properties` in `code.md`.
- **A policy that fails** is tried again after about five seconds, and the later
  events wait. That keeps the order, and it means that an event which can never be
  handled holds up all others. So the receiver must accept a repetition.

## Tests

| What | How |
|---|---|
| GWT scenarios of a command | `AxonTestFixture` with only this slice registered, without Spring |
| another instance does not get in the way | the same fixture, which respects tags and types |
| two commands at the same moment | the real application with an interceptor that holds both before the write |
| a boundary over several instances: the other one changes between decision and write | the same interceptor, holding one command |
| the tag of an event | read the event back by its tag in the running application (`code.md`). The fixture of the slice that writes the event passes without the tag |
| read model, query | plain Java: call the method for the event, then the one for the query; the fixture does not check queries |
| policy | plain Java with a mocked `Commands` |

Break the criteria on purpose by leaving out one event type at a time, and see a test
fail. There is no separate condition for the write that you could forget: Axon derives
it from the criteria.
