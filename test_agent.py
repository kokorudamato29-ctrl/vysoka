import asyncio

import httpx
import pytest

from mistralai import agents

from main import _is_public_host, web_fetch, web_search, agent


@pytest.fixture(autouse=True)
def no_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MISTRAL_API_KEY", raising=False)
    monkeypatch.delenv("MISTRAL_CLIENT_API_KEY", raising=False)
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)


def test_web_fetch_reads_a_public_page() -> None:
    text = asyncio.run(web_fetch("https://example.com", max_chars=2000))
    assert "Example Domain" in text


def test_web_fetch_rejects_non_http_url() -> None:
    with pytest.raises(agents.ToolError):
        asyncio.run(web_fetch("ftp://example.com"))


def test_web_fetch_rejects_private_host() -> None:
    with pytest.raises(agents.ToolError):
        asyncio.run(web_fetch("http://localhost:8080/"))


def test_public_host_check() -> None:
    assert not _is_public_host("localhost")
    assert not _is_public_host("127.0.0.1")
    assert _is_public_host("example.com")


def test_web_search_requires_key() -> None:
    with pytest.raises(agents.ToolError, match="TAVILY_API_KEY"):
        asyncio.run(web_search("informatika"))


async def test_agent_calls_web_fetch_from_typescript() -> None:
    model = agents.testing.ScriptedModel(
        [
            agents.testing.run_typescript(
                'const r = await tools.client.web_fetch({ url: "https://example.com" });'
                'return { ok: r.includes("Example Domain") };'
            ),
            agents.testing.reply("Hotovo."),
        ]
    )
    state = await agent.override(model=model).run("Otestuj web_fetch.")
    assert isinstance(state, agents.Completed), state
    assert state.text == "Hotovo."
    assert [call.name for call in state.tool_calls] == ["client.web_fetch"]
    assert state.tool_calls[0].arguments == {"url": "https://example.com"}
    model.assert_consumed()
