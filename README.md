# Podryad

Podryad reads your project's tracker, verification, and delivery rules. It can review a candidate at an exact SHA, take a ticket through independent acceptance, and coordinate an agreed version scope.

## Codex

Run these commands from the Podryad repository root.

```bash
codex plugin marketplace add "$PWD"
codex plugin add podryad@podryad-local
```

Start a new local chat in the project you want to use. Select **Podryad** from the `@` menu and ask it to `Connect this project`, `Take ticket #42 through acceptance`, or `Review ticket #42 at <commit SHA>`. If the plugin is missing from the menu, restart the app.

For local Codex runs, Podryad uses Python 3 to read token usage from the PM and implementer session logs and update the project's routing entry. If the logs or ticket-specific counters are unavailable, the entry records the reason.

## Claude Code

Run these commands from the Podryad repository root.

```bash
claude plugin marketplace add "$PWD"
claude plugin install podryad@podryad-local
```

Start Claude Code in the project you want to use. Run `/podryad:setup-project` to discover its rules, `/podryad:manage-ticket #42` to manage a ticket, or `/podryad:review-candidate #42 <commit SHA>` to review a candidate.

## Plan and deliver a version

Ask Podryad to refine an idea, plan a version, or finish the tickets in an existing version. Podryad uses the tracker configured by the project and records the approved scope, dependencies, and verification results for later chats.

- `Plan version 1.2` proposes a scope for approval.
- `Finish the tickets in version 1.2` coordinates the agreed tickets through closure and reports their verification results.
- `Publish version 1.2` uses the project's release procedure after checking readiness.

For a complex feature, Podryad points to Matt Pocock's `grill-with-docs`, `to-spec`, and `to-tickets` skills at the appropriate step. Invoke those skills explicitly to refine the feature, publish its specification, and approve its ticket breakdown.

## Shared package

Codex and Claude Code share the marketplace at `.claude-plugin/marketplace.json`, which points to `plugins/podryad/`. Both clients use the same `skills/` directory. Agent Plugins clients read `plugin.json`, and Claude Code reads `.claude-plugin/plugin.json` inside the package. Update `version` in both manifests when releasing a new version.

Install Matt Pocock's full skill collection as a separate plugin. [Installation instructions for Codex and Claude Code](https://github.com/mattpocock/skills#installation-30-second-setup)
