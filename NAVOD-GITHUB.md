# Návod: ako dostať projekt do GitHubu

Knižnica obsahuje 6 súborov projektu **odbor-comparator**. Nahraj ich do repozitára
`kokorudamato29-ctrl/vysok-` cez webové rozhranie GitHubu.

## Kroky na GitHube (bez inštalácie čohokoľvek)

1. Otvor https://github.com/kokorudamato29-ctrl/vysok-
2. Klikni na **Add file → Create new file**.
3. Do poľa s názvom súboru napíš `main.py` a skopíruj obsah dokumentu `main.py` z tejto knižnice.
4. Klikni **Commit changes**.
5. Zopakuj pre zvyšné súbory:
   - `test_agent.py` (obsah dokumentu `test_agent.py`)
   - `README.md`
   - `pyproject.toml` (obsah dokumentu `pyproject.toml.txt` – **pomenuvaj ho `pyproject.toml`, bez koncovky .txt**)
   - `.python-version` (obsah `python-version.txt` – názov musí začínať bodkou: `.python-version`)
   - `.gitignore` (obsah `gitignore.txt` – názov musí začínať bodkou)

Súbor `uv.lock` netreba – vygeneruje sa pri spustení (`uv sync`).

## Po nahraní do GitHubu

Keď budú všetky súbory v repozitári, napíš mi to – nasadím agenta do Studia
cez managed deployment priamo z repozitára.

## Alternatíva: spustenie na svojom počítači

```bash
# stiahni súbory do jedného priečinka odbor-comparator/
# (test_agent.py daj do podpriečinka tests/)
cd odbor-comparator
uv sync
echo 'MISTRAL_API_KEY=<kľúč z console.mistral.ai>' > .env
echo 'TAVILY_API_KEY=<kľúč z tavily.com>' >> .env
uv run agents chat
```

## Štruktúra priečinka

```
odbor-comparator/
├── main.py
├── pyproject.toml
├── README.md
├── .python-version
├── .gitignore
└── tests/
    └── test_agent.py
```