import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse, urlunparse
import concurrent.futures
import threading
from queue import Queue
import sys

def normalize_url(url):
    """
    Removes fragment and query parameters to avoid duplicate crawling of the same page.
    """
    parsed = urlparse(url)
    # Reconstruct without fragment. Keep query? Maybe. 
    # For wordlist generation, query params might change content, but often they don't change the structure significantly.
    # Let's keep query for now but definitely remove fragment.
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, parsed.query, ''))

def crawl_url(url, depth=1, max_workers=10):
    """
    Crawls a URL and extracts file paths and directory names using multiple threads.
    Returns a dictionary where keys are source URLs and values are lists of found paths.
    """
    url = normalize_url(url)
    visited = set()
    results = {}
    lock = threading.Lock()
    
    # Queue holds tuples of (url, current_depth)
    # We don't use the queue object directly for scheduling, but the concept remains.
    
    visited.add(url)
    
    print(f"Starting crawl of {url} with depth {depth}...")
    
    def process_url(current_url, current_depth):
        try:
            # print(f"Fetching {current_url} (Depth {current_depth})")
            response = requests.get(current_url, timeout=10)
            response.raise_for_status()
        except Exception as e:
            # print(f"Error fetching {current_url}: {e}")
            return []

        soup = BeautifulSoup(response.text, 'html.parser')
        found_paths = set()
        new_links = []

        # 1. Extract from attributes
        for tag in soup.find_all(['a', 'link', 'script', 'img']):
            href = tag.get('href') or tag.get('src')
            if href:
                found_paths.add(href)
                
                # Recursive step for same domain
                full_url = urljoin(current_url, href)
                full_url = normalize_url(full_url)
                
                if urlparse(full_url).netloc == urlparse(url).netloc:
                     if current_depth < depth:
                         new_links.append((full_url, current_depth + 1))

        # 2. Regex scanning
        text = soup.get_text()
        path_pattern = re.compile(r'(?:/?[\w\-\.]+(?:/[\w\-\.]+)+)')
        matches = path_pattern.findall(text)
        found_paths.update(matches)
        
        with lock:
            results[current_url] = list(found_paths)
            
        return new_links

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            
            # Submit initial task
            f = executor.submit(process_url, url, 1)
            futures[f] = url
            
            processed_count = 0
            
            while futures:
                # Wait for any future to complete
                # Use a timeout to allow checking for KeyboardInterrupt if needed (though wait handles it)
                done, _ = concurrent.futures.wait(futures, return_when=concurrent.futures.FIRST_COMPLETED)
                
                for future in done:
                    original_url = futures.pop(future)
                    processed_count += 1
                    if processed_count % 10 == 0:
                        print(f"Processed {processed_count} URLs. Pending: {len(futures)}")
                        
                    try:
                        new_links = future.result()
                        for link, d in new_links:
                            with lock:
                                if link not in visited:
                                    visited.add(link)
                                    # Submit new task
                                    new_future = executor.submit(process_url, link, d)
                                    futures[new_future] = link
                    except Exception as e:
                        print(f"Task failed for {original_url}: {e}")
                        
    except KeyboardInterrupt:
        print("\nCrawl interrupted by user. Saving partial results...")
    
    return results
