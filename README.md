## Janusmed scraper

Scrapes the boxed content from Janusmed document pages for the two indexes (`lactation`, `birthdefect`).

### Setup

1. Activate the virtualenv in this folder.
2. Install deps:

```bash
pip install -r requirements.txt
```

If Crawl4AI requests Playwright setup, run:

```bash
crawl4ai-setup --yes
```

### Run

Aggregate JSON for both indexes and all letters (no per-document HTML):

```bash
python scripts/janusmed_scrape.py --index all --letter all --output data --no-html --aggregate data/janusmed_documents.json
```

Options:

- `--index`: `all`, `lactation`, or `birthdefect`
- `--letter`: one of `a`..`z`, `å`, `ä`, `ö`, `0`..`9`, or `all`
- `--delay`: optional seconds to wait after navigation
- `--aggregate`: path to write a single JSON array of all documents
- `--no-html`: do not save per-document HTML boxes

When `--aggregate` is provided, an array of objects is saved at that path. Each object:

```json
{
  "index": "lactation",
  "letter": "a",
  "url": "https://janusmed.se/amning/Abatacept",
  "title": "Janusmed amning – Abatacept",
  "content": "...plain text from the info box..."
}
```

If you omit `--no-html`, per-document files are also saved under `data/<index>/<letter>/`:

- `<slug>.json` (same fields as aggregate item, plus `box_html`)
- `<slug>.html` (raw box HTML)

### Examples

- Lactation only, letter a, aggregate only:

```bash
python scripts/janusmed_scrape.py --index lactation --letter a --output data --no-html --aggregate data/lactation_a.json
```

- Birthdefect only, all letters, save per-document files and aggregate:

```bash
python scripts/janusmed_scrape.py --index birthdefect --letter all --output data --aggregate data/birthdefect_all.json
```

- Without aggregate (per-document JSON only; no HTML):

```bash
python scripts/janusmed_scrape.py --index lactation --letter a --output data --no-html
```

- Without aggregate and with HTML saved per document:

```bash
python scripts/janusmed_scrape.py --index birthdefect --letter a --output data
```



