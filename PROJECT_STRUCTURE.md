# Project Structure

```
.
├── main.py                 # Main automation script
├── api_server.py          # REST API server for n8n
├── config.yaml            # Main configuration file
├── example_config.yaml    # Example configuration for testing
├── requirements.txt       # Python dependencies
├── README.md             # Main documentation
├── SETUP.md              # Detailed installation guide
├── QUICKSTART.md         # Quick start guide
├── PROJECT_STRUCTURE.md  # This file
├── .gitignore           # Git ignore file
├── env.example          # Environment variables example (create manually)
├── credentials.json     # Google Service Account key (create manually)
│
├── parsers/             # Content parsers from different sources
│   ├── __init__.py
│   ├── base_parser.py          # Base class for all parsers
│   ├── linkedin_parser.py      # LinkedIn posts parser
│   ├── reddit_parser.py        # Reddit posts parser
│   ├── rss_parser.py           # RSS feeds parser
│   ├── youtube_parser.py       # YouTube videos parser
│   ├── tiktok_parser.py        # TikTok videos parser
│   └── instagram_parser.py     # Instagram Reels parser
│
├── services/            # Services for content processing and generation
│   ├── __init__.py
│   ├── google_sheets.py        # Google Sheets integration
│   ├── content_evaluator.py    # Relevance and popularity evaluation
│   ├── deduplicator.py         # Content deduplication
│   ├── claude_generator.py     # Content generation via Claude API
│   └── publisher.py            # Content publishing (optional)
│
├── utils/               # Helper utilities
│   ├── __init__.py
│   ├── helpers.py              # Helper functions
│   └── cloud_proxy.py          # Cloud proxy management
│
└── logs/                # System logs (created automatically)
```

## Component Description

### Parsers (parsers/)

Each parser inherits from `BaseParser` and implements:
- `parse(query, max_results)` method - content parsing by query
- `validate_url(url)` method - URL validation for the platform
- Automatic data structure normalization

**Features:**
- **LinkedIn**: Uses Selenium (may violate ToS)
- **Reddit**: Uses official API via PRAW
- **RSS**: Simple parsing via feedparser
- **YouTube**: Supports official API and yt-dlp
- **TikTok/Instagram**: Use Selenium (requires caution)

### Services (services/)

- **GoogleSheetsService**: Read niches/keywords, export results
- **ContentEvaluator**: Evaluate relevance by keywords and popularity by metrics
- **Deduplicator**: Remove duplicates using SimHash algorithm
- **ClaudeGenerator**: Generate blog posts and video scripts
- **Publisher**: Publish content to blogs (WordPress, Medium, etc.)

### Main Module (main.py)

The `ContentAutomation` class coordinates the entire process:
1. Load niches from Google Sheets
2. Parse content from all sources
3. Evaluate and filter content
4. Deduplication
5. Generate content via Claude
6. Export to Google Sheets

## Data Flow

```
Google Sheets (Niches)
    ↓
Parsers (LinkedIn, Reddit, RSS, YouTube, TikTok, Instagram)
    ↓
Content Evaluator (Relevance, Popularity)
    ↓
Deduplicator (Remove duplicates)
    ↓
Claude Generator (Generate posts/scripts)
    ↓
Google Sheets (Export results)
    ↓
Publisher (Optional publishing)
```

## Extending the System

### Adding a New Parser

1. Create a file in `parsers/`
2. Inherit from `BaseParser`
3. Implement `parse()` and `validate_url()` methods
4. Add import to `parsers/__init__.py`
5. Add initialization to `main.py`

### Adding a New Service

1. Create a file in `services/`
2. Implement required functionality
3. Add import to `services/__init__.py`
4. Integrate into `ContentAutomation` class
