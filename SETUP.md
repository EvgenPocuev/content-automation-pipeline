# Installation and Setup Guide

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

If you encounter issues installing some packages:

```bash
# For Windows, you may need to install additional tools
pip install --upgrade pip
pip install wheel
```

## Step 2: Set Up Google Sheets API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the following APIs:
   - Google Sheets API
   - Google Drive API
4. Create a Service Account:
   - Go to "IAM & Admin" > "Service Accounts"
   - Create a new Service Account
   - Create a key (JSON) and download it
   - Save the file as `credentials.json` in the project root
5. Open your Google Spreadsheet
6. Click "Share" and add the email from `credentials.json` with editor permissions

## Step 3: Create Google Spreadsheet

Create a Google Spreadsheet with the following structure:

### "Niches" Sheet
Columns:
- `niche` - niche name (e.g., "Artificial Intelligence")
- `keywords` - keywords separated by commas (e.g., "AI, machine learning, deep learning")
- `sources` - sources separated by commas (e.g., "linkedin, reddit, youtube")

Example:
| niche | keywords | sources |
|-------|----------|---------|
| Artificial Intelligence | AI, machine learning, neural networks | linkedin, reddit, youtube |
| Marketing | digital marketing, SEO, social media | linkedin, rss, instagram |

### "RSS Feeds" Sheet (optional)
Columns:
- `url` - RSS feed URL

### "Subreddits" Sheet (optional)
Columns:
- `subreddit` - subreddit name (with or without r/)

The "Generated Content" sheet will be created automatically.

## Step 4: Configure API Keys

Copy `.env.example` to `.env` and fill in the necessary keys:

```bash
cp env.example .env
```

### Required Settings:

1. **Google Sheets:**
   ```
   GOOGLE_SHEETS_CREDENTIALS_FILE=credentials.json
   GOOGLE_SPREADSHEET_ID=your_spreadsheet_id
   ```
   You can find the spreadsheet ID in the URL: `https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit`

2. **Claude API:**
   ```
   ANTHROPIC_API_KEY=your_anthropic_api_key
   ```
   Get your key at https://console.anthropic.com/

### Optional Settings:

- **Reddit API** - for improved Reddit parsing (get at https://www.reddit.com/prefs/apps)
- **YouTube API** - for official YouTube API (get in Google Cloud Console)
- **LinkedIn/Instagram/TikTok** - credentials for authorization (be careful with ToS!)

## Step 5: Configure Settings

Open `config.yaml` and configure parameters:
- Enable/disable sources
- Set relevance and popularity thresholds
- Configure content generation parameters

## Step 6: Test Run

```bash
# Run for all niches
python main.py

# Run for a specific niche
python main.py --niche "Artificial Intelligence"
```

## Troubleshooting

### Error "Credentials not found"
- Make sure `credentials.json` is in the project root
- Check that the file is not corrupted

### Error "Permission denied" for Google Sheets
- Make sure you shared the spreadsheet with the email from `credentials.json`
- Check access rights (should have editor permissions)

### Parsing errors for LinkedIn/Instagram/TikTok
- These platforms have strict anti-scraping measures
- You may need to use browser automation
- Make sure Chrome and ChromeDriver are installed

### Error "ANTHROPIC_API_KEY not set"
- Check that `.env` file exists and contains the key
- Make sure you're using the correct variable name

## Additional Notes

1. **Rate Limits:** Make sure you comply with rate limits of all platforms
2. **ToS:** Some parsing methods may violate platform terms of service
3. **Security:** Never commit `.env` or `credentials.json` to Git
4. **Logs:** Logs are saved in the `logs/` folder
