import argparse
import sys
import os
from datetime import datetime
from crawler import crawl_url
from github_scraper import scrape_github
from generator import generate_wordlist

def main():
    parser = argparse.ArgumentParser(description="Wordlist Generator Tool")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--url", help="URL to crawl")
    group.add_argument("--github", help="GitHub repository URL")
    
    parser.add_argument("--output", help="Output file path (defaults to wordlists folder with timestamp)", default=None)
    parser.add_argument("--depth", type=int, default=1, help="Crawling depth (default: 1)")
    
    args = parser.parse_args()
    
    # Create wordlists directory if it doesn't exist
    wordlists_dir = "wordlists"
    os.makedirs(wordlists_dir, exist_ok=True)
    
    # Generate default output filename if not provided
    if args.output is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if args.url:
            source_name = "url"
        else:
            source_name = "github"
        args.output = os.path.join(wordlists_dir, f"wordlist_{source_name}_{timestamp}.txt")
    
    data = {}
    
    if args.url:
        print(f"Crawling URL: {args.url}")
        data = crawl_url(args.url, args.depth)
    elif args.github:
        print(f"Scraping GitHub: {args.github}")
        data = scrape_github(args.github)
        
    if data:
        generate_wordlist(data, args.output)
        print(f"Wordlist generated at {args.output}")
    else:
        print("No data found.")

if __name__ == "__main__":
    main()
