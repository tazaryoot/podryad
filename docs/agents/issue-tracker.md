# GitHub issue tracker

Track issues and specifications in `tazaryoot/podryad`. Use the `gh` CLI.

- Read a ticket with `gh issue view <number> --json number,title,body,labels,comments`.
- Publish a specification or ticket with `gh issue create --title "..." --body-file <file>`.
- Link approved implementation tickets to their parent specification as GitHub sub-issues. Record dependencies with GitHub issue dependencies or a `Blocked by` list in the issue body when native links are unavailable.
- Apply the label for the relevant triage role from [Triage labels](triage-labels.md).

**PRs as a request surface: no.**
