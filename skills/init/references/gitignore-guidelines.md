# Gitignore Guidelines

Use this guide when `init` needs to create or update `.gitignore`.

## Principles

- Build `.gitignore` from the detected stack and current repo tooling.
- Keep existing comments and organization when the repo already has a curated file.
- Avoid huge boilerplate templates that ignore ecosystems the repo does not use.
- Ignore local worktree directories when the repo uses the internal `.worktrees/` convention.

## Always Consider

- `.DS_Store`
- `.env`
- `.env.*`
- `!.env.example`
- `.worktrees/`

Keep `!.env.example` only when the repo actually ships an example env file.

## Stack-Specific Signals

### Node.js

Usually consider:

- `node_modules/`
- `dist/`
- `build/`
- `coverage/`
- `.next/`
- `.turbo/`
- `.vite/`
- `.cache/`

### Python

Usually consider:

- `__pycache__/`
- `*.py[cod]`
- `.pytest_cache/`
- `.mypy_cache/`
- `.ruff_cache/`
- `.venv/`
- `venv/`
- `dist/`
- `build/`

### Go

Usually consider:

- `bin/`
- `.coverprofile`

### Rust

Usually consider:

- `target/`

### Java and Kotlin

Usually consider:

- `build/`
- `.gradle/`
- `out/`
- `target/`

### Ruby

Usually consider:

- `.bundle/`
- `log/`
- `tmp/`
- `vendor/bundle/`

## Tooling and Local Workflow

Also consider repo-local tools that create noise:

- coverage reports
- generated SDKs or codegen outputs that are not meant to be committed
- local databases such as `*.sqlite` when they are development-only
- editor directories like `.idea/` or `.vscode/` if the repo does not intentionally commit them

## Review Rules

Before changing `.gitignore`, verify:

- whether the repo intentionally commits lockfiles, fixtures, codegen outputs, or editor settings
- whether any current ignored paths should actually be tracked
- whether `.worktrees/` is already covered indirectly by a broader ignore rule

Prefer a small, justified diff over a giant pasted template.
