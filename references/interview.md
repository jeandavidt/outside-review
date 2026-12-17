# Phase 0 — Maintainer interview

Goal: a `BRIEF.md` (template in `templates/BRIEF.md`) that every reviewer can judge against. The brief turns "is this good?" into "is this good *for this*?".

## Before asking anything

Spend a few minutes reading, so the interview only covers what the repository cannot tell you:

- README, any docs index, CONTRIBUTING, LICENSE
- manifests and lockfiles (pyproject.toml, package.json, Cargo.toml, go.mod, Dockerfile, compose files, CI workflows)
- `git log --oneline -30` and the contributor count (`git shortlog -sn | head`)
- existing ADRs or design notes, open issues labelled as debt if you can see them

Pre-fill the template with what you found and mark every inferred line `(inferred)`. Showing the maintainer a draft to correct is faster for them than answering a blank questionnaire, and it exposes your misreadings early.

## How to ask

- Ask in small batches (up to four questions at a time). Use the multiple-choice question tool when the answer is a choice; ask in plain text when it is open.
- Accept "I don't know" and "not decided" — record them as open, because an undecided scope is itself useful for reviewers to know.
- Never invent an answer. If you must assume something to proceed, write it under "Assumptions" so reviewers and the maintainer can see it.
- Use the maintainer's language for the conversation; the report language is a separate setting.

## What to cover

Skip whatever the pre-scan already settled.

**1. Purpose and users.** What problem does this solve? Who uses it — end users, operators, developers integrating it, contributors? Roughly how many, and how technical are they?

**2. Stage and lifespan.** Prototype, research code, internal tool, production service, or published library? How long should it live, and how many people maintain it? (A two-year research prototype and a ten-year municipal system deserve different verdicts on the same code.)

**3. Deployment and exposure.** Where does it run and who operates it? Is it local-only, on an intranet, or reachable from the internet? Which platforms must it support?

**4. Data.** What data does it hold or process? Is any of it personal, confidential, regulated, or safety-relevant? Where does the authoritative copy live?

**5. Threat model, briefly.** Who could plausibly attack or misuse it, what would they want, and what is the worst realistic outcome? Use the answers to propose an OWASP ASVS level and let the maintainer confirm it:
- L1 — baseline; fits most internal tools and research software with no sensitive data;
- L2 — the default for applications that hold personal or business-sensitive data or are internet-facing;
- L3 — high-assurance systems (critical infrastructure, health, finance).

**6. Scale and performance.** Expected data volumes, users and latency needs, now and in two years. "Not a concern" is a valid answer.

**7. Constraints.** Mandated technologies (an institution's database, hosting), a brand or design system (fonts, colours, components, a house voice for copy and docs), compatibility promises, team skills, budget, licensing obligations. Reviewers must not recommend against a hard constraint; they may note its cost.

**8. Non-goals.** What is deliberately out of scope? This is the most effective way to cut noise.

**9. Decisions and known debt.** Decisions already made and why (link ADRs if they exist). Problems the maintainer already knows about. Reviewers will not re-report known debt unless they have something new, such as evidence that it is worse than believed.

**10. Key user journeys.** Three to five tasks that matter most, each as "As <who>, I want to <do what>, starting from <where>, done when <what>". For software with a UI, ask how to run it locally, with seed data and a test account if needed. For a library or CLI, the journeys are the developer's or operator's tasks (install, configure, first call, upgrade).

**11. Testing.** How the tests are run locally and in CI, which parts the maintainer trusts least, and known flaky or slow tests. (Skip if the pre-scan shows it clearly.)

**12. Documentation audiences.** Who reads the docs — end users, operators, developers or contributors — and where do the docs live?

**13. Worries and exclusions.** Anything the maintainer particularly wants scrutinized, and anything to skip (vendored code, generated files, data folders, a module being rewritten).

**14. Scientific context** — only if the project is research or scientific software (models, simulators, data-processing pipelines, analysis toolkits). If the pre-scan suggests it is, propose `profile: scientific` and ask:
- the field and sub-field, and who the scientific users are;
- the methods, models and equations implemented, and the key references each one comes from (ask for DOIs or full citations — do not fill these in from memory);
- prior work the project deliberately builds on, extends, or departs from, and reference implementations it should agree with;
- domain conventions: nomenclature or notation standards, units and bases, vocabularies or ontologies, data and reporting standards;
- the claims the software is meant to support (exploration, teaching, publication, design or operational decisions), since that sets how much verification and validation is needed;
- the verification and validation evidence that exists (benchmarks, analytical cases, comparisons with data) and the stated validity domain;
- reproducibility and citation expectations (published results to regenerate, archived releases, DOI).

**15. Review settings.**
- profile: `general` or `scientific`
- lenses to run (default: all seven; eight with the scientific profile)
- report language (default: the language of this conversation)
- tracker: a GitHub repository (`owner/name`), or "markdown" to produce issue drafts for another tracker
- whether reviewers may run code: tests, the build, the app, a tutorial's commands (default: yes, locally, nothing that touches external services or production data)
- time budget for running the test suite and mutation testing (default 20 minutes), and any tests known to be flaky or slow
- confidence threshold for the report (default 70)
- for large repositories: which components are in scope

## Finishing

Write `.review/BRIEF.md`, show it, and ask the maintainer to confirm or correct it. Do not start phase 1 until they confirm, because every later judgment depends on this file. If they are unavailable, proceed with the draft and state at the top of the report that the brief was not confirmed.
