# Knowledge Academy — MVC-R0

Java 21, Spring Boot 4.0.10, Spring MVC, Thymeleaf, Maven. First server-rendered vertical slice, independent of the existing static simulator. No React, WebFlux, DB, authentication or external AI.

Run from the repository root:
```sh
mvn -f mvc/pom.xml clean verify
java -jar mvc/target/knowledge-academy-mvc-0.1.0-SNAPSHOT.jar
```
Open http://localhost:8080. For a different port set PORT.

- GET / lists the 14 canonical banks (1,149 questions).
- GET /learn/{bank}/{number}?lang=ru renders a question; POST to the same route checks an answer on the server. ru/kk/en supported.
- Existing canonical JSON is packaged as private classpath data, not duplicated or publicly served. The existing simulator remains untouched and is still the full-featured local demo.
- Basic authored hint and post-answer explanation; no full EXTRA/Q/XP/history migration yet.
- Stateless public educational preview, not a secured exam or production student system. A submitted answer reveals the key. No persistent learner records.
- Fraction/decimal comparison mirrors the existing numerical tolerance; symbolic equivalence beyond this is not claimed.
- Startup validates canonical bank counts and unique IDs. Integration tests cover all banks, server checks, errors and non-public raw bank resources.

Next: MVC-R1 persistent learning history and per-profile migration, followed by full Q/EXTRA and gamification parity, then PostgreSQL and protected accounts. CI must pass before acceptance.
