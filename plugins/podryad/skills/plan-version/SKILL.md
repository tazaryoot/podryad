---
name: plan-version
description: Propose the scope of a named version and record its approved tickets in the project's tracker. Use when the user wants to plan a version, create a milestone plan, or revise a version scope.
---

# Plan a version

1. Identify the project, requested version, and its tracker mechanism. Use the project's existing version record when present. Typical membership mechanisms are a GitHub milestone or Jira's Fix versions field. Resolve an ambiguous version name against the configured project.
2. Review the current version membership and proposed tickets. Identify dependencies, blockers, open product decisions, and existing version-level acceptance checks. For unresolved ticket details, follow [plan-work](../plan-work/SKILL.md).
3. Propose the version goal, exact ticket list, and blocking relationships. Indicate which work can proceed independently and which outcomes need a user decision. Ask for approval of the proposed scope.
4. Record approved membership changes in the project's tracker. For an active version run, update its recorded scope with the user's approval and re-evaluate affected dependencies. Present the saved version and ticket list. An implementation or release request controls the next execution step.
