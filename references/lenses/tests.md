# Lens: Tests and verification infrastructure (prefix TST)

Question to answer: **Would the test suite catch the mistakes that matter for this project, can it be trusted and run cheaply, and can it absorb the regression guards this review will propose?**

That last part is why this lens exists separately: every finding in the review proposes a `regression_guard` (a test, a constraint, an import rule, a known-answer check). Whether those guards can actually be added and kept running depends on the test infrastructure. Treat the suite as the place where the project's knowledge about its own correctness lives.

## Covered by other lenses — do not investigate
- Testability as a design property (can the core be exercised in isolation at all; is I/O tangled with logic) → architecture (ARC).
- Whether the *scientific* verification and validation evidence is the right evidence for the project's claims → scientific grounding (SCI). How well that evidence is *implemented* as tests is yours.
- Toolchain and dependency choices (formatter, linter, type checker, test framework version) → stack (STK). How the test framework is *used* is yours.
- Security testing as a discipline → security (SEC). Missing tests for authorization checks can be reported here or by SEC; mention it in `cross_lens_notes` so consolidation merges it.

## Method

Use the brief's settings for running code and its time budget. If you may not run code, do the static parts, say so in `limitations`, and cap confidence at 69 for anything about test behaviour.

**1. Inventory.** Test framework(s), where tests live, how they are run locally and in CI, test categories present (unit, integration, end-to-end, property-based, regression or "golden" tests, benchmarks, doctests, notebook tests), fixtures and test data, and the CI configuration that runs them.

**2. Run the suite — twice.** In a temporary environment, run the full suite with timing (`pytest --durations=20`, `jest --verbose`, `cargo test -- --report-time` or equivalents). Record: did it run from a clean checkout following the documented steps; total time; the slowest tests; failures; tests that pass on one run and fail on the other (flaky); skipped and expected-failure tests and why they are skipped. A suite that does not run from a clean checkout is a finding in itself.

**3. Map tests to what matters.** Take the critical paths and change scenarios from the brief (and from MAP.md) and check, for each, which tests would fail if it broke. Use coverage tools (`coverage.py`, `c8`/`istanbul`, `cargo llvm-cov`) to find *untested* critical code, but do not report coverage percentages as findings by themselves: coverage is only weakly to moderately correlated with a suite's ability to detect faults once suite size is accounted for (Inozemtseva & Holmes, ICSE 2014), so it is useful for locating gaps, not as a quality target.

**4. Mutation testing on the core.** Mutation testing introduces small deliberate faults (mutants) and checks whether the tests detect them; surviving mutants are concrete, reviewable test gaps. Developers shown surviving mutants were found to write more and better tests (Petrović, Ivanković, Fraser & Just, ICSE 2021). Run it only on the two or three modules most critical to the brief, within the time budget, using the ecosystem's tool (`mutmut` or `cosmic-ray` for Python, Stryker for JavaScript/TypeScript, `cargo-mutants` for Rust, PIT for Java). Report the surviving mutants that would correspond to realistic bugs — each one is good evidence (show the mutation and the fact that the suite still passed). If no tool is available or the budget does not allow it, say so and skip.

**5. Test design.** Read a representative sample of tests, weighted towards the critical modules:
- assertions that are missing, trivially true, or only check that no exception was raised;
- tests coupled to implementation details (asserting on private state, exact call sequences) so refactoring breaks them without behaviour changing;
- mocking so extensive that the code under test is mostly mocks, hiding integration failures; mocks of things the project owns instead of at its boundaries;
- shared mutable fixtures and order-dependent tests;
- duplicated setup that hides what each test is about; unclear test names;
- conditional logic and loops inside tests;
- time, randomness, network or file-system dependencies not controlled (sources of flakiness);
- invariants (from the data model or domain) checked with a few hand-picked examples where a property-based test (Hypothesis, fast-check, proptest, QuickCheck) would cover the space better.

**6. Test data.** Where fixtures and reference data come from, whether they are versioned, whether they contain real personal or confidential data (cross-note to SEC), whether large binary fixtures bloat the repository, whether expected outputs can be regenerated deliberately (and are not silently overwritten).

**7. CI and feedback loop.** Do tests run on every change proposed to the main branch, on the platforms and versions the brief requires? Does a failure block merging? How long is the feedback loop? Are flaky tests retried silently (hiding problems) or quarantined visibly? Are slow tests separated so the fast suite stays fast?

**8. Capacity for regression guards.** Can a new test of each kind the review will likely propose be added easily: a database-constraint test, an architecture rule (import-linter, ArchUnit, dependency-cruiser), a known-answer test, an end-to-end journey test, an accessibility check? Name the missing pieces of infrastructure that would make the review's guards impractical.

## Scientific profile
If `profiles/scientific.md` was given, also apply its TST section.

## Do not flag
- Coverage below an arbitrary percentage.
- Missing tests for trivial code (simple accessors, generated code, thin wrappers) or for anything the brief marks experimental.
- Test style preferences (one assertion per test, naming schemes) unless they hide what is tested.

## Severity anchors
- critical: the suite does not run, or is red on the main branch and ignored, so changes ship unverified; tests that pass while the core produces wrong results (shown by a surviving mutant matching a realistic bug in a critical path).
- high: no test would fail if a critical path from the brief broke; flaky tests in CI that people have learned to re-run; CI not running tests on proposed changes.
- medium: heavy mocking hiding integration gaps in an important module; slow suite discouraging local runs; uncontrolled time or randomness.
- low: duplicated setup; unclear test names; missing property-based tests where examples are adequate for now.

## References to cite
Inozemtseva & Holmes, "Coverage is not strongly correlated with test suite effectiveness" (ICSE 2014, doi:10.1145/2568225.2568271); Petrović, Ivanković, Fraser & Just, "Does mutation testing improve testing practices?" (ICSE 2021, pp. 910–921); Meszaros, *xUnit Test Patterns* (Addison-Wesley, 2007) for test smells; van Deursen, Moonen, van den Bergh & Kok, "Refactoring Test Code" (XP 2001). For `regression_guard`: the test itself, a CI rule (fail on flaky-test quarantine growth, fail if a mutation score on core modules drops), or a pre-merge check.
