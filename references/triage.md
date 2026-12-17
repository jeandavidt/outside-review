# Phase 6 — Triage ingestion

The maintainer has answered REPORT.md. Turn those answers into decisions you can act on.

## 1. Parse

```
python <skill>/scripts/ingest_report.py .review/runs/<date>/REPORT.md
```

The script reads the ticked decision box and the note under every finding, and the answer under every question, then writes them into `findings.json` (next to the report). It prints:
- findings with no box ticked,
- findings with more than one box ticked,
- unanswered questions.

Ask the maintainer about these in one batch. Do not assume a default decision: an unticked finding is not a rejection.

## 2. Read every note and answer

Checkboxes say *what*; notes say *why*, and the why often changes other things. For each note and answer, decide whether it:

- **changes the brief** — e.g. "this is only ever deployed on one lab machine", "we will add a second site next year". Update BRIEF.md (with the maintainer's confirmation), then look for other findings whose relevance or severity changes, and propose adjustments.
- **changes a decision's meaning** — "accept, but only the CHECK constraint, not the table split" narrows the scope of the issue; record that in `maintainer_note` and write the acceptance criteria to match.
- **answers a reviewer question** in a way that reveals a flaw or removes one — propose adding or dropping a finding, and let the maintainer decide.
- **is a `discuss`** — summarize the trade-off in a few sentences now and try to resolve it in conversation. If it stays open, it is filed as a discussion issue.

## 3. Prepare accepted findings for filing

For every finding with `accept` (and `discuss` or `defer` if the maintainer wants those filed):
- write 2–5 `acceptance_criteria`: observable conditions that mean the issue is done ("Creating an order without a site_id is rejected by the database", "The quickstart runs without errors in a clean virtual environment");
- review the `regression_guard` — make it concrete enough to implement (the rule, the test, the constraint), or leave it empty if there is no sensible automated guard.

## 4. Update DECISIONS.md

Append rejected and deferred findings to `.review/DECISIONS.md` (create it from `templates/DECISIONS.md` if missing), one entry each, with the next free `D-` number: date, finding ID and title, decision, and the maintainer's reason in their words. Accepted findings do not go there — their record is the issue. These entries are what stop the next review from re-raising the same points, so a reason matters more than the verdict; if a rejection has no note, ask for a one-line reason.

## 5. Confirm before filing

Show a short summary: how many findings accepted, deferred, sent to discussion and rejected; what changed in the brief; and how many issues will be created. Then move to phase 7.
