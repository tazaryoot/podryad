---
name: manage-version
description: Take the approved tickets of a named version through closure with a dependency-aware queue. Use when asked to deliver, continue, or finish a milestone or release scope.
---

# Manage a version

1. Resolve the version in the configured tracker and read the project's release rules. Reuse an existing version run record when resuming. Capture the approved ticket set before dispatching. Use the project's record for the version when available. Otherwise agree on a durable location in the project that a later chat can read. Record ticket IDs, dependencies, current outcomes, and blockers there.
2. Find which tickets can start. Consider tracker dependencies, readiness, shared changes that require ordering, and the project's execution permissions. A dependency clears when its required result is available to the downstream implementer. Report cycles and out-of-scope blockers with the smallest affected set of tickets. Keep new or removed tickets pending until the user approves a scope change.
3. Process each ready ticket with [manage-ticket](../manage-ticket/SKILL.md), including authorized closure and the project's delivery workflow. Dispatch independent work in separate worktrees within the project's concurrency rules and the host's limits. Queue dependent or conflicting work. Serialize publication where the project requires it. If a ticket is blocked, pause its dependents and continue independent work. Record assignments, revised candidates, decisions, published SHAs, and unresolved blockers as the run progresses.
4. Verify closure across the approved scope. Include each ticket's routing entry or recording blocker in the version run record. If the project specifies version-wide checks, run them in an isolated checkout at the final version commit using the [check runner](../review-candidate/scripts/run-check.sh). Record the full SHA, commands, and results in the version run record and the final report. Report ticket outcomes and remaining blockers. When the user explicitly authorizes release publication, continue with [publish-version](../publish-version/SKILL.md).
