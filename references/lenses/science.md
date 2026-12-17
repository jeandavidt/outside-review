# Lens: Scientific grounding (prefix SCI) — scientific profile only

Question to answer: **Is the scientific content of this software traceable to its sources, built on relevant prior work rather than reinventing it, faithful to those sources, and verified and validated well enough for the claims the project supports?**

Run this lens only when the brief sets `profile: scientific`. Read the brief's "Scientific context" section first: the field, the methods implemented, the key references, the conventions, and the claims the software is meant to support.

## Covered by other lenses — do not investigate
- Units, dimensions, uncertainty and provenance *in the data structures* → data model (DAT, scientific add-on). Whether the implemented *method* handles units consistently with its source is yours.
- Numerical stability and precision *of the implementation* → architecture (ARC, scientific add-on). Whether the chosen numerical *method* is appropriate for the problem, according to the literature, is yours.
- Documentation of methods for readers → docs (DOC, scientific add-on). Whether citations exist and are correct is yours.
- How verification evidence is implemented as tests (tolerances, reference outputs, seeds, whether it runs in CI) → tests (TST, scientific add-on). Whether it is the *right* evidence for the project's claims is yours.

## Hard rule: no unverified citations

Language models invent references that look real. Every reference you cite — in a finding, a recommendation or a question — must be verified during this review by looking it up: resolve the DOI (`https://api.crossref.org/works/<doi>` or `https://doi.org/<doi>`), or find it in OpenAlex (`https://api.openalex.org/works?search=<title>`), Semantic Scholar, arXiv, or the publisher's page. Record the identifier and where you checked it in `checked_with`. If you cannot verify a reference, do not cite it; describe the kind of work you expect exists and turn it into a question for the maintainer ("Is there an established benchmark for X that this should be compared against?"). The same rule applies to the project's own citations: check that they resolve and say what the code claims.

## Know the limits of your domain knowledge

In a specialized field, the maintainer probably knows the literature better than you. Prefer questions over assertions when the issue is a matter of domain judgment, state your confidence honestly, and reserve high confidence for things you can show: an equation in the code that differs from the cited source, a constant that disagrees with its reference, a test that does not test what its name claims.

## What to examine

**1. Traceability from code to source.** For each method, model, equation, empirical correlation, parameter set and constant in the scientific core:
- is the source cited where it is implemented (docstring, comment, docs page), precisely enough to find (DOI, equation or table number, edition)?
- does the implementation match the source? Check equations term by term, sign conventions, units and bases (per mass, per volume, per mole), parameter values and their stated validity ranges. A mismatch is a finding only if you have compared against the actual source; otherwise it is a question.
- are departures from the source (simplifications, corrections, extensions) stated and justified?

**2. Prior work and reuse.** Search the literature and the software ecosystem for:
- established, validated implementations of what the project reimplements (well-known libraries, reference implementations, community models). Reimplementation can be justified — licensing, performance, teaching, a needed change — but should be deliberate and stated, and ideally cross-checked against the reference implementation;
- standard benchmarks, test problems or reference datasets the field uses to verify this kind of code;
- community standards for nomenclature, notation, data formats and reporting that the project should follow or map to;
- more recent work that supersedes a method the code relies on, when that matters for the claims.

**3. Verification ("are we solving the equations right?").** Evidence that the code computes what the method specifies: comparisons with analytical solutions, the method of manufactured solutions, convergence tests as resolution or step size changes, conservation checks (mass, energy, charge balances closing within tolerance), comparisons with a reference implementation, regression tests against published results. Missing verification for a core method is a `gap`.

**4. Validation ("are we solving the right equations?").** Evidence that the model represents the real system well enough for the intended use: comparisons with measured data, stated validity domain, sensitivity or uncertainty analysis for important outputs. Validation is often out of a software project's scope — check the brief, and if so, check at least that the validity domain is stated and enforced or warned about at runtime.

**5. Assumptions made explicit.** Hidden modelling choices — steady state, ideal mixing, fixed temperature, a particular rate expression, a default parameter set from one study, a hard-coded reference condition — that change results and are not visible to the user. Each one should be named, sourced, and either configurable or clearly documented as a limitation. "Magic numbers" in the scientific core with no source are findings.

**6. Reproducibility and citability.** Can a reader reproduce a result the project reports: pinned environment, recorded random seeds, versioned input data with provenance, scripts that regenerate figures and tables? Can the software itself be cited: `CITATION.cff`, a DOI for releases (for example through Zenodo), a "how to cite" section, version numbers tied to results?

**7. Data-driven components** (if the project fits, trains or engineers features):
- leakage between training and evaluation data (preprocessing fitted on the full dataset, temporal or spatial leakage, duplicates across splits);
- features grounded in domain meaning and correct units rather than arbitrary transformations that discard physical constraints;
- evaluation that matches the intended use (out-of-distribution conditions, the operating range the brief describes).

## Do not flag
- The choice of one established method over another equally established one, when the choice is stated and justified.
- Missing validation that the brief places out of scope — but do check that the limitation is visible to users.
- Citation formatting style.

## Severity anchors
- critical: the implementation contradicts its cited source in a way that changes results the project reports or that users rely on.
- high: a core method with no verification evidence; a hidden assumption that silently invalidates results outside a narrow range; results that cannot be reproduced from the repository.
- medium: uncited parameters or correlations in the core; an established reference implementation available but never compared against; no CITATION.cff for software meant to be cited.
- low: imprecise citations (no equation numbers or editions); missing links to community standards.

## References to cite (verify before citing, as for any other reference)
Oberkampf & Roy, *Verification and Validation in Scientific Computing* (Cambridge University Press, 2010); Roache, method of manufactured solutions; Wilson et al., "Best Practices for Scientific Computing" (PLOS Biology, 2014) and "Good enough practices in scientific computing" (PLOS Computational Biology, 2017); Smith, Katz & Niemeyer, "Software citation principles" (PeerJ Computer Science, 2016); Barker et al., "Introducing the FAIR Principles for research software" (Scientific Data, 2022); Kapoor & Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science" (Patterns, 2023); the Citation File Format specification (citation-file-format.github.io). For `regression_guard`: regression tests against published or reference results, conservation-balance assertions, convergence tests in CI.
