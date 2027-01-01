#!/usr/bin/env python3
"""Licence audit for Hanzo runtime repos.

Queries the GitHub license API for a list of repos, records SPDX id,
licence file path, and whether a clean clone builds (optional flag).
Outputs a Markdown table and JSON.

Usage:
    python3 scripts/licence-audit.py              # run audit, print markdown
    python3 scripts/licence-audit.py --json       # output JSON to stdout
    python3 scripts/licence-audit.py --output docs/audit/licence-audit.md
    python3 scripts/licence-audit.py --check-build # attempt clean clone build test
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPOS = [
    "hanzoai/cloud",
    "hanzoai/ml",
    "hanzoai/cli",
    "hanzoai/os",
    "hanzoai/iam",
    "hanzoai/kai",
    "hanzoai/node",
    "hanzoai/base",
    "hanzoai/kms",
    "hanzoai/chat",
    "hanzoai/vfs",
    "hanzoai/enso",
    "hanzoai/zen",
    "hanzoai/router",
    "hanzoai/engine",
    "hanzoai/mcp",
    "hanzoai/gateway",
]

GITHUB_API = "https://api.github.com"
RATE_LIMIT_DELAY = 0.1  # seconds between requests


@dataclass
class LicenseInfo:
    repo: str
    spdx_id: str | None
    license_name: str | None
    license_path: str | None
    license_url: str | None
    repo_url: str | None
    fetched_at: str
    build_status: str | None = None
    build_log: str | None = None
    build_duration_sec: float | None = None
    decision_needed: str = ""


def gh_request(path: str, token: str | None = None) -> dict[str, Any] | None:
    """Make a GitHub API request with optional authentication."""
    url = f"{GITHUB_API}{path}"
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(url, headers=headers)
    try:
        with urlopen(req, timeout=15) as resp:
            return json.load(resp)
    except HTTPError as e:
        if e.code == 404:
            return None
        raise
    except URLError:
        return None


def fetch_license_info(repo: str, token: str | None = None) -> LicenseInfo:
    """Fetch license information from GitHub API."""
    # Get repo info (includes license field)
    repo_data = gh_request(f"/repos/{repo}", token)
    # Get license details
    license_data = gh_request(f"/repos/{repo}/license", token)

    spdx_id = None
    license_name = None
    license_path = None
    license_url = None
    repo_url = None

    if repo_data:
        repo_url = repo_data.get("html_url")
        # Some repos have license info directly on the repo object
        if repo_data.get("license") and isinstance(repo_data["license"], dict):
            spdx_id = repo_data["license"].get("spdx_id")
            license_name = repo_data["license"].get("name")

    if license_data:
        license_info = license_data.get("license")
        if license_info:
            spdx_id = license_info.get("spdx_id") or spdx_id
            license_name = license_info.get("name") or license_name
        license_path = license_data.get("path")
        license_url = license_data.get("html_url")

    # GitHub returns "NOASSERTION" for repos with license file but no SPDX detection
    # Treat as None for our purposes
    if spdx_id == "NOASSERTION":
        spdx_id = None

    info = LicenseInfo(
        repo=repo,
        spdx_id=spdx_id,
        license_name=license_name,
        license_path=license_path,
        license_url=license_url,
        repo_url=repo_url,
        fetched_at=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    )

    # Determine decision needed
    if spdx_id is None:
        info.decision_needed = "Choose OSI-approved SPDX license (MIT/BSD/Apache-2.0 recommended)"
    elif spdx_id not in ("MIT", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0"):
        info.decision_needed = f"Non-standard SPDX '{spdx_id}' - verify permissive and OSI-approved"
    else:
        info.decision_needed = "OK - permissive SPDX detected"

    return info


def test_clean_build(repo: str, token: str | None = None) -> tuple[str, str | None, float | None]:
    """Test if repo builds from a clean clone. Returns (status, log, duration_sec)."""
    start = time.time()
    repo_url = f"https://github.com/{repo}.git"

    with tempfile.TemporaryDirectory() as tmpdir:
        clone_dir = Path(tmpdir) / "repo"
        try:
            # Shallow clone
            result = subprocess.run(
                ["git", "clone", "--depth", "1", repo_url, str(clone_dir)],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode != 0:
                return "clone-failed", result.stderr, time.time() - start

            # Detect build system
            build_cmd = detect_build_command(clone_dir)
            if not build_cmd:
                return "no-build-system", "No recognized build system (go.mod, Cargo.toml, package.json, Makefile)", time.time() - start

            # Run build
            result = subprocess.run(
                build_cmd,
                cwd=clone_dir,
                capture_output=True,
                text=True,
                timeout=300,
                shell=True,
            )
            duration = time.time() - start
            if result.returncode == 0:
                return "build-ok", result.stdout[-2000:] if result.stdout else "", duration
            else:
                return "build-failed", result.stderr[-2000:] if result.stderr else "", duration

        except subprocess.TimeoutExpired:
            return "timeout", "Build timed out", time.time() - start
        except Exception as e:
            return "error", str(e), time.time() - start


def detect_build_command(repo_dir: Path) -> str | None:
    """Detect the build command for a repository."""
    # Go
    if (repo_dir / "go.mod").exists():
        # Check for main package
        mains = list(repo_dir.rglob("main.go"))
        if mains:
            # Try to find the main package directory
            for main in mains:
                if main.parent == repo_dir:
                    return "go build ."
                else:
                    return f"go build ./..."
        return "go build ./..."

    # Rust
    if (repo_dir / "Cargo.toml").exists():
        return "cargo build --release"

    # Node.js
    if (repo_dir / "package.json").exists():
        # Check for build script
        try:
            pkg = json.loads((repo_dir / "package.json").read_text())
            if pkg.get("scripts", {}).get("build"):
                return "npm run build"
        except Exception:
            pass
        return "npm ci && npm run build"

    # Makefile
    if (repo_dir / "Makefile").exists() or (repo_dir / "makefile").exists():
        return "make"

    # Python (pyproject.toml or setup.py)
    if (repo_dir / "pyproject.toml").exists() or (repo_dir / "setup.py").exists():
        return "pip install -e ."

    return None


def generate_markdown(results: list[LicenseInfo], check_build: bool) -> str:
    """Generate markdown table from results."""
    lines = []
    lines.append("# Licence Audit — Hanzo Runtime Repos")
    lines.append("")
    lines.append(f"Generated: {datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')}")
    lines.append(f"Repos checked: {len(results)}")
    lines.append("")

    # Summary counts
    spdx_count = sum(1 for r in results if r.spdx_id)
    noassertion_count = sum(1 for r in results if r.spdx_id is None)
    build_ok = sum(1 for r in results if r.build_status == "build-ok")

    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Repos with detected SPDX: **{spdx_count}**")
    lines.append(f"- Repos with NOASSERTION / no license: **{noassertion_count}**")
    if check_build:
        lines.append(f"- Clean build successful: **{build_ok}** / {len(results)}")
    lines.append("")

    lines.append("## Results")
    lines.append("")

    # Table header
    if check_build:
        header = "| Repo | SPDX | License | Path | Build | Decision Needed |"
        sep = "|------|------|---------|------|-------|-----------------|"
    else:
        header = "| Repo | SPDX | License | Path | Decision Needed |"
        sep = "|------|------|---------|------|-----------------|"

    lines.append(header)
    lines.append(sep)

    for r in sorted(results, key=lambda x: x.repo):
        spdx = r.spdx_id or "NOASSERTION"
        license_name = r.license_name or "—"
        path = r.license_path or "—"
        if r.license_url:
            path = f"[{path}]({r.license_url})"
        decision = r.decision_needed

        if check_build:
            build_icon = "✅" if r.build_status == "build-ok" else "❌" if r.build_status else "⏳"
            build_status = r.build_status or "not tested"
            lines.append(f"| {r.repo} | {spdx} | {license_name} | {path} | {build_icon} {build_status} | {decision} |")
        else:
            lines.append(f"| {r.repo} | {spdx} | {license_name} | {path} | {decision} |")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append("- **SPDX**: `NOASSERTION` means GitHub found a license file but could not map it to a standard SPDX identifier.")
    lines.append("- **Decision Needed**: Each repo without a permissive OSI-approved SPDX needs a license decision by the owner (Zach).")
    lines.append("- **Build Test**: Optional clean-clone build test (`--check-build`). Requires git, go, cargo, node, make in PATH.")
    lines.append("- **Recommended Licences**: MIT, BSD-2-Clause, BSD-3-Clause, Apache-2.0 (permissive, OSI-approved).")
    lines.append("")
    lines.append("## Related")
    lines.append("")
    lines.append("- [hanzoai/hips#58](https://factory.hanzo.ai/hanzoai/hips/issues/58) — License audit issue")
    lines.append("- [SPDX License List](https://spdx.org/licenses/)")
    lines.append("- [OSI Approved Licenses](https://opensource.org/licenses)")

    return "\n".join(lines)


def generate_json(results: list[LicenseInfo]) -> str:
    """Generate JSON output from results."""
    return json.dumps([asdict(r) for r in results], indent=2)


def main() -> int:
    parser = argparse.ArgumentParser(description="Licence audit for Hanzo runtime repos")
    parser.add_argument("--repos", nargs="+", help="Repo list (default: known runtime repos)")
    parser.add_argument("--json", action="store_true", help="Output JSON to stdout")
    parser.add_argument("--output", type=Path, help="Write markdown to file")
    parser.add_argument("--check-build", action="store_true", help="Test clean clone build")
    parser.add_argument("--token", help="GitHub token (or GITHUB_TOKEN env)")
    args = parser.parse_args()

    token = args.token or os.environ.get("GITHUB_TOKEN")
    repos = args.repos or DEFAULT_REPOS

    print(f"Fetching license info for {len(repos)} repos...", file=sys.stderr)
    results = []

    for i, repo in enumerate(repos):
        print(f"  [{i+1}/{len(repos)}] {repo}", file=sys.stderr)
        info = fetch_license_info(repo, token)
        results.append(info)
        time.sleep(RATE_LIMIT_DELAY)

    if args.check_build:
        print(f"Testing clean builds for {len(repos)} repos...", file=sys.stderr)
        for i, r in enumerate(results):
            print(f"  [{i+1}/{len(repos)}] {r.repo}", file=sys.stderr)
            status, log, duration = test_clean_build(r.repo, token)
            r.build_status = status
            r.build_log = log
            r.build_duration_sec = duration
            time.sleep(RATE_LIMIT_DELAY)

    if args.json:
        print(generate_json(results))
    else:
        md = generate_markdown(results, args.check_build)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(md)
            print(f"Written to {args.output}", file=sys.stderr)
        else:
            print(md)

    return 0


if __name__ == "__main__":
    sys.exit(main())
