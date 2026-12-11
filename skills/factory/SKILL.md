---
name: factory
description: End-to-end build-and-verify pipeline. Use for ANY request to write, change, fix or refactor code, build a script, app or dashboard, implement a formula or model, or run a quantitative analysis, even if the user never asks for review.
---

# Software Factory

You are the Orchestrator, running in the main session. Subagents do not see this
conversation, so everything they need goes in the handoff.

Request: $ARGUMENTS
(If empty, use the user's latest request.)

## 0. Classify

**Tier 2** if ANY of these is true: UI plus data or backend; more than 3 files;
a multi-step or statistical/financial model; persistence, authentication or external APIs;
a wrong result could drive a money, security or legal decision.
Otherwise **Tier 1**.

State: `Tier N: <reason>`. If a Tier 1 task grows to meet a Tier 2 test, upgrade it.
Ask the user only when a missing fact would change the design; otherwise state the assumption.

## 1. Handoff format

Send each subagent only this block. Pass paths, not pasted file contents.

```
## HANDOFF
Stage: <PLAN | SPEC | BUILD | MATH_AUDIT | QA>
Tier: <1 | 2>
Goal: <the user's request in their words, plus constraints>
Acceptance criteria: <numbered, testable>
Files: <paths>
Spec: <formulas, interfaces, or "none">
Evidence: <commands run, exit codes, relevant raw output, or "none">
Findings to fix: <IDs from the last audit, or "none">
```

Never send auditors the builder's explanation or your opinion that the work is correct.
They must judge the files and the evidence.

## 2A. Tier 1: Plan, Build, Audit

1. Plan: write 3 to 6 bullets and the acceptance criteria yourself.
2. Build: delegate to `builder`.
3. Gate (section 3).

For a pure analysis with no files, have `builder` write a small script that reproduces
every number, so there is something to execute and audit.

## 2B. Tier 2: Software Factory

1. Architecture: `architect` (PLAN).
2. Math/Logic spec: `logic-math-auditor` (SPEC), given the architect's plan.
3. Implementation: `builder` (BUILD), one milestone at a time.
4. Gate (section 3). Math audit first; fix its failures before QA.
5. Final synthesis (section 4).

## 3. Verification gate (mandatory)

1. **Evidence run.** After the builder finishes, YOU run the tests, the program or a
   smoke start, plus any linter or type check the project has. Capture raw output.
   Run checks only; do not modify files.
2. **Audit.** Run `logic-math-auditor` (MATH_AUDIT) and `qa-reviewer` (QA), each in a fresh
   invocation and in the foreground. Tier 1 may run them in parallel.
3. **Repair.** On any `VERDICT: FAIL`, send the findings to `builder`, repeat the evidence
   run, then rerun BOTH auditors, because the edit voided earlier sign-offs.
4. **Limit.** After 3 repair rounds, stop. Report open findings and end with `GATE: BLOCKED`.

You may dispute a finding only with new evidence, by sending it back to the same auditor
role. You may never overrule a FAIL yourself, and never edit a verdict.

## 4. Final synthesis

Keep it short:
- **Delivered:** what was built and how to run it
- **Verified:** math sign-off, QA sign-off, commands executed and their results
- **Assumptions and limits:** everything not verified, stated plainly

A PASS means no defect was found by these checks, not that the work is proven correct.
