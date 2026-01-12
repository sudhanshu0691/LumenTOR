"""
TOR-based Dark Web Crawler
Crawls .onion services through TOR SOCKS proxy
"""

import requests
import time
import re
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from datetime import datetime
import socket
import socks
from typing import List, Set, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TORCrawler:
    """Dark Web crawler using TOR network"""
    
    def __init__(self, tor_proxy='127.0.0.1', tor_port=9050, timeout=30):
        """
        Initialize TOR crawler
        
        Args:
            tor_proxy: TOR SOCKS proxy host
            tor_port: TOR SOCKS proxy port (default 9050)
            timeout: Request timeout in seconds
        """
        self.tor_proxy = tor_proxy
        self.tor_port = tor_port
        self.timeout = timeout
        self.session = None
        self.crawled_urls: Set[str] = set()
        self.failed_urls: Set[str] = set()
        self.is_running = False
        self.max_depth = 2
        self.delay = 2  # Delay between requests (seconds)
        
        self._setup_session()
    
    def _setup_session(self):
        """Configure requests session with TOR proxy"""
        self.session = requests.Session()
        self.session.proxies = {
            'http': f'socks5h://{self.tor_proxy}:{self.tor_port}',
            'https': f'socks5h://{self.tor_proxy}:{self.tor_port}'
        }
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def _is_onion_url(self, url: str) -> bool:
        """Check if URL is a .onion address"""
        return '.onion' in url.lower()
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL format"""
        if not url.startswith('http'):
            url = 'http://' + url
        return url.rstrip('/')
    
    def _extract_links(self, html: str, base_url: str) -> List[str]:
        """Extract all .onion links from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        links = []
        
        for tag in soup.find_all(['a', 'link']):
            href = tag.get('href', '')
            if href:
                full_url = urljoin(base_url, href)
                if self._is_onion_url(full_url):
                    links.append(self._normalize_url(full_url))
        
        return list(set(links))  # Remove duplicates
    
    def _extract_images(self, html: str, base_url: str) -> List[str]:
        """Extract image URLs from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        images = []
        
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if src:
                full_url = urljoin(base_url, src)
                images.append(full_url)
        
        return images
    
    def _extract_text(self, html: str) -> str:
        """Extract clean text from HTML"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def _get_title(self, html: str) -> str:
        """Extract page title"""
        soup = BeautifulSoup(html, 'html.parser')
        title_tag = soup.find('title')
        return title_tag.get_text().strip() if title_tag else ''
    
    def crawl_url(self, url: str, depth: int = 0) -> Optional[dict]:
        """
        Crawl a single URL
        
        Args:
            url: URL to crawl
            depth: Current crawling depth
            
        Returns:
            Dictionary with crawled data or None if failed
        """
        if not self.is_running:
            return None
        
        if url in self.crawled_urls or url in self.failed_urls:
            return None
        
        if depth > self.max_depth:
            return None
        
        try:
            logger.info(f"Crawling: {url} (depth: {depth})")
            
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            response.raise_for_status()
            
            html = response.text
            title = self._get_title(html)
            text = self._extract_text(html)
            links = self._extract_links(html, url)
            images = self._extract_images(html, url)
            
            self.crawled_urls.add(url)
            
            result = {
                'url': url,
                'title': title,
                'html_content': html,
                'text_content': text,
                'status_code': response.status_code,
                'links': links,
                'images': images,
                'depth': depth,
                'crawled_at': datetime.utcnow().isoformat()
            }
            
            # Respect rate limits
            time.sleep(self.delay)
            
            return result
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to crawl {url}: {str(e)}")
            self.failed_urls.add(url)
            return None
        except Exception as e:
            logger.error(f"Unexpected error crawling {url}: {str(e)}")
            self.failed_urls.add(url)
            return None
    
    def crawl_recursive(self, seed_urls: List[str], max_urls: int = 50):
        """
        Recursively crawl starting from seed URLs
        
        Args:
            seed_urls: List of starting URLs
            max_urls: Maximum number of URLs to crawl
        """
        self.is_running = True
        queue = [(url, 0) for url in seed_urls]  # (url, depth)
        
        while self.is_running and queue and len(self.crawled_urls) < max_urls:
            url, depth = queue.pop(0)
            
            result = self.crawl_url(url, depth)
            
            if result:
                # Add discovered links to queue
                for link in result.get('links', []):
                    if link not in self.crawled_urls and link not in self.failed_urls:
                        if depth < self.max_depth:
                            queue.append((link, depth + 1))
                
                yield result
    
    def stop(self):
        """Stop the crawler"""
        self.is_running = False
        logger.info("Crawler stopped")
    
    def get_status(self) -> dict:
        """Get crawler status"""
        return {
            'is_running': self.is_running,
            'crawled_count': len(self.crawled_urls),
            'failed_count': len(self.failed_urls),
            'max_depth': self.max_depth
        }
