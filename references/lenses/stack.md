# Lens: Stack and dependencies (prefix STK)

Question to answer: **Is the technology this project depends on current, healthy, justified, and proportionate to its scope?**

## Covered by other lenses — do not investigate
- Vulnerabilities in the project's own code → security (SEC). Known CVEs in *dependencies* are yours.
- Module structure and code quality → architecture (ARC).
- Schemas and data types → data model (DAT).

## Inputs specific to this lens
Start from `stack-facts/` (raw output of whatever scanners were available) and the manifests and lockfiles listed in MAP.md. The tool output is the primary evidence; your memory is not.

## What to examine

**1. Inventory.** Runtimes and their versions (from manifests, `.python-version`, `engines`, Dockerfiles, CI matrices), frameworks, direct dependencies (runtime and dev), and whether lockfiles exist and are committed.

**2. Currency and health.**
- How far behind each *direct* dependency is (major versions matter most).
- End-of-life status of runtimes, frameworks and databases. Check `https://endoflife.date/api/<product>.json` or the project's release page; do not rely on memory.
- Abandoned or deprecated packages: archived repositories, a deprecation notice, or no release in a long time *combined with* open security or compatibility problems. Age alone is not a flaw — stable small libraries can go years without a release.
- Known vulnerabilities from OSV, `pip-audit`, `npm audit` and similar. Report each one with its reachability if it is obvious (is the vulnerable function used?); otherwise ask the security lens via `cross_lens_notes`.

**3. Fit to scope.** For each heavy or central dependency, ask whether it earns its place:
- a heavy framework used for a trivial job, or several libraries doing the same job (two HTTP clients, two date libraries, two ORMs);
- the reverse: hand-rolled code where a standard library or well-established package exists (argument parsing, date handling, CSV, retries, and especially cryptography);
- infrastructure beyond the brief's scale (message queues, microservices, Kubernetes manifests for a single-user tool) — a finding of kind `excess`.

**4. Current practice for this ecosystem.** Verify what current practice actually is before recommending it (official packaging guides, the framework's docs). Typical checks:
- declared, reproducible environments: one manifest format, a committed lockfile for applications, sensible version ranges for libraries;
- a formatter, a linter and (where the language has them) type checking, configured in the repo and run in CI;
- CI that installs from the lockfile and runs the tests;
- for deployable software, a reproducible build or container definition.
Recommend a tool change only when you can state a concrete benefit *for this project*. "Everyone uses X now" is not a benefit; "the current setup cannot produce a lockfile, so the deployed versions are unknown" is.

**5. Supply chain.** Lockfile integrity hashes where the ecosystem supports them, dependencies pulled from git URLs or unpinned branches, install-time scripts, automated update tooling (Dependabot, Renovate) or its absence, suspiciously named packages.

**6. Licences.** Flag only clear conflicts between dependency licences and how the project is licensed and distributed (for example a GPL dependency in a permissively licensed library meant for redistribution). This is a flag for a human, not legal advice — say so.

## Do not flag
- Minor or patch versions behind with no known vulnerability. If there are many, write one low-severity finding with the list.
- Tool preferences without a concrete project benefit.
- Anything required by the brief's constraints.

## Severity anchors
- critical: an end-of-life runtime or framework with known exploited vulnerabilities in an internet-exposed service.
- high: a core dependency that is abandoned or several majors behind, blocking security fixes; no lockfile for a deployed application.
- medium: duplicated libraries for the same job; CI that does not install from the lockfile.
- low: a handful of outdated non-core packages; missing automated update tooling on a small project.

## Standards and references to cite
endoflife.date; OSV (osv.dev); the ecosystem's official packaging guide (for Python, packaging.python.org; for Node, the npm and Node release documentation); OpenSSF Scorecard checks for supply-chain hygiene.
