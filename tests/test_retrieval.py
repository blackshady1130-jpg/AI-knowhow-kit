"""Real-corpus checks. Run python -B -m tests.test_retrieval to compare the two routes."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/search.py"

# Known relevant Notes, not exhaustive relevance labels. Each tuple is one query.
CASES = [
    (("Manus",), {432, 558}),
    (("KV Cache",), {534}),
    (("Claude Code",), {250}),
    (("AGENTS.md",), {179, 180}),
    (("SkillFlow",), {244}),
    (("隐喻率",), {432}),
    (("Build to Delete",), {206}),
    (("Manus", "评测"), {432, 558}),
    (("按结果付费",), {321}),
    (("Claude Code", "时间戳"), {250}),
    (("Manus", "重新加载页面"), {558}),
    (("Prompt Caching",), {250}),
]


def search(*args):
    if not SCRIPT.is_file():
        raise AssertionError("Local retrieval CLI is missing")
    result = subprocess.run([sys.executable, "-X", "utf8", "-B", str(SCRIPT), "--json", *args],
                            cwd=ROOT, capture_output=True, encoding="utf-8")
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def compare():
    """Same literal terms, same Notes snapshot and cutoff as the old PowerShell example."""
    source = ROOT / "notes/AI行业扫描_keywords.jsonl"
    rows = [json.loads(line) for line in source.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    fields = [(r["id"], " ".join([r["title"], *r["keywords"], r["why"] or ""]).casefold())
              for r in rows]
    for query, targets in CASES:
        old = [i for i, text in fields if all(q.casefold() in text for q in query)][:8]
        new = [r["id"] for r in search("--source", "notes", *query)]
        yield query, targets, old, new


class RetrievalTests(unittest.TestCase):
    def test_known_notes_in_top_eight(self):
        for query, targets, _, new in compare():
            with self.subTest(query=query):
                self.assertTrue(targets <= set(new), new)

    def test_body_evidence_is_locatable(self):
        for entity, term, target in [("Manus", "重新加载页面", 558), ("Claude Code", "时间戳", 250)]:
            with self.subTest(term=term):
                self.assertEqual(search(entity, term, "--source", "notes", "--fulltext", "never"), [])
                hit = next(r for r in search(entity, term) if r["id"] == target)
                evidence = hit["evidence"]
                lines = (ROOT / evidence["path"]).read_text(encoding="utf-8-sig").splitlines()
                self.assertIn(term, lines[evidence["line"] - 1])
                self.assertIn(term, evidence["snippet"])

    def test_force_fulltext_checks_index_hits_too(self):
        results = search("Manus", "隐喻率", "--fulltext", "always", "--source", "notes")
        hit = next(r for r in results if r["id"] == 432)
        self.assertIn("隐喻率", hit.get("evidence", {}).get("snippet", ""))
        self.assertIn(511, {r["id"] for r in results})

    def test_abstract_and_unknown_id(self):
        self.assertEqual(search("179")[0]["files"][0]["state"], "abstract")
        self.assertEqual(search("bm-999999"), [])

    def test_dedup_keeps_source_ids(self):
        for q, note, related in [("SkillFlow", 244, {"bm-000840", "bm-000847"}),
                                 ("Build to Delete", 206, {"bm-000772"})]:
            hits = search(q)
            hit = next(r for r in hits if r["id"] == note)
            self.assertTrue(related <= set(hit["related"]))
            self.assertFalse(related.intersection(r["id"] for r in hits))

    def test_stronger_bookmark_title_keeps_author_comment(self):
        hits = search("Stanford", "--detail")
        note = next((h for h in hits if h["id"] == 236), None)
        self.assertIsNotNone(note)
        self.assertIn("bm-000812", note["related"])
        self.assertNotIn("bm-000812", [r["id"] for r in hits])
        self.assertTrue(note["why"])

    def test_id_and_source_boundaries(self):
        self.assertEqual(search("bm-000008")[0]["status"], "hold")
        self.assertEqual(search("#558", "--source", "bookmarks"), [])
        self.assertEqual(search("bm-000772")[0]["files"][0]["path"].split("/")[-1][:4], "0819")
        self.assertIn("中间研究笔记", search("#558", "--detail")[0]["why"])
        self.assertEqual(search("Manus", "--source", "notes", "--since", "2026-12",
                                "--until", "2026-12")[0]["id"], 558)

    def test_multiple_urls_and_paths(self):
        hit = search("https://ysymyth.github.io/The-Second-Half/?utm_source=x#part")[0]
        self.assertEqual(hit["id"], 1)
        self.assertEqual(len(hit["files"]), 2)
        self.assertEqual(len(hit["urls"]), 2)

    def test_file_exists_is_not_proof(self):
        self.assertEqual(search("#10")[0]["files"], [])
        for key, state in [("#46", "empty"), ("#64", "blocked"), ("bm-000080", "empty"),
                           ("bm-000733", "blocked"), ("bm-000751", "missing")]:
            with self.subTest(key=key):
                self.assertEqual(search(key)[0]["files"][0]["state"], state)

    def test_no_match_does_not_return_partial_matches(self):
        self.assertEqual(search("Manus", "unrelated-phrase-9f19ae3b"), [])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    results = list(compare())
    for terms, wanted, old, new in results:
        print(" + ".join(terms), sorted(wanted), old, "->", new)
    for k in (3, 8):
        for name, side in (("old", 2), ("new", 3)):
            count = sum(row[1] <= set(row[side][:k]) for row in results)
            print(f"{name} all targets @{k}: {count}/{len(results)}")
