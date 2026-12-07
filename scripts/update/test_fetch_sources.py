"""Tests for fetch_sources.py: commit sources, per-source keywords and caps. Run: python -m unittest discover scripts/update"""
import json, pathlib, subprocess, sys, tempfile, unittest

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import fetch_sources  # noqa: E402


def commit(sha, msg, date):
    return {"sha": sha, "html_url": f"https://github.com/openssh/openssh-portable/commit/{sha}",
            "commit": {"message": msg, "committer": {"date": date}}}


class Commits(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        commits = [
            commit("a1", "ssh-keygen: make ECDSA P-384 the default key type\n\nInstead of Ed25519.", "2026-12-03T10:00:00Z"),
            commit("b2", "Fix typo in manual page", "2026-12-04T10:00:00Z"),
            commit("c3", "Add ssh-mldsa87-p384 hybrid signature support", "2026-12-05T10:00:00Z"),
            commit("d4", "remove obsolete compat code", "2026-11-01T10:00:00Z"),  # outside window
        ]
        (self.tmp / "commits.json").write_text(json.dumps(commits))
        self.sources = self.tmp / "sources.json"
        self.sources.write_text(json.dumps({
            "window_days": 8, "keywords": "post-quantum",
            "sources": [{"name": "OpenSSH development tree", "type": "github_commits", "repo": "openssh/openssh-portable",
                         "fixture": str(self.tmp / "commits.json"), "kind": "software", "filter": True,
                         "keywords": r"mldsa|p-?384|\bdefault\b|\bremov", "max_items": 5}]}))

    def run_fetch(self, *extra):
        out = self.tmp / "cand.json"
        subprocess.run([sys.executable, str(HERE / "fetch_sources.py"), "--sources", str(self.sources), "--out", str(out),
                        "--now", "2026-12-07T06:00:00+00:00", *extra], check=True, capture_output=True)
        return json.loads(out.read_text())

    def test_parse_commit_message(self):
        items = fetch_sources.parse_commits((self.tmp / "commits.json").read_bytes())
        self.assertEqual(items[0]["title"], "ssh-keygen: make ECDSA P-384 the default key type")
        self.assertEqual(items[0]["summary"], "Instead of Ed25519.")
        self.assertTrue(items[0]["url"].endswith("/a1"))

    def test_source_keywords_and_window(self):
        got = self.run_fetch()
        titles = [i["title"] for i in got["items"]]
        self.assertEqual(titles, ["ssh-keygen: make ECDSA P-384 the default key type", "Add ssh-mldsa87-p384 hybrid signature support"])
        self.assertEqual(got["errors"], [])
        self.assertEqual({i["source"] for i in got["items"]}, {"OpenSSH development tree"})

    def test_max_items(self):
        cfg = json.loads(self.sources.read_text())
        cfg["sources"][0]["max_items"] = 1
        self.sources.write_text(json.dumps(cfg))
        self.assertEqual(len(self.run_fetch()["items"]), 1)

    def test_real_sources_file_is_valid(self):
        import re
        cfg = json.loads((HERE / "sources.json").read_text())
        re.compile(cfg["keywords"])
        for s in cfg["sources"]:
            if s.get("keywords"):
                re.compile(s["keywords"])
            self.assertTrue(s.get("url") or (s.get("type") == "github_commits" and s.get("repo")), s["name"])


if __name__ == "__main__":
    unittest.main()
