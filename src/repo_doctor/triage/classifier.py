"""Issue triage: classify, label, and auto-respond to new issues."""

from __future__ import annotations

import json
import logging
from typing import Any

from github.GithubException import GithubException

from repo_doctor.codex_client import CodexClient
from repo_doctor.github_client import GitHubClient

logger = logging.getLogger(__name__)

PROMPT_TEMPLATE = """
You are an open-source issue triage assistant. Analyse the following issue
and return a JSON object with exactly these keys:

- category: one of "bug", "feature", "question", "documentation", "other"
- labels: a list of 1-3 recommended GitHub labels (lowercase, hyphenated)
- response: a friendly first-response message (max 200 words). Acknowledge
the reporter, confirm the category, and if it is a bug, ask for a minimal
reproduction. If it is a feature request, thank them and note that PRs are
welcome.

Return ONLY the JSON object, no markdown fences, no extra text.

Issue title: {title}
Issue body:
{body}
"""


class IssueTriage:
    """Classify new issues with Codex, apply labels, and post a first response."""

    def __init__(self, gh: GitHubClient, codex: CodexClient, repo_name: str) -> None:
        self._gh = gh
        self._codex = codex
        self._repo_name = repo_name

    def triage(self, issue_number: int) -> dict[str, Any]:
        """Run the full triage pipeline on an issue.

        Returns a dict with ``category``, ``labels``, ``response``, and
        ``labeled`` / ``commented`` booleans.
        """
        issue = self._gh.get_issue(self._repo_name, issue_number)
        title = issue.title
        body = issue.body or ""

        # 1. Ask Codex to classify
        raw = self._codex.chat(
            [
                {
                    "role": "user",
                    "content": PROMPT_TEMPLATE.format(title=title, body=body),
                }
            ]
        )
        if not raw:
            logger.warning("Codex returned empty response for issue #%d", issue_number)
            return {
                "category": "other",
                "labels": [],
                "response": "",
                "labeled": False,
                "commented": False,
            }

        result = self._parse_codex_output(raw)

        # 2. Apply labels
        try:
            labels = result.get("labels", [])
            if labels:
                issue.add_to_labels(*labels)
                result["labeled"] = True
            else:
                result["labeled"] = False
        except GithubException:
            logger.exception("Failed to add labels to issue #%d", issue_number)
            result["labeled"] = False

        # 3. Post first response if there are no comments yet
        result["commented"] = False
        try:
            if issue.comments == 0:
                response_text = result.get("response", "")
                if response_text:
                    issue.create_comment(response_text)
                    result["commented"] = True
        except GithubException:
            logger.exception("Failed to comment on issue #%d", issue_number)

        return result

    @staticmethod
    def _parse_codex_output(raw: str) -> dict[str, Any]:
        """Best-effort JSON parse from Codex output."""
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Try to extract JSON if Codex wrapped it in markdown fences
            for line in raw.splitlines():
                stripped = line.strip()
                if stripped.startswith("{") or stripped.startswith("["):
                    try:
                        return json.loads(stripped)
                    except json.JSONDecodeError:
                        pass

            logger.warning("Codex returned non-JSON output: %s", raw[:200])
            return {
                "category": "other",
                "labels": [],
                "response": "",
            }
