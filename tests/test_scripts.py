import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_bundle  # noqa: E402
import check_evidence  # noqa: E402

GOOD = """schema_version: 1
id: EXAMPLE-0001
evidence:
  - url: https://example.com/a
    title: t
    retrieved: 2026-11-07
tier: {tier}
provenance:
  drafted_by: {drafted}
  reviewed_by: {reviewed}
  reviewed_on: null
"""


def overlay(tier="warm", drafted="human", reviewed="[someone]"):
    return GOOD.format(tier=tier, drafted=drafted, reviewed=reviewed)


class CheckEvidence(unittest.TestCase):
    def test_example_passes(self):
        text = (ROOT / "examples" / "overlay.EXAMPLE-0001.yml").read_text()
        self.assertEqual(check_evidence.check_text(text, "x", True), [])

    def test_missing_evidence_fails(self):
        text = "id: X\nevidence: []\ntier: warm\n"
        self.assertTrue(check_evidence.check_text(text, "x", True))

    def test_evidence_without_url_fails(self):
        text = "id: X\nevidence:\n  - title: nothing\ntier: warm\n"
        self.assertTrue(check_evidence.check_text(text, "x", True))

    def test_hot_llm_unreviewed_fails(self):
        probs = check_evidence.check_text(overlay("hot", "llm", "[]"), "x", True)
        self.assertEqual(len(probs), 1)
        self.assertIn("reviewed_by", probs[0])

    def test_hot_llm_reviewed_block_list_passes(self):
        text = overlay("hot", "llm", "").replace(
            "reviewed_by: \n", "reviewed_by:\n    - alice\n")
        self.assertEqual(check_evidence.check_text(text, "x", True), [])

    def test_warm_llm_unreviewed_passes(self):
        self.assertEqual(
            check_evidence.check_text(overlay("warm", "llm", "[]"), "x", True), [])

    def test_rule_pack_needs_evidence_on_every_rule(self):
        rule = "  - id: {}\n    title: t\n    evidence:\n      - url: https://example.com/a\n"
        bare = "  - id: {}\n    title: t\n    evidence: []\n"
        good = "schema_version: 0\npack: p\nrules:\n" + rule.format("a") + rule.format("b")
        self.assertEqual(check_evidence.check_text(good, "x", False), [])
        bad = "schema_version: 0\npack: p\nrules:\n" + rule.format("a") + bare.format("b")
        probs = check_evidence.check_text(bad, "x", False)
        self.assertEqual(len(probs), 1)
        self.assertIn("rule 2", probs[0])

    def test_hot_rule_is_not_tier_checked(self):
        self.assertEqual(
            check_evidence.check_text(overlay("hot", "llm", "[]"), "x", False), [])

    def test_main_on_directory(self):
        with tempfile.TemporaryDirectory() as d:
            ov = Path(d) / "overlays"
            ov.mkdir()
            (ov / "a.yml").write_text(overlay())
            (ov / "b.yml").write_text("id: B\ntier: warm\n")
            self.assertEqual(check_evidence.main([str(ov)]), 1)
            (ov / "b.yml").unlink()
            self.assertEqual(check_evidence.main([str(ov)]), 0)


class BuildBundle(unittest.TestCase):
    def make_root(self, d):
        root = Path(d) / "repo"
        (root / "overlays").mkdir(parents=True)
        (root / "rules").mkdir()
        (root / "overlays" / ".gitkeep").write_text("")
        (root / "overlays" / "b.yml").write_text(overlay("hot"))
        (root / "overlays" / "a.yml").write_text(overlay("warm"))
        (root / "rules" / "r.yml").write_text("id: r\n")
        return root

    def run_build(self, root, out, **kw):
        return build_bundle.build(root, out, "0.0.1", "0.0.0",
                                  "2026-11-07T00:00:00Z", kw.get("sources", []),
                                  build_bundle.DEFAULT_DIRS)

    def test_manifest_contents(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.make_root(d)
            bundle, manifest = self.run_build(root, Path(d) / "out")
            m = json.loads(manifest.read_text())
            self.assertEqual([f["path"] for f in m["files"]],
                             ["overlays/a.yml", "overlays/b.yml", "rules/r.yml"])
            self.assertEqual(m["tiers"], {"hot": 1, "warm": 1, "cold": 0})
            self.assertEqual(m["files"][2]["tier"], None)
            import hashlib
            self.assertEqual(m["bundle_sha256"],
                             hashlib.sha256(bundle.read_bytes()).hexdigest())
            with tarfile.open(bundle) as t:
                self.assertEqual(t.getnames(), [f["path"] for f in m["files"]])

    def test_deterministic(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.make_root(d)
            b1, _ = self.run_build(root, Path(d) / "o1")
            b2, _ = self.run_build(root, Path(d) / "o2")
            self.assertEqual(b1.read_bytes(), b2.read_bytes())

    def test_overlay_without_tier_errors(self):
        with tempfile.TemporaryDirectory() as d:
            root = self.make_root(d)
            (root / "overlays" / "c.yml").write_text("id: c\n")
            with self.assertRaises(ValueError):
                self.run_build(root, Path(d) / "out")

    def test_parse_sources(self):
        s = build_bundle.parse_sources(["osv=https://osv.dev"], "t")
        self.assertEqual(s, [{"name": "osv", "url": "https://osv.dev",
                              "retrieved_at": "t"}])
        with self.assertRaises(ValueError):
            build_bundle.parse_sources(["bad"], "t")


if __name__ == "__main__":
    unittest.main()
