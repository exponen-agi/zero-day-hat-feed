import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_evidence_urls as ceu  # noqa: E402

OVERLAY = """schema_version: 1
id: EXAMPLE-0001
evidence:
  - url: {url}
    title: t
    retrieved: 2026-11-07
tier: warm
"""

RULE_PACK = """schema_version: 0
pack: example-pack
rules:
  - id: example-rule-0001
    homepage:
      url: https://example.com/not-evidence
    evidence:
      - url: https://example.com/a
        title: t
        retrieved: 2026-11-07
      - {url: "https://example.com/b", title: t, retrieved: 2026-11-07}
    provenance:
      drafted_by: human
updated: 2026-11-07
"""


def no_network(url, timeout):
    raise AssertionError(f"fetch called for {url}")


def run(argv, fetch=no_network):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = ceu.main(argv, fetch=fetch)
    return code, out.getvalue()


class EvidenceUrls(unittest.TestCase):
    def test_example_overlay(self):
        text = (ROOT / "examples" / "overlay.EXAMPLE-0001.yml").read_text()
        self.assertEqual(ceu.evidence_urls(text),
                         ["https://example.com/advisories/EXAMPLE-0001"])

    def test_nested_rule_evidence_only(self):
        self.assertEqual(ceu.evidence_urls(RULE_PACK),
                         ["https://example.com/a", "https://example.com/b"])

    def test_quotes_and_comments_stripped(self):
        text = OVERLAY.format(url="'https://example.com/a'  # note")
        self.assertEqual(ceu.evidence_urls(text), ["https://example.com/a"])

    def test_empty_url_is_collected(self):
        self.assertEqual(ceu.evidence_urls(OVERLAY.format(url="")), [""])


class WellFormed(unittest.TestCase):
    def test_good(self):
        for url in ("https://example.com", "https://example.com/a?b=c#d",
                    "https://example.com:8443/a"):
            self.assertIsNone(ceu.malformed(url), url)

    def test_bad(self):
        for url in ("", "example.com/a", "http://example.com/a", "ftp://example.com",
                    "https://", "https:///path", "https://exa mple.com",
                    "https://user:pw@example.com/a", "https://example.com:port/a",
                    "https://example..com/a", "https://-example.com/a"):
            self.assertIsNotNone(ceu.malformed(url), url)


class PrivateHost(unittest.TestCase):
    def test_private(self):
        for host in ("localhost", "LOCALHOST", "a.localhost", "printer.local",
                     "127.0.0.1", "10.1.2.3", "192.168.0.1", "172.16.0.1",
                     "169.254.169.254", "0.0.0.0", "::1", "fe80::1", "fd00::1",
                     "::ffff:127.0.0.1", "intranet"):
            self.assertTrue(ceu.private_host(host), host)

    def test_public(self):
        for host in ("example.com", "93.184.216.34", "2606:4700::1111"):
            self.assertFalse(ceu.private_host(host), host)


class Main(unittest.TestCase):
    def tree(self, d, **files):
        ov = Path(d) / "overlays"
        ov.mkdir()
        for name, url in files.items():
            (ov / f"{name}.yml").write_text(OVERLAY.format(url=url))
        return str(ov)

    def test_unreachable_is_warning_exit_0(self):
        with tempfile.TemporaryDirectory() as d:
            ov = self.tree(d, a="https://example.com/gone")
            code, out = run([ov], fetch=lambda url, timeout: "HTTP 404")
            self.assertEqual(code, 0)
            self.assertIn("WARN", out)
            self.assertIn("HTTP 404", out)
            self.assertNotIn("FAIL", out)

    def test_fetch_exception_is_warning_exit_0(self):
        def boom(url, timeout):
            raise OSError("network down")
        with tempfile.TemporaryDirectory() as d:
            ov = self.tree(d, a="https://example.com/a")
            code, out = run([ov], fetch=boom)
            self.assertEqual(code, 0)
            self.assertIn("WARN", out)

    def test_reachable_is_clean(self):
        with tempfile.TemporaryDirectory() as d:
            ov = self.tree(d, a="https://example.com/a")
            code, out = run([ov], fetch=lambda url, timeout: None)
            self.assertEqual(code, 0)
            self.assertNotIn("WARN", out)

    def test_malformed_fails_and_is_not_fetched(self):
        with tempfile.TemporaryDirectory() as d:
            ov = self.tree(d, a="http://example.com/a", b="not a url")
            code, out = run([ov])
            self.assertEqual(code, 1)
            self.assertEqual(out.count("FAIL"), 2)

    def test_private_host_is_not_fetched(self):
        with tempfile.TemporaryDirectory() as d:
            ov = self.tree(d, a="https://localhost/a", b="https://10.0.0.1/a")
            code, out = run([ov])
            self.assertEqual(code, 0)
            self.assertEqual(out.count("WARN"), 2)

    def test_urls_are_deduplicated(self):
        seen = []
        with tempfile.TemporaryDirectory() as d:
            ov = self.tree(d, a="https://example.com/a", b="https://example.com/a",
                           c="https://example.com/c")
            code, _ = run([ov], fetch=lambda url, timeout: seen.append(url))
            self.assertEqual(code, 0)
            self.assertEqual(seen, ["https://example.com/a", "https://example.com/c"])

    def test_offline_does_not_fetch(self):
        with tempfile.TemporaryDirectory() as d:
            ov = self.tree(d, a="https://example.com/a")
            self.assertEqual(run(["--offline", ov])[0], 0)
            (Path(ov) / "b.yml").write_text(OVERLAY.format(url="http://example.com"))
            self.assertEqual(run(["--offline", ov])[0], 1)

    def test_missing_path_is_usage_error(self):
        self.assertEqual(run(["no-such-dir"])[0], 2)


if __name__ == "__main__":
    unittest.main()
