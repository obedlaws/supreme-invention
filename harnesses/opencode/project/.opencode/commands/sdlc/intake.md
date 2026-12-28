---
description: Run the BA intake stage and prepare scoped ticket drafts
agent: sdlc-ba
model: openai/gpt-6-luna#low
---
Run shared workflow stage `intake`. Read `workflow/README.md` and `workflow/roles/ba.md`. Inspect the original requirements and relevant project docs, ask focused questions, and persist a clarification record. Do not create tickets for unresolved scope. When scope is confirmed, reconcile/create tickets through the configured tracker and emit one handoff per ticket. Input and latest handoff: $ARGUMENTS
