# Quick Start

## Fastest local setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Copy `env.example` to `.env`.

3. Put your `ANTHROPIC_API_KEY` into `.env` if you want content generation.

4. Edit `config.yaml` and keep only stable sources for the first run:

```yaml
sources:
  reddit:
    enabled: true
  rss:
    enabled: true
  youtube:
    enabled: true
  linkedin:
    enabled: false
  tiktok:
    enabled: false
  instagram:
    enabled: false
```

5. Run:

```bash
python main.py
```

## Google Sheets setup

Google Sheets is optional. If you want spreadsheet-driven niches and export:

1. Create a Google service account
2. Save the key as `credentials.json`
3. Set `GOOGLE_SPREADSHEET_ID` in `.env`
4. Enable `output.google_sheets.enabled: true` in `config.yaml`

## Good order for enabling sources

1. Start with `rss`
2. Add `reddit`
3. Add `youtube`
4. Enable LinkedIn, TikTok, and Instagram only when you are ready to maintain browser automation

## Common issues

- `No niches found`: add local niches to `config.yaml` or configure Google Sheets
- `Claude generator not available`: set `ANTHROPIC_API_KEY`
- `Google Sheets export skipped`: either enable export and configure credentials, or ignore it for local mode
