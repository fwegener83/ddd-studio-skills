# Code patterns for OpenCQRS

The classes here compile and their tests pass with **OpenCQRS 2.0.0**,
**EventSourcingDB 1.2.0**, Spring Boot 4.1 and Java 21. The read model was only
compiled, and the configuration not run in this form. Copy the imports from
here.

The example: a person takes a seat in a workshop. Only active members may, and
only while a seat is left.

- [Events and their stored names](#events-and-their-stored-names)
- [Addresses](#addresses)
- [A command that depends on two addresses](#a-command-that-depends-on-two-addresses)
- [Test of a command slice](#test-of-a-command-slice)
- [Read model and policy](#read-model-and-policy)
- [Send a command and decide again](#send-a-command-and-decide-again)
- [Something happens between decision and write](#something-happens-between-decision-and-write)
- [Once per application](#once-per-application)

## Events and their stored names

```java
public record WorkshopAnnounced(String workshopId, int seats) {
}

public record MembershipNoted(String personId, boolean active) {
}

public record SeatTaken(String workshopId, String personId) {
}
```

```java
import com.example.platform.EventTypes;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.Map;

@Configuration
class WorkshopEventTypes {

    @Bean
    EventTypes workshopEvents() {
        return new EventTypes(Map.of(
                "com.example.workshops.workshop-announced.v1", WorkshopAnnounced.class,
                "com.example.workshops.membership-noted.v1", MembershipNoted.class,
                "com.example.workshops.seat-taken.v1", SeatTaken.class));
    }
}
```

`EventTypes` collects the names of all contexts for the framework:

```java
import com.opencqrs.framework.types.EventTypeResolver;
import com.opencqrs.framework.types.PreconfiguredAssignableClassEventTypeResolver;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The names under which a context stores its events. Without them OpenCQRS would store the names of the Java classes,
 * and renaming a class would make old events unreadable. Every context declares one bean of this type.
 *
 * @param byName the stored name of an event, for example {@code com.example.workshops.seat-taken.v1}, and its class
 */
public record EventTypes(Map<String, Class<?>> byName) {

    @Configuration
    static class OfAllContexts {

        @Bean
        EventTypeResolver eventTypeResolver(List<EventTypes> contexts) {
            Map<String, Class<?>> all = new HashMap<>();
            contexts.forEach(context -> context.byName().forEach((name, event) -> {
                if (all.put(name, event) != null) {
                    throw new IllegalStateException("Two events are stored under the name " + name);
                }
            }));
            return new PreconfiguredAssignableClassEventTypeResolver(all);
        }
    }
}
```

## Addresses

```java
import java.nio.charset.StandardCharsets;

/** Builds the addresses under which events are stored, such as {@code /workshops/people/P-1}. */
public final class Subjects {

    private Subjects() {
    }

    /**
     * @param context the Bounded Context. All contexts share one database, so its name comes first
     * @param kind    what is addressed, in the plural
     * @param id      may contain any character, for example a scanned barcode
     */
    public static String of(String context, String kind, String id) {
        return "/" + context + "/" + kind + "/" + encoded(id);
    }

    /**
     * The database accepts only letters, digits, hyphens and underscores between two slashes. Everything else, and the
     * underscore itself, becomes an underscore with two hexadecimal digits per byte. Two ids never get the same address,
     * as long as both are valid Unicode text.
     */
    private static String encoded(String id) {
        if (id.isEmpty()) {
            throw new IllegalArgumentException("An address needs an id");
        }
        StringBuilder encoded = new StringBuilder();
        for (byte b : id.getBytes(StandardCharsets.UTF_8)) {
            char c = (char) (b & 0xff);
            if (c >= 'a' && c <= 'z' || c >= 'A' && c <= 'Z' || c >= '0' && c <= '9' || c == '-') {
                encoded.append(c);
            } else {
                encoded.append("_%02x".formatted((int) c));
            }
        }
        return encoded.toString();
    }
}
```

## A command that depends on two addresses

A command that needs only its own address is the same without `OtherEvents`, and
`publish` then takes only the event.

```java
import com.opencqrs.framework.command.Command;
import com.example.platform.Subjects;

public record TakeSeat(String workshopId, String personId) implements Command {

    /** The seats taken are stored with the workshop, because whether one is left depends on them. */
    @Override
    public String getSubject() {
        return Subjects.of("workshops", "workshops", workshopId);
    }
}
```

```java
import com.opencqrs.framework.command.CommandEventPublisher;
import com.opencqrs.framework.command.CommandHandlerConfiguration;
import com.opencqrs.framework.command.CommandHandling;
import com.opencqrs.framework.command.SourcingMode;
import com.opencqrs.framework.command.StateRebuilding;
import com.example.platform.OtherEvents;
import com.example.platform.Subjects;
import org.jspecify.annotations.Nullable;
import org.springframework.beans.factory.annotation.Autowired;

import java.util.List;
import java.util.Map;

@CommandHandlerConfiguration
class TakeSeatHandler {

    @CommandHandling(sourcingMode = SourcingMode.LOCAL)
    void handle(@Nullable Workshop workshop, TakeSeat command, CommandEventPublisher<Workshop> events,
                @Autowired OtherEvents otherEvents) {
        // at another address, so OpenCQRS neither reads nor protects it
        OtherEvents.Found memberships = otherEvents.at(Subjects.of("workshops", "people", command.personId()));

        if (!isActive(memberships.events())) {
            throw new NotAMember();
        }
        if (workshop == null || workshop.seatsLeft() <= 0) {
            throw new WorkshopFull();
        }
        events.publish(new SeatTaken(command.workshopId(), command.personId()),
                Map.of(), List.of(memberships.unchanged()));
    }

    private static boolean isActive(List<Object> memberships) {
        return !memberships.isEmpty() && memberships.getLast() instanceof MembershipNoted newest && newest.active();
    }

    record Workshop(int seatsLeft) {
    }

    /** Returns the new state and never decides. Without the first parameter for the first event. */
    @StateRebuilding
    Workshop on(WorkshopAnnounced event) {
        return new Workshop(event.seats());
    }

    @StateRebuilding
    Workshop on(Workshop workshop, SeatTaken event) {
        return new Workshop(workshop.seatsLeft() - 1);
    }
}
```

`OtherEvents` reads another address and returns the condition that protects it:

```java
import com.opencqrs.esdb.client.Option;
import com.opencqrs.esdb.client.Precondition;
import com.opencqrs.framework.persistence.EventReader;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.atomic.AtomicReference;

/** For a command that depends on more than the events at its own address. OpenCQRS reads only those by itself. */
@Component
public class OtherEvents {

    private final EventReader reader;

    OtherEvents(EventReader reader) {
        this.reader = reader;
    }

    /** Reads the events at one address, oldest first. */
    public Found at(String subject) {
        return read(subject, Set.of());
    }

    /** Reads the events at all addresses below. They cannot be protected: a new address may appear at any time. */
    public List<Object> below(String subject) {
        return read(subject, Set.of(new Option.Recursive())).events();
    }

    private Found read(String subject, Set<Option> options) {
        List<Object> events = new ArrayList<>();
        AtomicReference<String> lastId = new AtomicReference<>();
        reader.consumeRaw(
                (client, consumer) -> client.read(subject, options, consumer),
                (callback, raw) -> {
                    lastId.set(raw.id());
                    callback.upcast((upcasted, event) -> upcasted.convert((metaData, object) -> events.add(object)));
                });
        return new Found(events, lastId.get() == null
                ? new Precondition.SubjectIsPristine(subject)
                : new Precondition.SubjectIsOnEventId(subject, lastId.get()));
    }

    /**
     * @param unchanged must be handed over when the new event is published. The database then refuses the write if
     *                  something was added at the address after it was read
     */
    public record Found(List<Object> events, Precondition unchanged) {
    }
}
```

## Test of a command slice

The fixtures come from Spring, so the module needs one class with
`@SpringBootApplication` in its test sources.

```java
import com.opencqrs.esdb.client.Precondition;
import com.opencqrs.framework.command.CommandHandlingTest;
import com.opencqrs.framework.command.CommandHandlingTestFixture;
import com.example.platform.OtherEvents;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

import java.util.List;

import static org.mockito.Mockito.when;

@CommandHandlingTest
class TakeSeatTest {

    @Autowired
    CommandHandlingTestFixture<TakeSeat> fixture;
    @MockitoBean
    OtherEvents otherEvents;

    @Test
    @DisplayName("a-member-takes-the-last-seat")
    void takesTheLastSeat() {
        givenAtThePerson("P-1", new MembershipNoted("P-1", true));

        fixture.given().events(new WorkshopAnnounced("W-1", 1))
               .when(new TakeSeat("W-1", "P-1"))
               .succeeds().allEvents().exactly(new SeatTaken("W-1", "P-1"));
    }

    @Test
    @DisplayName("full-workshop-refused")
    void refusesAFullWorkshop() {
        givenAtThePerson("P-1", new MembershipNoted("P-1", true));

        fixture.given().events(new WorkshopAnnounced("W-1", 1), new SeatTaken("W-1", "P-2"))
               .when(new TakeSeat("W-1", "P-1"))
               .fails().throwing(WorkshopFull.class);
    }

    @Test
    @DisplayName("unknown-workshop-refused")
    void refusesAnUnknownWorkshop() {
        givenAtThePerson("P-1", new MembershipNoted("P-1", true));

        fixture.given().nothing()
               .when(new TakeSeat("W-9", "P-1"))
               .fails().throwing(WorkshopFull.class);
    }

    private void givenAtThePerson(String personId, Object... stored) {
        String address = "/workshops/people/" + personId;
        when(otherEvents.at(address)).thenReturn(
                new OtherEvents.Found(List.of(stored), new Precondition.SubjectIsPristine(address)));
    }
}
```

The fixture applies **every** given event, whatever its address is. Hand over only
those at the address of the command, and give the others to `OtherEvents`, as above. The
condition in `Found` plays no part here, because the fixture ignores it. If the handler asks
for another address than the test expects, the mock returns null and the test ends with a
`NullPointerException`.

## Read model and policy

```java
import com.opencqrs.framework.eventhandler.EventHandling;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Component;

record Participant(String workshopId, String personId) {
}

@Component // not from a @Bean method: its handlers would be ignored without a message
class Participants {

    private final Map<String, Participant> rows = new ConcurrentHashMap<>();

    @EventHandling("participants")
    void on(SeatTaken event) {
        rows.put(event.workshopId() + " " + event.personId(),
                new Participant(event.workshopId(), event.personId()));
    }

    List<Participant> of(String workshopId) {
        return rows.values().stream().filter(row -> row.workshopId().equals(workshopId)).toList();
    }
}
```

A policy looks the same: one group, and `commands.send(…)` in the method. Queries are
ordinary methods, the framework has nothing for them. Test both as plain Java.

## Send a command and decide again

```java
import com.opencqrs.framework.client.ConcurrencyException;
import com.opencqrs.framework.command.Command;
import com.opencqrs.framework.command.CommandRouter;
import org.springframework.stereotype.Component;

/** Sends commands and waits until they are decided. */
@Component
public class Commands {

    private static final int ATTEMPTS = 3;

    private final CommandRouter router;

    Commands(CommandRouter router) {
        this.router = router;
    }

    /**
     * If another command changed what this one decided on, the database refuses the write. The command is then decided
     * again on the new state, so it either succeeds or is refused by the rule that now applies.
     *
     * @throws CommandRefused   if a rule forbids it
     * @throws ChangedMeanwhile if others were faster every time
     */
    public void send(Command command) {
        for (int attempt = 1; attempt <= ATTEMPTS; attempt++) {
            try {
                router.send(command);
                return;
            } catch (ConcurrencyException someoneWasFaster) {
                // decide again
            }
        }
        throw new ChangedMeanwhile();
    }
}
```

`CommandRefused` is an own `RuntimeException` that carries the name of the
invariant; `ChangedMeanwhile` extends it.

## Something happens between decision and write

`EventStoreInContainer` is a test configuration that starts
`thenativeweb/eventsourcingdb:1.2.0` with Testcontainers and sets
`esdb.server.uri`.

```java
import com.opencqrs.framework.persistence.EventRepository;
import com.opencqrs.framework.persistence.ImmediateEventPublisher;
import com.example.EventStoreInContainer;
import com.example.platform.Commands;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

import java.util.concurrent.atomic.AtomicBoolean;

import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.anyList;
import static org.mockito.Mockito.doAnswer;

@SpringBootTest(properties = "opencqrs.event-handling.standard.life-cycle.auto-start=false")
@Import(EventStoreInContainer.class)
class SimultaneousSeatsTest {

    @Autowired
    Commands commands;
    @Autowired
    ImmediateEventPublisher publisher;
    @MockitoSpyBean
    EventRepository eventStore;

    @Test
    void noticesAMembershipThatEndsBetweenDecisionAndWrite() {
        publisher.publish("/workshops/workshops/W-1", new WorkshopAnnounced("W-1", 1));
        publisher.publish("/workshops/people/P-1", new MembershipNoted("P-1", true));

        AtomicBoolean firstWrite = new AtomicBoolean(true);
        doAnswer(write -> {
            if (firstWrite.getAndSet(false)) {
                publisher.publish("/workshops/people/P-1", new MembershipNoted("P-1", false));
            }
            return write.callRealMethod();
        }).when(eventStore).publish(anyList(), anyList());

        assertThatThrownBy(() -> commands.send(new TakeSeat("W-1", "P-1"))).isInstanceOf(NotAMember.class);
    }
}
```

For two commands at once, replace the flag by a `CountDownLatch(2)` that both count
down and await before `callRealMethod()`. The latch holds every write, so store the
test data before you set it. Test the opposite as well: two commands with the same
second address and different subjects both succeed.

## Once per application

Progress of the policies in a database, that of the read models in memory:

```yaml
opencqrs.event-handling:
  standard:
    progress.tracking: in-memory   # without this line the tracker below is used for every group
    retry.max-interval: 30s
  groups:
    name-of-the-policy.progress.tracking: jdbc
```

```java
import com.opencqrs.framework.eventhandler.progress.JdbcProgressTracker;
import org.springframework.boot.sql.init.dependency.DependsOnDatabaseInitialization;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.transaction.PlatformTransactionManager;

import javax.sql.DataSource;

@Configuration
class PolicyProgressConfiguration {

    /**
     * Used only by the groups that application.yaml names. They start very early. Without the second annotation the table
     * is not there yet, and every policy gives up before the first event.
     */
    @Bean
    @DependsOnDatabaseInitialization
    JdbcProgressTracker progressOfPolicies(DataSource dataSource, PlatformTransactionManager transactions) {
        return new JdbcProgressTracker(dataSource, transactions);
    }
}
```

Its table, for example in `schema.sql`:

```sql
-- The table is given by the JdbcProgressTracker of OpenCQRS.
CREATE TABLE IF NOT EXISTS EVENTHANDLER_PROGRESS (
    GROUP_KEY    VARCHAR(100) NOT NULL,
    PARTITION_ID BIGINT       NOT NULL,
    EVENT_ID     VARCHAR(100) NOT NULL,
    PRIMARY KEY (GROUP_KEY, PARTITION_ID)
);
```

With H2 in a file, add `;WRITE_DELAY=0` to the address of the database.
Dependencies: `com.opencqrs:framework-spring-boot-starter`, and
`com.opencqrs:framework-test` for tests.
