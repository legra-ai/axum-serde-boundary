"""Dependabot merges must use the dedicated App without release authority."""
from pathlib import Path
import unittest


class DependabotPolicyTests(unittest.TestCase):
    def test_dedicated_merge_identity(self):
        root = Path(__file__).resolve().parents[1]
        path = root / ".github/workflows/dependabot-merge.yml"
        self.assertTrue(path.exists(), "A trusted completed-CI handler is required")
        workflow = path.read_text()
        self.assertNotIn("secrets.RELEASE_WRITER_APP_", workflow)
        self.assertIn("app-id: ${{ secrets.RELEASE_MERGER_APP_ID }}", workflow)
        self.assertIn("private-key: ${{ secrets.RELEASE_MERGER_APP_KEY }}", workflow)
        action = workflow.split("merge-tested-dependabot@", 1)[1]
        self.assertIn("app-id: ${{ secrets.RELEASE_MERGER_APP_ID }}", action)
        self.assertIn("workflow_run:", workflow)
        self.assertNotIn("pull_request_target:", workflow)


class SharedActionsGroup(unittest.TestCase):
    def test_shared_revisions_precede_semver_filter(self):
        config = (Path(__file__).resolve().parents[1] / ".github/dependabot.yml").read_text()
        actions = config.split("package-ecosystem: github-actions", 1)[1]
        self.assertIn("groups:", actions)
        groups = actions.split("groups:", 1)[1]
        self.assertIn("shared-policy:", groups)
        shared = groups.split("shared-policy:", 1)[1].split("compatible-updates:", 1)[0]
        self.assertIn("applies-to: version-updates", shared)
        self.assertIn('patterns: ["legra-ai/github-actions*"]', shared)
        self.assertNotIn("update-types:", shared)
        self.assertIn("applies-to: security-updates", groups)


if __name__ == "__main__":
    unittest.main()
