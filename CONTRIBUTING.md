# Contributing to repo-doctor

Thanks for your interest in contributing! 🎉

## Getting Started

1. **Fork** the repository and clone it locally.
2. Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

3. Install dev dependencies:

```bash
pip install -e ".[dev]"
```

4. Make your changes on a new branch.

## Code Style

- We use **black** for formatting (line-length=120) and **ruff** for linting.
- Run checks before committing:

```bash
black src tests scripts
ruff check src tests scripts
```

## Testing

```bash
pytest -v
```

All new features should include tests. We use `unittest.mock` — no external mocking framework needed.

## Pull Request Checklist

- [ ] PR description explains **what** and **why**
- [ ] Includes a linked issue (`fixes #NNN`)
- [ ] Tests pass locally
- [ ] Formatting and linting pass
- [ ] Documentation is updated if needed

## Project Structure

```
src/repo_doctor/
├── config.py          # Environment variable loading
├── codex_client.py    # OpenAI API wrapper
├── github_client.py   # PyGithub wrapper
├── triage/            # Issue classification & auto-response
├── pr/                # PR description linting & AI summarization
└── doc/               # Documentation sync checking
```

## Questions?

Open an issue — we'll triage it automatically 😉

Happy contributing!
