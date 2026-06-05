"""Tests for the GitHub client."""

from unittest.mock import MagicMock, patch

import pytest
from github.GithubException import BadCredentialsException, GithubException

import repo_doctor.github_client as gh_mod
from repo_doctor.github_client import GitHubClient


class TestGitHubClient:
    """Test the GitHub API client wrapper."""

    def test_init_requires_token_when_not_set(self):
        gh_mod.GITHUB_TOKEN = ""
        with pytest.raises(ValueError, match="GITHUB_TOKEN"):
            GitHubClient()

    def test_init_with_env_token(self):
        gh_mod.GITHUB_TOKEN = "ghp_test"
        client = GitHubClient()
        assert client._token == "ghp_test"

    def test_init_with_explicit_token(self):
        client = GitHubClient(token="ghp_explicit")
        assert client._token == "ghp_explicit"

    def test_get_issue(self):
        gh_mod.GITHUB_TOKEN = "ghp_test"
        client = GitHubClient()

        mock_issue = MagicMock()
        mock_issue.title = "Test issue"
        mock_repo = MagicMock()
        mock_repo.get_issue.return_value = mock_issue

        with patch.object(client._gh, "get_repo", return_value=mock_repo):
            result = client.get_issue("owner/repo", 1)
            assert result.title == "Test issue"
            mock_repo.get_issue.assert_called_once_with(number=1)

    def test_get_issue_propagates_github_exception(self):
        gh_mod.GITHUB_TOKEN = "ghp_test"
        client = GitHubClient()

        mock_repo = MagicMock()
        mock_repo.get_issue.side_effect = BadCredentialsException(401, "Bad credentials", None)

        with patch.object(client._gh, "get_repo", return_value=mock_repo), pytest.raises(GithubException):
            client.get_issue("owner/repo", 1)

    def test_get_pr_files_returns_empty_on_error(self):
        gh_mod.GITHUB_TOKEN = "ghp_test"
        client = GitHubClient()

        mock_pr = MagicMock()
        mock_pr.get_files.side_effect = BadCredentialsException(401, "Bad credentials", None)
        mock_repo = MagicMock()
        mock_repo.get_pull.return_value = mock_pr

        with patch.object(client._gh, "get_repo", return_value=mock_repo):
            result = client.get_pr_files("owner/repo", 1)
            assert result == []
