import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# The organization was renamed from apollo-theme to apollo-dev-tools. Its old site URL is dead, and its old
# repository URLs are only redirects that end if someone else takes the name.
OLD_ORGANIZATION = re.compile(
    r"apollo-theme\.github\.io"
    r"|(?:github|githubusercontent)\.com/apollo-theme(?![\w-])"
    r"|(?<![\w./-])apollo-theme/apollo-(?:theme|palette)(?![\w-])"
    r"|/apollo-theme/apollo-(?:theme|palette)(?![\w-])"
)
# Dated plans, and the one-time migration tools whose text must match already published releases.
HISTORY = (
    "docs/plans/", "docs/specs/", "tests/fixtures/releases/", "tests/test_organization.py",
    "scripts/delete_repos.py", "scripts/migration.py", "scripts/restore_releases.py", "scripts/verify_migration.py",
    "tests/test_delete_repos.py", "tests/test_restore_releases.py", "tests/test_verify_migration.py",
)


class OrganizationTests(unittest.TestCase):
    def test_nothing_points_at_the_old_organization(self):
        listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True).stdout
        stale = []
        for name in listed.decode("utf-8").split("\0"):
            if not name or name.startswith(HISTORY):
                continue
            text = (ROOT / name).read_bytes().decode("utf-8", "replace")
            stale += [f"{name}: {match}" for match in sorted(set(OLD_ORGANIZATION.findall(text)))]
        self.assertEqual([], stale)

    def test_pattern_separates_old_links_from_new_links_and_local_paths(self):
        for old in (
            "https://apollo-theme.github.io/#app-bat", "https://github.com/apollo-theme", "github.com/apollo-theme/.github",
            "https://raw.githubusercontent.com/apollo-theme/x/main/a.svg", '"apollo-theme/apollo-theme"',
            "img.shields.io/github/license/apollo-theme/apollo-theme?style=flat",
        ):
            self.assertRegex(old, OLD_ORGANIZATION)
        for current in (
            "https://apollo-dev-tools.github.io/", "https://github.com/apollo-dev-tools/apollo-theme",
            "$HOME/.config/apollo-theme/bat/Apollo.tmTheme", "dist/apollo-theme.vsix", "apollo-dev-tools/apollo-theme",
        ):
            self.assertNotRegex(current, OLD_ORGANIZATION)


if __name__ == "__main__":
    unittest.main()
