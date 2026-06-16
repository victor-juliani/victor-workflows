#!/usr/bin/env python3
"""Build a lightweight repository x-ray for the init skill."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".next",
    ".turbo",
    ".venv",
    ".idea",
    ".vscode",
    "node_modules",
    "dist",
    "build",
    "coverage",
    "vendor",
    "tmp",
    "temp",
    "__pycache__",
}

PRIORITY_DOC_NAMES = [
    "README.md",
    "CONTRIBUTING.md",
    "CLAUDE.md",
    "testing-strategy.md",
    "documentation-standards.md",
    "ARCHITECTURE.md",
    "DEVELOPMENT.md",
    "STACK.md",
    "SECURITY.md",
]

TECH_SIGNALS = [
    ("Node.js package", ["package.json"]),
    ("pnpm", ["pnpm-lock.yaml", "pnpm-workspace.yaml"]),
    ("npm", ["package-lock.json"]),
    ("Yarn", ["yarn.lock"]),
    ("Bun", ["bun.lockb", "bun.lock"]),
    (
        "Python",
        ["pyproject.toml", "requirements.txt", "requirements-dev.txt", "Pipfile"],
    ),
    ("Poetry", ["poetry.lock"]),
    ("Go", ["go.mod"]),
    ("Rust", ["Cargo.toml"]),
    ("Ruby", ["Gemfile"]),
    ("PHP", ["composer.json"]),
    ("Java", ["pom.xml", "build.gradle", "build.gradle.kts"]),
    (
        "Docker",
        [
            "Dockerfile",
            "docker-compose.yml",
            "docker-compose.yaml",
            "compose.yml",
            "compose.yaml",
        ],
    ),
    ("Terraform", ["main.tf", "terraform.tf"]),
    ("Nix", ["flake.nix", "default.nix"]),
    ("Make", ["Makefile"]),
    ("Just", ["justfile"]),
]

WORKFLOW_PATTERNS = {
    "draft_pr": re.compile(r"\bdraft (pr|pull request)s?\b", re.IGNORECASE),
    "linked_issue": re.compile(
        r"\b(link(ed)? issue|issue link(ed)?|closes\s+#|fixes\s+#|resolves\s+#)\b",
        re.IGNORECASE,
    ),
    "conventional_commits": re.compile(r"\bconventional commit(s)?\b", re.IGNORECASE),
    "branch_naming": re.compile(
        r"\bbranch naming\b|\bbranch strategy\b", re.IGNORECASE
    ),
    "review_gate": re.compile(
        r"\bready for review\b|\breview checklist\b|\brequired review\b", re.IGNORECASE
    ),
}

TRIVIAL_FILES = {
    ".DS_Store",
    ".gitignore",
    ".gitattributes",
    "README.md",
    "README.txt",
    "LICENSE",
    "LICENSE.md",
}

BOOTSTRAP_FILES = {
    "CLAUDE.md",
    "docs/agent-handbook.md",
    "docs/engineering-workflow.md",
    "docs/testing-strategy.md",
    "docs/documentation-standards.md",
    ".github/pull_request_template.md",
    ".gitmessage",
    ".gitmessage.txt",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/bug-report.yml",
    ".github/ISSUE_TEMPLATE/feature-request.yml",
    ".github/ISSUE_TEMPLATE/task.yml",
}

PR_TEMPLATE_CANDIDATES = [
    ".github/pull_request_template.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    "pull_request_template.md",
    "docs/pull_request_template.md",
]

COMMIT_TEMPLATE_CANDIDATES = [
    ".gitmessage",
    ".gitmessage.txt",
    ".github/commit-template.txt",
    ".github/commit_message_template.txt",
    "docs/commit-template.txt",
]


def run_command(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def walk_files(root: Path):
    for current_root, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(name for name in dirnames if name not in SKIP_DIRS)
        for filename in sorted(filenames):
            yield Path(current_root) / filename


def relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def doc_sort_key(doc_path: str):
    path = Path(doc_path)
    depth = len(path.parts)
    name = path.name
    priority = (
        PRIORITY_DOC_NAMES.index(name)
        if name in PRIORITY_DOC_NAMES
        else len(PRIORITY_DOC_NAMES)
    )
    return (depth, priority, doc_path.lower())


def collect_markdown_files(root: Path) -> list[str]:
    docs = []
    for path in walk_files(root):
        if path.suffix.lower() in {".md", ".mdx"}:
            docs.append(relative(path, root))
    docs.sort(key=doc_sort_key)
    return docs


def collect_priority_reads(docs: list[str]) -> list[str]:
    priority = []
    seen = set()

    def maybe_add(doc_path: str):
        if doc_path not in seen:
            priority.append(doc_path)
            seen.add(doc_path)

    for doc_path in docs:
        name = Path(doc_path).name
        if name in PRIORITY_DOC_NAMES:
            maybe_add(doc_path)

    for doc_path in docs:
        lowered = doc_path.lower()
        if any(
            token in lowered
            for token in ("architecture", "workflow", "adr", "design", "decision")
        ):
            maybe_add(doc_path)

    for doc_path in docs[:12]:
        maybe_add(doc_path)

    return priority


def collect_tech_signals(root: Path) -> list[dict[str, object]]:
    signals = []
    for label, candidates in TECH_SIGNALS:
        matches = [candidate for candidate in candidates if (root / candidate).exists()]
        if matches:
            signals.append({"label": label, "matches": matches})
    return signals


def find_existing_paths(root: Path, candidates: list[str]) -> list[str]:
    return [candidate for candidate in candidates if (root / candidate).exists()]


def detect_git(root: Path) -> dict[str, object]:
    git_root_cmd = run_command(["git", "rev-parse", "--show-toplevel"], root)
    is_git_repo = git_root_cmd.returncode == 0

    if not is_git_repo:
        return {
            "is_git_repo": False,
            "repo_root": str(root.resolve()),
            "branch": None,
            "remotes": [],
            "commit_template_config": None,
        }

    repo_root = Path(git_root_cmd.stdout.strip())
    branch_cmd = run_command(["git", "branch", "--show-current"], repo_root)
    remotes_cmd = run_command(["git", "remote", "-v"], repo_root)
    commit_template_cmd = run_command(
        ["git", "config", "--get", "commit.template"], repo_root
    )

    remotes = []
    seen = set()
    for line in remotes_cmd.stdout.splitlines():
        parts = line.split()
        if len(parts) < 2:
            continue
        name = parts[0]
        url = parts[1]
        pair = (name, url)
        if pair in seen:
            continue
        seen.add(pair)
        remotes.append({"name": name, "url": url})

    return {
        "is_git_repo": True,
        "repo_root": str(repo_root),
        "branch": branch_cmd.stdout.strip() or None,
        "remotes": remotes,
        "commit_template_config": commit_template_cmd.stdout.strip() or None,
    }


def collect_workflow_signals(root: Path, docs: list[str]) -> dict[str, object]:
    github_actions = []
    workflows_dir = root / ".github" / "workflows"
    if workflows_dir.exists():
        github_actions = sorted(
            relative(path, root) for path in workflows_dir.glob("*") if path.is_file()
        )

    doc_hits = {name: [] for name in WORKFLOW_PATTERNS}
    for doc_path in docs:
        path = root / doc_path
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = path.read_text(encoding="utf-8", errors="ignore")
        for name, pattern in WORKFLOW_PATTERNS.items():
            if pattern.search(text):
                doc_hits[name].append(doc_path)

    return {
        "github_actions": github_actions,
        "doc_hits": doc_hits,
    }


def collect_nontrivial_files(root: Path) -> list[str]:
    files = []
    for path in walk_files(root):
        rel = relative(path, root)
        if Path(rel).name in TRIVIAL_FILES:
            continue
        if rel in BOOTSTRAP_FILES:
            continue
        files.append(rel)
    return files


def recommend_actions(data: dict[str, object]) -> list[str]:
    git_info = data["git"]
    templates = data["templates"]
    docs = data["docs"]
    workflow = data["workflow"]
    gitignore = data["gitignore"]
    actions = []

    if not git_info["is_git_repo"]:
        actions.append(
            "Initialize Git before treating the repository as fully bootstrapped."
        )
    elif not git_info["remotes"]:
        actions.append(
            "Ask the user to create a remote and share it before assuming host-specific Git workflows."
        )

    if "docs/agent-handbook.md" not in docs["markdown_files"]:
        actions.append(
            "Create docs/agent-handbook.md as the shared onboarding layer for Claude Code."
        )

    if "docs/testing-strategy.md" not in docs["markdown_files"]:
        actions.append(
            "Create docs/testing-strategy.md and tie it to the detected stack family, suite mix, and validation commands."
        )

    if "docs/documentation-standards.md" not in docs["markdown_files"]:
        actions.append(
            "Create docs/documentation-standards.md as the canonical documentation-system guide for the repository."
        )

    if not templates["issue_templates"]:
        actions.append(
            "Create structured issue templates under .github/ISSUE_TEMPLATE/."
        )

    if not templates["pull_request_templates"]:
        actions.append(
            "Create .github/pull_request_template.md with issue linkage and validation expectations."
        )

    if not templates["commit_template_paths"]:
        actions.append(
            "Create .gitmessage.txt with a conventional-commit-friendly commit template."
        )

    if not git_info["commit_template_config"]:
        actions.append(
            "Suggest git config commit.template .gitmessage.txt after the commit template is added."
        )

    if not gitignore["present"]:
        actions.append(
            "Create .gitignore based on the detected stack and include .worktrees/."
        )
    elif not gitignore["has_worktrees_rule"]:
        actions.append(
            "Update .gitignore to cover the internal .worktrees/ directory if this repo will use worktrees."
        )

    if not workflow["github_actions"]:
        actions.append(
            "Check whether CI or automation should be documented or added; do not assume it exists."
        )

    if not any(workflow["doc_hits"].values()):
        actions.append(
            "Document draft PR, linked issue, commit convention, and validation rules in docs/engineering-workflow.md or CONTRIBUTING.md."
        )

    if not data["docs"]["priority_reads"]:
        actions.append(
            "Add a README.md or another top-level orientation document if the repo is not intentionally empty."
        )

    return actions


def build_probe(root: Path) -> dict[str, object]:
    git_info = detect_git(root)
    repo_root = Path(git_info["repo_root"])

    docs = collect_markdown_files(repo_root)
    priority_reads = collect_priority_reads(docs)
    tech_signals = collect_tech_signals(repo_root)
    workflow = collect_workflow_signals(repo_root, docs)

    templates = {
        "issue_templates": sorted(
            relative(path, repo_root)
            for path in (repo_root / ".github" / "ISSUE_TEMPLATE").glob("*")
            if path.is_file() and path.name.lower() != "config.yml"
        )
        if (repo_root / ".github" / "ISSUE_TEMPLATE").exists()
        else [],
        "issue_template_config": ".github/ISSUE_TEMPLATE/config.yml"
        if (repo_root / ".github" / "ISSUE_TEMPLATE" / "config.yml").exists()
        else None,
        "pull_request_templates": find_existing_paths(
            repo_root, PR_TEMPLATE_CANDIDATES
        ),
        "commit_template_paths": find_existing_paths(
            repo_root, COMMIT_TEMPLATE_CANDIDATES
        ),
    }

    gitignore_path = repo_root / ".gitignore"
    gitignore_text = (
        gitignore_path.read_text(encoding="utf-8", errors="ignore")
        if gitignore_path.exists()
        else ""
    )
    gitignore = {
        "present": gitignore_path.exists(),
        "path": ".gitignore" if gitignore_path.exists() else None,
        "has_worktrees_rule": bool(
            re.search(r"(^|/)\.worktrees/?$", gitignore_text, re.MULTILINE)
        ),
    }

    nontrivial_files = collect_nontrivial_files(repo_root)
    is_empty_or_near_empty = not tech_signals and len(nontrivial_files) <= 3

    data = {
        "root": str(repo_root),
        "git": git_info,
        "docs": {
            "priority_reads": priority_reads,
            "markdown_files": docs,
        },
        "tech_signals": tech_signals,
        "templates": templates,
        "gitignore": gitignore,
        "workflow": workflow,
        "is_empty_or_near_empty": is_empty_or_near_empty,
    }
    data["recommended_actions"] = recommend_actions(data)
    return data


def render_markdown_list(items: list[str], empty_message: str) -> str:
    if not items:
        return f"- {empty_message}"
    return "\n".join(f"- {item}" for item in items)


def render_probe_markdown(data: dict[str, object]) -> str:
    git_info = data["git"]
    templates = data["templates"]
    workflow = data["workflow"]

    tech_lines = [
        f"{signal['label']}: {', '.join(signal['matches'])}"
        for signal in data["tech_signals"]
    ]

    workflow_lines = []
    if workflow["github_actions"]:
        workflow_lines.append(
            "- GitHub Actions: " + ", ".join(workflow["github_actions"])
        )
    else:
        workflow_lines.append("- GitHub Actions: none found")

    for key, label in [
        ("draft_pr", "Docs mentioning draft PR"),
        ("linked_issue", "Docs mentioning linked issues"),
        ("conventional_commits", "Docs mentioning conventional commits"),
        ("branch_naming", "Docs mentioning branch naming"),
        ("review_gate", "Docs mentioning review gates"),
    ]:
        hits = workflow["doc_hits"][key]
        workflow_lines.append(f"- {label}: {', '.join(hits) if hits else 'none found'}")

    remote_lines = [
        f"{remote['name']}: {remote['url']}" for remote in git_info["remotes"]
    ]

    sections = [
        "# Repo Probe",
        "",
        "## Identity",
        f"- Root: {data['root']}",
        f"- Git repo: {'yes' if git_info['is_git_repo'] else 'no'}",
        f"- Empty or near-empty: {'yes' if data['is_empty_or_near_empty'] else 'no'}",
        f"- Current branch: {git_info['branch'] or 'none'}",
        f"- Git commit.template: {git_info['commit_template_config'] or 'not configured'}",
        "### Remotes",
        render_markdown_list(remote_lines, "none"),
        "",
        "## Priority Reads",
        render_markdown_list(data["docs"]["priority_reads"], "none found"),
        "",
        "## All Markdown Files",
        render_markdown_list(data["docs"]["markdown_files"], "none found"),
        "",
        "## Tech Signals",
        render_markdown_list(tech_lines, "none found"),
        "",
        "## Templates",
        "### Issue Templates",
        render_markdown_list(templates["issue_templates"], "none found"),
        f"- Issue template config: {templates['issue_template_config'] or 'none'}",
        "### Pull Request Templates",
        render_markdown_list(templates["pull_request_templates"], "none found"),
        "### Commit Templates",
        render_markdown_list(templates["commit_template_paths"], "none found"),
        "",
        "## Gitignore",
        f"- Present: {'yes' if data['gitignore']['present'] else 'no'}",
        f"- Path: {data['gitignore']['path'] or 'none'}",
        f"- Has .worktrees/ rule: {'yes' if data['gitignore']['has_worktrees_rule'] else 'no'}",
        "",
        "## Workflow Signals",
        "\n".join(workflow_lines),
        "",
        "## Recommended Actions",
        render_markdown_list(data["recommended_actions"], "none"),
    ]
    return "\n".join(sections)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect a repository before running the init skill."
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Repository path to inspect. Defaults to the current working directory.",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format.",
    )
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.exists():
        print(f"Path does not exist: {root}", file=sys.stderr)
        return 1
    if not root.is_dir():
        print(f"Path is not a directory: {root}", file=sys.stderr)
        return 1

    data = build_probe(root)
    if args.format == "json":
        print(json.dumps(data, indent=2))
    else:
        print(render_probe_markdown(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
