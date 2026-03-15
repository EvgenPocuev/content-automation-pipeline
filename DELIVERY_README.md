# Content Automation System - User Guide

## Quick Start

### 1. Installation

```bash
pip install -r requirements.txt
```

### 2. Configuration

1. Copy `env.example` to `.env`
2. Fill in necessary API keys:
   - `ANTHROPIC_API_KEY` - required for content generation
   - `GOOGLE_SPREADSHEET_ID` - required for spreadsheet operations
   - Other keys are optional

### 3. Run

**Basic run:**
```bash
python main.py
```

**Start API server (for n8n):**
```bash
python api_server.py
```

## n8n Integration

The system provides REST API for n8n integration. See `n8n_integration.md` for detailed instructions.

**Quick start with n8n:**
1. Start API server: `python api_server.py`
2. In n8n, create HTTP Request node
3. Set URL: `http://localhost:5000/api/run`
4. Method: POST

See `n8n_integration.md` for details.

## Main Features

- ✅ Content parsing from LinkedIn, Reddit, RSS, YouTube, TikTok, Instagram
- ✅ Relevance and popularity evaluation
- ✅ Automatic deduplication
- ✅ Blog post and video script generation via Claude API
- ✅ Export to Google Sheets
- ✅ REST API for n8n integration

## Documentation

- `README.md` - main documentation
- `SETUP.md` - detailed installation guide
- `QUICKSTART.md` - quick start guide
- `n8n_integration.md` - n8n integration
- `PROJECT_STRUCTURE.md` - project structure
- `CLOUD_SETUP.md` - cloud services setup

## Support

All settings can be changed in:
- `config.yaml` - system configuration
- `.env` - environment variables and API keys

## License

MIT License
