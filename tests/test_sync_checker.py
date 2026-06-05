"""Tests for the documentation sync checker."""

from unittest.mock import MagicMock

import repo_doctor.github_client as gh_mod
from repo_doctor.doc.sync_checker import BOT_SIGNATURE, DocSyncChecker
from repo_doctor.github_client import GitHubClient


def _make_gh():
    gh_mod.GITHUB_TOKEN = "ghp_test"
    return GitHubClient()


class TestDocSyncChecker:
    """Test the doc sync checker module."""

    def test_code_only_no_docs_triggers_warning(self):
        gh = _make_gh()
        mock_file = MagicMock()
        mock_file.filename = "src/main.py"
        gh.get_pr_files = MagicMock(return_value=[mock_file])

        checker = DocSyncChecker(gh, "owner/repo")
        result = checker.check(1)

        assert result["needs_docs"] is True
        assert result["code_files"] == ["src/main.py"]
        assert result["doc_files"] == []

    def test_code_with_docs_no_warning(self):
        gh = _make_gh()
        mock_py = MagicMock()
        mock_py.filename = "src/main.py"
        mock_doc = MagicMock()
        mock_doc.filename = "README.md"
        gh.get_pr_files = MagicMock(return_value=[mock_py, mock_doc])

        checker = DocSyncChecker(gh, "owner/repo")
        result = checker.check(1)

        assert result["needs_docs"] is False

    def test_docs_only_no_warning(self):
        gh = _make_gh()
        mock_doc = MagicMock()
        mock_doc.filename = "CHANGELOG.md"
        gh.get_pr_files = MagicMock(return_value=[mock_doc])

        checker = DocSyncChecker(gh, "owner/repo")
        result = checker.check(1)

        assert result["needs_docs"] is False

    def test_skips_comment_when_already_posted(self):
        gh = _make_gh()
        mock_file = MagicMock()
        mock_file.filename = "src/main.go"
        gh.get_pr_files = MagicMock(return_value=[mock_file])

        mock_comment = MagicMock()
        mock_comment.body = f"Automated reminder by {BOT_SIGNATURE}"
        mock_pr = MagicMock()
        mock_pr.get_issue_comments.return_value = [mock_comment]
        mock_pr.user.login = "testuser"
        gh.get_pull_request = MagicMock(return_value=mock_pr)

        checker = DocSyncChecker(gh, "owner/repo")
        result = checker.check(1)

        assert result["needs_docs"] is True
        assert result["commented"] is False
        mock_pr.create_issue_comment.assert_not_called()
