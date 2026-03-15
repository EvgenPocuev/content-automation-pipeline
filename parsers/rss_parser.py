"""
RSS feed parser.
"""

import feedparser
import re
from typing import List, Dict, Optional
from datetime import datetime
from .base_parser import BaseParser


class RSSParser(BaseParser):
    """Parser for RSS feeds."""
    
    def __init__(self, config: Optional[Dict] = None):
        super().__init__(config)
        self.feeds = self.config.get('feeds', [])
    
    def parse(self, query: str, max_results: int = 50) -> List[Dict]:
        """
        Parse RSS feeds for content matching the query.
        
        Args:
            query: Search keywords
            max_results: Maximum number of items to retrieve
            
        Returns:
            List of parsed content dictionaries
        """
        results = []
        
        # Get feeds from config or use query as feed URL
        feeds_to_parse = self.feeds if self.feeds else [query] if self._is_url(query) else []
        
        for feed_url in feeds_to_parse:
            try:
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:max_results]:
                    # Check if entry matches query (if query is not a URL)
                    if not self._is_url(query):
                        searchable_text = f"{entry.title} {entry.get('summary', '')}".lower()
                        search_terms = self._extract_search_terms(query)
                        if search_terms and not any(term in searchable_text for term in search_terms):
                            continue
                    
                    content_dict = self._extract_entry_data(entry, feed)
                    if content_dict:
                        results.append(self.normalize_content(content_dict))
            
            except Exception as e:
                print(f"Error parsing RSS feed {feed_url}: {e}")
                continue
        
        return results
    
    def _extract_search_terms(self, query: str) -> List[str]:
        """Split a query string into keyword phrases for RSS filtering."""
        terms = [term.strip().lower() for term in query.split(',') if term.strip()]
        if terms:
            return terms
        
        return [
            term.strip().lower()
            for term in re.split(r'\s+', query)
            if len(term.strip()) >= 3
        ]
    
    def _is_url(self, string: str) -> bool:
        """Check if string is a URL."""
        return string.startswith('http://') or string.startswith('https://')
    
    def _extract_entry_data(self, entry, feed) -> Dict:
        """Extract data from RSS feed entry."""
        try:
            # Parse date
            post_date = datetime.now()
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                post_date = datetime(*entry.published_parsed[:6])
            elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                post_date = datetime(*entry.updated_parsed[:6])
            
            # Get content (prefer summary, fallback to description)
            content = entry.get('summary', '') or entry.get('description', '')
            
            # Clean HTML tags from content
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(content, 'html.parser')
            content = soup.get_text(strip=True)
            
            # Extract tags/categories
            tags = []
            if hasattr(entry, 'tags'):
                tags = [tag.term for tag in entry.tags]
            elif hasattr(entry, 'categories'):
                tags = entry.categories
            
            # RSS feeds typically don't have engagement metrics
            metrics = {
                'likes': 0,
                'comments': 0,
                'views': 0,
                'shares': 0
            }
            
            return {
                'title': entry.title,
                'content': content,
                'url': entry.link,
                'author': entry.get('author', feed.feed.get('title', 'Unknown')),
                'date': post_date,
                'metrics': metrics,
                'tags': tags,
                'feed_title': feed.feed.get('title', '')
            }
        except Exception as e:
            print(f"Error extracting RSS entry data: {e}")
            return None
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is an RSS feed URL."""
        # Simple check - can be improved
        return any(ext in url.lower() for ext in ['.rss', '.xml', '/feed', '/rss'])

