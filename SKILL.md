---
name: browser-automation
description: Automates web browser operations for content scraping and data extraction. Use when the user asks to visit a website, scrape web content, extract data from pages, capture screenshots, or automate browser tasks. Handles both static and dynamic pages, supports manual login workflows, and returns structured data. Trigger on phrases like "scrape this website", "extract data from [URL]", "get content from this page", "automate browser to visit", or "capture screenshot of".
compatibility:
  required_tools:
    - Bash
  dependencies:
    - playwright
    - python3
---

# Browser Automation Skill

Automates browser operations for web scraping, data extraction, and content capture using Playwright. Supports semi-automated workflows where manual login is required.

## Core Capabilities

1. **Open browser and navigate** to any URL
2. **Wait for manual login** when authentication is needed
3. **Extract content** from pages (text, structured data, metadata)
4. **Capture screenshots** of pages or specific elements
5. **Handle dynamic content** that loads via JavaScript
6. **Return structured data** in JSON, Markdown, or CSV format

## When to Use This Skill

Use this skill when the user wants to:
- Scrape content from websites (articles, product data, listings)
- Extract specific fields from web pages (titles, prices, descriptions)
- Capture screenshots of websites
- Automate repetitive browser tasks
- Access content from pages that require JavaScript to render

## Workflow Pattern

### Standard Flow
1. Install Playwright if not already available
2. Launch browser (visible by default for manual login)
3. Navigate to target URL
4. If login required: pause and prompt user to log in manually
5. After login confirmed: execute scraping/extraction logic
6. Return results in requested format
7. Close browser

### Semi-Automated Login
When a site requires authentication:
- Browser opens in **visible mode** (not headless)
- Script **pauses** and displays message: "Please log in manually. Press Enter when done."
- User completes login in the browser window
- User returns to terminal and presses Enter
- Script continues with data extraction

## Installation Check

Before running any browser automation, check if Playwright is installed:

```bash
python3 -c "import playwright" 2>/dev/null || pip install playwright
playwright install chromium
```

## Basic Usage Pattern

### Simple Page Scraping

```python
from playwright.sync_api import sync_playwright
import json

def scrape_page(url, selectors=None):
    """
    Scrape content from a web page.
    
    Args:
        url: Target URL
        selectors: Dict of {field_name: css_selector} to extract
    
    Returns:
        Dict with extracted data
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # Visible for login
        page = browser.new_page()
        
        page.goto(url, wait_until='networkidle')
        
        # Extract data
        data = {}
        if selectors:
            for field, selector in selectors.items():
                try:
                    element = page.query_selector(selector)
                    data[field] = element.inner_text() if element else None
                except Exception as e:
                    data[field] = f"Error: {str(e)}"
        else:
            # Default: get page title and body text
            data['title'] = page.title()
            data['url'] = page.url
            data['content'] = page.inner_text('body')
        
        browser.close()
        return data
```

### With Manual Login Support

```python
def scrape_with_login(url, selectors=None):
    """Scrape page that requires manual login."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        page.goto(url, wait_until='networkidle')
        
        # Pause for manual login
        print("\n" + "="*60)
        print("MANUAL LOGIN REQUIRED")
        print("="*60)
        print(f"Browser opened at: {url}")
        print("Please complete login in the browser window.")
        print("Press Enter here when you're done logging in...")
        print("="*60 + "\n")
        
        input()  # Wait for user confirmation
        
        print("Continuing with data extraction...")
        
        # Now extract data (user is logged in)
        data = {}
        if selectors:
            for field, selector in selectors.items():
                try:
                    element = page.query_selector(selector)
                    data[field] = element.inner_text() if element else None
                except Exception as e:
                    data[field] = f"Error: {str(e)}"
        else:
            data['title'] = page.title()
            data['url'] = page.url
            data['content'] = page.inner_text('body')
        
        browser.close()
        return data
```

## Common Extraction Patterns

### Extract Structured Data

