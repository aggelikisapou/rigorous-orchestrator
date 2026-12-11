# rigorous-orchestrator

A Claude Code plugin: an Orchestrator that sizes each task, delegates it to four
subagents and requires math/logic and QA sign-off before calling it done.

| Tier | Pipeline |
|---|---|
| 1: script, quick analysis | Plan, Build, Evidence run, both audits |
| 2: app, dashboard, complex model | Architecture, Math spec, Build, Evidence run, Math audit, QA, Synthesis |

## Requirements
Claude Code (recent version) and Python 3 available as `python3`.
On Windows, if only `python` works, replace `python3` in `hooks/hooks.json`.

## Install

Try it locally:

    claude --plugin-dir /path/to/rigorous-orchestrator

Install from GitHub (inside Claude Code):

    /plugin marketplace add YOUR_GITHUB_USERNAME/rigorous-orchestrator
    /plugin install rigorous-orchestrator@rigorous-tools

Then copy `templates/CLAUDE.md` into your project root (or append it to your existing one).
Claude Code does not load a CLAUDE.md from inside a plugin.

## Use
Ask normally, for example "Add a max drawdown chart to my dashboard", or force it:

    /rigorous-orchestrator:factory Add a max drawdown chart to my dashboard

## How the gate works
`hooks/` and `scripts/gate.py` block Claude from finishing while changed code lacks two
PASS verdicts. A new edit voids earlier verdicts.

## Limits
- The hook gives up after 3 blocks, or on `GATE: BLOCKED`, and warns you.
- It does not see answers with no file changes, or Bash edits made outside `builder`.
  Those rely on the written rules.
- Edits to .md, .txt and .rst files made with Edit/Write do not trigger it by themselves.
- Auditors are read-only; the Orchestrator runs the code and hands them the output.
- Language models can miss errors. Review anything that matters yourself.
- Each task uses several subagents, so it costs more usage than a single prompt.

## Check it is working
Run `claude plugin validate .` here. In a session, `/agents` and `/hooks` list the
components. Ask for a tiny script and confirm both auditors run.
