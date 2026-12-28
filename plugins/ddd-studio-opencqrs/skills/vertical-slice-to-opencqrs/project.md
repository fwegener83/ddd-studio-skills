# Once per project

What the first slice needs and every later one copies. If the project has these
parts, use its own. Compiled and run with **OpenCQRS 2.0.0**, **EventSourcingDB
1.2.0**, Spring Boot 4.1.4 and Java 21.

- [Decide before the first slice](#decide-before-the-first-slice)
- [Where code goes](#where-code-goes)
- [Build and database](#build-and-database)
- [Configuration and progress](#configuration-and-progress)
- [Start the event handlers yourself](#start-the-event-handlers-yourself)
- [Health check](#health-check)

## Decide before the first slice

Stored events are never changed, so these are hard to correct later. Propose the
defaults to the user in one message, and write the answers where every later session reads
them, such as the "DDD Studio" section of the project's `CLAUDE.md`.

| Question | Default |
|---|---|
| Amounts of money | a whole number of the smallest unit with the currency beside it, `long amountInCents`, `String currency`. If fractions of it occur, a decimal number as text. Never a `BigDecimal` as it is: it travels as a floating-point number, `10.50` came back as `10.5` and `12345678901234567.89` as `12345678901234568`. Whole numbers are exact up to 2^53 |
| A point in time | `Instant`, stored as ISO 8601 text in UTC |
| A day in the business ("due on") | `LocalDate`, and one written-down time zone that says when a day ends |
| Who says what time it is | the command carries it, or a `Clock` bean. Never `Instant.now()` in a rule, because then a scenario cannot be tested |
| Names of events | `<reverse domain>.<context>.<event>.v1` |
| Ids | who creates them. The caller is a good choice: a repeated command then has the same id |

## Where code goes

```
com.example
├── platform                  Subjects, EventTypes, Commands, OtherEvents, EventHandlers …
├── lending                   one package per bounded context
│   ├── events                its events and their stored names
│   ├── copy                  one package per aggregate
│   │   ├── CopyState         state that several commands need, with its @StateRebuilding methods
│   │   ├── lendcopy          one package per slice
│   │   └── returncopy
│   └── overdueloans          read model with its query
└── policies                  one class per policy
```

- **Policies belong to no context** in the model: a policy listens to one context and
  sends a command to another. In a package of their own no context depends on another
  because of them, and all automatic reactions can be read in one place. They use only
  the events of one side and the commands of the other, never a state or a rule.
- **State of an aggregate** starts inside its slice. When a second command needs the same
  one, move the record and its methods to a class beside the slices (`code.md`).
  A consistency boundary stays in its slice: it belongs to one decision.

## Build and database

```groovy
dependencies {
    implementation 'com.opencqrs:framework-spring-boot-starter:2.0.0'
    implementation 'org.springframework.boot:spring-boot-starter-webmvc'
    implementation 'org.springframework.boot:spring-boot-starter-actuator'
    implementation 'org.springframework.boot:spring-boot-starter-jdbc'   // progress of the policies
    runtimeOnly 'com.h2database:h2'                                       // or the database of the project
    testImplementation 'com.opencqrs:framework-test:2.0.0'
    testImplementation 'org.springframework.boot:spring-boot-starter-test'
    testImplementation 'org.springframework.boot:spring-boot-testcontainers'
    testRuntimeOnly 'org.junit.platform:junit-platform-launcher'
}
```

For development, `compose.yaml`:

```yaml
services:
  event-store:
    image: thenativeweb/eventsourcingdb:1.2.0   # not 1.3.0, see SKILL.md
    user: root   # the volume belongs to root
    command: run --api-token secret --data-directory /events --http-enabled --https-enabled=false --with-ui
    ports: ["3000:3000"]
    volumes: ["events:/events"]
volumes:
  events:
```

For tests, a container that Spring starts and stops:

```java
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.test.context.DynamicPropertyRegistrar;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;

/** The real database for a test: {@code @Import(EventStoreInContainer.class)}. */
@TestConfiguration(proxyBeanMethods = false)
public class EventStoreInContainer {

    private static final int PORT = 3000;

    @Bean
    GenericContainer<?> eventStore() {
        return new GenericContainer<>("thenativeweb/eventsourcingdb:1.2.0")
                .withExposedPorts(PORT)
                .withCommand("run", "--api-token", "secret", "--data-directory-temporary",
                        "--http-enabled", "--https-enabled=false")
                .waitingFor(Wait.forHttp("/api/v1/ping").forPort(PORT));
    }

    @Bean
    DynamicPropertyRegistrar addressOfTheEventStore(GenericContainer<?> eventStore) {
        return properties -> {
            properties.add("esdb.server.uri",
                    () -> "http://" + eventStore.getHost() + ":" + eventStore.getMappedPort(PORT));
            properties.add("esdb.server.api-token", () -> "secret");
        };
    }
}
```

## Configuration and progress

The progress of the policies is kept in a database, that of the read models in memory:

```yaml
esdb.server:
  uri: http://localhost:3000
  api-token: secret

opencqrs.event-handling:
  standard:
    life-cycle.auto-start: false               # EventHandlers starts them
    progress.tracker-ref: progressOfReadModels
    retry.max-interval: 30s
  groups:
    name-of-the-policy.progress.tracker-ref: progressOfPolicies
```

Use `tracker-ref` in both places. `tracking: jdbc` for a group is ignored without a
message as long as the standard has a `tracker-ref`, and the policy sends all its commands
again after a restart.

```java
import com.opencqrs.framework.eventhandler.progress.InMemoryProgressTracker;
import com.opencqrs.framework.eventhandler.progress.JdbcProgressTracker;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.transaction.PlatformTransactionManager;

import javax.sql.DataSource;

@Configuration
class ProgressConfiguration {

    @Bean
    JdbcProgressTracker storedProgress(DataSource dataSource, PlatformTransactionManager transactions) {
        return new JdbcProgressTracker(dataSource, transactions);
    }

    /** For every group that must not handle an event again after a restart. */
    @Bean
    WatchedProgress progressOfPolicies(JdbcProgressTracker stored) {
        return new WatchedProgress(stored);
    }

    /** For read models in memory, which start from the first event each time. */
    @Bean
    WatchedProgress progressOfReadModels(InMemoryProgressTracker inMemory) {
        return new WatchedProgress(inMemory);
    }
}
```

The table, for example in `schema.sql`:

```sql
-- The table is given by the JdbcProgressTracker of OpenCQRS.
CREATE TABLE IF NOT EXISTS EVENTHANDLER_PROGRESS (
    GROUP_KEY    VARCHAR(100) NOT NULL,
    PARTITION_ID BIGINT       NOT NULL,
    EVENT_ID     VARCHAR(100) NOT NULL,
    PRIMARY KEY (GROUP_KEY, PARTITION_ID)
);
```

Spring runs `schema.sql` by itself only for a database in memory. For any other, also H2
in a file, set `spring.sql.init.mode: always` or use the migrations of the project;
without the table the application does not start. With H2 in a file, add `;WRITE_DELAY=0`
to its address.

`WatchedProgress` notices an event that a group does not get done, whether its handler
fails again and again or hangs:

```java
import com.opencqrs.framework.eventhandler.progress.Progress;
import com.opencqrs.framework.eventhandler.progress.ProgressTracker;

import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Supplier;

/** Remembers since when a group has been working on the same event. OpenCQRS writes that only to the log. */
public class WatchedProgress implements ProgressTracker {

    private final ProgressTracker tracker;
    private final Map<String, Instant> busySince = new ConcurrentHashMap<>();

    WatchedProgress(ProgressTracker tracker) {
        this.tracker = tracker;
    }

    @Override
    public Progress current(String group, long partition) {
        return tracker.current(group, partition);
    }

    /** Called for every attempt. */
    @Override
    public void proceed(String group, long partition, Supplier<Progress> handling) {
        String name = group + "/" + partition;
        busySince.putIfAbsent(name, Instant.now());
        tracker.proceed(group, partition, handling);
        busySince.remove(name); // not reached if the handler failed
    }

    /** The groups that have not got one event done for longer than this, and since when. */
    Map<String, Instant> stuckFor(Duration limit) {
        Instant latest = Instant.now().minus(limit);
        Map<String, Instant> stuck = new TreeMap<>(busySince);
        stuck.values().removeIf(since -> since.isAfter(latest));
        return stuck;
    }
}
```

## Start the event handlers yourself

OpenCQRS starts its processors and forgets them. Two obvious ways to ask for their
state fail without a message in 2.0.0:

- A constructor with `List<EventHandlingProcessor>` gets an **empty list**. They live
  in a Spring context of their own, `openCqrsEventHandlingProcessorContext`. (The
  development version after 2.0.0 has them in that of the application.)
- `isRunning()` stays **true** after a processor has given up. Only the `Future` that
  `start()` returns tells the end.

So one class starts them and keeps the futures. It starts them when the application is
complete, so the table for the progress exists by then.

```java
import com.opencqrs.framework.eventhandler.EventHandlingProcessor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.ApplicationContext;
import org.springframework.context.SmartLifecycle;
import org.springframework.context.support.GenericApplicationContext;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Future;
import java.util.stream.Stream;

/** Starts all event handlers and knows which groups have given up. */
@Component
public class EventHandlers implements SmartLifecycle {

    private final ApplicationContext application;
    private final boolean autoStart;
    private final Map<EventHandlingProcessor, Future<?>> started = new ConcurrentHashMap<>();
    private volatile boolean running;

    EventHandlers(ApplicationContext application, @Value("${event-handlers.auto-start:true}") boolean autoStart) {
        this.application = application;
        this.autoStart = autoStart;
    }

    @Override
    public void start() {
        running = true;
        processors().forEach(processor -> started.put(processor, processor.start()));
    }

    @Override
    public void stop() {
        started.keySet().forEach(EventHandlingProcessor::stop);
        started.clear();
        running = false;
    }

    @Override
    public boolean isRunning() {
        return running;
    }

    @Override
    public boolean isAutoStartup() {
        return autoStart;
    }

    /** All groups that were started, with their partition. */
    List<String> all() {
        return started.keySet().stream().map(EventHandlers::nameOf).sorted().toList();
    }

    /** The groups that handle no event any more until the application is restarted. */
    List<String> givenUp() {
        return started.entrySet().stream().filter(entry -> entry.getValue().isDone())
                .map(entry -> nameOf(entry.getKey())).sorted().toList();
    }

    /** OpenCQRS 2.0.0 keeps the processors in a context of its own, later versions in that of the application. */
    private Stream<EventHandlingProcessor> processors() {
        return Stream.concat(Stream.of(application),
                        application.getBeansOfType(GenericApplicationContext.class).values().stream())
                .flatMap(context -> context.getBeansOfType(EventHandlingProcessor.class).values().stream())
                .distinct();
    }

    private static String nameOf(EventHandlingProcessor processor) {
        return processor.getGroupId() + "/" + processor.getPartition();
    }
}
```

If OpenCQRS still starts them too, the application stops at its start with "already
started". Several instances of the application with leader election
need another solution: there OpenCQRS has to start them, and a group that does not run
on this instance is normal.

## Health check

```java
import org.springframework.boot.health.contributor.Health;
import org.springframework.boot.health.contributor.HealthIndicator;
import org.springframework.stereotype.Component;

import java.time.Duration;
import java.util.List;

/** Down as soon as one group has given up, or has not got one event done for minutes. */
@Component
class EventHandlersHealthIndicator implements HealthIndicator {

    /** Longer than the longest pause between two attempts. */
    private static final Duration LIMIT = Duration.ofMinutes(5);

    private final EventHandlers handlers;
    private final List<WatchedProgress> progress;

    EventHandlersHealthIndicator(EventHandlers handlers, List<WatchedProgress> progress) {
        this.handlers = handlers;
        this.progress = progress;
    }

    @Override
    public Health health() {
        Health.Builder health = Health.up().withDetail("groups", handlers.all());
        List<String> givenUp = handlers.givenUp();
        if (!givenUp.isEmpty()) {
            health.down().withDetail("givenUp", givenUp);
        }
        progress.stream().map(tracker -> tracker.stuckFor(LIMIT)).filter(stuck -> !stuck.isEmpty())
                .forEach(stuck -> stuck.forEach((group, since) -> health.down().withDetail("stuck " + group, since)));
        return health.build();
    }
}
```

The test starts the application, waits until a group is seen, and lets it give up. The
first half matters as much as the second: a check that finds no group is always "up".

```java
import com.example.EventStoreInContainer;
import com.opencqrs.esdb.client.EsdbClient;
import com.opencqrs.esdb.client.EventCandidate;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.health.contributor.Health;
import org.springframework.boot.health.contributor.Status;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.annotation.DirtiesContext;

import java.time.Duration;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.InstanceOfAssertFactories.LIST;
import static org.awaitility.Awaitility.await;

@SpringBootTest
@Import(EventStoreInContainer.class)
@DirtiesContext // its event handlers have given up afterwards
class EventHandlersHealthTest {

    @Autowired
    EventHandlersHealthIndicator indicator;
    @Autowired
    EsdbClient eventStore;

    @Test
    void goesDownWhenAGroupGivesUp() {
        Health before = indicator.health();
        assertThat(before.getStatus()).isEqualTo(Status.UP);
        assertThat(before.getDetails().get("groups")).asInstanceOf(LIST).contains("participants/0");

        // nobody knows this type, and every group gives up when it cannot read an event
        eventStore.write(List.of(new EventCandidate("https://example.com/test", "/workshops/workshops/W-1",
                "com.example.workshops.not-registered.v1", Map.of("payload", Map.of(), "metadata", Map.of()))),
                List.of());

        await().atMost(Duration.ofSeconds(10)).untilAsserted(() -> {
            Health after = indicator.health();
            assertThat(after.getStatus()).isEqualTo(Status.DOWN);
            assertThat(after.getDetails()).containsKey("givenUp");
        });
    }
}
```

```java
import com.opencqrs.framework.eventhandler.progress.InMemoryProgressTracker;
import com.opencqrs.framework.eventhandler.progress.Progress;
import org.junit.jupiter.api.Test;

import java.time.Duration;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

class WatchedProgressTest {

    WatchedProgress progress = new WatchedProgress(new InMemoryProgressTracker());

    @Test
    void noticesAnEventThatIsTriedAgainAndAgain() {
        assertThatThrownBy(() -> progress.proceed("welcomes", 0, () -> {
            throw new IllegalStateException("refused");
        })).hasMessage("refused");
        assertThat(progress.stuckFor(Duration.ZERO)).containsKey("welcomes/0");
        assertThat(progress.stuckFor(Duration.ofMinutes(5))).isEmpty();

        progress.proceed("welcomes", 0, () -> new Progress.Success("1"));
        assertThat(progress.stuckFor(Duration.ZERO)).isEmpty();
    }
}
```

`/actuator/health` shows only the status. To see which group it is, set
`management.endpoint.health.show-details`, for example to `when-authorized`.

**Do not let "down" restart the application by itself**, and keep this check out of
the liveness and readiness probes. Commands and queries still work, and a policy that is
refused by a rule is refused again after a restart. Somebody has to look:

- **Stuck:** the log names the event and the reason. Usually the command does not
  accept being sent twice.
- **Given up:** an event that nobody can read, or the database with the progress was
  away while an event was handled. Repair the cause, then restart.
