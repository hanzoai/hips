#!/usr/bin/env python3
"""Print the live inventory or produce a verified, opt-in Git include on stdout."""

import argparse
import json
import re
import subprocess
import sys

SSH = "git@ssh.hanzo.ai:"
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")


def inventory():
    data = json.loads(
        subprocess.check_output(["hanzo", "git", "activity", "-o", "json"])
    )
    if data.get("complete") is not True or not data.get("orgs"):
        raise ValueError("incomplete forge inventory")
    return sorted(row["name"] for row in data["orgs"])


def render(repos, probe):
    lines = []
    for repo in sorted(set(repos)):
        org, name = repo.split("/")
        if not all(NAME.fullmatch(s) for s in (org, name)) or name.endswith(".git"):
            raise ValueError("expected owner/repository without .git")
        target = SSH + repo + ".git"
        if probe(["git", "ls-remote", "--get-url", target]).strip() != target:
            raise ValueError("existing Git rules redirect " + target)
        head = probe(["git", "ls-remote", "--exit-code", target, "HEAD"])
        if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\s+HEAD\s*", head):
            raise ValueError("no default commit for " + repo)
        lines.append(f'[url "{target}"]')
        for base in ("https://github.com/", "git@github.com:", "ssh://git@github.com/"):
            lines.append(f"    insteadOf = {base}{repo}.git")
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("repos", nargs="*", metavar="owner/repository")
    args = cli.parse_args()
    if not args.repos:
        print("\n".join(inventory()))
        return

    def probe(cmd):
        return subprocess.check_output(cmd, text=True, timeout=30)

    print(render(args.repos, probe))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as e:
        sys.exit(str(e))
