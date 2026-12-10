# agent-demo

Spring Boot 3.5 to-do REST API. Java 21, Maven. Data is kept in memory.

## Project facts
- Code: `src/main/java/com/example/agentdemo/` (`Todo` record, `TodoController`)
- Tests: `src/test/java/com/example/agentdemo/` (`@WebMvcTest` + MockMvc)
- Run the app: `mvn -q spring-boot:run` (port 8080)

## Rules
- After changing Java code, run `mvn -q test`. Do not report work as done while tests fail.
- Every endpoint, and every new field, needs a `@WebMvcTest` test for the success case and the error case.
- Keep the README's endpoint table in sync with the controller.
- `pom.xml` is protected: propose dependency changes in chat instead of editing it.
- Before finishing a feature, ask the `springboot-reviewer` agent for a review and fix what it reports.
- Work on a branch; never push to `main`.
