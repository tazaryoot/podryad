---
name: consult-specialist
description: Open or link a separate chat for a specialist consultation, or bring its conclusions back to the project chat when the user says they discussed it (for example, "we talked to the designer" or "с дизайнером обсудили").
---

# Consult a specialist

## Open or link the consultation

1. Identify the role, topic, and project or ticket from the request and the current chat. Read the relevant project rules and gather the decision to discuss, current constraints, and useful links.
2. When the user asks for a new chat, use the host's tool for creating a separate user-visible chat. In Codex, use `list_projects` to identify the current project for `create_thread`. Put the role and topic in the title. Give the specialist a short brief with the question, context, constraints, and source links. Ask them to discuss options with the user and make agreed decisions, recommendations, and open questions explicit. Limit the brief to consultation unless the user also requests implementation. Reuse a supplied chat or a chat already created for this request when retrying.
3. Save the role, topic, ticket if any, and specialist chat link in the [consultation record](#consultation-record). In Codex, include the confirmed thread ID and host ID when available. Use `codex://threads/<threadId>` if the host returns an ID without a link. If creation is still pending, preserve the pending reference and resolve it before treating the chat as ready. Return the direct link and where it was saved so the user can open the chat.

## Bring back the outcome

1. Treat a message such as “we talked to the designer” as a request to retrieve the discussion. Use a supplied link first. Otherwise, use the current chat and consultation records to match the role, topic, and ticket. If more than one match remains plausible, show their topics and ask which one the user means.
2. Read the relevant turns in the named chat. In Codex, use `read_thread` with its saved thread ID and host ID and page back if the latest turns omit a relevant decision. Identify what the user agreed to, what the specialist recommended, and what is still open. If the source does not establish agreement, record the recommendation as provisional.
3. Save the outcome and its source link in the same consultation record. Create the record if the user supplied a previously unlinked chat. Tell the user what was agreed and what still needs a decision. Use the outcome in ticket planning or implementation when the user requests that next step.

## Consultation record

Use the project's documented local consultation or handoff location when it has one. Otherwise, keep one local Markdown file per specialist chat in `<project-root>/.podryad/consultations/`. Use the host chat ID in the filename when available. Save the role, topic, optional ticket, chat link and identifiers, and a short outcome when there is one. Use the same record when a discussion is revisited. Keep local records out of commits and use shared trackers or other publication destinations only when authorized.

Use the host's equivalent chat tools when available. If the host cannot create a separate visible chat, offer the prepared brief and record the link when the user provides it. If the host cannot read the linked chat, ask for its outcome or an accessible note and save the source used. If the record cannot be written, report that and keep the direct link in the current chat.
