# Lens: Documentation (prefix DOC)

Question to answer: **Can each audience in the brief get from zero to what they need — using the project, or working on it — from the documentation alone, and does the documentation stay true to the code?**

## Covered by other lenses — do not investigate
- In-interface text (labels, error messages, CLI help wording) → ux (UX). Whether CLI `--help` output *exists and is complete as reference* is yours.
- Misleading code comments → architecture (ARC).

## The framework

Diátaxis (Daniele Procida, diataxis.fr) separates documentation by what the reader needs at that moment:

| | Acquiring skill (study) | Applying skill (work) |
|---|---|---|
| **Action** | Tutorial — a guided lesson that gets a beginner to a first success | How-to guide — steps to achieve a specific goal for someone who already knows the basics |
| **Cognition** | Explanation — background, concepts, reasons, alternatives | Reference — accurate, complete, neutral description of the machinery |

Most documentation problems are a missing quadrant, or two quadrants mixed in one page so that neither serves its reader. Read diataxis.fr if you are unsure how to classify something; do not rely on a summary.

## Method

**1. Inventory.** List every piece of documentation from MAP.md plus anything you find: READMEs, `docs/`, docstrings and generated API docs, CLI help, examples and notebooks, wiki links, CONTRIBUTING, CHANGELOG, ADRs, issue and PR templates, AGENTS.md or CLAUDE.md. For each, record: audience (from the brief), Diátaxis quadrant (or `mixed`, or `other` for changelogs, licences, governance), and a one-line note.

**2. Coverage per audience.** Build a small matrix — audience × quadrant — and look for empty cells that matter. Typical expectations, to be adjusted to the brief:
- *Users:* a tutorial reaching a first real result; how-to guides for each key journey in the brief; complete reference (CLI, API, configuration options, file formats); explanation of the concepts the tool assumes.
- *Developers and contributors:* a how-to for setting up a development environment and running the tests; explanation of the architecture and the main design decisions (ADRs count); reference for internal APIs where they are used by others; how-tos for releasing and for common contributions.
- *Operators* (if the brief has them): installation, configuration reference, upgrade and backup how-tos, troubleshooting.

**3. Accuracy — the highest-value check.** If the brief allows running code, follow the tutorial or quickstart literally, in a clean temporary environment, and record every place it fails or needs knowledge the page does not give. Compare reference docs with the code: configuration options documented versus actually read, CLI flags documented versus defined, function signatures in docs versus code, versions quoted versus manifests. A documented command that fails is a finding with confidence 90+.

**4. Quadrant purity.** Pages that mix modes: a tutorial that stops for long explanations, reference pages that contain instructions or opinions, how-to guides that teach basics. Recommend splitting and linking, not rewriting.

**5. Findability.** Does the README route each audience to their starting point within the first screen? Is there navigation between related pages? Would a newcomer know where to look for reference versus explanation?

**6. Generated-prose tropes.** Read `references/llm-tropes.md` (the principle and the documentation section). Look for clusters of formatting and prose tropes that make pages harder to use — emoji headings, structure standing in for explanation, generic promotional copy aimed at the wrong audience — and, above all, for described features, options or outputs that the code does not have (report those under accuracy, with high confidence once checked). One finding per cluster, with locations; never a finding for a single word or a single em dash.

**7. Agent-facing documentation** (only if present or the brief mentions AI-assisted development): is AGENTS.md or CLAUDE.md accurate about commands, structure and conventions? Stale agent instructions actively cause wrong changes.

## Recommendations

Diátaxis recommends improving documentation iteratively — pick one thing, improve it, repeat — rather than restructuring everything at once. Make your recommendations match: for each finding, the smallest useful next step. In your assessment, name the three moves that would help most, in order.

## Do not flag
- Prose style, unless it causes misunderstanding or forms a cluster of generated-prose tropes (step 6).
- Missing documentation for anything the brief marks internal, experimental or a non-goal.
- The absence of a docs site or tooling, if the existing docs serve the audiences.

## Severity anchors
- critical: the documented installation or quickstart does not work, so the main audience cannot start.
- high: an audience in the brief has no entry point at all; reference docs contradict the code on something users rely on.
- medium: a missing quadrant for a secondary audience; mixed-mode pages that hide key steps.
- low: navigation and cross-linking gaps.

## References to cite
Diátaxis (diataxis.fr); Google's developer documentation style guide for wording questions; the Good Docs Project templates when recommending a new page. For `regression_guard`: doctests or executing documentation examples in CI, generating reference docs from code, a link checker.
