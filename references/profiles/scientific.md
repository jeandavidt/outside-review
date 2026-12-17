# Scientific profile — additions to each lens

Used when the brief sets `profile: scientific`. The orchestrator gives each lens reviewer this file's path in addition to its lens file; the reviewer reads the shared principle and **the section for its own lens** and treats it as part of its lens instructions. The scientific grounding lens (`lenses/science.md`, prefix SCI) also runs.

## Shared principle: keep the science separable from the machinery

Scientific software ages badly when one view of the process is baked into the infrastructure. Typical symptoms: a single rate law or process configuration hard-wired into data structures, so that an alternative model means a rewrite; parameters or reference conditions that live as defaults deep inside functions; derived or estimated quantities stored as if they were measurements; units decided implicitly by whoever wrote the function. The general remedy is to keep three things distinct and explicit:

1. **Observations** — what was measured, with units, method, time, location and quality;
2. **Models and assumptions** — the equations, parameters and modelling choices, each named and sourced;
3. **Numerics and infrastructure** — solvers, storage, I/O, which should not care which model they serve.

An abstraction is *opinionated* (in the bad sense) when it forces one answer to a question the domain still treats as open, without saying so. It is a *leak* when a choice from one of these three layers shows up in another — for example a solver's internal state variables appearing in the stored data, or a particular model's parameter names in a general data schema.

## Stack (STK) — add

- Established scientific libraries versus hand-rolled numerics: units (pint, unyt), uncertainty propagation (uncertainties), ODE/DAE solvers, optimization, interpolation, statistics. Reimplementing a solver is rarely justified; say so when it is not.
- Numerical libraries pinned exactly where results must be reproducible, since minor releases can change floating-point results. Environment captured (lockfile, `environment.yml`, container) for the published results.
- Notebooks: are they part of the deliverable or exploration? Notebooks that hold core logic are hard to test and version.

## Architecture (ARC) — add

- **Separation of the three layers above.** Can a second model or process variant be added without touching solver or storage code? Make this one of your change scenarios.
- **Numerical correctness of the implementation:** floating-point comparisons with `==`; catastrophic cancellation (subtracting nearly equal quantities); accumulation error in long sums (consider compensated or pairwise summation); mixed precision; integer division; silent overflow or NaN propagation; tolerances that are absolute where they should be relative (or the reverse); solver tolerances and step controls hard-coded or inconsistent; stiff problems solved with explicit methods; convergence and failure flags from solvers ignored.
- **Determinism:** random seeds controlled and recorded; parallel reductions whose results depend on scheduling.
- **Testability of the scientific core** in isolation: can a model be run on a small known case without the full pipeline?

References: Goldberg, "What every computer scientist should know about floating-point arithmetic" (ACM Computing Surveys, 1991); Higham, *Accuracy and Stability of Numerical Algorithms* (SIAM, 2nd ed. 2002).

## Data model (DAT) — add

- **Units and dimensions** are part of the type, not the variable name. Check every quantity crossing a boundary (file input, database, API, function call between modules) for explicit units; look for conversion factors scattered in code instead of one conversion layer; check dimensional consistency of equations if a units library is used, and recommend one if conversions are frequent.
- **Basis and reference conditions:** per mass versus per volume, dry versus wet, standard versus actual conditions, concentration as element versus compound — these are unit-like and must be explicit.
- **Observation versus interpretation:** raw measurements stored separately from cleaned, gap-filled, estimated or modelled values, with the processing step and its parameters recorded. Overwriting raw data with corrected data is a high-severity finding where data are authoritative. (ISO 19156 Observations and Measurements and the W3C SOSA ontology formalize this separation.)
- **Uncertainty and quality:** measurement uncertainty, detection limits and quality flags representable where the domain needs them; values below detection limits not silently stored as zero or as the limit itself.
- **Time:** sampling time versus recording time; time zones; irregular sampling; aggregation windows and their alignment stated.
- **Domain-neutral schema:** does the schema encode one modelling paradigm or one site's configuration as if it were universal (for example process-model state variables as the only way to describe a sample)? Where the field has a standard vocabulary, nomenclature or ontology, is it used or mapped to?
- **Feature engineering:** derived features defined in one place, with units and domain meaning, and computed identically in training and use.

References: JCGM 100:2008 (GUM) for uncertainty; ISO 19156; W3C SOSA/SSN.

## Tests (TST) — add

- **Known-answer tests** for each core method: analytical solutions, published benchmark cases, conservation balances that must close. Check that they exist where SCI says verification evidence is needed, and that they run in CI rather than only in a notebook or a one-off script.
- **Tolerances:** floating-point results compared with relative and absolute tolerances (`numpy.testing.assert_allclose`, `pytest.approx`, `math.isclose`) rather than `==`; tolerances justified (by solver tolerance, measurement precision, or a stated accuracy target) rather than loosened until the test passes. Tolerances so loose that a wrong equation would still pass are a high-severity finding if you can show it — a mutation of a coefficient or sign that survives is the clearest evidence.
- **Regression against reference outputs** ("golden" files): stored with provenance (which version and parameters produced them), compared with tolerances, and regenerated only deliberately, with the change reviewed.
- **Randomness:** seeds fixed and recorded in tests of stochastic methods; statistical tests of stochastic outputs with stated false-failure rates rather than single-sample assertions.
- **Convergence tests** where the method has a resolution parameter (time step, mesh, sample size): the error should shrink at the expected rate.
- **Platform and library sensitivity:** tests that pass on one platform or numerical-library version and fail on another, which signals either too-tight tolerances or real instability.

## Security (SEC) — adjust

Most research software sits at ASVS L1, but data integrity matters more than usual: check that authoritative scientific data cannot be modified without a trace (audit trail, immutable raw data, checksums for input datasets), and that shared computing credentials (HPC, cloud, instrument APIs) are not in the repository.

## User flows (UX) — add

Journeys usually belong to researchers and analysts: configure a run, execute it, inspect and export results. Check that the assumptions in effect are visible when a run is configured; outputs carry units, the software version and the parameters used (so a figure can be traced back); plots label axes with quantities and units; warnings appear when inputs leave the stated validity domain; long computations show progress and can be resumed.

## Documentation (DOC) — add

- *Explanation* is where the science lives: the model, its assumptions, validity domain and limitations, with references (verify any you cite, as in the SCI lens).
- *Reference* documents every equation with its source, every parameter with units, default, range and source, and every input and output format with units.
- A *tutorial* reproduces a known result (a published figure or benchmark), so a new user both learns and verifies the installation.
- "How to cite" and `CITATION.cff`; a changelog that flags changes affecting numerical results.
