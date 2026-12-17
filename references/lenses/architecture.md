# Lens: Architecture and code (prefix ARC)

Question to answer: **Does the structure of the code make the changes this project will need cheap and safe, without more machinery than it needs?**

## Covered by other lenses — do not investigate
- Database schemas, domain types, serialization formats → data model (DAT).
- Dependency choice and freshness, toolchain → stack (STK).
- Vulnerabilities → security (SEC).
- The test suite, its quality, flakiness and CI → tests (TST). Testability as a property of the design is yours.
- Documentation, including docstrings as reference docs → docs (DOC). Misleading code comments are yours.

## What to examine

**1. Change scenarios (ATAM-lite).** Before reading code in detail, derive three to five realistic change scenarios from the brief — for example "add a new data source", "support a second deployment site", "a new contributor fixes a bug in the import pipeline", "replace the plotting library". For each, trace which modules would have to change and how risky that would be. This is the backbone of the lens: findings that connect to a scenario are the ones that matter. Report *sensitivity points* (a small change with wide effects) and *trade-offs* the code has made implicitly.

**2. Boundaries and dependency direction.** Build an import graph — use `pydeps`, `import-linter`, `madge`, `go list` or a grep-based approximation — and check:
- cycles between modules;
- core or domain logic importing infrastructure, UI, web framework or database code (the dependency should point the other way);
- modules that everything imports (a hidden "utils" god module) and modules that import everything.

**3. Separation of logic and effects.** Can the core logic be exercised without a database, network, file system or GUI? Where are I/O and computation tangled together in the same functions?

**4. Abstractions.**
- Leaky: callers need to know internals, or must call methods in a specific undocumented order.
- Shallow (in Ousterhout's sense): interfaces nearly as complex as what they hide; pass-through layers that only forward calls.
- Premature (`excess`): interfaces with one implementation and no plausible second, plugin systems with one plugin, configuration for things that never vary.
- Missing: the same concept handled ad hoc in several places.

**5. Hotspots.** Combine size or complexity with change frequency: `git log --format= --name-only | sort | uniq -c | sort -rn | head -30`, cross-referenced with file length or a complexity tool (`radon`, `lizard`). Large, complex files that change often are where refactoring pays (Tornhill's hotspot analysis). Large files that never change are usually fine.

**6. Code health at the level that matters.** Very long functions or classes with several responsibilities; duplicated logic (not duplicated boilerplate); inconsistent error handling (exceptions swallowed, errors returned in three different styles); configuration and paths hard-coded in logic; dead code; misleading names or comments. Also check for generated-code noise (see the code-comment section of `references/llm-tropes.md`): narrating comments, over-defensive catch-all handlers, leftover scaffolding — one grouped low-severity finding unless a swallowed exception sits in a critical path.

**7. Testability as a design property.** Whether the structure *allows* testing: can the core be instantiated without the whole application, are dependencies injectable or at least replaceable at the boundaries, are there global singletons or hidden state that make isolation impossible? What the test suite actually covers, how good the tests are, and the CI setup belong to the tests lens (TST).

## Do not flag
- Anything a formatter or linter would catch (style, import order, line length). If no linter is configured, the stack lens covers that.
- Naming preferences, unless names are actively misleading.
- Deviations from a pattern (SOLID, clean architecture, hexagonal) that cause no concrete cost in a change scenario. Patterns are means, not goals.

## Severity anchors
- critical: rare for this lens; e.g. a structure that makes a change listed as essential in the brief practically impossible without a rewrite.
- high: a cycle or wrong-way dependency at the core that every change scenario hits; a frequently changed hotspot whose design makes it impossible to test in isolation.
- medium: a leaky abstraction that forces callers to duplicate knowledge; tangled I/O making a key module untestable.
- low: local duplication; a pass-through layer.

## References to cite
ATAM (Kazman, Klein & Clements, CMU/SEI-2000-TR-004) for scenario-based evaluation; Ousterhout, *A Philosophy of Software Design* (deep vs shallow modules); Tornhill, *Your Code as a Crime Scene* (hotspots); Ford, Parsons & Kua, *Building Evolutionary Architectures* (fitness functions — use these when filling `regression_guard`, e.g. an import-linter contract forbidding the wrong-way dependency).
