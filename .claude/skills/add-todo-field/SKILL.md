---
name: add-todo-field
description: Add a new field to the Todo resource end to end (record, controller, validation, tests, README, live check). Use when the user asks to add a property or attribute to to-do items, such as priority, due date or tags.
---

# Add a field to Todo

Follow these steps in order. Do not skip the tests or the review.

1. **Plan.** Decide the field's name, Java type and default value. For a fixed set of values
   (for example LOW / MEDIUM / HIGH), add an `enum` next to `Todo.java`. Say the plan in one line.
2. **Model.** Add the field to the `Todo` record.
3. **Controller.** In `TodoController.create`, apply the default when the request leaves the field out.
   Reject invalid values with `400 Bad Request` (an unknown enum value already fails JSON parsing;
   make sure that becomes a 400, not a 500).
4. **Tests.** Hand this to the `test-writer` agent: tell it the field, its default and its invalid values.
   It must cover: the field is returned, the default is applied, an invalid value gives 400.
5. **Run** `mvn -q test` until it passes.
6. **README.** Update the example request body in the endpoint table.
7. **Review.** Ask the `springboot-reviewer` agent to review the change. Fix anything it reports, then rerun the tests.
8. **Live check.** Ask the user before starting the app (`mvn -q spring-boot:run` in the background).
   Then use the `todo-api` MCP tools: `create_todo` with the new field, then `list_todos`, and confirm the field
   comes back. Stop the app afterwards.
9. **Report.** Summarise the change in 3 to 5 lines: files changed, test count, review outcome, live check result.
