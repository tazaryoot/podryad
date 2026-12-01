---
name: publish-version
description: Publish the release of a named version after explicit authorization. Use when the user asks to publish or release a specific version and the project defines a release procedure.
---

# Publish a version

1. Require an explicit request to publish the named version itself. Identify the release procedure, target branch or commit, artifacts, destinations, and any project-specific approval requirements from the project rules. Ask only about unresolved decisions that block publication.
2. Read the version run record and the tracker. Verify the closure of the agreed tickets and the outcome of any required version-wide checks on the intended release commit. Stop publication if a required outcome is missing or a hold applies. Report the exact blocker and what remains ready.
3. Check the existing release state before performing each publishing action. Reuse a matching tag or artifact when resuming. Surface an existing release that points to a different commit for a user decision. Perform the approved release procedure in the project's order and verify the resulting remote state.
4. Record and report the version, full released SHA, published artifacts or release links, version-wide checks, and remaining blockers. Update the agreed project record.
