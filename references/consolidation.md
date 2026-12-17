# Phase 4 — Consolidation

You (the orchestrator) do this step yourself; it needs the whole picture. Inputs: every `findings/<lens>.json`, every `verified/<lens>.json`, `BRIEF.md`, and `.review/DECISIONS.md` if it exists. Output: `findings.json` in the consolidated shape from `findings-schema.md`.

## Steps

**1. Apply verdicts.** For each finding, copy the verifier's verdict into `verification`. Replace `severity` and `confidence` with the verifier's values, keeping the originals in `verification.original_severity` / `original_confidence` when they differ. Remove questions that the verifier showed the repository already answers.

**2. Filter.** Move to `dropped`, with a short reason:
- every `refuted` finding;
- every finding whose confidence is below the brief's threshold.
The dropped list appears in the report's appendix so the maintainer can see what the filter removed and pull something back.

**3. Merge root causes.** Findings from different lenses often describe one problem from several angles — a wide, loosely constrained table can show up as a data-model flaw, an architecture coupling problem and a security gap. Merge them when **one fix would resolve all of them**:
- keep the finding from the lens where the fix lives as the primary; give it the highest severity among the merged findings;
- combine locations and evidence (concisely), and list the absorbed IDs in `merged_from`;
- leave related-but-separate findings apart, linked through `related`.
Do not merge merely similar findings — two unrelated SQL injections are two fixes.

**4. Apply past decisions.** For each entry in DECISIONS.md, look for findings that raise the same point.
- If the finding brings nothing new, move it to `previously_decided` with the decision ID.
- If it brings new evidence or the context has changed (the brief's scope moved, the problem is worse than recorded), keep it and set `challenges_decision` to the decision ID, with the new evidence stated in `impact`.

**5. Handle cross-lens notes.** For each note in `cross_lens_notes` or `verifier_notes`: if a finding already covers it, ignore it; otherwise put it in `unverified_notes`. Do not promote notes to findings yourself — they were not reviewed or verified.

**6. Order.** Within each lens: severity (critical first), then confidence, then effort (smaller first, so quick wins surface).

**7. Fill the header.** `review` (project, date, threshold, language, tracker, whether the brief was confirmed) and `lenses` (assessment, strengths, limitations from each lens).

**8. Sanity checks before rendering.**
- Every finding has at least one location and non-empty evidence.
- IDs are unique.
- Nothing contradicts a constraint in the brief.
- If more than about 40 findings survive, the review is probably too noisy for one sitting: tell the maintainer, and offer to raise the threshold or report only critical and high now.

Then run `scripts/render_report.py findings.json` and read the result once before handing it over.
