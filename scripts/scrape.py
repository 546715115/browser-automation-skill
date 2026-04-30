#!/usr/bin/env python3
"""
Browser automation script for web scraping with manual login support.

Usage:
    python scrape.py <url> [--login] [--selectors key:selector ...] [--format json|md|csv] [--output file]

Examples:
    # Simple scraping
    python scrape.py https://example.com

    # With manual login
    python scrape.py https://example.com --login

    # Extract specific fields
    python scrape.py https://example.com --selectors title:h1 price:.price-tag

    # Save as markdown
    python scrape.py https://example.com --format md --output result.md
"""

import argparse
import json
import sys
import os
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Error: Playwright not installed. Installing now...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright"])
    subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
    from playwright.sync_api import sync_playwright

# 默认输出目录
DEFAULT_OUTPUT_DIR = r"E:\ai-下载素材"

def ensure_output_dir():
    """确保输出目录存在"""
    if not os.path.exists(DEFAULT_OUTPUT_DIR):
        os.makedirs(DEFAULT_OUTPUT_DIR)
        print(f"创建输出目录: {DEFAULT_OUTPUT_DIR}")
    return DEFAULT_OUTPUT_DIR

def generate_filename(url, file_type, extension):
    """生成输出文件名"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    domain = urlparse(url).netloc.replace("www.", "").split(".")[0]
    # 清理域名中的特殊字符
    domain = "".join(c for c in domain if c.isalnum() or c in ('-', '_'))
    return f"{timestamp}_{domain}_{file_type}.{extension}"


def scrape_page(url, selectors=None, needs_login=False, headless=False):
    """
    Scrape content from a web page.

    Args:
        url: Target URL
        selectors: Dict of {field_name: css_selector}
        needs_login: Whether to pause for manual login
        headless: Run browser in headless mode

    Returns:
        Dict with extracted data
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()

        try:
            print(f"Navigating to {url}...")
            page.goto(url, wait_until='networkidle', timeout=30000)

            if needs_login:
                print("\n" + "="*60)
                print("MANUAL LOGIN REQUIRED")
                print("="*60)
                print(f"Browser opened at: {url}")
                print("Please complete login in the browser window.")
                print("Press Enter here when you're done logging in...")
                print("="*60 + "\n")
                input()
                print("Continuing with data extraction...\n")

            # Extract data
            data = {}

            if selectors:
                for field, selector in selectors.items():
                    try:
                        element = page.query_selector(selector)
                        if element:
                            data[field] = element.inner_text().strip()
                        else:
                            data[field] = None
                            print(f"Warning: Selector '{selector}' not found for field '{field}'")
                    except Exception as e:
                        data[field] = f"Error: {str(e)}"
                        print(f"Error extracting '{field}': {e}")
            else:
                # Default: extract basic page info
                data['title'] = page.title()
                data['url'] = page.url
                data['content'] = page.inner_text('body')

            print(f"Successfully extracted {len(data)} fields")
            return data

        except Exception as e:
            print(f"Error during scraping: {e}")
            return None
        finally:
            browser.close()


def format_as_markdown(data):
    """Format scraped data as Markdown."""
    md = f"# {data.get('title', 'Scraped Content')}\n\n"
    md += f"**URL:** {data.get('url', 'N/A')}\n\n"

    for key, value in data.items():
        if key not in ['title', 'url']:
            md += f"## {key.replace('_', ' ').title()}\n\n"
            md += f"{value}\n\n"

    return md


def save_as_csv(data, filename):
    """Save data as CSV (for list of items)."""
    import csv

    if isinstance(data, dict):
        data = [data]

    if not data:
        print("No data to save")
        return

    keys = data[0].keys()
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)


def main():
    parser = argparse.ArgumentParser(
        description='Browser automation for web scraping',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument('url', help='Target URL to scrape')
    parser.add_argument('--login', action='store_true',
                       help='Pause for manual login before scraping')
    parser.add_argument('--selectors', nargs='+', metavar='KEY:SELECTOR',
                       help='CSS selectors to extract (format: field:selector)')
    parser.add_argument('--format', choices=['json', 'md', 'csv'], default='json',
                       help='Output format (default: json)')
    parser.add_argument('--output', '-o', help='Output file path')
    parser.add_argument('--headless', action='store_true',
                       help='Run browser in headless mode (not recommended with --login)')

    args = parser.parse_args()

    # Parse selectors
    selectors = None
    if args.selectors:
        selectors = {}
        for item in args.selectors:
            if ':' not in item:
                print(f"Error: Invalid selector format '{item}'. Use KEY:SELECTOR")
                sys.exit(1)
            key, selector = item.split(':', 1)
            selectors[key] = selector

    # Scrape
    data = scrape_page(
        url=args.url,
        selectors=selectors,
        needs_login=args.login,
        headless=args.headless and not args.login
    )

    if not data:
        print("Scraping failed")
        sys.exit(1)

    # Format output
    if args.format == 'json':
        output = json.dumps(data, indent=2, ensure_ascii=False)
    elif args.format == 'md':
        output = format_as_markdown(data)
    elif args.format == 'csv':
        if args.output:
            save_as_csv(data, args.output)
            print(f"Data saved to {args.output}")
            return
        else:
            print("Error: --output required for CSV format")
            sys.exit(1)

    # Save or print
    if args.output:
        output_path = args.output
    else:
        # 使用默认输出目录
        output_dir = ensure_output_dir()
        filename = generate_filename(args.url, 'data',
                                     'json' if args.format == 'json' else 'md')
        output_path = os.path.join(output_dir, filename)

    Path(output_path).write_text(output, encoding='utf-8')
    print(f"✅ 数据已保存到: {output_path}")


if __name__ == '__main__':
    main()