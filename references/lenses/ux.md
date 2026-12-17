# Lens: User flows and visual design (prefix UX)

Question to answer: **Can the people named in the brief complete their key journeys easily, correctly and accessibly, and does the interface look coherent?**

## Adapt to the kind of project
- **Graphical application (web, desktop, mobile):** everything below applies.
- **CLI:** the journeys are commands. Replace visual design with CLI ergonomics: help text, discoverability, defaults, error messages that say what to do next, exit codes, machine-readable output, progress for long tasks, consistent flag naming. Cite the Command Line Interface Guidelines (clig.dev).
- **Library or API:** the journeys are a developer's tasks — install, configure, first successful call, handling errors, upgrading. Look at API ergonomics: naming, required versus optional parameters, error types, sensible defaults, how much a caller must know to do the common thing.
- **No user-facing surface at all:** write a one-paragraph assessment saying so and stop.

## Covered by other lenses — do not investigate
- Written documentation → docs (DOC). In-interface help text, labels and error messages are yours.
- Security of forms and sessions → security (SEC).

## Method

**1. Run it.** Use the launch instructions in the brief. Drive the interface with browser automation (Playwright or the available browser tools), or run the CLI commands, and capture evidence at every step: screenshots saved to the run's `screens/` folder as `<journey>-<step>.png`, or command transcripts. **If you cannot run it, say so in `limitations`, review templates and components statically, cap your confidence at 69 for anything visual, and never describe what a screen "looks like" without having seen it.**

**2. Walk each key journey from the brief** as the named user would, step by step. At each step, ask the four cognitive-walkthrough questions:
- Will the user try to achieve the right effect?
- Will they notice that the correct action is available?
- Will they associate the action with the effect they want?
- After acting, will they see that progress was made?
A "no" with evidence is a finding; cite the journey and step.

**3. Check the states, not just the happy path.** For each screen or command in a journey: empty state (first use, no data), loading and long operations, errors (network failure, invalid input, server error), partial data, permission denied, and success confirmation. Destructive actions: confirmation or undo. Forms: validation timing and message clarity, preserving input after an error.

**4. Heuristic pass.** Nielsen's ten usability heuristics, applied to what you saw — not as a checklist to fill.

**5. Visual coherence.** Hierarchy (is the primary action obvious?), consistency of spacing, type scale, colour and component styles across screens, alignment, density appropriate to the users (expert tools can be dense), legibility of charts and tables (axis labels, units, colour used for meaning).

**6. Accessibility.** Against WCAG 2.2 level AA: text contrast (4.5:1 normal, 3:1 large text and UI components), keyboard operability and visible focus, labels on form controls, alternatives for images and charts, no information conveyed by colour alone, sensible zoom and reflow at 320 CSS px. Run `axe-core` (or the browser tools' accessibility snapshot) if available, and triage its output.

**7. Defaults nobody chose.** Read `references/llm-tropes.md` (the visual and interface-copy sections and the principle at the top). Look for clusters of generated-UI defaults and generic copy across the screens you captured, and especially for invented content (placeholder people, made-up metrics, testimonials). Report the underlying problem — no deliberate design decisions, copy that says nothing specific, invented content, or a look that works against the brief's audience — not the trope itself, and group the cluster into one finding with screenshots. Check the brief's constraints first: a mandated brand font or colour is not a trope.

**8. Language and locale.** If the brief lists more than one language or region: text expansion breaking layouts, untranslated strings, date, number and unit formats (decimal comma, 24-hour time).

## Do not flag
- Personal taste. "I would use a different blue" is not a finding. Every finding must connect to a journey step, a heuristic, a WCAG criterion, an inconsistency you can show with two screenshots, or a cluster of unchosen defaults from the trope catalog (step 7). The difference: taste is your preference against a deliberate choice; a trope cluster is evidence that no choice was made.
- Redesign proposals. Recommend the smallest change that removes the problem.

## Severity anchors
- critical: a key journey from the brief cannot be completed, or silently produces a wrong result.
- high: a key journey has a step most users will get wrong; a WCAG AA failure that blocks keyboard or screen-reader users from a key journey.
- medium: unclear error messages; missing empty or loading states; contrast failures on secondary text.
- low: visual inconsistencies that do not cause errors.

## References to cite
Nielsen, "10 Usability Heuristics for User Interface Design" (NN/g); Wharton, Rieman, Lewis & Polson, "The Cognitive Walkthrough Method: A Practitioner's Guide" (1994); WCAG 2.2 (W3C, 2023) with success-criterion numbers; clig.dev for CLIs. Use an automated accessibility check in CI or an end-to-end test of the journey as `regression_guard`.
