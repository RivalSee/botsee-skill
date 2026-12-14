import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "gsc_harvest",
    Path(__file__).resolve().parents[1] / "skills/search-console-harvest/gsc_harvest.py",
)
gsc_harvest = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gsc_harvest)


def row(page, query, impressions, clicks, position):
    return {"keys": [page, query], "impressions": impressions, "clicks": clicks, "position": position}


class RankPagesTest(unittest.TestCase):
    def test_keeps_striking_distance_pages_sorted_by_impressions(self):
        rows = [
            row("/top", "a", 500, 100, 1.5),        # already ranks top 3: skip
            row("/near", "b", 300, 3, 6.0),
            row("/near", "c", 100, 1, 10.0),
            row("/bigger", "d", 900, 9, 12.0),
            row("/deep", "e", 800, 0, 45.0),        # too deep to move: skip
            row("/tiny", "f", 10, 0, 8.0),          # below min impressions: skip
        ]

        pages = gsc_harvest.rank_pages(rows, min_impressions=50, top=10)

        self.assertEqual([p["page"] for p in pages], ["/bigger", "/near"])
        near = pages[1]
        self.assertEqual(near["impressions"], 400)
        self.assertEqual(near["clicks"], 4)
        self.assertEqual(near["position"], 7.0)  # impression-weighted
        self.assertEqual([q["query"] for q in near["queries"]], ["b", "c"])

    def test_limits_to_top_n(self):
        rows = [row(f"/p{i}", "q", 100 + i, 0, 8.0) for i in range(5)]

        pages = gsc_harvest.rank_pages(rows, min_impressions=50, top=2)

        self.assertEqual([p["page"] for p in pages], ["/p4", "/p3"])


class ListSitesTest(unittest.TestCase):
    def test_skips_unverified_properties(self):
        entries = {"siteEntry": [
            {"siteUrl": "sc-domain:a.com", "permissionLevel": "siteOwner"},
            {"siteUrl": "https://b.com/", "permissionLevel": "siteUnverifiedUser"},
            {"siteUrl": "sc-domain:c.ai", "permissionLevel": "siteFullUser"},
        ]}
        with patch.object(gsc_harvest, "api_request", return_value=entries):
            self.assertEqual(gsc_harvest.list_sites(), ["sc-domain:a.com", "sc-domain:c.ai"])


class RepoForTest(unittest.TestCase):
    SITE_MAP = {
        "https://example.com/": "~/dev/example",
        "https://example.com/blog/": "~/dev/example-blog",
    }

    def test_longest_prefix_wins_and_www_is_ignored(self):
        home = str(Path("~/dev").expanduser())
        self.assertEqual(gsc_harvest.repo_for("https://www.example.com/blog/post", self.SITE_MAP), f"{home}/example-blog")
        self.assertEqual(gsc_harvest.repo_for("https://example.com/pricing", self.SITE_MAP), f"{home}/example")

    def test_unmapped_page_has_no_repo(self):
        self.assertIsNone(gsc_harvest.repo_for("https://other.com/", self.SITE_MAP))


if __name__ == "__main__":
    unittest.main()
