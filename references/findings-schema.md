# Findings schema

Two shapes: what each lens writes (`lens_output`), and the consolidated `findings.json` that the scripts read and write.

## lens_output — `findings/<lens>.json`

```json
{
  "lens": "security",
  "assessment": "One paragraph: overall verdict for this lens, relative to the brief.",
  "strengths": ["Specific thing done well", "..."],
  "limitations": "What you could not check and why (tools missing, app would not start, ...). Empty string if none.",
  "findings": [
    {
      "id": "SEC-01",
      "title": "Imperative, specific title (max ~80 chars)",
      "kind": "flaw",
      "severity": "high",
      "confidence": 85,
      "locations": [{"path": "src/api/routes.py", "lines": "40-58"}],
      "evidence": "What you observed: short excerpt, command output, or reproduction steps.",
      "impact": "Why it matters for THIS project, referring to the brief.",
      "recommendation": "What to do, concretely. Mention alternatives if the trade-off is real.",
      "effort": "M",
      "standard_ref": "OWASP ASVS v5.0.0-8.2.1",
      "regression_guard": "An automated check that would stop this from coming back, if one exists.",
      "checked_with": ["semgrep 1.x", "manual trace"]
    }
  ],
  "questions": [
    {
      "id": "SEC-Q1",
      "question": "Is the /admin route meant to be reachable without login in development builds only?",
      "why_it_matters": "If yes, the config switch is a risk; if no, it is a high-severity flaw.",
      "assumption_if_unanswered": "Assume it is reachable in production.",
      "locations": [{"path": "src/app.py", "lines": "12-20"}]
    }
  ],
  "cross_lens_notes": [
    {"for_lens": "data-model", "note": "orders.status and orders.cancelled_at can disagree (see models.py:88)."}
  ]
}
```

Field rules:
- `kind`: `flaw` (something is wrong), `risk` (not wrong yet, but exposed), `gap` (something needed is missing), `excess` (complexity or tooling beyond the project's needs).
- `severity`: `critical | high | medium | low`. `confidence`: integer 0–100. `effort`: `S` (under a day) | `M` (days) | `L` (a week or more).
- `standard_ref`, `regression_guard` and `checked_with` may be empty, but are worth filling.
- `locations[].lines` may be `""` for a whole file, or a path may be a directory.

## findings.json — consolidated

```json
{
  "review": {
    "project": "name",
    "date": "2026-12-16",
    "brief": ".review/BRIEF.md",
    "threshold": 70,
    "language": "en",
    "tracker": "owner/repo",
    "brief_confirmed": true
  },
  "lenses": {
    "security": {"assessment": "...", "strengths": ["..."], "limitations": "..."}
  },
  "findings": [
    {
      "...all lens finding fields...": "",
      "lens": "security",
      "related": ["DAT-03"],
      "merged_from": [],
      "verification": {"verdict": "confirmed", "confidence": 88, "severity": "high", "note": "Traced from route to query; no upstream validation."},
      "challenges_decision": "",
      "decision": "",
      "maintainer_note": "",
      "acceptance_criteria": [],
      "issue": null
    }
  ],
  "questions": [
    {"...lens question fields...": "", "lens": "security", "answer": ""}
  ],
  "dropped": [
    {"id": "ARC-07", "title": "...", "reason": "refuted: input is validated in middleware (mw.py:30)"}
  ],
  "previously_decided": [
    {"id": "STK-02", "title": "...", "decision_ref": "D-004"}
  ],
  "unverified_notes": [
    {"from_lens": "ux", "for_lens": "docs", "note": "..."}
  ],
  "filing": {"master": null, "lens_parents": {}}
}
```

- After verification, the finding's top-level `severity` and `confidence` are replaced by the verifier's values; the original values are kept in `verification.original_severity` / `verification.original_confidence` when they differ.
- `decision`: `""` (unanswered) | `accept | reject | defer | discuss`.
- `issue`: `null`, or `{"number": 42, "id": 123456789, "url": "..."}` once filed. `filing.master` and `filing.lens_parents[<lens>]` use the same shape (lens parents are lists, to allow splitting past 100 sub-issues).
