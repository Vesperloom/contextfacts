# Originality check — 2026-12-21

Rule from Arian: «ایده های قبلی رو ندزد» — do not copy existing projects.
Ten candidates were checked by web search for direct equivalents before
building. Nine had direct equivalents and were rejected. One had none found.

## Rejected (direct equivalent exists)

1. **Agent-skill security scanner** — many exist (SkillSentry, SkillWard,
   AgentWard, SkillFence, skill-vet, Pantry…). Rejected.
2. **Context/token auditor for AGENTS.md & CLAUDE.md** — tokensavings.dev
   calculator, `ctx-burn`, paid prompt-cost optimizer skills. Rejected.
3. **Git commits as a vintage newspaper** — The Daily Commit, irnews. Rejected.
4. **Git history as a constellation/galaxy poster** — github-constellation,
   T180 GitGalaxy, CommitConstellation. Rejected.
5. **Daily work receipt from GitHub activity** — Daxerly, CommitReceipt,
   GitReceipt, Git Receipts. Rejected.
6. **Meeting timezone pain-score calculator** — NomadTime, FairMeet,
   SyncHours. Rejected.
7. **Screenshot secret redactor** — DataBlur, SwiftShot, Redaktix, Snapframe.
   Rejected.
8. **Abandoned-project graveyard scanner** — project-graveyard skill,
   Cryptkeeper. Rejected.
9. **Repo/developer horoscope** — code-oracle skill (tarot/horoscope from
   code metrics), Terminal Fortune Teller, GitHub Oracle. Rejected as too
   close.
10. **Tab-bankruptcy / tab triage tool** — Tabs Outliner, ChromeTabOverflow,
    5MinRead system. Rejected.

## Chosen: ContextFacts — "Nutrition Facts" labels for MCP servers & skills

Searches run: "MCP server nutrition label tokens tools permissions card",
"context facts label MCP server", "nutrition facts label generator for MCP
servers / AI tools / APIs". Results were food-nutrition MCP servers and FDA
food-label generators — **no tool found that renders a Nutrition-Facts-style
label about an MCP server/skill itself** (serving size = 1 session, calories
= tokens, ingredients = tools, allergens = capabilities, % daily value =
share of context window, grade A–E, embeddable SVG for READMEs, side-by-side
comparison).

### What exists nearby, and how this differs
- Token calculators / `ctx-burn` measure footprint and cost. ContextFacts is
  not another calculator dashboard: it is a **standardized, shareable label
  format** — designed to be screenshotted, embedded in READMEs, and compared
  at a glance, including by non-developers.
- MCP directories list token estimates in tables. None produce a portable
  label artifact the server author can ship with their project.
- The browser demo accepts any paste (tools list, config, skill, prompt),
  which widens it beyond MCP to anyone who pays for context.

Honest caveat: "no direct equivalent found" means none surfaced in these
searches on 2026-12-21, not a guarantee none exists anywhere. If one is
found, we credit it and differentiate further or pivot.
