# Wordlist Generator

A tool to generate wordlists for web crawlers from URLs or GitHub repositories.

## Features

- **URL Crawling**: Extracts paths from web pages
- **GitHub Scraping**: Extracts file paths from GitHub repositories
- **Auto-formatted Paths**: All paths automatically start with `/` for crawler compatibility
- **Base URL Filtering**: Filters out base URLs and keeps only the paths
- **Organized Output**: Wordlists are saved in a dedicated `wordlists/` folder with timestamps

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Crawl a URL

```bash
python main.py --url https://example.com --depth 2
```

### Scrape a GitHub Repository

```bash
python main.py --github https://github.com/user/repo
```

### Custom Output File

```bash
python main.py --url https://example.com --output custom_wordlist.txt
```

## Output Format

- All paths start with `/` for crawler compatibility
- Base URLs (without paths) are automatically filtered out
- Duplicate paths are removed
- Output is organized by source with labeled sections:

```
[https://example.com]
/path/to/page
/api/endpoint
/docs/reference

[https://example.com/subpage]
/subpage/path
/subpage/resource
```

## Folder Structure

- `wordlists/` - Contains all generated wordlists with timestamps
- `main.py` - Entry point for the tool
- `crawler.py` - URL crawling logic
- `github_scraper.py` - GitHub repository scraping
- `generator.py` - Wordlist generation and formatting

## Notes for Crawlers

- All paths are formatted with a leading `/` for direct use with crawlers
- Base URLs without path components are excluded
- Fragments (e.g., `#section`) are automatically filtered out
- Full URLs are parsed to extract only the path component
