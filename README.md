# Podryad

Podryad uses your project's issue tracker, checks, and delivery rules to review a specific commit, take a ticket through acceptance, or coordinate the agreed tickets for a version.

## Codex

Run these commands from the Podryad repository root.

```bash
codex plugin marketplace add "$PWD"
codex plugin add podryad@podryad-local
```

Open a local chat in the project you want to use. Select **Podryad** from the `@` menu and ask it to `Connect this project`, `Take ticket #42 through acceptance`, or `Review ticket #42 at <commit SHA>`. If the plugin is missing from the menu, restart the app.

## Claude Code

Run these commands from the Podryad repository root.

```bash
claude plugin marketplace add "$PWD"
claude plugin install podryad@podryad-local
```

Start Claude Code in the project you want to use. Run `/podryad:setup-project` to discover its rules, `/podryad:manage-ticket #42` to manage a ticket, or `/podryad:review-candidate #42 <commit SHA>` to review a candidate.

## Work on tickets

Connecting a project is optional. Use `Connect this project` in Codex or `/podryad:setup-project` in Claude Code to see which issue tracker, checks, and delivery rules Podryad finds. If your project already documents these rules, you can ask Podryad to take a ticket right away. It reads the project rules as part of the ticket workflow.

When you ask Podryad to take a ticket, it sends the implementation to a separate agent. Podryad reports progress in your chat and independently checks the submitted commit against the ticket criteria and project checks.

- `Take ticket #42 through acceptance` asks Podryad to report its decision, the commit it checked, and the check results.
- `Take ticket #42 through closure` also asks Podryad to follow the project's delivery rules and close the ticket after acceptance.

For local Codex runs, Podryad uses Python 3 to read token usage from the session logs and update the project's routing entry. It tracks the chat that coordinates the work and the agent that implements it separately. If a coordination turn covers several tickets, Podryad records its usage once and links it from each ticket. It saves the final usage entry after the implementing agent finishes and records the reason if any usage data is unavailable.

## Consult a specialist

- `Open a designer chat for the settings screen` gives the designer a brief and saves the chat link. You can also give Podryad a link to a chat you already opened.
- `We talked to the designer` asks Podryad to read the saved chat and bring back the agreed decisions and open questions.

Use these requests in the project chat. Podryad saves the link and outcome in the project's local handoff location or in `.podryad/consultations/`. Automatic opening and retrieval use the client's chat tools. In clients without those tools, bring back the link and a summary from the specialist.

## Plan and deliver a version

Ask Podryad to refine an idea, plan a version, or finish the tickets in an existing version. Podryad uses the tracker configured by the project and records the approved scope, dependencies, and verification results for later chats.

- `Plan version 1.2` proposes a scope for approval.
- `Finish the tickets in version 1.2` coordinates the agreed tickets through closure and reports their verification results.
- `Publish version 1.2` uses the project's release procedure after checking readiness.

For a complex feature, Podryad points to Matt Pocock's `grill-with-docs`, `to-spec`, and `to-tickets` skills at the appropriate step. Invoke those skills explicitly to refine the feature, publish its specification, and approve its ticket breakdown.

## Recommended workflow

- Use one project chat to assign tickets, ask for progress, and see results. Ask for a separate work chat if you want to follow implementation there.
- Give the ticket ID and say whether to stop at acceptance or continue through closure.
- Group related tickets or name an agreed version. Ask for independent tickets to run in parallel and request release publication explicitly.
- Document the project tracker, required checks, and delivery rules. At acceptance, look for the checked commit, check results, and a link to the routing entry.
- Compare token usage on similar tickets at the same stage. Use the routing entries to compare model, reasoning effort, and review rounds.

## Shared package

Codex and Claude Code share the marketplace at `.claude-plugin/marketplace.json`, which points to `plugins/podryad/`. Both clients use the same `skills/` directory. Agent Plugins clients read `plugin.json`, and Claude Code reads `.claude-plugin/plugin.json` inside the package. Update `version` in both manifests when releasing a new version.

Install Matt Pocock's full skill collection as a separate plugin. [Installation instructions for Codex and Claude Code](https://github.com/mattpocock/skills#installation-30-second-setup)
