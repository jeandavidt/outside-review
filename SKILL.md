---
name: outside-review
description: Run an independent, whole-codebase "outside review" of a software project across seven lenses — stack and dependencies, architecture and code, data model, tests and verification infrastructure, security, user flows and visual design, documentation (Diátaxis) — plus, for scientific and research software, an eighth lens on prior work, method traceability, verification and validation, starting with a maintainer interview that captures scope and goals, then producing an evidence-backed report the maintainer answers, and finally filing accepted findings as a master issue with sub-issues in the issue tracker. Use this whenever someone wants an audit, health check, due-diligence review, second opinion or critique of an entire repository or project (not a single PR diff), wants fresh agents to critique a stack or architecture, or wants review findings turned into tracked issues, even if they don't say "outside review".
---

# Outside review

A structured, repeatable audit of a whole project by reviewers who did not build it. The output is not a pile of opinions: it is a short list of verified findings, each with evidence, judged against the project's own stated scope, which the maintainer accepts or rejects before anything reaches the issue tracker.

## Why the workflow is shaped this way

Four failure modes drive every design choice below. Keep them in mind when you have to improvise.

1. **Judging without scope.** A reviewer who does not know the project's purpose, users, scale and threat model falls back on generic "enterprise" norms and recommends Kubernetes for a lab script. So the review starts with a brief, and every finding has to say why it matters *for this project*. Proportionality cuts both ways: complexity beyond the scope is also a finding.
2. **Noise.** Each false positive costs the maintainer minutes of inspection, and after enough of them they stop reading. So findings need evidence, a separate agent tries to refute each one, and "no findings" is a legitimate result.
3. **Stale knowledge.** Model memory about versions, end-of-life dates and "current best practice" is out of date by construction. Anything time-sensitive is checked with tools or the web, or explicitly flagged as unchecked.
4. **Forgetting.** Without a record of what the maintainer already decided, every review re-raises the same rejected points. So decisions are logged and fed back into the next run.

## Where things live

Everything the review writes goes in `.review/` at the root of the reviewed repository:

```
.review/
├── BRIEF.md              # persistent: scope, goals, constraints (commit this)
├── DECISIONS.md          # persistent: maintainer decisions on past findings (commit this)
└── runs/<YYYY-MM-DD>/
    ├── MAP.md            # neutral repo map built in phase 1
    ├── stack-facts/      # raw tool output (dependency scanners etc.)
    ├── screens/          # screenshots from the UX lens
    ├── findings/<lens>.json        # raw lens output
    ├── verified/<lens>.json        # after verification
    ├── findings.json     # consolidated, canonical record
    └── REPORT.md         # what the maintainer reads and answers
```

`findings.json` is the single source of truth; `REPORT.md` is rendered from it and parsed back. The schema is in `references/findings-schema.md` — read it before phase 2.

In the commands below, `<skill>` is this skill's own directory (the folder containing this SKILL.md). The scripts need Python 3.9+ and nothing outside the standard library; issue filing also needs the `gh` CLI.

## Independence

The point is an *outside* view. If this session helped write the code, say so and suggest the maintainer start a fresh session for the review. Lens reviewers always run as fresh subagents that receive only the files named below — never the conversation history, earlier reports, or DECISIONS.md (decisions are applied later, at consolidation, so a reviewer can still challenge one with new evidence).

## Phases

Create a task list with these phases so the maintainer can see progress. Phases 0 and 5 need the maintainer, and phase 7 needs their explicit go-ahead; the rest can run unattended.

### Phase 0 — Interview and brief

Read `references/interview.md` and follow it. In short: skim the repo first (README, manifests, recent git log, existing ADRs) and pre-fill `templates/BRIEF.md`, then ask the maintainer only what you could not infer, a few questions at a time. Write `.review/BRIEF.md` and have the maintainer confirm it. If a brief already exists from a previous run, show it and ask what changed instead of re-interviewing.

The brief also records the review settings: the profile (`general` or `scientific` — see below), which lenses to run, the confidence threshold (default 70), the language of the report, the tracker, whether reviewers may run code, and how to launch the app.

### Phase 1 — Map

Build `MAP.md`: a neutral description of the repository, with no judgments. Include a depth-limited tree, languages and approximate size (`tokei` or `cloc` if available), entry points, modules with a one-line purpose each, how tests and the build run, CI configuration, a docs inventory (every README, docs page, docstring-heavy module, CLI help, notebook, CHANGELOG, ADR), and the directories to ignore (vendored, generated, data). Its purpose is to save every reviewer from exploring the same ground again.

Then run `python <skill>/scripts/collect_stack_facts.py <repo> --out .review/runs/<date>/stack-facts`. It detects package manifests and runs whichever dependency tools are installed. If important tools are missing, tell the maintainer which ones would improve the stack and security lenses (for example `osv-scanner`, `pip-audit`, `semgrep`, `gitleaks`) and offer to continue without them.

### Phase 2 — Lens reviews (parallel)

For each lens enabled in the brief, spawn one fresh subagent (the Agent/Task tool, general-purpose type) in the same turn so they run in parallel. Each prompt is assembled from:

