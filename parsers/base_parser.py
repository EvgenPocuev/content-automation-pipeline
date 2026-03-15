"""
Base parser class that all platform parsers should inherit from.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime


class BaseParser(ABC):
    """Base class for all content parsers."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the parser.
        
        Args:
            config: Optional configuration dictionary for the parser
        """
        self.config = config or {}
        self.name = self.__class__.__name__
        
        # Cloud/Proxy configuration
        self.cloud_proxy_config = self.config.get('cloud_proxy', {})
        if self.cloud_proxy_config:
            from utils.cloud_proxy import CloudProxyManager
            self.proxy_manager = CloudProxyManager(self.cloud_proxy_config)
        else:
            self.proxy_manager = None
    
    @abstractmethod
    def parse(self, query: str, max_results: int = 10) -> List[Dict]:
        """
        Parse content from the platform based on query.
        
        Args:
            query: Search query or keywords
            max_results: Maximum number of results to return
            
        Returns:
            List of dictionaries containing parsed content with structure:
            {
                'title': str,
                'content': str,
                'url': str,
                'author': str,
                'date': datetime,
                'platform': str,
                'metrics': {
                    'likes': int,
                    'comments': int,
                    'views': int,
                    'shares': int
                },
                'tags': List[str]
            }
        """
        pass
    
    @abstractmethod
    def validate_url(self, url: str) -> bool:
        """
        Validate if URL belongs to this platform.
        
        Args:
            url: URL to validate
            
        Returns:
            True if URL is valid for this platform
        """
        pass
    
    def normalize_content(self, content: Dict) -> Dict:
        """
        Normalize content structure to standard format.
        
        Args:
            content: Raw content dictionary from platform
            
        Returns:
            Normalized content dictionary
        """
        return {
            'title': content.get('title', ''),
            'content': content.get('content', ''),
            'url': content.get('url', ''),
            'author': content.get('author', 'Unknown'),
            'date': content.get('date', datetime.now()),
            'platform': self.name.replace('Parser', '').lower(),
            'metrics': content.get('metrics', {
                'likes': 0,
                'comments': 0,
                'views': 0,
                'shares': 0
            }),
            'tags': content.get('tags', []),
            'raw_data': content  # Keep original data for reference
        }
    
    def calculate_popularity_score(self, metrics: Dict) -> float:
        """
        Calculate popularity score based on metrics.
        
        Args:
            metrics: Dictionary with likes, comments, views, shares
            
        Returns:
            Popularity score (weighted sum)
        """
        likes = metrics.get('likes', 0) * 1.0
        comments = metrics.get('comments', 0) * 2.0
        views = metrics.get('views', 0) * 0.1
        shares = metrics.get('shares', 0) * 1.5
        
        return likes + comments + views + shares

