# Quick Cloud Services Setup

## Minimal Setup for Cloud Operation

### Option 1: Proxy (Simplest)

Add to `.env`:
```env
PROXY_ENABLED=true
PROXY_TYPE=http
PROXY_HOST=your-proxy-host.com
PROXY_PORT=8080
PROXY_USERNAME=your_username
PROXY_PASSWORD=your_password
```

In `config.yaml`:
```yaml
cloud_proxy:
  enabled: true
```

### Option 2: Selenium Grid

If you have a cloud Selenium Grid:

```env
SELENIUM_GRID_URL=https://your-grid-url/wd/hub
```

In `config.yaml`:
```yaml
cloud_proxy:
  enabled: true
  use_selenium_grid: true
```

### Option 3: BrowserStack

```env
BROWSERSTACK_ENABLED=true
BROWSERSTACK_USERNAME=your_username
BROWSERSTACK_ACCESS_KEY=your_key
```

In `config.yaml`:
```yaml
cloud_proxy:
  enabled: true
  browserstack:
    enabled: true
```

## What Will Work Through Cloud

✅ **All HTTP Requests** - through proxy  
✅ **Selenium Browsers** - through cloud services  
✅ **LinkedIn, Instagram, TikTok** - fully through cloud  
✅ **RSS, Reddit, YouTube** - through proxy for API requests

## Testing

After configuration, run:
```bash
python test_parsers.py
```

Everything should work through cloud services!
