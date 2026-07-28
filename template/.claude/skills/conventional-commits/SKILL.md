---
name: conventional-commits
description: Write and validate git commit messages in Conventional Commits format for this project. Use whenever creating a commit, writing a commit message, or reviewing one before it's made. Release Please depends on this format to determine version bumps.
---

# Conventional Commits

This project's release automation (Release Please) parses commit messages on
the default branch to decide the next version. A commit that doesn't follow
this format either triggers the wrong release or no release at all.

## Format

    <type>[optional scope]: <description>

    [optional body]

    [optional footer(s)]

## Types that affect the release

| Type | Release |
|---|---|
| `fix:` | patch |
| `feat:` | minor |
| `feat!:` or a footer `BREAKING CHANGE: ...` | major |
| `docs:`, `style:`, `refactor:`, `perf:`, `test:`, `build:`, `ci:`, `chore:`, `revert:` | no release |

## Rules

- Type is lowercase.
- Description starts lowercase, imperative mood ("add", not "added" or "adds").
- No period at the end of the subject line.
- Subject line under 100 characters.
- Breaking changes use `!` after the type/scope, or a `BREAKING CHANGE:` footer — pick one, don't rely on both silently agreeing.
- Scope is optional, useful when a change is clearly confined to one area: `fix(cli): handle empty stdin`.

## Before proposing a commit

1. Run `git status` and `git diff --staged` — do not guess at what changed.
2. Group unrelated changes into separate commits rather than one broad commit.
3. State the type honestly. A refactor with no behavior change is `refactor:`, not `fix:`, even if a bug hunt is what prompted it.

## Enforcement

A `commit-msg` hook validates this format locally (see `lefthook.yml` and
`scripts/check_commit_msg.py`). CI also lints the PR title on every pull
request, since a squash-merge uses the PR title as the final commit message
that Release Please will actually read.
