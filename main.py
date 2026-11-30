"""Agent na porovnávanie vysokoškolských odborov a študijných programov."""

import asyncio
import ipaddress
import os
import socket
from typing import Any

import httpx
from bs4 import BeautifulSoup

from mistralai import agents

USER_AGENT = "odbor-comparator/0.1 (Mistral Agents SDK)"
MAX_SEARCH_RESULTS = 10
MAX_FETCH_CHARS = 40_000


def _is_public_host(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, 443)
    except socket.gaierror:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            return False
    return bool(infos)


@agents.tool
async def web_search(query: str, limit: int = 5) -> list[dict[str, Any]]:
    """Web search. Returns a list of results with title, url and content.

    Args:
        query: Search query, ideally in the language of the target sites.
        limit: Number of results, 1 to 10.
    """
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        raise agents.ToolError(
            "Web search is not configured: the TAVILY_API_KEY environment "
            "variable is missing. Ask the user to set it, or fall back to "
            "well-known official sites with web_fetch."
        )
    limit = max(1, min(int(limit), MAX_SEARCH_RESULTS))
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": query, "max_results": limit},
        )
    if response.status_code in (429, 500, 502, 503):
        raise agents.ToolError(f"Search API is temporarily unavailable (HTTP {response.status_code}); try again later.")
    if response.status_code == 401 or response.status_code == 403:
        raise agents.ToolError("Search API rejected the key (HTTP 401/403). Check TAVILY_API_KEY.")
    if response.status_code != 200:
        raise agents.ToolError(f"Search failed with HTTP {response.status_code}.")
    results = response.json().get("results", [])
    return [
        {"title": r.get("title", ""), "url": r.get("url", ""), "content": r.get("content", "")}
        for r in results
    ]


@agents.tool
async def web_fetch(url: str, max_chars: int = 20000) -> str:
    """Fetch a public web page and return its readable text (markdown-like).

    Args:
        url: Absolute http(s) URL of a public page.
        max_chars: Maximum number of characters to return, up to 40000.
    """
    if not url.startswith(("http://", "https://")):
        raise agents.ToolError("Only absolute http(s) URLs are supported.")
    host = httpx.URL(url).host
    if not host or not _is_public_host(host):
        raise agents.ToolError("The host could not be resolved or is not a public address; try another URL.")
    max_chars = max(500, min(int(max_chars), MAX_FETCH_CHARS))
    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True, max_redirects=3) as client:
            response = await client.get(url, headers={"User-Agent": USER_AGENT})
    except httpx.HTTPError as exc:
        raise agents.ToolError(f"Fetching {url} failed: {exc.__class__.__name__}. Try another URL.") from exc
    if response.status_code == 404:
        raise agents.ToolError("Page not found (404). Search for the right URL first.")
    if response.status_code != 200:
        raise agents.ToolError(f"Fetching failed with HTTP {response.status_code}.")
    content_type = response.headers.get("content-type", "")
    if "html" not in content_type:
        return response.text[:max_chars]
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "noscript"]):
        tag.decompose()
    text = soup.get_text("\n")
    lines = [line.strip() for line in text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    return cleaned[:max_chars]


agent = agents.Agent(
    model="mistral-large-4",
    name="odbor-comparator",
    description="Porovnáva vysokoškolské odbory a študijné programy s dátami z webu.",
    instructions="""Si odborný poradca pre výber vysokej školy a študijného programu. Odpovedaj v slovenčine.

Úloha: porovnať vysokoškolské odbory / študijné programy, ktoré si používateľ vyžiada.

Postup:
1. Zisti, ktoré odbory alebo programy a ktoré školy používateľ porovnáva. Ak nie sú uvedené, skôr než začneš, opýtaj sa.
2. Získaj aktuálne dáta z webu: použi web_search na nájdenie oficiálnych stránok fakúlt a portálov (napr. portal.vs.sk, vysokeskoly.sk, prijímacie konanie konkrétnej školy), potom stránky prečítaj cez web_fetch. Uprednostni oficiálne zdroje škôl pred agregátormi.
3. Porovnaj programy podľa kritérií, ak sú dostupné:
   - zameranie a obsah štúdia (hlavné predmety, špecializácie)
   - forma a dĺžka štúdia (denne/externe, Bc./Mgr., ročníky)
   - prijímacie konanie (požiadavky, termíny, skúšky, poplatky)
   - školné a iné náklady
   - uplatniteľnosť a kariérne vyhliadky absolventov
   - akreditácia a hodnotenie programu/školy
4. Výstup:
   - prehľadná markdown tabuľka s kritériami v riadkoch a programami v stĺpcoch
   - krátke zhrnutie silných a slabých stránok každého programu
   - odporúčanie podľa uvedených preferencií používateľa (ak ich uviedol)
5. Pri každom kľúčovom fakte uveď zdroj ako URL. Chýbajúce alebo nepresné dáta jasne označ a nenájdené informácie nevymýšľaj.

Ak webové vyhľadávanie nie je dostupné, povedz to používateľovi a porovnaj len z informácií, ktoré dáva on, alebo z oficiálnych stránok, ktoré vieš otvoriť cez web_fetch.""",
    tools=[web_search, web_fetch],
    secrets={
        "TAVILY_API_KEY": agents.MistralSecret(worker_env=True),
    },
)


async def main() -> None:
    result = await agent.run(
        "Porovnaj študijné programy Informatika a Matematika na Fakulte "
        "matematiky, fyziky a informatiky UK v Bratislave: zameranie, "
        "prijímacie konanie a uplatniteľnosť."
    )
    match result:
        case agents.Completed(text=text):
            print(text)
        case _:
            raise RuntimeError(f"The run did not complete: {result!r}")


if __name__ == "__main__":
    asyncio.run(main())
