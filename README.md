# Podryad

Podryad helps you manage tickets and large features according to your project's rules. Version `0.1.0` reads the repository and reports where issues are tracked, which checks are required, and how work is reviewed and delivered.

## Codex

Run these commands from the Podryad repository root.

```bash
codex plugin marketplace add "$PWD"
codex plugin add podryad@podryad-local
```

Start a new local chat in the project you want to connect. Select **Podryad** from the `@` menu and ask it to "Connect this project." If the plugin is missing from the menu, restart the app.

## Claude Code

Run these commands from the Podryad repository root.

```bash
claude plugin marketplace add "$PWD"
claude plugin install podryad@podryad-local
```

Start Claude Code in the project you want to connect and run `/podryad:setup-project`.

## Shared package

Codex and Claude Code share the marketplace at `.claude-plugin/marketplace.json`, which points to `plugins/podryad/`. Both clients use the same `skills/` directory. Agent Plugins clients read `plugin.json`, and Claude Code reads `.claude-plugin/plugin.json` inside the package. Update `version` in both manifests when releasing a new version.

Install Matt Pocock's full skill collection as a separate plugin. [Installation instructions for Codex and Claude Code](https://github.com/mattpocock/skills#installation-30-second-setup)
