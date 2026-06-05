"""PyGithub wrapper providing high-level convenience methods."""

from __future__ import annotations

import logging

from github import Auth, Github
from github.File import File
from github.GithubException import GithubException
from github.Issue import Issue
from github.PullRequest import PullRequest

from repo_doctor.config import GITHUB_TOKEN

logger = logging.getLogger(__name__)


class GitHubClient:
    """Thin wrapper around PyGithub with repo-doctor-specific helpers."""

    def __init__(self, token: str | None = None) -> None:
        self._token = token or GITHUB_TOKEN
        if not self._token:
            raise ValueError("GITHUB_TOKEN is not set")
        self._gh = Github(auth=Auth.Token(self._token))

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def get_issue(self, repo_name: str, issue_number: int) -> Issue:
        """Fetch a single issue by repository full-name and number.

        Raises GithubException on API errors (auth, not found, rate limit).
        """
        try:
            return self._gh.get_repo(repo_name).get_issue(number=issue_number)
        except GithubException:
            logger.exception("Failed to get issue #%d from %s", issue_number, repo_name)
            raise

    def get_pull_request(self, repo_name: str, pr_number: int) -> PullRequest:
        """Fetch a single pull request by repository full-name and number.

        Raises GithubException on API errors (auth, not found, rate limit).
        """
        try:
            return self._gh.get_repo(repo_name).get_pull(number=pr_number)
        except GithubException:
            logger.exception("Failed to get PR #%d from %s", pr_number, repo_name)
            raise

    def get_pr_files(self, repo_name: str, pr_number: int) -> list[File]:
        """Return the list of files changed in a pull request.

        Returns an empty list on recoverable errors.
        """
        pr = self.get_pull_request(repo_name, pr_number)
        try:
            return list(pr.get_files())
        except GithubException:
            logger.exception("Failed to get files for PR #%d", pr_number)
            return []
