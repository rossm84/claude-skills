---
name: glm-lane
description: Use when dispatching well-scoped implementation work (modules, tests, mechanical refactors, migrations) to the free GLM 5.2 headless child via ~/bin/claude-glm with a PLAN.md spec/implement/review loop.
---

# Cheap Implementation Lane (GLM 5.2)

`~/bin/claude-glm` launches a headless Claude Code child against Spotify's self-hosted GLM 5.2 (Taskforce, free tokens). Roughly Sonnet 5-class coding, 262K context.

**When to dispatch:** Well-scoped implementation with checkable acceptance criteria - modules, test suites, mechanical refactors, migrations, boilerplate. Write a `PLAN.md` with objective, file-by-file changes, constraints, verify commands, and deviation protocol ("if ambiguous or blocked, write to PLAN-NOTES.md and stop; do not improvise").

**When NOT to dispatch:** Ambiguous or judgment-heavy work, vision/screenshots, outward actions (Slack, PR comments), fact assembly, link-heavy reports. Resolve ambiguity in the main session first, then dispatch.

**Three-phase loop:**
1. **Spec** (this session): explore, decide, write PLAN.md
2. **Implement** (GLM child): `claude-glm -p "Read PLAN.md. Implement it exactly as written. Follow the deviation protocol." --permission-mode acceptEdits --max-turns 100 --output-format json > glm-run.json 2> glm-run.err`
3. **Review** (this session): run verify commands independently, read diff against PLAN.md, read PLAN-NOTES.md

**Escalation:** If the same check fails twice or the diff sprawls beyond planned files, take the task back to the main session.
