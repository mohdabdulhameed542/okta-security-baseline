"""Read Okta System Log events and write them as JSON Lines."""

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from collections.abc import Iterator, Sequence
from datetime import UTC, datetime
from email.message import Message
from typing import cast
from urllib.error import HTTPError
from urllib.parse import SplitResult, urlencode, urljoin, urlsplit

_LOG_PATH = "/api/v1/logs"
_MAX_RATE_LIMIT_RETRIES = 3
_MAX_RATE_LIMIT_WAIT = 60.0
_LINK_PARAM = r'\s*;\s*([\w-]+)(?:\s*=\s*(?:"((?:[^"\\]|\\.)*)"|([^,;\s]+)))?'
_LINK_VALUE = re.compile(r"(?:^|,)\s*<([^<>]+)>((?:" + _LINK_PARAM + r")*)")
_LINK_PARAMETER = re.compile(_LINK_PARAM)


class Options(argparse.Namespace):
    since: str | None
    until: str | None
    filter: str | None
    limit: int | None


def _https_url(url: str) -> SplitResult:
    if "\\" in url or any(ord(char) <= 32 or ord(char) == 127 for char in url):
        raise ValueError("invalid HTTPS URL")
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username is not None:
        raise ValueError("expected an HTTPS URL without credentials")
    if parts.fragment:
        raise ValueError("URL must not include a fragment")
    return parts


def _next_link(headers: Sequence[str]) -> str | None:
    for header in headers:
        for link in _LINK_VALUE.finditer(header):
            for parameter in _LINK_PARAMETER.finditer(link[2]):
                relations = parameter[2] or parameter[3] or ""
                if parameter[1].lower() == "rel" and "next" in relations.lower().split():
                    return link[1]
    return None


def _now() -> datetime:
    return datetime.now(UTC)


def _rate_limit_wait(headers: Message, attempt: int) -> float:
    """Seconds to wait after HTTP 429, from X-Rate-Limit-Reset (UTC epoch seconds)."""
    try:
        reset = float(headers.get("X-Rate-Limit-Reset", ""))
    except ValueError:
        return float(min(2**attempt, _MAX_RATE_LIMIT_WAIT))
    return min(max(reset - _now().timestamp(), 0.0) + 1.0, _MAX_RATE_LIMIT_WAIT)


def _fetch(url: str, token: str) -> tuple[object, str | None]:
    request = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
    # Do not forward the bearer token on redirects.
    request.add_unredirected_header("Authorization", f"Bearer {token}")
    for attempt in range(_MAX_RATE_LIMIT_RETRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                page: object = json.loads(response.read())
                return page, _next_link(response.headers.get_all("Link", []))
        except HTTPError as error:
            if error.code != 429 or attempt == _MAX_RATE_LIMIT_RETRIES:
                raise
            time.sleep(_rate_limit_wait(error.headers, attempt))
    raise AssertionError("unreachable")


def _events(org_url: str, token: str, query: dict[str, str]) -> Iterator[dict[str, object]]:
    org = _https_url(org_url)
    if org.path not in ("", "/") or org.query:
        raise ValueError("OKTA_ORG_URL must contain only the HTTPS origin")

    url = f"https://{org.netloc}{_LOG_PATH}"
    if query:
        url = f"{url}?{urlencode(query)}"

    while True:
        page, next_link = _fetch(url, token)
        if not isinstance(page, list):
            raise TypeError("expected a JSON array from the System Log")
        for event in page:
            if not isinstance(event, dict):
                raise TypeError("expected a JSON object in the System Log array")
            yield cast(dict[str, object], event)

        # A query without an upper bound is a polling request: every page, even an
        # empty one, carries a next link. An empty page means the log is exhausted.
        if not page or next_link is None:
            return
        url = urljoin(url, next_link)
        if _https_url(url).netloc.lower() != org.netloc.lower():
            raise ValueError("System Log pagination link points outside OKTA_ORG_URL")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", help="start time in ISO 8601 format")
    parser.add_argument("--until", help="end time in ISO 8601 format (default: now)")
    parser.add_argument("--filter", help="SCIM filter")
    parser.add_argument("--limit", type=int, help="page size from 0 to 1000")
    options = parser.parse_args(argv, namespace=Options())
    if options.limit is not None and not 0 <= options.limit <= 1000:
        parser.error("--limit must be between 0 and 1000")

    org_url = os.environ.get("OKTA_ORG_URL")
    token = os.environ.get("OKTA_ACCESS_TOKEN")
    for name, value in (("OKTA_ORG_URL", org_url), ("OKTA_ACCESS_TOKEN", token)):
        if not value or not value.strip():
            print(f"{parser.prog}: set {name}", file=sys.stderr)
            return 2
    assert org_url is not None and token is not None

    until = options.until or _now().isoformat(timespec="milliseconds").replace("+00:00", "Z")
    query = {
        name: str(value)
        for name, value in (
            ("since", options.since),
            ("until", until),
            ("filter", options.filter),
            ("limit", options.limit),
        )
        if value is not None
    }
    try:
        for event in _events(org_url, token, query):
            print(json.dumps(event, separators=(",", ":")))
    except HTTPError as error:
        print(f"{parser.prog}: System Log request failed: HTTP {error.code}", file=sys.stderr)
        return 1
    except (OSError, TypeError, ValueError) as error:
        print(f"{parser.prog}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
