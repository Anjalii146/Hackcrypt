import requests
import re
from urllib.parse import urljoin, urlparse

class OuroborosCrawler:
    def __init__(self):
        self.visited = set()
        self.urls_to_scan = []
        
    def crawl(self, base_url: str, depth: int = 2):
        """
        Crawl the target URL to discover attack surface.
        Returns a list of unique internal URLs found.
        """
        print(f"🕷️  Crawler started on {base_url} (Depth: {depth})")
        
        self.visited = set()
        queue = [(base_url, 0)]
        self.visited.add(base_url)
        self.urls_to_scan = [base_url]
        
        domain = urlparse(base_url).netloc
        
        while queue:
            current_url, current_depth = queue.pop(0)
            
            if current_depth >= depth:
                continue
            
            try:
                response = requests.get(current_url, timeout=3)
                if response.status_code == 200:
                    # Simple regex to find links (href="...")
                    links = re.findall(r'href=[\'"]?([^\'" >]+)', response.text)
                    
                    for link in links:
                        # Normalize URL
                        absolute_link = urljoin(current_url, link)
                        
                        # Only follow internal links
                        if urlparse(absolute_link).netloc == domain:
                            if absolute_link not in self.visited:
                                self.visited.add(absolute_link)
                                self.urls_to_scan.append(absolute_link)
                                queue.append((absolute_link, current_depth + 1))
                                
            except Exception:
                continue
                
        print(f"🕷️  Crawler finished. Discovered {len(self.urls_to_scan)} endpoints.")
        return list(self.visited)
