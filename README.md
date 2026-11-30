# odbor-comparator

Agent na porovnávanie vysokoškolských odborov a študijných programov. Postavený na
[Mistral Agents SDK](https://docs.mistral.ai/) – model `mistral-large-4` s vlastnými nástrojmi
`web_search` (Tavily API) a `web_fetch` (čítanie stránok).

## Čo agent robí

1. Zistí, ktoré odbory/programy a školy chce používateľ porovnávať.
2. Nájde aktuálne informácie na webe (oficiálne stránky fakúlt, portal.vs.sk a pod.).
3. Porovná ich podľa kritérií: zameranie a obsah, forma a dĺžka štúdia, prijímacie konanie,
   školné, uplatniteľnosť, akreditácia.
4. Vypíše markdown tabuľku, silné/slabé stránky a odporúčanie, s uvedením zdrojov (URL).

## Inštalácia a spustenie lokálne

```bash
uv sync
echo 'MISTRAL_API_KEY=<tvoj-kľúč>' > .env
echo 'TAVILY_API_KEY=<tvoj-tavily-kľúč>' >> .env
uv run python main.py              # jeden ukážkový beh
uv run agents chat                 # interaktívny chat v termináli
```

- `MISTRAL_API_KEY` – API kľúč z [console.mistral.ai](https://console.mistral.ai/api-keys).
- `TAVILY_API_KEY` – kľúč z [tavily.com](https://tavily.com) (bezplatný tarif stačí).
  Bez neho agent vyhľadávanie nevyužije a oznámi to; stránky vie aj tak otvárať cez `web_fetch`.

## Overenie projektu

```bash
uv run agents info
```

## Nasadenie do Studia (Mistral-managed deployment)

Nasadenie potrebuje git repozitár (Mistral CLI vie nasadiť z projektu, ktorý je v git):

```bash
mistral agents deploy \
  --secret-binding TAVILY_API_KEY=secret:workspace:TAVILY_API_KEY
```

Pred tým ulož `TAVILY_API_KEY` ako workspace secret v Mistral Studiu (Secrets). Potom agenta
voláš z aplikácie podľa mena `odbor-comparator`, alebo si ho otvoríš v Studiu.

## Štruktúra

- `main.py` – definícia agenta, nástroje `web_search` a `web_fetch`, ukážkový beh.
- `pyproject.toml` – závislosti a entrypoint `main:agent`.
