import json
from contextlib import nullcontext
from dataclasses import dataclass
from datetime import UTC, datetime
from email.message import Message
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

import pytest
from query_system_log import main

_ORG_URL = "https://example.okta.com"
_LOG_URL = f"{_ORG_URL}/api/v1/logs"
_TEST_TOKEN = "test-token"
_NOW = datetime(2026, 12, 5, 14, 0, 0, tzinfo=UTC)
_NOW_ISO = "2026-12-05T14:00:00.000Z"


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
    monkeypatch.setattr("query_system_log._now", lambda: _NOW)
    monkeypatch.setattr("time.sleep", lambda seconds: None)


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
    assert parse_qs(urlsplit(first_request.full_url).query) == {
        "until": [_NOW_ISO],
        "limit": ["1"],
    }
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
    assert parse_qs(urlsplit(request.full_url).query)["filter"] == [expression]


def _rate_limited(reset: str | None) -> HTTPError:
    headers = Message()
    if reset is not None:
        headers.add_header("X-Rate-Limit-Reset", reset)
    return HTTPError(_LOG_URL, 429, "Too Many Requests", headers, None)


def test_until_defaults_to_now(okta_env: None) -> None:
    with patch("urllib.request.urlopen", return_value=nullcontext(_page())) as urlopen:
        assert main(["--since", "2026-12-05T12:00:00Z"]) == 0

    query = parse_qs(urlsplit(urlopen.call_args.args[0].full_url).query)
    assert query == {"since": ["2026-12-05T12:00:00Z"], "until": [_NOW_ISO]}


def test_endless_next_links_stop_at_empty_page(
    okta_env: None, capsys: pytest.CaptureFixture[str]
) -> None:
    next_url = f"{_LOG_URL}?after=cursor"
    link = (f'<{next_url}>; rel="next"',)
    responses = [
        nullcontext(_page({"eventType": "user.session.start"}, links=link)),
        nullcontext(_page(links=link)),
        nullcontext(_page({"eventType": "must.not.be.read"}, links=link)),
    ]

    with patch("urllib.request.urlopen", side_effect=responses) as urlopen:
        assert main([]) == 0

    assert urlopen.call_count == 2
    lines = capsys.readouterr().out.splitlines()
    assert [json.loads(line) for line in lines] == [{"eventType": "user.session.start"}]


def test_cross_origin_next_link_is_rejected(
    okta_env: None, capsys: pytest.CaptureFixture[str]
) -> None:
    first = _page(
        {"eventType": "user.session.start"},
        links=('<https://attacker.example.com/api/v1/logs?after=x>; rel="next"',),
    )

    with patch("urllib.request.urlopen", side_effect=[nullcontext(first)]) as urlopen:
        assert main([]) == 1

    assert urlopen.call_count == 1
    result = capsys.readouterr()
    assert [json.loads(line) for line in result.out.splitlines()] == [
        {"eventType": "user.session.start"}
    ]
    assert "outside OKTA_ORG_URL" in result.err


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (b'{"eventType": "user.session.start"}', "expected a JSON array"),
        (b'[{"eventType": "user.session.start"}, "text"]', "expected a JSON object"),
        (b"not json", "Expecting value"),
    ],
)
def test_bad_response_shapes(
    body: bytes, message: str, okta_env: None, capsys: pytest.CaptureFixture[str]
) -> None:
    response = StubResponse(body, Message())

    with patch("urllib.request.urlopen", side_effect=[nullcontext(response)]):
        assert main([]) == 1

    result = capsys.readouterr()
    assert message in result.err
    if message != "expected a JSON object":
        assert result.out == ""


@pytest.mark.parametrize("limit", ["0", "1000"])
def test_limit_boundaries_are_sent(limit: str, okta_env: None) -> None:
    with patch("urllib.request.urlopen", return_value=nullcontext(_page())) as urlopen:
        assert main(["--limit", limit]) == 0

    query = parse_qs(urlsplit(urlopen.call_args.args[0].full_url).query)
    assert query["limit"] == [limit]


@pytest.mark.parametrize("limit", ["-1", "1001"])
def test_limit_out_of_range(limit: str, okta_env: None, capsys: pytest.CaptureFixture[str]) -> None:
    with patch("urllib.request.urlopen") as urlopen, pytest.raises(SystemExit) as exit_info:
        main(["--limit", limit])

    assert exit_info.value.code == 2
    urlopen.assert_not_called()
    assert "--limit must be between 0 and 1000" in capsys.readouterr().err


def test_rate_limit_waits_for_reset_then_succeeds(okta_env: None) -> None:
    reset = str(int(_NOW.timestamp()) + 5)
    responses = [_rate_limited(reset), nullcontext(_page({"eventType": "user.session.start"}))]

    with (
        patch("urllib.request.urlopen", side_effect=responses) as urlopen,
        patch("time.sleep") as sleep,
    ):
        assert main([]) == 0

    assert urlopen.call_count == 2
    sleep.assert_called_once_with(6.0)


def test_rate_limit_without_header_backs_off(okta_env: None) -> None:
    responses = [_rate_limited(None), _rate_limited("soon"), nullcontext(_page())]

    with patch("urllib.request.urlopen", side_effect=responses), patch("time.sleep") as sleep:
        assert main([]) == 0

    assert [call.args[0] for call in sleep.call_args_list] == [1.0, 2.0]


def test_rate_limit_gives_up_after_bounded_retries(
    okta_env: None, capsys: pytest.CaptureFixture[str]
) -> None:
    responses = [_rate_limited(str(int(_NOW.timestamp()) + 1)) for _ in range(4)]

    with patch("urllib.request.urlopen", side_effect=responses) as urlopen:
        assert main([]) == 1

    assert urlopen.call_count == 4
    assert "HTTP 429" in capsys.readouterr().err
