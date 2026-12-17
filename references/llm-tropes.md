# Defaults nobody chose: a catalog of LLM tropes

Used by the UX lens (visual and interface copy), the docs lens (prose and formatting), and briefly by the architecture lens (code comments). Last revised: December 2026 — tropes drift as models change (once-notorious words fade and new favourites replace them), so treat every list below as examples of a pattern, not as a word filter.

## The principle

A trope is not wrong in itself. Plenty of people use Inter, em dashes, or a purple button by choice. Following Wikipedia's "Signs of AI writing" guide, treat a trope as **a sign of a problem, not the problem**. The underlying problems are:

1. **Nobody decided.** The look, structure or wording is the statistical default of a generator, not a choice made for this project's users. The giveaway is usually a *cluster* of tropes plus incoherence between screens or pages, because generated UI and text are produced locally, one piece at a time.
2. **It says nothing specific.** Copy that would fit any product ("Unlock the power of your data") carries no information; the reader learns nothing about *this* project.
3. **It invents things.** Placeholder people, made-up metrics, testimonials, features or citations that do not exist. This is the serious one: it is a correctness and honesty problem, not a style problem.
4. **It works against the audience.** Marketing gloss on an expert tool, decorative effects that cost contrast or attention, a README that reads like a landing page to researchers who wanted the install command.

A finding must name the underlying problem and show the cluster (two or more tropes, or one trope plus incoherence), with locations or screenshots. A single isolated trope is not a finding.

Always check the brief first: if a font, colour or tone is mandated by a brand, institution or design system, it is a constraint, not a trope.

## Visual tropes (UX lens)

- Purple-to-blue or violet-to-indigo gradients, especially on hero sections, headline text and primary buttons; "aurora" glows on dark backgrounds.
- Unmodified framework defaults used as a design: default accent colours (Tailwind indigo/violet-500/600), unchanged component-library styling, Inter or system-ui everywhere with no typographic hierarchy.
- The template landing page: centred hero, gradient headline, two buttons, then three equal feature cards with icons, then a testimonial strip.
- Cards everywhere: large radii on everything, soft drop shadows on floating cards, glassmorphism, coloured left borders on cards, nested cards.
- Emoji used as icons or bullet markers; decorative 3D blobs, abstract illustrations or stock-like gradients that illustrate nothing.
- Badges, pills and status chips on everything; sparkle (✨) for any "smart" feature.
- Several neon or saturated accents with no single focus colour; colour used decoratively rather than to mean something.
- Dashboards with vanity stat tiles (big numbers with green arrows) that answer no question the user has.
- Placeholder people and data left in: John Doe, Jane Smith, Sarah Johnson, Michael Chen; "Acme"; round invented metrics ("10,000+ users", "99.9% uptime") with no source.

## Interface copy tropes (UX lens)

- Generic promises: "Unlock", "Supercharge", "Elevate", "Seamless", "Effortless", "Powerful yet simple", "Your all-in-one…", "Built for the modern…".
- Headlines of the form "X, reimagined", "The future of X", "Not just X — Y".
- Buttons and empty states with cheerful filler ("Let's get started! 🚀") instead of saying what happens next.
- Error messages that apologize but do not say what went wrong or what to do.
- Invented social proof: testimonials, logos, user counts.

## Documentation tropes (docs lens)

**Formatting**
- Emoji in headings (🚀 Getting Started, ✨ Features, 📦 Installation).
- Everything as bullet lists, bold scattered through sentences, headings for every paragraph — structure standing in for explanation.
- Walls of badges at the top of a README before the reader learns what the project is.
- "Features" lists that restate the project name in eight ways; "Conclusion" or "Summary" sections that repeat what was just said.

**Prose**
- Overused vocabulary (examples, they drift): delve, tapestry, landscape, pivotal, crucial, robust, seamless, leverage, harness, streamline, foster, underscore, testament, intricate, "quietly".
- Negative parallelism: "It's not X — it's Y", "not just X but Y".
- Reflexive triads ("fast, flexible, and reliable"); em dashes used as a universal connector for punchy emphasis where a comma or full stop would do.
- Throat-clearing and hedging: "It's important to note that", "In today's fast-paced world", "Whether you're a beginner or an expert".
- Inflated significance: a utility function described as "a powerful solution that transforms how you work".

**Content (the serious part)**
- Described features, options, commands or file formats that the code does not have — check them against the code; this overlaps with the docs lens's accuracy check and is reported there with high confidence when shown.
- Example output that the code cannot produce; benchmark numbers with no script behind them.
- References and links that do not resolve.

## Code comment tropes (architecture lens)

- Comments that narrate the next line (`# Loop through the items`), docstrings that restate the function name ("This function is responsible for processing data"), section banners in short files.
- Over-defensive code produced "just in case": catch-all exception handlers that log and continue, redundant `None` checks on values that cannot be `None`, re-validation of already-validated data.
- Leftover scaffolding: `# TODO: implement` in shipped paths, example or placeholder values in configuration.

These are noise rather than errors; group them into one low-severity finding unless they hide a real problem (a swallowed exception in a critical path is an architecture finding in its own right).

## Recommendations

- Do not swap one trope for another ("use a teal gradient instead"). Recommend deriving the look and voice from the project's audience and purpose: a small set of design tokens (one accent colour with a meaning, a type scale, a spacing scale) and a one-paragraph voice note.
- For copy, recommend the specific version: what the product does, for whom, with a concrete example.
- For invented content, recommend removing it or replacing it with real, sourced content.
- `regression_guard` ideas: a lint rule or CI grep that bans the specific default classes or values found (some teams ban the default gradient and accent utility classes outright); a docs linter (Vale) with a project word list; a test that every documented CLI flag exists.

## Severity

- high: invented content presented as real (testimonials, metrics, features, citations) — honesty and correctness.
- medium: a cluster of visual or copy tropes that makes the product read as generic or untrustworthy to the brief's audience (for example a research tool whose README reads like a startup landing page), or that costs usability (gradient text with insufficient contrast, decoration competing with data).
- low: isolated clusters that are cosmetic.

## References
Wikipedia, "Signs of AI writing" (WikiProject AI Cleanup) — the most thorough field guide for prose, and explicit that the signs are indicators rather than rules. Adrian Krebs, "Design slop" (2026), on the convergence of Show HN projects on one generated look. For voice and microcopy: the Google developer documentation style guide; Nielsen Norman Group on error-message guidelines.
