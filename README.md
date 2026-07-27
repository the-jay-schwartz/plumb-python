# python-template

An opinionated [Copier](https://copier.readthedocs.io) template for Python projects that are set up right from the first commit. Generate a project in one command and start writing code instead of wiring config.

## Why

Every new Python project starts with the same hour of plumbing: linting, type checking, tests, coverage, CI, release setup. This template does that once, correctly, so a fresh project has a working quality floor before you write a line, and stays current as the template improves.

## What each generated project includes

- **uv** for fast dependency and environment management
- **Ruff** for linting and formatting, with the `S` security rules enabled
- **Pyright** for type checking
- **pytest** with a coverage gate that fails CI below a threshold you set
- **pip-audit** for known-CVE scanning, plus hallucinated-package detection
- **GitHub Actions CI** with hardened defaults and a locked lockfile
- **Release Please** and OIDC trusted publishing to PyPI, ready when you tag a release
- **Mutation testing** (cosmic-ray) to check the tests actually catch bugs, not just run
- **Dependabot** for weekly dependency and Actions updates
- **`AGENTS.md` and `CLAUDE.md`** so coding agents follow the project's conventions
- A **`just`** task runner, so `just check` runs the entire floor

## Quick start

Requires [uv](https://docs.astral.sh/uv/), [Copier](https://copier.readthedocs.io), and optionally [just](https://github.com/casey/just).

    copier copy gh:the-jay-schwartz/python-template my-project
    cd my-project
    uv sync
    just check

## Keeping projects up to date

Generated projects stay linked to this template. When it improves, pull the changes forward from inside a project:

    copier update

## License

MIT
