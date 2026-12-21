## What this changes

<!-- One paragraph. The behaviour before, the behaviour after. -->

## Why

<!-- The issue, the bug, or the admin workflow this unblocks. -->

Closes #

## Checks

- [ ] `make test` passes (the whole pytest suite, not a subset)
- [ ] A new test covers the change, or an existing one was updated for it
- [ ] Money is still handled as integer cents, and no query is built by string formatting
- [ ] Every new route that writes checks the session and the role the way its neighbours do
- [ ] README or the admin notes updated if a route, a template or the schema changed
- [ ] Screenshots attached for anything that changes how a page looks

## Schema and data

<!-- New columns or tables, and what happens to an existing instance database. Write "none" if none. -->
