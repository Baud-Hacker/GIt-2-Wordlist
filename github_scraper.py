import requests
import re

def scrape_github(repo_url):
    """
    Scrapes a GitHub repository for file and directory names.
    Returns a dictionary with the repo URL as key and list of file paths as values.
    """
    # Convert github.com URL to api.github.com
    # Example: https://github.com/user/repo -> https://api.github.com/repos/user/repo/git/trees/main?recursive=1
    
    match = re.search(r'github\.com/([^/]+)/([^/]+)', repo_url)
    if not match:
        print("Invalid GitHub URL")
        return {}
    
    owner, repo = match.groups()
    
    # Try to find the default branch (usually main or master)
    # For simplicity, we'll try 'main' then 'master' or just list the repo info to find it.
    api_base = f"https://api.github.com/repos/{owner}/{repo}"
    
    try:
        resp = requests.get(api_base)
        resp.raise_for_status()
        default_branch = resp.json().get('default_branch', 'main')
    except:
        default_branch = 'main'

    tree_url = f"{api_base}/git/trees/{default_branch}?recursive=1"
    
    try:
        response = requests.get(tree_url)
        response.raise_for_status()
        data = response.json()
        
        paths = []
        if 'tree' in data:
            for item in data['tree']:
                path = item['path']
                # Ensure path starts with '/'
                if not path.startswith('/'):
                    path = '/' + path
                paths.append(path)
        
        return {repo_url: paths}
        
    except Exception as e:
        print(f"Error scraping GitHub: {e}")
        return {}
