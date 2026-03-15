# n8n Integration

The content automation system provides REST API for integration with n8n and other workflow automation systems.

## Starting API Server

```bash
python api_server.py
```

The server will start on port 5000 (default) or on the port specified in the `API_PORT` environment variable.

## API Endpoints

### 1. Health Check
```
GET /health
```
Service health check.

**Response:**
```json
{
  "status": "ok",
  "service": "Content Automation API"
}
```

### 2. Run Automation
```
POST /api/run
```
Run the full automation cycle.

**Body (JSON):**
```json
{
  "niche": "optional niche filter",
  "config_path": "optional path to config.yaml"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Automation completed successfully"
}
```

### 3. Parse Content
```
POST /api/parse
```
Parse content from specified sources.

**Body (JSON):**
```json
{
  "niche": "Technology",
  "keywords": ["AI", "machine learning"],
  "sources": ["linkedin", "reddit", "youtube"],
  "max_results": 10
}
```

**Response:**
```json
{
  "status": "success",
  "content_count": 25,
  "content": [...]
}
```

### 4. Generate Content
```
POST /api/generate
```
Generate posts/scripts from source content.

**Body (JSON):**
```json
{
  "content": {
    "title": "Python Tutorial",
    "content": "Learn Python programming...",
    "url": "https://example.com"
  },
  "content_types": ["blog_post", "video_script"]
}
```

**Response:**
```json
{
  "status": "success",
  "generated_content": {
    "generated_content": {
      "blog_post": "...",
      "video_script": "..."
    }
  }
}
```

### 5. Get Niches
```
GET /api/niches
```
Get list of niches from Google Sheets.

**Response:**
```json
{
  "status": "success",
  "niches_count": 5,
  "niches": [...]
}
```

### 6. System Status
```
GET /api/status
```
Get system status and configuration.

**Response:**
```json
{
  "status": "ok",
  "parsers_count": 6,
  "claude_available": true,
  "sheets_configured": true
}
```

## n8n Integration

### Step 1: Start API Server

```bash
python api_server.py
```

### Step 2: Create Workflow in n8n

1. Add **HTTP Request** node
2. Configure:
   - **Method:** POST
   - **URL:** `http://localhost:5000/api/run`
   - **Body:** JSON
   - **JSON Body:** `{"niche": "Technology"}`

### Step 3: Example Workflow

```
[Webhook] → [HTTP Request: /api/parse] → [Code: Process] → [HTTP Request: /api/generate] → [Google Sheets: Save]
```

### Workflow Examples

#### Workflow 1: Daily Automation
```
[Cron: Daily] → [HTTP Request: /api/run] → [Notification: Email]
```

#### Workflow 2: On-Demand Parsing and Generation
```
[Webhook] → [HTTP Request: /api/parse] → 
  [Code: Filter] → [HTTP Request: /api/generate] → 
  [Google Sheets: Update] → [Slack: Notify]
```

#### Workflow 3: Integration with Other Services
```
[n8n Trigger] → [HTTP Request: /api/parse] → 
  [Code: Format] → [Zapier/Automation] → 
  [WordPress: Publish]
```

## Environment Variables for API

Add to `.env`:

```env
API_PORT=5000
API_HOST=0.0.0.0
```

## CORS

CORS is enabled for all origins. To restrict, change in `api_server.py`:

```python
CORS(app, origins=["https://your-n8n-domain.com"])
```

## Security

For production, it's recommended to:
1. Add authentication (API keys)
2. Use HTTPS
3. Restrict CORS
4. Add rate limiting

## Usage Examples in n8n

### Simple Run
```json
{
  "method": "POST",
  "url": "http://localhost:5000/api/run",
  "body": {
    "niche": "Technology"
  }
}
```

### Parsing with Filtering
```json
{
  "method": "POST",
  "url": "http://localhost:5000/api/parse",
  "body": {
    "niche": "Marketing",
    "keywords": ["SEO", "content marketing"],
    "sources": ["linkedin", "reddit"],
    "max_results": 20
  }
}
```

## Monitoring

Use `/health` endpoint for monitoring:
```
GET http://localhost:5000/health
```

You can set up health checks in n8n every few minutes.
