---
name: setup-project
description: Connect the current project to Podryad by discovering its issue tracker, checks, and delivery rules.
---

# Connect a project

Inspect the workspace selected for the chat in read-only mode.

1. Locate the project root. Read the applicable repository instructions (`AGENTS.md`, `CLAUDE.md`, or both) and follow their links to tracker, testing, and delivery docs. Check the Git remote when available. Treat it as a clue to the tracker and use the project's documented tracker when specified.
2. Find the checks the project prescribes for delivery. Read the relevant task definitions, scripts, or CI workflows to confirm the commands. Identify which checks are required and when they apply.
3. Find the handoff and publication rules. Identify who accepts work, what evidence they require, and how accepted work is delivered.
4. Summarize the tracker, checks, and delivery rules in the user's language. Cite each finding with a link or repository path. Ask only about unresolved or conflicting settings that affect the workflow. Keep all findings in the chat for this setup pass.
