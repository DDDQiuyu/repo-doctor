# 🩺 repo-doctor

**Lightweight automated health diagnostics for open-source repos.**

repo-doctor is a toolkit that helps solo maintainers keep their repositories healthy by automating the three biggest pain points: **issue triage**, **PR review**, and **documentation sync**.

[![CI](https://github.com/DDDQiuyu/repo-doctor/actions/workflows/ci.yml/badge.svg)](https://github.com/DDDQiuyu/repo-doctor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

## Why I built this

As a solo open-source maintainer, I found myself spending hours every week on the same three things:

1. **Triaging new issues** — reading every report, guessing the category, writing the "thanks, can you provide more details?" reply.
2. **Reviewing PR descriptions** — half the PRs I received had one-sentence descriptions with no linked issue, no testing notes, no context.
3. **Keeping docs in sync** — I'd merge a feature, forget to update the README, and a month later users couldn't find it.

I wanted a lightweight, GitHub Actions-native solution that just works. No heavy platform, no SaaS dependency — just Python scripts and the OpenAI API. That's **repo-doctor**.

## Features

### 🏷️ Issue Triage (`issue-triage.yml`)
- Automatically classifies new issues into `bug`, `feature`, `question`, `documentation`, or `other`
- Applies recommended labels
- Posts a friendly first response (and only if no one has commented yet)

### 📝 PR Doctor (`pr-doctor.yml`)
- Checks PR descriptions are at least 50 characters
- Detects missing issue links (`fixes/closes/resolves #NNN`)
- Checks for testing instructions
- If the description is too short, Codex reads the diff and **generates a summary** for you

### 📄 Doc Guard (`doc-guard.yml`)
- Detects when code files change but documentation files don't
- Posts a friendly reminder comment on the PR
- Covers Python, JavaScript, TypeScript, Go, Rust, Java, C/C++, and more

## Quick Start

### 1. Set up secrets

Add these to your GitHub repository **Settings → Secrets and variables → Actions**:

| Secret | Description |
|--------|-------------|
| `OPENAI_API_KEY` | Your OpenAI API key |

Optional variable:

| Variable | Default | Description |
|----------|---------|-------------|
| `CODEX_MODEL` | `codex-latest` | Override the Codex model |

### 2. Copy the workflows

Copy `.github/workflows/issue-triage.yml`, `pr-doctor.yml`, and `doc-guard.yml` into your repository's `.github/workflows/` directory.

### 3. Install the package (optional)

If you want to use the library directly:

```bash
pip install git+https://github.com/DDDQiuyu/repo-doctor.git
```

Or clone and install locally:

```bash
git clone https://github.com/DDDQiuyu/repo-doctor.git
cd repo-doctor
pip install -e ".[dev]"
```

### 4. Run locally

```bash
# Triage an issue
python scripts/triage.py 42

# Lint a PR
python scripts/pr_lint.py 12

# Check docs for a PR
python scripts/doc_check.py 12
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| Runtime | Python 3.11+ |
| GitHub API | [PyGithub](https://github.com/PyGithub/PyGithub) |
| AI | [OpenAI Codex API](https://platform.openai.com/docs) (Chat Completions) |
| CI/CD | GitHub Actions |
| Testing | pytest + unittest.mock |
| Linting | ruff, black |

## Project Structure

```
repo-doctor/
├── .github/workflows/
│   ├── issue-triage.yml
│   ├── pr-doctor.yml
│   └── doc-guard.yml
├── scripts/
│   ├── triage.py
│   ├── pr_lint.py
│   └── doc_check.py
├── src/repo_doctor/
│   ├── config.py
│   ├── codex_client.py
│   ├── github_client.py
│   ├── triage/classifier.py
│   ├── pr/linter.py
│   └── doc/sync_checker.py
├── tests/
│   ├── test_triage.py
│   └── test_pr.py
├── pyproject.toml
├── README.md
├── README.zh.md
├── CONTRIBUTING.md
└── LICENSE
```

## License

MIT © [DDDQiuYu](https://github.com/DDDQiuyu)
