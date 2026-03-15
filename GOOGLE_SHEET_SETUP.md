# Google Spreadsheet Setup

## Spreadsheet Structure

### "Niches" Sheet (Required)

Create a sheet named **"Niches"** with the following columns:

| niche | keywords | sources |
|-------|----------|---------|
| Artificial Intelligence | AI, machine learning, neural networks | linkedin, reddit, youtube |
| Marketing | digital marketing, SEO, social media | linkedin, rss, instagram |
| Technology | tech, innovation, startups | reddit, youtube |

#### Column Descriptions:

- **niche** - niche name (e.g., "Artificial Intelligence")
- **keywords** - keywords separated by commas (e.g., "AI, machine learning")
- **sources** - sources separated by commas (e.g., "linkedin, reddit, youtube")

#### Available Sources:
- `linkedin`
- `reddit`
- `rss`
- `youtube`
- `tiktok`
- `instagram`

### "Generated Content" Sheet (Created Automatically)

This sheet will be created automatically on first system run.

Columns:
- `timestamp` - creation time
- `niche` - niche
- `source` - content source
- `original_url` - original content URL
- `title` - title
- `content_type` - type (blog_post or video_script)
- `generated_content` - generated content
- `relevance_score` - relevance score
- `popularity_score` - popularity score
- `status` - status

## Important Steps

### 1. Service Account Setup

1. Create Service Account in Google Cloud Console
2. Download JSON key
3. Save as `credentials.json` in project root

### 2. Grant Access

1. Open your Google Spreadsheet
2. Click "Share"
3. Add email from `credentials.json` (usually looks like `xxx@xxx.iam.gserviceaccount.com`)
4. Give **Editor** permissions

### 3. Create Structure

Create "Niches" sheet with columns:
- niche
- keywords  
- sources

Add several example niches for testing.

## Connection Testing

After setup, run:

```bash
python -c "from services.google_sheets import GoogleSheetsService; import os; from dotenv import load_dotenv; load_dotenv(); s = GoogleSheetsService(os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE', 'credentials.json'), os.getenv('GOOGLE_SPREADSHEET_ID')); niches = s.get_niches(); print(f'Found niches: {len(niches)}')"
```

## Example Data

Copy into "Niches" sheet:

```
niche | keywords | sources
Artificial Intelligence | AI, machine learning, deep learning, neural networks | linkedin, reddit, youtube
Marketing | digital marketing, SEO, content marketing, social media | linkedin, rss, instagram
Programming | Python, JavaScript, web development, coding | reddit, youtube
```

## Ready!

After setup, the spreadsheet is ready for use. The system will automatically:
- ✅ Read niches from "Niches" sheet
- ✅ Export results to "Generated Content" sheet