```python
# Extract multiple items (e.g., product listings)
items = page.query_selector_all('.product-card')
products = []
for item in items:
    products.append({
        'title': item.query_selector('.title').inner_text(),
        'price': item.query_selector('.price').inner_text(),
        'link': item.query_selector('a').get_attribute('href')
    })
```

### Wait for Dynamic Content

```python
# Wait for specific element to appear
page.wait_for_selector('.content-loaded', timeout=10000)

# Wait for network to be idle
page.wait_for_load_state('networkidle')

# Wait for specific condition
page.wait_for_function('document.querySelectorAll(".item").length > 10')
```

### Capture Screenshots

```python
# Full page screenshot
page.screenshot(path='screenshot.png', full_page=True)

# Specific element
element = page.query_selector('.main-content')
element.screenshot(path='element.png')
```

## Output File Management

### Default Output Directory

All output files (screenshots, JSON data, CSV files) are automatically saved to:
```
E:\ai-下载素材
```

### File Naming Convention

Files are automatically named using the format:
```
{timestamp}_{domain}_{type}.{ext}
```

Example:
```
20260430_143022_example.com_data.json
20260430_143022_example.com_screenshot.png
```

### Custom Output Path

You can override the default directory using the `--output` parameter:
```bash
python scrape.py https://example.com --output /custom/path/result.json
```

### Automatic Directory Creation

If the output directory doesn't exist, it will be created automatically.

## Output Formats

### JSON Output
```python
import json
result = scrape_page(url, selectors)
print(json.dumps(result, indent=2, ensure_ascii=False))
```

### Markdown Output
```python
def format_as_markdown(data):
    md = f"# {data.get('title', 'Scraped Content')}\n\n"
    md += f"**URL:** {data.get('url', 'N/A')}\n\n"
    for key, value in data.items():
        if key not in ['title', 'url']:
            md += f"## {key.replace('_', ' ').title()}\n\n{value}\n\n"
    return md
```

### CSV Output
```python
import csv
def save_as_csv(items, filename):
    if not items:
        return
    keys = items[0].keys()
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(items)
```

## Error Handling

Always wrap browser operations in try-except blocks:

```python
try:
    page.goto(url, timeout=30000)
except Exception as e:
    print(f"Failed to load page: {e}")
    browser.close()
    return None
```

## Best Practices

1. **Use visible mode (headless=False)** when login might be needed
2. **Wait for content to load** before extracting (use `wait_for_selector` or `networkidle`)
3. **Handle missing elements gracefully** with try-except or null checks
4. **Close browser** in finally block to prevent resource leaks
5. **Respect robots.txt** and rate limits
6. **Add delays** between requests if scraping multiple pages

## Example: Complete Workflow

```python
#!/usr/bin/env python3
from playwright.sync_api import sync_playwright
import json
import sys

def main():
    url = sys.argv[1] if len(sys.argv) > 1 else input("Enter URL: ")
    needs_login = input("Does this site require login? (y/n): ").lower() == 'y'
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        try:
            page.goto(url, wait_until='networkidle')
            
            if needs_login:
                print("\nPlease log in manually. Press Enter when done...")
                input()
            
            # Extract data
            data = {
                'title': page.title(),
                'url': page.url,
                'content': page.inner_text('body')[:500]  # First 500 chars
            }
            
            # Save results
            with open('scraped_data.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"\nData saved to scraped_data.json")
            print(json.dumps(data, indent=2, ensure_ascii=False))
            
        finally:
            browser.close()

if __name__ == '__main__':
    main()
```

## Troubleshooting

**Browser doesn't open:**
- Run `playwright install chromium`
- Check if display is available (for headless environments, use `headless=True`)

**Elements not found:**
- Use `page.wait_for_selector()` before querying
- Inspect page with browser DevTools to verify selectors
- Try waiting for `networkidle` state

**Login doesn't persist:**
- Ensure you're not closing the browser between login and scraping
- Consider saving browser context/cookies for reuse

**Timeout errors:**
- Increase timeout: `page.goto(url, timeout=60000)`
- Check network connectivity
- Verify URL is accessible