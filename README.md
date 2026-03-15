# Content Automation System

A Python pipeline for collecting niche content, filtering it, removing duplicates, and generating derivative content with Claude.

This repository is designed as a practical automation tool, not a polished SaaS product. The stable path is `RSS + Reddit + YouTube`; browser-driven sources such as LinkedIn, TikTok, and Instagram are available but need more maintenance.

## What it does

- Parses content from multiple sources
- Scores items by relevance and engagement
- Removes near-duplicates with SimHash
- Generates blog posts and video scripts with Claude
- Exposes a small REST API for `n8n` or other automations
- Optionally reads niches from Google Sheets and exports results back there

## Supported sources

- Lower maintenance: RSS, Reddit, YouTube
- Higher maintenance: LinkedIn, TikTok, Instagram Reels

## Quick start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Copy `env.example` to `.env`.

3. Edit `config.yaml` and set your local niches. A minimal example is already included:

```yaml
niches:
  - niche: "AI automation"
    keywords:
      - "AI automation"
      - "workflow automation"
    sources:
      - reddit
      - rss
      - youtube
```

4. Add `ANTHROPIC_API_KEY` if you want generation enabled.

5. Run the pipeline:

```bash
python main.py
```

Run for one niche:

```bash
python main.py --niche "AI automation"
```

## Google Sheets mode

Google Sheets is optional now. If you want to use it:

1. Create a service account in Google Cloud
2. Download the credentials JSON as `credentials.json`
3. Set `GOOGLE_SPREADSHEET_ID` in `.env`
4. Enable `output.google_sheets.enabled: true` in `config.yaml` if you want export

When Google Sheets is configured, niches are loaded from the spreadsheet first. If not, the project falls back to local niches from `config.yaml`.

## API

Start the API server:

```bash
python api_server.py
```

Available endpoints:

- `POST /api/run`
- `POST /api/parse`
- `POST /api/generate`
- `GET /api/niches`
- `GET /api/status`
- `GET /health`

See `n8n_integration.md` for the full request examples.

## Notes

- Browser-driven parsers may break when target sites change markup or anti-bot rules.
- RSS items often do not have engagement metrics; the evaluator can now keep those items instead of discarding them by default.
- If `ANTHROPIC_API_KEY` is missing, parsing and filtering still work, but generation is skipped.

## Project layout

- `main.py` orchestrates the pipeline
- `api_server.py` exposes a small REST API
- `parsers/` contains source-specific collectors
- `services/` contains evaluation, generation, deduplication, export, and publishing helpers
- `utils/` contains config, logging, and proxy helpers

## License

MIT. See `LICENSE`.
