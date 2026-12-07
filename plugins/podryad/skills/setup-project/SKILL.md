---
name: setup-project
description: Connect the current project to Podryad by discovering its issue tracker, checks, and delivery rules.
---

# Connect a project

Inspect the workspace selected for the chat. A discovery pass reports what it found in the chat.

1. Locate the project root. Read the applicable repository instructions (`AGENTS.md`, `CLAUDE.md`, or both) and follow their links to tracker, testing, and delivery docs. Check the Git remote when available. Treat it as a clue to the tracker and use the project's documented tracker when specified.
2. Find the checks the project prescribes for delivery. Read the relevant task definitions, scripts, or CI workflows to confirm the commands. Identify which checks are required and when they apply.
3. Find the handoff and publication rules. Identify who accepts work, what evidence they require, how accepted work is delivered, and where the project records delegation and usage for each ticket.
4. Identify the tracker mechanism for versions, if the project uses one. Look for a project rule that governs version-wide verification and publication.
5. Summarize the tracker, checks, delivery rules, and routing log in the user's language. Explain who does the work and who checks it by describing their actions in plain language. Call the coordinating chat the project chat, including when the project uses a role abbreviation. Cite each finding with a link or repository path. If acceptance rules are missing, propose a short draft from the existing evidence and ask about unresolved choices. The user can keep the existing check commands as their project rules or approve saving a draft in the project's documentation.
