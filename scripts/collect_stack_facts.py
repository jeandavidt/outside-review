#!/usr/bin/env python3
"""Collect dependency facts for the stack and security lenses.

Usage: collect_stack_facts.py REPO_DIR --out OUT_DIR [--no-network] [--timeout 300]

Detects package manifests, extracts runtime version hints (requires-python,
engines, Dockerfile FROM lines, CI matrices, version files), and runs whichever
dependency tools are installed (osv-scanner, pip-audit, npm outdated/audit,
cargo audit, govulncheck, go list -u). Installs nothing and never modifies the
repository. Writes raw tool output plus a summary.md listing what ran, what was
missing, and what failed.

Note: pip-audit resolves requirements in an isolated environment, which can run
package build scripts; it is only used when osv-scanner is unavailable, and is
skipped with --no-network.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build",
             "vendor", ".review", ".tox", ".mypy_cache", ".pytest_cache", "target", ".next", "site-packages"}

MANIFESTS = {
    "python": ["pyproject.toml", "setup.py", "setup.cfg", "Pipfile", "Pipfile.lock", "poetry.lock",
               "uv.lock", "pdm.lock", "environment.yml", "environment.yaml", "conda-lock.yml"],
    "node": ["package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb"],
    "rust": ["Cargo.toml", "Cargo.lock"],
    "go": ["go.mod", "go.sum"],
    "ruby": ["Gemfile", "Gemfile.lock"],
    "java": ["pom.xml", "build.gradle", "build.gradle.kts"],
    "php": ["composer.json", "composer.lock"],
    "r": ["DESCRIPTION", "renv.lock"],
    "julia": ["Project.toml", "Manifest.toml"],
    "container": ["Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"],
}
VERSION_FILES = [".python-version", ".nvmrc", ".node-version", ".tool-versions", "runtime.txt", ".ruby-version"]


def walk(repo):
    for p in repo.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(repo).parts):
            continue
        yield p


def find_manifests(repo):
    found = {}
    for p in walk(repo):
        if not p.is_file():
            continue
        name = p.name
        for eco, names in MANIFESTS.items():
            if name in names or (eco == "python" and re.match(r"requirements.*\.(txt|in)$", name)) \
                    or (eco == "container" and name.startswith("Dockerfile")):
                found.setdefault(eco, []).append(str(p.relative_to(repo)))
        if name.endswith(".csproj"):
            found.setdefault("dotnet", []).append(str(p.relative_to(repo)))
    return found


def runtime_hints(repo, manifests):
    hints = []
    for rel in manifests.get("python", []):
        p = repo / rel
        if p.name == "pyproject.toml":
            try:
                import tomllib
                data = tomllib.loads(p.read_text(encoding="utf-8"))
                rp = data.get("project", {}).get("requires-python") or \
                    data.get("tool", {}).get("poetry", {}).get("dependencies", {}).get("python")
                if rp:
                    hints.append(f"{rel}: requires-python {rp}")
                deps = data.get("project", {}).get("dependencies", [])
                if deps:
                    hints.append(f"{rel}: {len(deps)} direct runtime dependencies declared")
            except ImportError:  # Python < 3.11 has no tomllib: fall back to a regex
                m = re.search(r'requires-python\s*=\s*"([^"]+)"', p.read_text(encoding="utf-8"))
                if m:
                    hints.append(f"{rel}: requires-python {m.group(1)}")
            except Exception as e:  # noqa: BLE001
                hints.append(f"{rel}: could not parse ({e})")
    for rel in manifests.get("node", []):
        p = repo / rel
        if p.name == "package.json":
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if data.get("engines"):
                    hints.append(f"{rel}: engines {data['engines']}")
                hints.append(f"{rel}: {len(data.get('dependencies', {}))} dependencies, "
                             f"{len(data.get('devDependencies', {}))} devDependencies")
            except Exception as e:  # noqa: BLE001
                hints.append(f"{rel}: could not parse ({e})")
    for rel in manifests.get("container", []):
        p = repo / rel
        if p.name.startswith("Dockerfile"):
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.strip().upper().startswith("FROM "):
                    hints.append(f"{rel}: {line.strip()}")
    for vf in VERSION_FILES:
        p = repo / vf
        if p.is_file():
            hints.append(f"{vf}: {p.read_text(encoding='utf-8', errors='replace').strip()[:200]}")
    wf_dir = repo / ".github" / "workflows"
    ci_files = list(wf_dir.glob("*.y*ml")) if wf_dir.is_dir() else []
    ci_files += [repo / f for f in (".gitlab-ci.yml", "azure-pipelines.yml") if (repo / f).is_file()]
    for wf in ci_files:
        text = wf.read_text(encoding="utf-8", errors="replace")
        for key in ("python-version", "node-version", "go-version", "java-version", "ruby-version"):
            for m in re.finditer(rf"{key}\s*:\s*(.+)", text):
                hints.append(f"{wf.relative_to(repo)}: {key}: {m.group(1).strip()}")
        for m in re.finditer(r"uses:\s*([^\s@]+)@(\S+)", text):
            pinned = "pinned to SHA" if re.fullmatch(r"[0-9a-f]{40}", m.group(2)) else "tag/branch"
            hints.append(f"{wf.relative_to(repo)}: action {m.group(1)}@{m.group(2)} ({pinned})")
    return hints, [str(f.relative_to(repo)) for f in ci_files]


def run(cmd, cwd, out_file, timeout, results, label):
    tool = cmd[0]
    if shutil.which(tool) is None:
        results.append((label, "missing", f"`{tool}` not installed"))
        return
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        results.append((label, "timeout", f"after {timeout}s"))
        return
    out_file.write_text(r.stdout + ("\n--- stderr ---\n" + r.stderr if r.stderr.strip() else ""), encoding="utf-8")
    # Many audit tools exit non-zero when they find issues; that is not a failure.
    status = "ran" if r.stdout.strip() else ("failed" if r.returncode else "ran (no output)")
    results.append((label, status, f"exit {r.returncode} → {out_file.name}"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-network", action="store_true", help="skip tools that query registries")
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    manifests = find_manifests(repo)
    hints, ci_files = runtime_hints(repo, manifests)
    (out / "manifests.json").write_text(json.dumps(manifests, indent=2), encoding="utf-8")

    results = []
    net = not args.no_network
    have_osv = shutil.which("osv-scanner") is not None
    if net:
        run(["osv-scanner", "scan", "source", "-r", "--format", "json", str(repo)], repo,
            out / "osv-scanner.json", args.timeout, results, "osv-scanner (all ecosystems)")
    if net and not have_osv:
        for rel in manifests.get("python", []):
            if re.match(r"requirements.*\.txt$", Path(rel).name):
                safe = rel.replace("/", "__")
                run(["pip-audit", "-r", rel, "-f", "json", "--progress-spinner", "off"], repo,
                    out / f"pip-audit__{safe}.json", args.timeout, results, f"pip-audit {rel}")
    for rel in manifests.get("node", []):
        if Path(rel).name == "package-lock.json" and net:
            d = (repo / rel).parent
            safe = str(Path(rel).parent).replace("/", "__") or "root"
            run(["npm", "outdated", "--json"], d, out / f"npm-outdated__{safe}.json", args.timeout, results,
                f"npm outdated ({Path(rel).parent or '.'})")
            run(["npm", "audit", "--json", "--package-lock-only"], d, out / f"npm-audit__{safe}.json",
                args.timeout, results, f"npm audit ({Path(rel).parent or '.'})")
    for rel in manifests.get("rust", []):
        if Path(rel).name == "Cargo.lock" and net:
            run(["cargo", "audit", "--json"], (repo / rel).parent, out / "cargo-audit.json",
                args.timeout, results, "cargo audit")
    for rel in manifests.get("go", []):
        if Path(rel).name == "go.mod" and net:
            d = (repo / rel).parent
            run(["govulncheck", "-json", "./..."], d, out / "govulncheck.json", args.timeout, results, "govulncheck")
            run(["go", "list", "-m", "-u", "-json", "all"], d, out / "go-list-updates.json",
                args.timeout, results, "go list -m -u")

    lines = ["# Stack facts", "", f"Repository: `{repo}`", "", "## Manifests found", ""]
    if manifests:
        for eco, files in sorted(manifests.items()):
            lines.append(f"- **{eco}**: " + ", ".join(f"`{f}`" for f in sorted(set(files))))
    else:
        lines.append("- none detected")
    lines += ["", "## Runtime and toolchain hints", ""] + ([f"- {h}" for h in hints] or ["- none found"])
    lines += ["", "## CI configuration files", ""] + ([f"- `{c}`" for c in ci_files] or ["- none found"])
    lines += ["", "## Tools", "", "| Tool | Status | Detail |", "|---|---|---|"]
    lines += [f"| {l} | {s} | {d} |" for l, s, d in results] or ["| — | — | no applicable tools |"]
    if args.no_network:
        lines += ["", "_Network tools skipped (--no-network)._"]
    missing = [l for l, s, _ in results if s == "missing"]
    if missing:
        lines += ["", "## Missing tools", "",
                  "These would make the stack and security lenses more reliable: " + ", ".join(missing) + "."]
    lines += ["", "End-of-life dates are not collected here: check https://endoflife.date/api/<product>.json "
              "for each runtime and framework listed above."]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out / 'summary.md'} — {sum(len(v) for v in manifests.values())} manifest(s), "
          f"{sum(1 for r in results if r[1].startswith('ran'))} tool run(s), {len(missing)} missing tool(s)")


if __name__ == "__main__":
    main()
