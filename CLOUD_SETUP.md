# Cloud Services and Proxy Setup

The system supports working through cloud proxy services and cloud Selenium services for more reliable operation and bypassing blocks.

## Features

✅ **Proxy Servers** - for all HTTP requests  
✅ **Selenium Grid** - for running browsers in the cloud  
✅ **BrowserStack** - for cloud browser testing  
✅ **Automatic Configuration** - all parsers automatically use proxies

## Proxy Configuration

### 1. Basic Proxies

Add to `.env` file:

```env
PROXY_ENABLED=true
PROXY_TYPE=http
PROXY_HOST=your-proxy-host.com
PROXY_PORT=8080
PROXY_USERNAME=your_username
PROXY_PASSWORD=your_password
```

### 2. Configuration in config.yaml

```yaml
cloud_proxy:
  enabled: true
  type: http  # http, https, socks5
  host: null  # Will be taken from PROXY_HOST
  port: null  # Will be taken from PROXY_PORT
  username: null
  password: null
```

### 3. Proxy Types

- **HTTP/HTTPS** - for regular HTTP requests
- **SOCKS5** - for more advanced scenarios

### Popular Proxy Providers

- **Bright Data (Luminati)** - https://brightdata.com
- **Oxylabs** - https://oxylabs.io
- **Smartproxy** - https://smartproxy.com
- **ProxyMesh** - https://proxymesh.com

## Selenium Grid Setup

Selenium Grid allows running browsers on remote servers.

### 1. Local Selenium Grid

Run Selenium Grid locally:

```bash
docker run -d -p 4444:4444 selenium/hub:latest
docker run -d --link selenium-hub:hub selenium/node-chrome:latest
```

Then in `.env`:
```env
SELENIUM_GRID_URL=http://localhost:4444/wd/hub
```

### 2. Cloud Selenium Grid

Use cloud services:
- **Selenium Cloud** - https://www.selenium.dev/documentation/grid/
- **LambdaTest** - https://www.lambdatest.com
- **CrossBrowserTesting** - https://crossbrowsertesting.com

In `.env`:
```env
SELENIUM_GRID_URL=https://your-cloud-grid-url/wd/hub
```

In `config.yaml`:
```yaml
cloud_proxy:
  enabled: true
  use_selenium_grid: true
  selenium_grid_url: null  # From env
```

## BrowserStack Setup

BrowserStack provides cloud browsers for testing.

### 1. Registration

1. Register at https://www.browserstack.com
2. Get Username and Access Key

### 2. Configuration

In `.env`:
```env
BROWSERSTACK_ENABLED=true
BROWSERSTACK_USERNAME=your_username
BROWSERSTACK_ACCESS_KEY=your_access_key
```

In `config.yaml`:
```yaml
cloud_proxy:
  enabled: true
  browserstack:
    enabled: true
    username: null  # From env
    access_key: null  # From env
    browser_version: "latest"
    os: "Windows"
    os_version: "10"
```

## Configuration Examples

### Full Configuration with Proxy

```yaml
cloud_proxy:
  enabled: true
  type: http
  host: proxy.example.com
  port: 8080
  username: user123
  password: pass123
  use_selenium_grid: false
```

### Configuration with Selenium Grid

```yaml
cloud_proxy:
  enabled: true
  use_selenium_grid: true
  selenium_grid_url: http://grid.example.com:4444/wd/hub
```

### Configuration with BrowserStack

```yaml
cloud_proxy:
  enabled: true
  browserstack:
    enabled: true
    browser_version: "latest"
    os: "Windows"
    os_version: "11"
```

## How It Works

1. **HTTP Requests** (RSS, API) automatically use proxies via `requests.Session`
2. **Selenium Browsers** are configured with proxies via Chrome options
3. **Cloud Services** (Grid/BrowserStack) are used instead of local drivers

## Application to Parsers

All parsers automatically use cloud configuration:

- ✅ **LinkedIn** - via Selenium with proxy
- ✅ **Instagram** - via Selenium with proxy  
- ✅ **TikTok** - via Selenium with proxy
- ✅ **Reddit** - via API with proxy (if needed)
- ✅ **RSS** - via requests with proxy
- ✅ **YouTube** - via API (proxy optional)

## Testing

After configuration, run a test:

```bash
python test_parsers.py
```

Check logs - you should see proxy/cloud services being used.

## Advantages

✅ **Bypass Blocks** - use different IP addresses  
✅ **Reliability** - cloud services are more stable  
✅ **Scalability** - easily increase number of parallel requests  
✅ **Geographic Distribution** - can choose proxy regions

## Important Notes

⚠️ **Cost** - cloud services are usually paid  
⚠️ **Performance** - may be slower than local execution  
⚠️ **Configuration** - requires additional setup  
⚠️ **Security** - store credentials in `.env`, don't commit them
