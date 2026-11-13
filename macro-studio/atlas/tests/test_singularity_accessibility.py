import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "singularity" / "index.html"


class SingularityAccessibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = PAGE.read_text(encoding="utf-8")

    def test_landmarks_and_skip_link_exist(self):
        for token in ('<header>', '<nav aria-label="Primary navigation">', '<main id="main">', '<footer>', 'href="#main"'):
            self.assertIn(token, self.html)

    def test_heading_structure_and_live_region_exist(self):
        self.assertIn('<h1>Woven Singularity</h1>', self.html)
        self.assertIn('aria-live="polite"', self.html)
        self.assertIn('aria-atomic="true"', self.html)

    def test_external_workspace_links_are_isolated(self):
        self.assertGreaterEqual(self.html.count('target="_blank" rel="noopener noreferrer"'), 3)
        self.assertNotIn('<iframe', self.html.lower())

    def test_chromevox_smoke_instructions_are_visible(self):
        self.assertIn('ChromeVox / keyboard smoke check', self.html)
        self.assertIn('Ctrl', self.html)
        self.assertIn('Tab', self.html)


if __name__ == "__main__":
    unittest.main()
