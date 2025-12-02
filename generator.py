import json
from urllib.parse import urlparse
import os

def generate_wordlist(data, output_file):
    """
    Generates a wordlist file from the collected data.
    Data is a dict: {source_url: [list of paths]}
    Ensures all paths start with '/' and filters out base URLs.
    """
    
    # Ensure directory exists
    output_dir = os.path.dirname(output_file)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # We will write a structured text file
    # Format:
    # [Source: URL]
    # /path/to/file
    # ...
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            for source, paths in data.items():
                f.write(f"[{source}]\n")
                # Clean and dedupe paths
                clean_paths = []
                for p in paths:
                    p_stripped = p.strip()
                    
                    # Skip empty paths
                    if not p_stripped:
                        continue
                    
                    # Filter out full URLs (things that start with http:// or https://)
                    if p_stripped.startswith(('http://', 'https://')):
                        # Parse the URL to extract just the path
                        parsed = urlparse(p_stripped)
                        path = parsed.path
                        
                        # Skip if it's just a base URL (no path or just '/')
                        if not path or path == '/':
                            continue
                        
                        p_stripped = path
                    
                    # Skip fragments and anchors (things starting with #)
                    if p_stripped.startswith('#'):
                        continue
                    
                    # Ensure the path starts with '/'
                    if not p_stripped.startswith('/'):
                        p_stripped = '/' + p_stripped
                    
                    clean_paths.append(p_stripped)
                
                # Remove duplicates and sort
                clean_paths = sorted(list(set(clean_paths)))
                
                for p in clean_paths:
                    f.write(f"{p}\n")
                f.write("\n")
    except Exception as e:
        print(f"Error writing wordlist: {e}")
