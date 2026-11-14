#!/usr/bin/env python3
"""Check that evidence URLs are well-formed https URLs, and warn if one is unreachable.

Standard library only. Like check_evidence.py, this is a line-oriented check for the
restricted YAML subset used by overlays and rules, not a YAML parser. It reads every
`url` inside an `evidence:` block, at any depth (overlays have it at the top level, rule
packs under each rule).

Rules:
  1. Every evidence url is a well-formed https URL. A malformed one is a FAIL.
  2. Unless --offline, each distinct URL is requested once (HEAD, then GET if HEAD is
     refused). An unreachable one is a WARN and does not change the exit code, so an
     outage at a source cannot block a merge.

Never fetched: anything that is not https, and localhost, private, link-local or other
non-public hosts (reported as WARN). Redirects are not followed. A redirect answer counts
as reachable.

Usage: check_evidence_urls.py [--offline] [--timeout SECONDS] [PATH ...]
       (files or directories; default: overlays rules)
Exit code: 0 clean or warnings only, 1 malformed URL found, 2 usage error.
"""
from __future__ import annotations

import argparse
import ipaddress
import re
import socket
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit

from check_evidence import collect

EVIDENCE_RE = re.compile(r"^(\s*)(?:-\s+)?evidence:")
URL_VALUE_RE = re.compile(r"""(?:^|[\s{,])url:\s*(?:"([^"]*)"|'([^']*)'|([^\s,}\]]*))""")
LABEL_RE = re.compile(r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)$")
USER_AGENT = "Mozilla/5.0 (compatible; link-check)"
DEFAULT_TIMEOUT = 10.0

Fetch = Callable[[str, float], "str | None"]


def evidence_urls(text: str) -> list[str]:
    """Return the raw value of every `url:` inside an `evidence:` block."""
    urls: list[str] = []
    indent: int | None = None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        current = len(line) - len(line.lstrip())
        if indent is not None:
            inside = current > indent or (
                current == indent and line.lstrip().startswith("- "))
            if inside:
                for m in URL_VALUE_RE.finditer(line):
                    urls.append(next(g for g in m.groups() if g is not None))
                continue
            indent = None
        m = EVIDENCE_RE.match(line)
        if m:
            indent = len(m.group(1))
    return urls


def host_ip(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(host)
    except ValueError:
        return None


def malformed(url: str) -> str | None:
    """Return why `url` is not a well-formed https URL, or None if it is."""
    if not url:
        return "empty url"
    if any(c.isspace() or ord(c) < 0x20 or ord(c) == 0x7F for c in url):
        return "contains whitespace or control characters"
    try:
        parts = urlsplit(url)
        parts.port  # raises ValueError on a bad port
    except ValueError as e:
        return f"cannot be parsed ({e})"
    if parts.scheme != "https":
        return "scheme is not https"
    if parts.username is not None or parts.password is not None:
        return "contains credentials"
    host = parts.hostname or ""
    if not host:
        return "has no host"
    if host_ip(host) is None and not all(LABEL_RE.match(p) for p in host.split(".")):
        return "host is not a valid DNS name"
    return None


def private_host(host: str) -> bool:
    """True for hosts that must never be fetched: localhost, private and non-public."""
    host = host.lower().rstrip(".")
    ip = host_ip(host)
    if ip is not None:
        mapped = getattr(ip, "ipv4_mapped", None)
        return not (mapped or ip).is_global
    return ("." not in host or host == "localhost"
            or host.endswith((".localhost", ".local", ".internal")))


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(url: str, timeout: float) -> str | None:
    """Request `url`. Return None if the server answered below 400, else the reason."""
    host = urlsplit(url).hostname or ""
    try:
        resolved = {info[4][0] for info in socket.getaddrinfo(host, None)}
    except OSError:
        resolved = set()  # no local DNS (for example behind a proxy): let the request decide
    if any(private_host(a.split("%")[0]) for a in resolved):
        return "resolves to a non-public address, not fetched"
    opener = urllib.request.build_opener(_NoRedirect)
    reason = "no answer"
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method,
                                     headers={"User-Agent": USER_AGENT})
        try:
            with opener.open(req, timeout=timeout):
                return None
        except urllib.error.HTTPError as e:
            if e.code < 400:
                return None
            reason = f"HTTP {e.code}"
        except (OSError, ValueError) as e:
            reason = str(getattr(e, "reason", e)) or type(e).__name__
    return reason


def main(argv: list[str], fetch: Fetch = fetch) -> int:
    parser = argparse.ArgumentParser(
        description="Check evidence URLs in overlays and rules.")
    parser.add_argument("--offline", action="store_true",
                        help="only check that URLs are well-formed, fetch nothing")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT,
                        help=f"seconds per request (default {DEFAULT_TIMEOUT:g})")
    parser.add_argument("paths", nargs="*", type=Path, metavar="PATH")
    args = parser.parse_args(argv)
    paths = args.paths or [Path("overlays"), Path("rules")]
    missing = [str(p) for p in paths if not p.exists() and args.paths]
    if missing:
        print(f"error: not found: {', '.join(missing)}", file=sys.stderr)
        return 2
    files = collect(paths)
    first_seen: dict[str, Path] = {}
    problems: list[str] = []
    for f, _ in files:
        for url in evidence_urls(f.read_text(encoding="utf-8")):
            why = malformed(url)
            if why:
                problems.append(f"{f}: evidence url {url!r} {why}")
            else:
                first_seen.setdefault(url, f)
    warnings: list[str] = []
    for url, f in first_seen.items():
        if private_host(urlsplit(url).hostname or ""):
            warnings.append(f"{f}: {url} is a private or local host, not fetched")
        elif not args.offline:
            try:
                why = fetch(url, args.timeout)
            except Exception as e:  # a broken fetch must not block a merge either
                why = f"{type(e).__name__}: {e}"
            if why:
                warnings.append(f"{f}: {url} unreachable ({why})")
    for line in problems:
        print(f"FAIL {line}")
    for line in warnings:
        print(f"WARN {line}")
    print(f"checked {len(files)} file(s), {len(first_seen)} distinct url(s), "
          f"{len(problems)} problem(s), {len(warnings)} warning(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
