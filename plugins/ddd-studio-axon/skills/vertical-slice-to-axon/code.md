# Code patterns for Axon Framework 5

The classes here compile and their tests pass with **Axon Framework 5.4.3**
(open source modules only), Spring Boot 4.1 and Java 21. The policy was only
compiled, and the configuration at the end not run in this form. Class names and
packages changed a lot between Axon 4 and 5, so copy the imports from here
and not from memory or from older examples.

The example: a person takes a seat in a workshop. Only active members may, and
only while a seat is left.

- [Events](#events)
- [The decision needs only "does it exist"](#the-decision-needs-only-does-it-exist)
- [The decision needs events of two instances](#the-decision-needs-events-of-two-instances)
- [Test of a command slice](#test-of-a-command-slice)
- [Read model](#read-model)
- [Policy](#policy)
- [Send a command and decide again](#send-a-command-and-decide-again)
- [Two commands at the same moment](#two-commands-at-the-same-moment)
- [The event is stored under its tag](#the-event-is-stored-under-its-tag)
- [First slice in an empty project](#first-slice-in-an-empty-project)
- [Once per application](#once-per-application)

## Events

A tag is how an event is found again. Tag every field that some decision selects
by. The constant keeps the name of the tag the same everywhere.

```java
import org.axonframework.eventsourcing.annotation.EventTag;

public record WorkshopAnnounced(@EventTag(key = WORKSHOP_ID) String workshopId, int seats) {

    public static final String WORKSHOP_ID = "workshopId";
}

public record MembershipNoted(@EventTag(key = PERSON_ID) String personId, boolean active) {

    public static final String PERSON_ID = "personId";
}

public record SeatTaken(@EventTag(key = WorkshopAnnounced.WORKSHOP_ID) String workshopId, String personId) {
}
```

## The decision needs only "does it exist"

```java
import org.axonframework.modelling.annotation.TargetEntityId;

public record AnnounceWorkshop(@TargetEntityId String workshopId, int seats) {
}
```

```java
import org.axonframework.eventsourcing.annotation.EventCriteriaBuilder;
import org.axonframework.eventsourcing.annotation.reflection.EntityCreator;
import org.axonframework.extension.spring.stereotype.EventSourced;
import org.axonframework.messaging.commandhandling.annotation.CommandHandler;
import org.axonframework.messaging.core.QualifiedName;
import org.axonframework.messaging.eventhandling.gateway.EventAppender;
import org.axonframework.messaging.eventstreaming.EventCriteria;
import org.axonframework.messaging.eventstreaming.Tag;
import org.axonframework.modelling.annotation.InjectEntity;
import org.springframework.stereotype.Component;

import java.util.Optional;

@Component
class AnnounceWorkshopHandler {

    @CommandHandler
    void handle(AnnounceWorkshop command, @InjectEntity Optional<Announced> existing, EventAppender events) {
        if (existing.isPresent()) {
            throw new WorkshopAlreadyAnnounced();
        }
        events.append(new WorkshopAnnounced(command.workshopId(), command.seats()));
    }

    /** Exists as soon as the workshop was announced. That is all this decision needs. */
    @EventSourced(idType = String.class)
    static class Announced {

        @EntityCreator
        Announced(WorkshopAnnounced event) {
        }

        @EventCriteriaBuilder
        static EventCriteria workshop(String workshopId) {
            return EventCriteria.havingTags(Tag.of(WorkshopAnnounced.WORKSHOP_ID, workshopId))
                                .andBeingOneOfTypes(new QualifiedName(WorkshopAnnounced.class));
        }
    }
}
```

## The decision needs events of two instances

The id is a record of both, and the criteria select the events of either.

```java
import org.axonframework.modelling.annotation.TargetEntityId;

public record TakeSeat(String workshopId, String personId) {

    /** The decision depends on the workshop and on the person. */
    @TargetEntityId
    Target target() {
        return new Target(workshopId, personId);
    }

    record Target(String workshopId, String personId) {
    }
}
```

```java
import org.axonframework.eventsourcing.annotation.EventCriteriaBuilder;
import org.axonframework.eventsourcing.annotation.EventSourcingHandler;
import org.axonframework.eventsourcing.annotation.reflection.ForcedEntityCreator;
import org.axonframework.extension.spring.stereotype.EventSourced;
import org.axonframework.messaging.commandhandling.annotation.CommandHandler;
import org.axonframework.messaging.core.QualifiedName;
import org.axonframework.messaging.eventhandling.gateway.EventAppender;
import org.axonframework.messaging.eventstreaming.EventCriteria;
import org.axonframework.messaging.eventstreaming.Tag;
import org.axonframework.modelling.annotation.InjectEntity;
import org.springframework.stereotype.Component;

@Component
class TakeSeatHandler {

    @CommandHandler
    void handle(TakeSeat command, @InjectEntity Decision decision, EventAppender events) {
        if (!decision.activeMember) {
            throw new NotAMember();
        }
        if (decision.seatsLeft <= 0) {
            throw new WorkshopFull();
        }
        events.append(new SeatTaken(command.workshopId(), command.personId()));
    }

    /** Assigns and never decides. Everything it reads is protected until the write. */
    @EventSourced(idType = TakeSeat.Target.class)
    static class Decision {

        private boolean activeMember;
        private int seatsLeft;

        @ForcedEntityCreator
        Decision() {
        }

        @EventSourcingHandler
        void on(MembershipNoted event) {
            activeMember = event.active();
        }

        @EventSourcingHandler
        void on(WorkshopAnnounced event) {
            seatsLeft = event.seats();
        }

        @EventSourcingHandler
        void on(SeatTaken event) {
            seatsLeft--;
        }

        @EventCriteriaBuilder
        static EventCriteria workshopAndPerson(TakeSeat.Target target) {
            return EventCriteria.either(
                    EventCriteria.havingTags(Tag.of(MembershipNoted.PERSON_ID, target.personId()))
                                 .andBeingOneOfTypes(new QualifiedName(MembershipNoted.class)),
                    EventCriteria.havingTags(Tag.of(WorkshopAnnounced.WORKSHOP_ID, target.workshopId()))
                                 .andBeingOneOfTypes(
                                         new QualifiedName(WorkshopAnnounced.class),
                                         new QualifiedName(SeatTaken.class)));
        }
    }
}
```

The same form without `either` fits one aggregate whose state starts empty, such
as an account with nothing on it.

## Test of a command slice

```java
import org.axonframework.eventsourcing.configuration.EventSourcedEntityModule;
import org.axonframework.eventsourcing.configuration.EventSourcingConfigurer;
import org.axonframework.messaging.commandhandling.configuration.CommandHandlingModule;
import org.axonframework.test.fixture.AxonTestFixture;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class TakeSeatTest {

    private AxonTestFixture fixture;

    @BeforeEach
    void setUp() {
        fixture = AxonTestFixture.with(EventSourcingConfigurer.create()
                .registerEntity(EventSourcedEntityModule.autodetected(
                        TakeSeat.Target.class, TakeSeatHandler.Decision.class))
                .registerCommandHandlingModule(CommandHandlingModule.named("take-seat")
                        .commandHandlers()
                        .autodetectedCommandHandlingComponent(configuration -> new TakeSeatHandler())));
    }

    @AfterEach
    void tearDown() {
        fixture.stop();
    }

    @Test
    @DisplayName("a-member-takes-the-last-seat")
    void takesTheLastSeat() {
        fixture.given().events(new WorkshopAnnounced("W-1", 1), new MembershipNoted("P-1", true))
               .when().command(new TakeSeat("W-1", "P-1"))
               .then().success().events(new SeatTaken("W-1", "P-1"));
    }

    @Test
    @DisplayName("full-workshop-refused")
    void refusesAFullWorkshop() {
        fixture.given().events(new WorkshopAnnounced("W-1", 1), new MembershipNoted("P-1", true),
                       new SeatTaken("W-1", "P-2"))
               .when().command(new TakeSeat("W-1", "P-1"))
               .then().exception(WorkshopFull.class).noEvents();
    }

    @Test
    @DisplayName("not from the model: a seat in another workshop does not count")
    void ignoresOtherWorkshops() {
        fixture.given().events(new WorkshopAnnounced("W-1", 1), new MembershipNoted("P-1", true),
                       new WorkshopAnnounced("W-2", 1), new SeatTaken("W-2", "P-2"))
               .when().command(new TakeSeat("W-1", "P-1"))
               .then().success().events(new SeatTaken("W-1", "P-1"));
    }
}
```

Without earlier events: `fixture.given().noPriorActivity()`. The exception of a
rule can be checked together with its text:
`.exception(WorkshopFull.class, "No seat is left")`.

## Read model

```java
import org.axonframework.messaging.eventhandling.annotation.EventHandler;
import org.axonframework.messaging.queryhandling.annotation.QueryHandler;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
class Participants {

    private final Map<List<String>, Participant> rows = new ConcurrentHashMap<>();

    /** An event can arrive twice, so a row is replaced, not added again. */
    @EventHandler
    void on(SeatTaken event) {
        rows.put(List.of(event.workshopId(), event.personId()),
                new Participant(event.workshopId(), event.personId()));
    }

    @QueryHandler
    List<Participant> handle(FindParticipants query) {
        return rows.values().stream().filter(row -> row.workshopId().equals(query.workshopId())).toList();
    }

    public record Participant(String workshopId, String personId) {
    }
}
```

The test calls `on(event)` and `handle(query)` directly. Over HTTP the endpoint
asks through `org.axonframework.messaging.queryhandling.gateway.QueryGateway`:
`queries.queryMany(new FindParticipants(id), Participant.class).join()`.

## Policy

```java
import com.example.platform.Commands; // the next section
import org.axonframework.messaging.eventhandling.annotation.EventHandler;
import org.springframework.stereotype.Component;

record NoteSeat(String workshopId, String personId) { // a command of the other context
}

@Component
class AnnounceSeatsElsewhere {

    private final Commands commands;

    AnnounceSeatsElsewhere(Commands commands) {
        this.commands = commands;
    }

    @EventHandler
    void on(SeatTaken event) {
        commands.send(new NoteSeat(event.workshopId(), event.personId()));
    }
}
```

The test hands an event to `on` and verifies the command on a mocked `Commands`.

## Send a command and decide again

```java
import org.axonframework.eventsourcing.eventstore.AppendEventsTransactionRejectedException;
import org.axonframework.messaging.commandhandling.gateway.CommandGateway;
import org.springframework.stereotype.Component;

/** Sends commands and waits until they are decided. */
@Component
public class Commands {

    private static final int ATTEMPTS = 3;

    private final CommandGateway gateway;

    Commands(CommandGateway gateway) {
        this.gateway = gateway;
    }

    /**
     * If another command changed what this one decided on, Axon refuses the write. The command is then decided again on
     * the new state, so it either succeeds or is refused by the rule that now applies.
     *
     * @throws CommandRefused     if a rule forbids it
     * @throws ChangedMeanwhile if others were faster every time
     */
    public void send(Object command) {
        for (int attempt = 1; attempt <= ATTEMPTS; attempt++) {
            try {
                gateway.sendAndWait(command);
                return;
            } catch (AppendEventsTransactionRejectedException someoneWasFaster) {
                // decide again
            }
        }
        throw new ChangedMeanwhile();
    }
}
```

`CommandRefused` is an own `RuntimeException` that carries the name of the
invariant; `ChangedMeanwhile` extends it.

## Two commands at the same moment

This interceptor holds a command between its decision and the write. As a Spring
bean in a test it is picked up by Axon.

```java
import org.axonframework.messaging.commandhandling.CommandMessage;
import org.axonframework.messaging.core.MessageHandlerInterceptor;
import org.axonframework.messaging.core.MessageHandlerInterceptorChain;
import org.axonframework.messaging.core.MessageStream;
import org.axonframework.messaging.core.unitofwork.ProcessingContext;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/**
 * Stops commands of one type between their decision and the write, so that a test can let something happen in between.
 * Lets everything through until a test asks for it, and again after that.
 */
public class HoldBeforeWriting implements MessageHandlerInterceptor<CommandMessage> {

    private volatile Class<?> held = Void.class;
    private volatile CountDownLatch decided = new CountDownLatch(0);
    private volatile CountDownLatch mayWrite = new CountDownLatch(0);

    /** Two commands run at the same time, and neither may write before both have decided. */
    public void untilBothHaveDecided(Class<?> commandType) {
        decided = new CountDownLatch(2);
        mayWrite = decided;
        held = commandType;
    }

    /** One command stops after its decision, see {@link #awaitDecision()} and {@link #release()}. */
    public void untilReleased(Class<?> commandType) {
        decided = new CountDownLatch(1);
        mayWrite = new CountDownLatch(1);
        held = commandType;
    }

    public void awaitDecision() {
        await(decided);
    }

    public void release() {
        mayWrite.countDown();
    }

    @Override
    public MessageStream<?> interceptOnHandle(CommandMessage command, ProcessingContext context,
                                              MessageHandlerInterceptorChain<CommandMessage> chain) {
        MessageStream<?> result = chain.proceed(command, context);
        if (command.payloadType().equals(held)) {
            decided.countDown();
            await(mayWrite);
        }
        return result;
    }

    private static void await(CountDownLatch latch) {
        try {
            if (!latch.await(5, TimeUnit.SECONDS)) {
                throw new IllegalStateException("The other command never came");
            }
        } catch (InterruptedException e) {
            throw new IllegalStateException(e);
        }
    }
}
```

```java
import com.example.HoldBeforeWriting;
import com.example.platform.Commands;
import org.axonframework.messaging.eventhandling.gateway.EventGateway;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;

import java.util.List;
import java.util.Objects;
import java.util.concurrent.CompletableFuture;
import java.util.stream.Stream;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
@Import(HoldBeforeWriting.class)
class SimultaneousSeatsTest {

    @Autowired
    Commands commands;
    @Autowired
    EventGateway events;
    @Autowired
    HoldBeforeWriting hold;

    @Test
    void givesTheLastSeatToOneOfTwo() {
        events.publish(List.of(new WorkshopAnnounced("W-1", 1),
                new MembershipNoted("P-1", true), new MembershipNoted("P-2", true))).join();
        hold.untilBothHaveDecided(TakeSeat.class);

        var one = CompletableFuture.supplyAsync(() -> failureOf(new TakeSeat("W-1", "P-1")));
        var two = CompletableFuture.supplyAsync(() -> failureOf(new TakeSeat("W-1", "P-2")));

        assertThat(Stream.of(one.join(), two.join()).filter(Objects::nonNull))
                .singleElement().isInstanceOf(WorkshopFull.class);
    }

    @Test
    void noticesAMembershipThatEndsBetweenDecisionAndWrite() {
        events.publish(List.of(new WorkshopAnnounced("W-2", 1), new MembershipNoted("P-3", true))).join();
        hold.untilReleased(TakeSeat.class);

        var seat = CompletableFuture.supplyAsync(() -> failureOf(new TakeSeat("W-2", "P-3")));
        hold.awaitDecision();
        events.publish(List.of(new MembershipNoted("P-3", false))).join();
        hold.release();

        assertThat(seat.join()).isInstanceOf(NotAMember.class);
    }

    private Throwable failureOf(Object command) {
        try {
            commands.send(command);
            return null;
        } catch (Exception e) {
            return e;
        }
    }
}
```

The second test covers a change between decision and write that is no competing command,
here the end of a membership.

## The event is stored under its tag

In the running application, for each event that a slice writes for the first time. Put it into a class with `@SpringBootTest`:

```java
import java.util.ArrayList;
import java.util.List;
import org.axonframework.eventsourcing.eventstore.EventStorageEngine;
import org.axonframework.eventsourcing.eventstore.SourcingCondition;
import org.axonframework.messaging.core.QualifiedName;
import org.axonframework.messaging.eventhandling.EventMessage;
import org.axonframework.messaging.eventstreaming.EventCriteria;
import org.axonframework.messaging.eventstreaming.Tag;
import org.springframework.beans.factory.annotation.Autowired;

    @Autowired
    EventStorageEngine store;

    private List<Object> announcedAs(String workshopId) {
        var criteria = EventCriteria.havingTags(Tag.of(WorkshopAnnounced.WORKSHOP_ID, workshopId))
                                    .andBeingOneOfTypes(new QualifiedName(WorkshopAnnounced.class));
        var found = new ArrayList<Object>();
        var stream = store.source(SourcingCondition.conditionFor(criteria));
        for (var entry = stream.next(); entry.isPresent(); entry = stream.next()) {
            EventMessage message = entry.get().message();
            if (message.payload() instanceof WorkshopAnnounced event) { // the last entry is no event
                found.add(event);
            }
        }
        return found;
    }
```

Expect the event for its own id, and nothing for another one.

## First slice in an empty project

Tried with one module per bounded context and one that starts them. Take only what the
slice needs:

| What | Where | From when on |
|---|---|---|
| parent `spring-boot-starter-parent` 4.1, versions of `axon-spring-boot-starter` and `axon-test` in `dependencyManagement` | root POM | the first slice |
| `axon-spring-boot-starter`, `spring-boot-starter-webmvc`; for tests `axon-test`, `spring-boot-starter-test` | module of the context | the first slice |
| the contexts; for tests `spring-boot-starter-webmvc-test`; the `spring-boot-maven-plugin` | module of the application | the first slice |
| package `event` of the context for events, one package per slice for everything else | module of the context | the first slice |
| `Commands` and a common type for refusals | a small module that all contexts may use | the first rule that depends on earlier events |
| `TokenStore` | application | the first `@EventHandler` |

A module for a context comes with its first slice, not before.

## Once per application

- A `TokenStore` bean, as soon as there is an `@EventHandler`. For events in memory:
  `new org.axonframework.messaging.eventhandling.processing.streaming.token.store.inmemory.InMemoryTokenStore()`.
- The system property `axoniq.update-checker.disabled=true`, set before
  `SpringApplication.run`, if no data may go to AxonIQ.
- `spring.test.context.cache.pause=never` in `src/test/resources/spring.properties`,
  as soon as there is more than one `@SpringBootTest`.
- Dependencies: `org.axonframework.extensions.spring:axon-spring-boot-starter`,
  and `org.axonframework:axon-test` for tests. Modules of the group
  `io.axoniq.framework` are commercial.
