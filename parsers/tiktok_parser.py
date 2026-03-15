"""
TikTok content parser.
Note: TikTok has strict anti-scraping measures. This parser uses unofficial methods.
"""

import requests
import re
import json
from typing import List, Dict, Optional
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
from .base_parser import BaseParser


class TikTokParser(BaseParser):
    """Parser for TikTok videos."""
    
    def __init__(self, config: Optional[Dict] = None):
        super().__init__(config)
        self.base_url = "https://www.tiktok.com"
        self.driver = None
        self.access_token = self.config.get('access_token')
        self.cloud_proxy_config = self.config.get('cloud_proxy', {})
    
    def _init_driver(self):
        """Initialize Selenium WebDriver."""
        if self.driver is None:
            # Use cloud proxy manager if configured
            if self.proxy_manager:
                use_grid = self.cloud_proxy_config.get('use_selenium_grid', False)
                self.driver = self.proxy_manager.get_selenium_driver(headless=True, use_grid=use_grid)
            else:
                chrome_options = Options()
                chrome_options.add_argument('--headless')
                chrome_options.add_argument('--no-sandbox')
                chrome_options.add_argument('--disable-dev-shm-usage')
                chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
                
                self.driver = webdriver.Chrome(options=chrome_options)
    
    def parse(self, query: str, max_results: int = 30) -> List[Dict]:
        """
        Parse TikTok videos based on search query or hashtag.
        
        Args:
            query: Search keywords or hashtag
            max_results: Maximum number of videos to retrieve
            
        Returns:
            List of parsed content dictionaries
        """
        results = []
        
        try:
            # TikTok search URL
            search_url = f"{self.base_url}/search?q={query}"
            
            if not self.driver:
                self._init_driver()
            
            self.driver.get(search_url)
            
            # Wait for page to load
            import time
            time.sleep(5)
            
            # Try to extract video data from page
            try:
                # TikTok stores video data in JSON-LD or script tags
                page_source = self.driver.page_source
                
                # Look for video links
                video_links = re.findall(r'https://www\.tiktok\.com/@[\w\.]+/video/\d+', page_source)
                
                unique_videos = list(set(video_links))[:max_results]
                
                for video_url in unique_videos:
                    try:
                        content_dict = self._extract_video_data(video_url)
                        if content_dict:
                            results.append(self.normalize_content(content_dict))
                    except Exception as e:
                        print(f"Error extracting video {video_url}: {e}")
                        continue
            
            except Exception as e:
                print(f"Error parsing TikTok page: {e}")
        
        except Exception as e:
            print(f"Error parsing TikTok: {e}")
        
        return results
    
    def _extract_video_data(self, video_url: str) -> Optional[Dict]:
        """Extract data from a TikTok video page."""
        try:
            if not self.driver:
                self._init_driver()
            
            self.driver.get(video_url)
            import time
            time.sleep(3)
            
            # Extract video information
            title = ""
            content = ""
            author = ""
            metrics = {'likes': 0, 'comments': 0, 'views': 0, 'shares': 0}
            
            try:
                # Try to find video description
                description_elem = self.driver.find_element(By.CSS_SELECTOR, "[data-e2e='browse-video-desc']")
                content = description_elem.text
                title = content[:100] + "..." if len(content) > 100 else content
            except:
                try:
                    # Alternative selector
                    description_elem = self.driver.find_element(By.CSS_SELECTOR, ".video-meta-caption")
                    content = description_elem.text
                    title = content[:100] + "..." if len(content) > 100 else content
                except:
                    pass
            
            # Try to find author
            try:
                author_elem = self.driver.find_element(By.CSS_SELECTOR, "[data-e2e='browse-username']")
                author = author_elem.text
            except:
                pass
            
            # Try to extract metrics
            try:
                # Likes
                likes_elem = self.driver.find_elements(By.CSS_SELECTOR, "[data-e2e='browse-like-count']")
                if likes_elem:
                    likes_text = likes_elem[0].text
                    metrics['likes'] = self._parse_count(likes_text)
                
                # Comments
                comments_elem = self.driver.find_elements(By.CSS_SELECTOR, "[data-e2e='browse-comment-count']")
                if comments_elem:
                    comments_text = comments_elem[0].text
                    metrics['comments'] = self._parse_count(comments_text)
                
                # Views
                views_elem = self.driver.find_elements(By.CSS_SELECTOR, "[data-e2e='browse-video-views']")
                if views_elem:
                    views_text = views_elem[0].text
                    metrics['views'] = self._parse_count(views_text)
            except:
                pass
            
            return {
                'title': title or "TikTok Video",
                'content': content,
                'url': video_url,
                'author': author or 'Unknown',
                'date': datetime.now(),
                'metrics': metrics,
                'tags': []
            }
        
        except Exception as e:
            print(f"Error extracting TikTok video data: {e}")
            return None
    
    def _parse_count(self, count_str: str) -> int:
        """Parse count string like '1.2M', '500K', etc. to integer."""
        if not count_str:
            return 0
        
        count_str = count_str.strip().upper()
        
        multipliers = {
            'K': 1000,
            'M': 1000000,
            'B': 1000000000
        }
        
        for suffix, multiplier in multipliers.items():
            if suffix in count_str:
                number = float(re.sub(r'[^\d.]', '', count_str))
                return int(number * multiplier)
        
        # Try to parse as regular number
        try:
            return int(re.sub(r'[^\d]', '', count_str))
        except:
            return 0
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is a TikTok URL."""
        return 'tiktok.com' in url.lower()
    
    def close(self):
        """Close the browser driver."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def __del__(self):
        """Cleanup on deletion."""
        self.close()

