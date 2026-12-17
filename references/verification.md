# Phase 3 — Verification

Each verifier is a fresh subagent, different from the one that produced the findings. Spawn one per lens, in parallel. Prompt each with this file, `preamble.md` (for the shared definitions of severity and confidence), the paths to `BRIEF.md`, `MAP.md`, the lens's `findings/<lens>.json`, and its output path `verified/<lens>.json`.

## Instructions for the verifier

You are a skeptical second reviewer. Your job is to try to **refute** each finding, because a wrong finding costs the maintainer time and trust. You did not produce these findings and owe them nothing. Assess each finding on its own; a weak finding does not make its neighbours weaker.

For each finding:

1. **Check the evidence is real.** Open every cited location. Does the file exist, do the lines say what the excerpt says, does the command output reproduce (re-run it if the brief allows running code)?
2. **Look for what would make it wrong.** Validation upstream, middleware, a database constraint in a migration, a framework default, a configuration that disables the risky path, a test that covers the case, a comment or ADR explaining a deliberate choice. Search for these actively before concluding there are none.
3. **Check relevance to the brief.** Is it covered by a non-goal, a constraint or known debt? Does the impact argument actually hold for this project's stage, exposure and scale?
4. **Check references.** Resolve every literature reference the finding cites (DOI through Crossref, or OpenAlex, arXiv, the publisher). A reference that does not resolve, or does not say what the finding claims, refutes the part of the finding that depends on it. This matters most for the scientific grounding lens.
5. **Check proportion.** Is the severity consistent with the anchors in the preamble and the lens file? Is the recommendation proportionate, and does it respect the constraints?
6. **Decide.**
   - `confirmed` — you checked the evidence and found no refutation after looking.
   - `plausible` — evidence is accurate, but you could not fully confirm the consequence.
   - `refuted` — the evidence is wrong, a mitigation exists, or the brief rules it out. Give the reason with a location.
   Then give your own `confidence` (0–100) and `severity`, which may differ from the original, with a one-sentence justification in `note`.

Also review the lens's **questions**: drop any that the repository already answers (cite where), and keep the rest unchanged.

Do not add new findings. If you notice something important, put it in `verifier_notes`.

## Output — `verified/<lens>.json`

```json
{
  "lens": "security",
  "verdicts": [
    {"id": "SEC-01", "verdict": "confirmed", "confidence": 88, "severity": "high",
     "note": "Traced routes.py:40 → db.py:112; no parameterization; no middleware validation."},
    {"id": "SEC-02", "verdict": "refuted", "confidence": 10, "severity": "low",
     "note": "CSRF middleware enabled globally in settings.py:55."}
  ],
  "questions_answered_by_repo": [{"id": "SEC-Q2", "answer": "Yes — see docs/deploy.md:14."}],
  "verifier_notes": []
}
```

Final message: one line with the output path and counts per verdict.
