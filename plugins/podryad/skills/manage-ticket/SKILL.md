---
name: manage-ticket
description: Take an existing ticket from assignment through independent acceptance, or through closure when requested. Use when the user asks Podryad to take, implement, deliver, or finish a single ticket.
---

# Manage one ticket

The current chat is PM. The default endpoint is a decision on a candidate at an exact Git commit. Include publication and closure only when the request authorizes that endpoint and the project's workflow governs the actions.

1. Resolve the ticket from the current project's tracker. Read its requirements, parent criteria, blockers, and the project rules for verification and delivery. Reuse an active assignment if the project already has one. Ask about any missing decisions that prevent work and report unresolved blockers.
2. Use the host's delegation capability to assign a separate implementer in an isolated worktree. Pass the ticket and references, the agreed scope, acceptance criteria, verification rules, authorized endpoint, and the handoff format. Ask for a candidate SHA, exact check commands and outcomes, and remaining risks. Record the selected model and effort at assignment. Identify any settings the host reports as inherited or unavailable. If separate delegation or isolation is unavailable, report that blocker and offer to review a candidate supplied by the user.
3. Review the submitted candidate independently using [review-candidate](../review-candidate/SKILL.md). Compare the report to the ticket and examine the actual commit. Return actionable findings to the same implementer. Review each revised candidate on its own SHA and repeat until acceptance, a user decision, or a concrete blocker.
4. For an acceptance-only request, report the decision, SHA, findings, check evidence, model and effort, review rounds, and any usage reported by the host. For authorized closure, follow the project's publication workflow and verify the published commit before closing the ticket. Apply the candidate review rules to a changed final SHA before publication. Record the result in the project's usual location within the authorized scope.
