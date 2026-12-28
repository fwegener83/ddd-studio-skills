---
name: vertical-slice-to-opencqrs
description: How the parts of a Vertical Slice from DDD Studio become code with OpenCQRS and EventSourcingDB - choosing the subject, protecting a decision across two subjects, read models, policies with saved progress, tests, and the mistakes that report nothing. Use together with implement-vertical-slice when a slice is built in an OpenCQRS project, or when asked how an aggregate, a dynamic consistency boundary, a policy or a GWT scenario looks in OpenCQRS.
---

# From the Vertical Slice to OpenCQRS and EventSourcingDB

This skill says **how** each part of a slice looks in OpenCQRS. The order of work
(fetch, ask, test, build, mark) is in `implement-vertical-slice` of the plugin
`ddd-studio`. If the project already has slices, their style wins over the
examples here, but not over the traps.

Two files in this folder have code with imports that compiles. Read `code.md` before you
write a slice. Read `project.md` when the project is new, or when it lacks one of these: a
test in front of the real database, saved progress of the policies, a health check for the
event handlers.

Tried with OpenCQRS 2.0.0, EventSourcingDB 1.2.0, Java 21, Spring Boot 4.1. With
OpenCQRS 2.0.0 do **not** use database 1.3.0: after an orderly restart of the
database the read models stand still for good. EventSourcingDB is proprietary and
free up to 25,000 events (December 2026, check again).

## First choose the subject

Every event is stored at one address, the *subject*, and stays there. OpenCQRS
reads the events at the subject of the command and protects exactly those until the
write. So the subject **is** the consistency boundary. This step has no counterpart
in the model, and it is the one with the most ways to be wrong. Do it before you
write a class, and write the answer down where the project keeps its addresses.

1. **Which events does the decision need?** Take the `select` gaps of a boundary, or
   the events of the aggregate. They should share one subject.
2. **Can that identity ever change?** Then it is no good as an address.
3. **Which other commands need the same events, and do they know the address?** If the
   project has a class with its addresses, start there. Otherwise look at the other slices of the context with `list_vertical_slices`. A command that
   knows only another id has to look the address up first.

Then:

- Start with the context: `/lending/copies/{barcode}`. All contexts share one
  database.
- The address follows the decision, not the aggregate. Events of a loan belong to
  the copy if "is it available?" depends on them.
- Uniqueness ("an ISBN exists once") becomes an address that contains the value.
- Bring a value into one spelling and check it **before** it becomes an address. A
  missing one is stored under `/…/null`.
- Only letters, digits, hyphens and underscores are allowed between two slashes.
  Build all addresses in one place (`Subjects` in `code.md`).
- An address cannot be changed once there are events. If existing events are at an
  address that does not fit your decision, do not move them. Read them there, as
  below.

**If the decision needs a second address**, the handler reads it itself and hands
the condition "nothing was added since" to `publish` (`OtherEvents` in `code.md`).
Without the condition every scenario of the model still passes, and the rule fails
only when two things happen at the same moment.

**Never** read a whole subtree to find out that something does *not* exist:
OpenCQRS protects the subjects it has read, not against a new one below.

## What becomes what

| In the slice | In OpenCQRS |
|---|---|
| command | a record that implements `Command`; `getSubject()` returns the address |
| event | a plain record, registered under a name of its own, such as `com.example.lending.copy-taken-in.v1` |
| aggregate with its state (gaps `evolve`) | a small record inside the slice, or beside the slices as soon as a second command needs the same one; one `@StateRebuilding` method per event returns the new state and never decides |
| consistency boundary (gaps `select`) | the subject with `SourcingMode.LOCAL`; for a second address, `OtherEvents` with its condition |
| invariant that is checked (gap `guard`) | an exception in the `@CommandHandling` method; it carries the invariant's name |
| nothing to do (gap `outcome`) | return without publishing |
| published event (gap `emit`) | `events.publish(…)` |
| read model and projection rule | `@EventHandling("group")` per event, one row per key, overwritten |
| query | an ordinary method; the framework has nothing for it |
| policy | `@EventHandling("group")` that sends a command, all events of one policy in **one** group. The model gives it no context: put it into a package `policies` beside the contexts |
| system actor on a schedule | an ordinary scheduled method that asks the query and sends one command per row |
| event handler that calls another system | `@EventHandling` in a group of its own with saved progress, otherwise every restart calls again for all past events; and a key per operation, because the call can still be made twice ("Call another system" in `code.md`) |

Declare the state parameter as `@Nullable`: there may be no events yet. Set the
sourcing mode yourself, the default reads everything below the subject.

`SubjectCondition.PRISTINE` and `EXISTS` also protect a rule, but the refusal then
comes from the framework, before your handler, and without the name of the
invariant. Prefer the rule in the handler.

## Traps

These report nothing, or only a line in the log:

- **An event type that is not registered** is stored under its class name. Renaming
  the class makes old events unreadable. One test should compare a stored event with
  its literal name and fields.
- **Handlers in a class from a `@Bean` method** are ignored. Use `@Component`.
- **The fixture is blind** to addresses and conditions. It applies every given event,
  and it accepts a write that the database would refuse. Hand over only events at the
  address of the command, and test every rule that depends on earlier events in front
  of the real database. An event without a `@StateRebuilding` method in the handler makes
  it fail, while the application ignores such an event: leave it out of the given ones.
- **Two `@StateRebuilding` methods for the same state and event**, in whatever classes, are
  both applied. Everything then counts twice.
- **A new policy without saved progress** sends all its commands again after every
  restart. A `JdbcProgressTracker` bean, on the other hand, applies to **every** group
  that names no other, and read models in memory are then empty after a restart. Name the
  tracker of the standard and of each policy (`project.md`).
- **The policies start before their table exists** and give up, if OpenCQRS starts them
  itself. `EventHandlers` in `project.md` starts them later. Without it, the tracker's
  bean needs `@DependsOnDatabaseInitialization`.
- **A group that gives up** stands still while commands go on. Only the log says so. One
  event of a type that is not registered is enough, or a short outage of the database with
  the progress while an event is handled.
- **The obvious health check is always "up".** An injected `List<EventHandlingProcessor>`
  is empty, and `isRunning()` stays true after a group has given up. Take the one from
  `project.md`, with its test.
- **A policy that repeats one event forever** still runs. `WatchedProgress` in
  `project.md` notices it.
- **A limit for retries** skips the event afterwards: the read model has a hole. Keep
  the default without a limit.
- **Events and saved progress belong together.** Delete or restore both or none.
- **`ConcurrencyException`** means that somebody was faster. Send commands through one
  class that decides again a few times (`Commands` in `code.md`); then the rule answers.
- **A query as precondition** (EventQL) finds nothing if the path is wrong. The event is
  below `e.data.payload`.

Whatever a policy sends can arrive twice. The command must accept that and change
nothing the second time. If a rule refuses it, the policy repeats the event without
end, and everything behind it waits.

## Tests

| What | How |
|---|---|
| GWT scenarios of a command | `@CommandHandlingTest` with `CommandHandlingTestFixture` |
| another instance does not get in the way | in front of the real database |
| two commands at the same moment, and a change at a second address between decision and write | in front of the real database, with Testcontainers |
| read model, query | plain Java |
| policy | plain Java with a mocked `Commands` |

Leave out the condition of the second address once on purpose, and see a test fail.
