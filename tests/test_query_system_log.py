import json
from contextlib import nullcontext
from dataclasses import dataclass
from email.message import Message
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import pytest
from query_system_log import main

_ORG_URL = "https://example.okta.com"
_LOG_URL = f"{_ORG_URL}/api/v1/logs"
_TEST_TOKEN = "test-token"


@dataclass
class StubResponse:
    body: bytes
    headers: Message

    def read(self) -> bytes:
        return self.body


def _page(*events: dict[str, str], links: tuple[str, ...] = ()) -> StubResponse:
    headers = Message()
    for link in links:
        headers.add_header("Link", link)
    return StubResponse(json.dumps(events).encode("utf-8"), headers)


@pytest.fixture
def okta_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OKTA_ORG_URL", _ORG_URL)
    monkeypatch.setenv("OKTA_ACCESS_TOKEN", _TEST_TOKEN)


def test_two_pages(okta_env: None, capsys: pytest.CaptureFixture[str]) -> None:
    next_url = f"{_LOG_URL}?after=opaque%2Bcursor&limit=1"
    first = _page(
        {"eventType": "user.session.start"},
        links=(f'<{_LOG_URL}>; rel="self", <{next_url}>; title="Page, two"; rel="next"',),
    )
    second = _page({"eventType": "group.privilege.grant"}, links=(f"<{next_url}>; rel=self",))

    with patch(
        "urllib.request.urlopen", side_effect=[nullcontext(first), nullcontext(second)]
    ) as urlopen:
        assert main(["--limit", "1"]) == 0

    assert urlopen.call_count == 2
    first_request, second_request = (call.args[0] for call in urlopen.call_args_list)
    assert first_request.full_url == f"{_LOG_URL}?limit=1"
    assert second_request.full_url == next_url
    for request in (first_request, second_request):
        assert request.get_method() == "GET"
        assert request.get_header("Authorization") == f"Bearer {_TEST_TOKEN}"

    result = capsys.readouterr()
    assert result.err == ""
    assert [json.loads(line) for line in result.out.splitlines()] == [
        {"eventType": "user.session.start"},
        {"eventType": "group.privilege.grant"},
    ]


def test_query_encoding(okta_env: None) -> None:
    since = "2026-12-05T12:00:00+00:00"
    until = "2026-12-05T13:00:00+00:00"
    log_filter = 'eventType eq "user.session.start" and actor.alternateId eq "a+b&c"'
    args = ["--since", since, "--until", until, "--filter", log_filter, "--limit", "25"]

    with patch("urllib.request.urlopen", return_value=nullcontext(_page())) as urlopen:
        assert main(args) == 0

    urlopen.assert_called_once()
    url = urlsplit(urlopen.call_args.args[0].full_url)
    assert url.path == "/api/v1/logs"
    assert parse_qs(url.query, strict_parsing=True) == {
        "since": [since],
        "until": [until],
        "filter": [log_filter],
        "limit": ["25"],
    }


@pytest.mark.parametrize("name", ["OKTA_ORG_URL", "OKTA_ACCESS_TOKEN"])
def test_missing_environment_variable(
    name: str,
    okta_env: None,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.delenv(name)

    with patch("urllib.request.urlopen") as urlopen:
        assert main([]) == 2

    urlopen.assert_not_called()
    result = capsys.readouterr()
    assert result.out == ""
    assert f"set {name}" in result.err


def test_or_filter_is_sent_unchanged(okta_env: None) -> None:
    expression = (
        '(eventType eq "user.mfa.factor.reset_all" or eventType eq "user.mfa.factor.deactivate")'
        ' and outcome.result eq "SUCCESS"'
    )
    with patch("urllib.request.urlopen", side_effect=[nullcontext(_page())]) as urlopen:
        assert main(["--filter", expression]) == 0

    request = urlopen.call_args.args[0]
    assert parse_qs(urlsplit(request.full_url).query) == {"filter": [expression]}
