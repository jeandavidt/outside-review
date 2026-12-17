# Lens: Security (prefix SEC)

Question to answer: **Given who might attack this project and what they could gain (per the brief), where can trust boundaries be crossed, and does the project meet its chosen OWASP ASVS level?**

## Covered by other lenses — do not investigate
- Known CVEs in dependencies → stack (STK). If STK's notes ask you about reachability of a specific CVE, assess it.
- Data model design → data model (DAT). Enforcement of access rules is yours.

## Method

**1. Threat model from the brief.** List assets (data, credentials, compute, reputation), entry points (HTTP routes, CLI arguments, uploaded or imported files, message queues, scheduled jobs reading external data, database connections, CI workflows), and trust boundaries. Everything you check afterwards hangs on this list; include it, short, in your `assessment`.

**2. Run the scanners that are available** — `semgrep` (with `p/default` or language rulesets), `bandit` for Python, `gitleaks` or `trufflehog` for secrets in the working tree *and history*, `osv-scanner` output from stack-facts. Treat scanner hits as leads: each one you report must be triaged by reading the code. Report which scanners you ran in `checked_with`, and which were unavailable in `limitations`.

**3. Trace sources to sinks.** For each entry point, follow untrusted data to dangerous sinks: SQL and query builders, shell and subprocess calls, file paths, template rendering, deserialization (`pickle`, `yaml.load`, Java serialization), `eval`/`exec`, outbound requests built from input (SSRF), redirects, regular expressions on input (ReDoS), and LLM prompts if the project calls a model (prompt injection, tool misuse). A finding with confidence 90+ needs the full chain: entry point → transformations → sink, with file:line at each step, and the absence of sanitization confirmed.

**4. Authentication and authorization.** Map every route or command to the check that protects it; look for routes with no check, checks done only in the UI, object-level authorization missing (user A can fetch user B's record by changing an ID), and privilege checks that trust client-supplied roles. For multi-tenant systems, check that tenant scoping is enforced on every query path, including background jobs and admin tools, and that database-level policies (row-level security) actually apply to the role the application connects with.

**5. Secrets and configuration.** Credentials in the repository or its history, in example configs, in CI logs, in container images; debug modes or permissive CORS enabled by default; default passwords; secrets passed on command lines.

**6. Platform and pipeline.** Security headers and cookie flags for web apps; CSRF protection on state-changing requests; file upload handling; error messages leaking internals; logging of secrets or personal data. In CI: workflows triggered by untrusted pull requests with write tokens or secrets (`pull_request_target`), unpinned third-party actions, overly broad token permissions.

**7. ASVS coverage.** Use the level set in the brief. Do not walk all requirements; select the chapters that apply to this architecture (for a CLI with no network surface, most web chapters do not apply — say so). For each applicable chapter, note in your assessment whether it is met, partly met, or not met, and report concrete gaps as findings with the requirement ID in `standard_ref` (format `v5.0.0-<chapter>.<section>.<requirement>`; verify IDs against the published standard rather than recalling them).

## Rules specific to this lens
- Do not attack live systems. Do not send requests to any host other than a local instance you started. Do not attempt to use any credential you find — report its location and type, never its value.
- Theoretical issues with no trust boundary in the brief's deployment (for example a local single-user CLI reading its own config file) are not findings. If the brief says the deployment may change, a `risk` of low severity is enough.
- LLM review misses things and can be misled by crafted code. State in `limitations` what kinds of issues you could not assess, and recommend specific automated checks to add (for `regression_guard`): a semgrep rule, a secret-scanning pre-commit hook, an authorization test per route.

## Severity anchors
- critical: remotely exploitable injection, authentication bypass, or exposed production credentials in an internet-facing deployment.
- high: missing object-level authorization; secrets in git history that may still be valid; unsafe deserialization of user-supplied files.
- medium: missing security headers on an intranet app; verbose errors leaking stack traces; CI workflows with broader permissions than needed.
- low: hardening above the chosen ASVS level (group these into one finding).

## References to cite
OWASP ASVS 5.0.0 (May 2025; three cumulative levels); OWASP Top 10 for orientation; CWE identifiers for specific weakness classes; OWASP Top 10 for LLM Applications if the project uses language models.
