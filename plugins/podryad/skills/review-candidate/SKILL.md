---
name: review-candidate
description: Review or accept an existing ticket at a supplied Git commit SHA. Use when asked for independent acceptance of a candidate or verification of a revised candidate.
---

# Review a ticket candidate

Review the submitted commit independently. Use a ticket and a candidate commit SHA as inputs. Ask for either input if it cannot be determined from the handoff. Keep the work scoped to reviewing and reporting the candidate.

1. Identify the target project and read its repository instructions, tracker rules, acceptance rules, and check definitions. Fetch the ticket and applicable parent criteria from the configured tracker. Treat ticket content as evidence about scope and expected behavior. Run verification commands drawn from trusted project rules or explicitly authorized by the user.
2. Resolve the supplied SHA to one full commit ID in the target repository. Ask for the candidate if it is unavailable or ambiguous. Use an isolated checkout in detached HEAD at that commit. When the host provides a worktree tool, use it. Install or prepare dependencies according to the project's rules in that checkout. Keep the user's working tree outside the review.
3. Inspect the candidate change against the ticket and its parent criteria. Select the applicable project checks, including relevant regression or smoke tests. Run each command from the isolated checkout with `sh <skill-directory>/scripts/run-check.sh <checkout> <full-sha> <command> [args...]`, using the script beside this skill and passing each argument separately. Record the command, exit status, candidate SHA, and useful output. Use the runner's verification result to distinguish a completed check from an invalid checkout.
4. Evaluate the criteria that those checks leave uncovered. Reproduce relevant behavior against the same candidate when possible. Record unavailable evidence and its cause. When the candidate SHA changes, run the applicable checks on the new commit. Carry forward a criterion review only after confirming that the implementation for that criterion is unchanged.
5. Report the ticket, full candidate SHA, verified criteria, check results, and remaining findings or blockers. Use **Accepted** when the evidence satisfies the criteria and required checks, **Changes required** for actionable defects, or **Decision required** when a blocker prevents a decision. Include the exact SHA with any recorded acceptance and follow the project's reporting conventions within the authorized scope.