1. `references/preamble.md` (shared rules — evidence, confidence, scope, output),
2. the lens file from `references/lenses/`,
3. for the scientific profile, `references/profiles/scientific.md` (the reviewer reads the shared principle and its own lens's section),
4. for the UX, docs and architecture lenses, `references/llm-tropes.md` (a catalog of generated-UI, generated-prose and generated-code defaults, framed as signs of unchosen defaults, generic content or invented content — not as a word filter),
5. the paths to `BRIEF.md`, `MAP.md`, `stack-facts/`, the schema file, and the output path `findings/<lens>.json`.

Give every path as an absolute path, since the subagent does not know where this skill is installed.

Pass paths, not pasted content, so the subagent reads current files. The lenses and their ID prefixes:

| Lens key | Lens | File | Prefix |
|---|---|---|---|
| `stack` | Stack & dependencies | `lenses/stack.md` | STK |
| `architecture` | Architecture & code | `lenses/architecture.md` | ARC |
| `data-model` | Data model | `lenses/data-model.md` | DAT |
| `science` | Scientific grounding (scientific profile only) | `lenses/science.md` | SCI |
| `tests` | Tests & verification infrastructure | `lenses/tests.md` | TST |
| `security` | Security | `lenses/security.md` | SEC |
| `ux` | User flows & visual design | `lenses/ux.md` | UX |
| `docs` | Documentation | `lenses/docs.md` | DOC |

Use the lens key as the `lens` value in JSON and in file names.

### The scientific profile

For research and scientific software — models, simulators, data-processing pipelines, analysis toolkits — set `profile: scientific` in the brief. Two things change:

- an extra lens, **scientific grounding** (SCI), checks that methods are traceable to their sources and faithful to them, that relevant prior work and reference implementations are used or deliberately departed from, that verification and validation evidence matches the project's claims, and that the software is reproducible and citable;
- every other lens gets a scientific add-on (`profiles/scientific.md`): units, bases and uncertainty in the data model; observations kept separate from interpretations; numerical correctness and the separation of models from numerics in the architecture; known-answer tests, justified tolerances and reference-output regression in the tests lens; methods, equations and parameters in the documentation. The common thread is keeping the science separable from the machinery, so the software does not quietly embed one opinionated view of the process.

The interview covers extra questions for this profile (field, methods, key references, conventions, intended claims). Language models invent citations, so the SCI lens may only cite references it has resolved during the review (DOI via Crossref, or OpenAlex, arXiv, the publisher); the verifier re-checks them.

If no subagent tool exists (for example in a plain chat), run the lenses one at a time, re-reading only the preamble, the lens file and the inputs for each, and tell the maintainer that independence is weaker this way.

Check that every lens wrote valid JSON before moving on; re-run a lens that failed rather than patching its output yourself.

### Phase 3 — Verification

Read `references/verification.md`. Spawn one verifier subagent per lens (not the agent that produced the findings), in parallel. Each verifier tries to refute each finding independently and writes `verified/<lens>.json`. Verifiers do not add findings.

### Phase 4 — Consolidation and report

Read `references/consolidation.md`. Merge findings that share a root cause, drop refuted ones and those below the threshold (keep them in the `dropped` list so the maintainer can audit the filter), apply DECISIONS.md, order by severity, and write `findings.json`. Then render the report:

```
python <skill>/scripts/render_report.py .review/runs/<date>/findings.json
```

Read the rendered REPORT.md once yourself before handing it over. Tell the maintainer how many findings and questions there are, and how to answer: tick one decision box per finding, add a note where useful, and answer the questions.

### Phase 5 — Maintainer answers (human)

Wait. The maintainer edits REPORT.md directly, or answers in chat — in that case write their answers into REPORT.md for them.

### Phase 6 — Triage ingestion

Read `references/triage.md`. Run `python <skill>/scripts/ingest_report.py .review/runs/<date>/REPORT.md` to copy the decisions back into `findings.json`. The script reports unanswered or ambiguous items; ask about those rather than guessing. Then read every maintainer note, because notes carry meaning the checkboxes cannot: a note may narrow scope (update BRIEF.md), invalidate other findings, or change a severity. Write acceptance criteria and a regression guard for each accepted finding, and append rejections and deferrals to DECISIONS.md.

### Phase 7 — Filing issues

Read `references/filing.md`. Always run `scripts/file_issues.py` as a dry run first and show the maintainer what will be created: one master issue, one parent issue per lens, and one sub-issue per accepted finding. Create the issues only after they say yes — this publishes to a shared tracker. The script records issue numbers in `findings.json`, so re-running it never duplicates issues.

### Phase 8 — Close the loop

Summarize the review in a few lines: counts by decision, the issues created, and the regression guards worth turning into automated checks (CI rules, lint rules, architecture tests, database constraints). Suggest committing `.review/BRIEF.md` and `.review/DECISIONS.md` so the next review starts from them.

## Scaling the review

For a small project (a few thousand lines), the full pipeline is still worth it, but tell lens reviewers to expect few findings. For a large monorepo, ask the maintainer in phase 0 which components are in scope, and run the code-facing lenses (architecture, data model, security) once per component, with component-specific ID prefixes (e.g. `ARC-api-03`).

The tests lens runs the suite and, within the brief's time budget, mutation testing on the most critical modules; on a large project it is usually the slowest lens, so start it first.

A maintainer can also ask for a subset ("just security and docs"); record that in the brief and skip the rest.
