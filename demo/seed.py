#!/usr/bin/env python3
"""Replay the frozen inputs into an empty GitHub repository you own.

Requires Git, GitHub CLI with push and pull-request permissions, and Python 3.9+.
The destination must already exist. Deliberately leaves all PRs open.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

SOURCE = "https://github.com/MergetAI/flask-queue-demo.git"


def run(command, cwd=None):
    return subprocess.check_output(command, cwd=cwd, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", help="owner/repository, already created and empty")
    parser.add_argument("--source", default=SOURCE, help="Git URL of a seeded copy")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.destination):
        parser.error("use an owner/repository name")
    with tempfile.TemporaryDirectory() as directory:
        repo = Path(directory) / "source"
        target = run(["gh", "repo", "view", args.destination, "--json", "url", "--jq", ".url"]) + ".git"
        if run(["git", "ls-remote", "--heads", target]):
            parser.error("destination has branches; use a new empty repository")
        run(["git", "init", "--bare", str(repo)])
        run(["git", "fetch", "--no-tags", args.source,
             "refs/heads/demo-inputs:refs/heads/demo-inputs",
             "refs/tags/demo/*:refs/tags/demo/*"], repo)
        manifest = json.loads(run(["git", "show", "demo-inputs:demo/frozen.json"], repo))
        changes = manifest["pull_requests"]
        refs = ["refs/tags/demo/target:refs/heads/main", "refs/heads/demo-inputs:refs/heads/demo-inputs", "refs/tags/demo/*:refs/tags/demo/*"]
        for change in changes:
            tag = f"refs/tags/demo/pr-{change['id']:02d}"
            if run(["git", "rev-parse", tag], repo) != change["head"]:
                parser.error(f"frozen tag differs for input {change['id']}")
            refs.append(f"{tag}:refs/heads/{change['branch']}")
        run(["git", "push", "--atomic", target, *refs], repo)
        run(["gh", "repo", "edit", args.destination, "--default-branch", "main"])
        for change in changes:
            body = (f"Replay input **{change['id']:02d}** · {change['area']}.\n\n"
                    f"{change['intent']}\n\nAcceptance test: `{change['test']}`.\n\n"
                    f"Patch provenance: {change['provenance']}")
            print(run(["gh", "pr", "create", "-R", args.destination, "--base", "main",
                       "--head", change["branch"], "--title", change["title"], "--body-file", 
                       write_body(Path(directory), body)]), flush=True)


def write_body(directory, body):
    path = directory / "pr-body.md"
    path.write_text(body + "\n", encoding="utf-8")
    return str(path)


if __name__ == "__main__":
    main()
