# ContextFacts — Nutrition Facts for MCP servers

**ShipDrop Day 1.** One free open-source tool, built in public.

Your MCP server eats thousands of tokens before you type a word. Every enabled
server injects its full tool schemas into your agent's context window at the
start of every session — whether you call those tools or not. ContextFacts
makes that invisible cost visible as a label anyone can read in five seconds:

```
┌──────────────────────────────────────────────┐
│ CONTEXT FACTS                                │
│ heavy-server-tools                           │
├──────────────────────────────────────────────┤
│ Serving size: 1 session                      │
│ Tokens per serving (est.): 6,495             │
│ % of 200,000 context: 3.25%                  │
│ Grade: C (heavy)                             │
├──────────────────────────────────────────────┤
│ Ingredients (24):                            │
│   mark_notification_read  357 tok            │
│   search_issues  355 tok                     │
│   delete_issue_comment  355 tok              │
│   … and 12 more                              │
├──────────────────────────────────────────────┤
│ Contains: deletes, network access, writes…   │
└──────────────────────────────────────────────┘
```

**Try it in your browser (nothing uploaded):** https://vesperloom.github.io/contextfacts/

## Quickstart (30 seconds)

```bash
pipx install contextfacts        # or: pip install contextfacts
contextfacts label tools.json    # a tools/list dump from any MCP server
contextfacts label ~/.cursor/mcp.json
contextfacts label ./my-skill/   # an agent skill folder
contextfacts compare light.json heavy.json
contextfacts label tools.json --format svg -o label.svg   # embed in your README
```

No install? Clone and run: `python3 -m contextfacts label examples/heavy-server-tools.json`

## What the label tells you

- **Tokens per serving** — estimated tokens the server/skill/prompt adds to
  every session (~4 characters per token; labelled as an estimate).
- **% of context window** — share of a 200k window (change with `--context`).
- **Grade A–E** — A under 1k tokens, B under 3k, C under 7k, D under 15k,
  E 15k+ ("context hog").
- **Ingredients** — every tool, heaviest first, so you know what to trim.
- **Contains** — capability "allergens" detected in tool names/descriptions:
  writes files, deletes, runs shell commands, network access, sends messages,
  payments, database, reads files.

Formats: `--format text|markdown|json|svg`. The SVG is made to be embedded in
an MCP server's README, so users see the serving size before they install.

## Honest limitations

- Token counts are estimates, not a real tokenizer. Expect roughly ±15%.
  The point is comparison and awareness, not billing.
- An MCP *config* alone doesn't contain tool schemas, so its label shows the
  config footprint only and says so. Feed it the server's `tools/list` output
  for the real serving size.
- "Contains" is keyword detection on names/descriptions. It can miss things
  and occasionally over-flag. It is a label, not a security audit.

## Why

People complain that their agent got slower, dumber or more expensive after
adding "just a few" MCP servers — but there's no standard, glanceable way to
see what a server costs. Food solved this with the Nutrition Facts label.
ContextFacts is that label for context.

## Contributing

Issues and PRs welcome: better token estimation, more input formats
(OpenAPI, function-calling schemas), label themes, translations.
Run the tests with `python3 -m unittest discover -s tests -v`.

MIT license. Built by [Arian Pirehadi](https://github.com/Vesperloom) as
ShipDrop Day 1 — one free open-source tool, built in public, with a vote for
the next build.
