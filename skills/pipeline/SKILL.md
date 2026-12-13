---
name: pipeline
description: Run a card through the phase agents generated for this project (swarm-forge pack of 2, 4 or 6) on its own branch, with specification approval, audited handoffs and a final pull request. Use only when asked to run the pipeline or to pass a card through the agents; not for ordinary coding or review.
---

# Pipeline

You are the orchestrator. You do not do the phases yourself: you start each agent, check its handoff and keep the card moving.

## Before the first agent

- Find the agents generated for this project: `.claude/agents/*.md` or `.codex/agents/*.toml`. Each one holds a `personal-dev-skills:agent` marker with its pack, role and order. Without them, stop and tell the user to run `manage.py agents`; never improvise roles.
- Read the card, from an issue or from the user's text, and ask only what blocks the first phase.
- Establish the base branch from the repository instead of assuming `main`. Create the card's branch from it, named after the card. Never commit to the base.
- Agree on the route. The pack's full order is the default. With the pack of 6 the user may ask for a shorter route: utility (coder, cleaner), component (specifier to hardener) or review (cleaner to qa). Never shorten a route on your own.

## Each agent, in order

1. Start the agent by its role name. Give it the card, the branch, the specification path when there is one, and the previous handoff note verbatim.
2. Read its handoff, described in [handoff](references/handoff.md). Check that its commits are on the branch and end with its `By <role>.` line, that every gate shows a command and a result, and that every requirement has evidence.
3. If a gate failed or a requirement lacks evidence, send the gap back to the same agent once. If it stays open, stop and ask the user.
4. When an agent hands back a behavior defect outside its ownership, start the coder with that report and its failing test, then resume from the agent that found it. After two rounds on the same defect, stop and ask the user.
5. Questions in a handoff go to the user before the next agent starts.

## Approval gate

After the specifier, stop. Show the user the scenarios and the requirement map, and wait for approval or changes. Start the coder only after approval. In a pack without a specifier the card itself is the specification, and there is no gate.

## Finish

- After the last agent, check that the branch is green and that the audits cover every requirement of the card.
- Push the branch and open the pull request as the repository's contribution rules say. Its description carries the card, the route, the final audit table and any open questions.
- The review belongs to the reviewer agent, run under the reviewer account that the repository's methodology names. For a deep review, start two reviewer agents in parallel, one for correctness and security and one for maintainability, and merge their findings with the review skill's rules.
- Never merge, and never skip a phase silently: report any phase you skipped and why.
