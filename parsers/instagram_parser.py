"""
Instagram Reels parser.
Note: Instagram has strict anti-scraping measures. This parser uses unofficial methods.
"""

import requests
import re
import json
from typing import List, Dict, Optional
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from .base_parser import BaseParser


class InstagramParser(BaseParser):
    """Parser for Instagram Reels."""
    
    def __init__(self, config: Optional[Dict] = None):
        super().__init__(config)
        self.base_url = "https://www.instagram.com"
        self.driver = None
        self.username = self.config.get('username')
        self.password = self.config.get('password')
        self.include_reels_only = self.config.get('include_reels_only', True)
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
    
    def _login(self):
        """Login to Instagram (use with caution - may violate ToS)."""
        if not self.username or not self.password:
            return False
        
        if not self.driver:
            self._init_driver()
        
        try:
            self.driver.get(f"{self.base_url}/accounts/login/")
            
            import time
            time.sleep(3)
            
            # Enter username
            username_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "username"))
            )
            username_field.send_keys(self.username)
            
            # Enter password
            password_field = self.driver.find_element(By.NAME, "password")
            password_field.send_keys(self.password)
            
            # Click login button
            login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            login_button.click()
            
            time.sleep(5)
            
            # Check if login was successful
            if "instagram.com" in self.driver.current_url and "accounts/login" not in self.driver.current_url:
                return True
        
        except Exception as e:
            print(f"Error logging into Instagram: {e}")
        
        return False
    
    def parse(self, query: str, max_results: int = 30) -> List[Dict]:
        """
        Parse Instagram Reels based on hashtag or query.
        
        Args:
            query: Hashtag (without #) or search query
            max_results: Maximum number of Reels to retrieve
            
        Returns:
            List of parsed content dictionaries
        """
        results = []
        
        try:
            # Login if credentials provided
            if self.username and self.password:
                self._login()
            
            # Search for hashtag or query
            if query.startswith('#'):
                query = query[1:]
            
            # Instagram Reels hashtag URL
            hashtag_url = f"{self.base_url}/explore/tags/{query}/"
            
            if not self.driver:
                self._init_driver()
            
            self.driver.get(hashtag_url)
            
            import time
            time.sleep(5)
            
            # Scroll to load more content
            for _ in range(3):  # Scroll 3 times
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Extract Reels links
            try:
                # Find all article elements (posts/reels)
                articles = self.driver.find_elements(By.TAG_NAME, "article")
                
                reel_urls = []
                for article in articles[:max_results * 2]:  # Get more to filter
                    try:
                        links = article.find_elements(By.TAG_NAME, "a")
                        for link in links:
                            href = link.get_attribute('href')
                            if href and '/reel/' in href:
                                if href not in reel_urls:
                                    reel_urls.append(href)
                                    if len(reel_urls) >= max_results:
                                        break
                        if len(reel_urls) >= max_results:
                            break
                    except:
                        continue
                
                # Extract data from each Reel
                for reel_url in reel_urls[:max_results]:
                    try:
                        content_dict = self._extract_reel_data(reel_url)
                        if content_dict:
                            results.append(self.normalize_content(content_dict))
                    except Exception as e:
                        print(f"Error extracting Reel {reel_url}: {e}")
                        continue
            
            except Exception as e:
                print(f"Error parsing Instagram page: {e}")
        
        except Exception as e:
            print(f"Error parsing Instagram: {e}")
        
        return results
    
    def _extract_reel_data(self, reel_url: str) -> Optional[Dict]:
        """Extract data from an Instagram Reel page."""
        try:
            if not self.driver:
                self._init_driver()
            
            self.driver.get(reel_url)
            
            import time
            time.sleep(3)
            
            title = ""
            content = ""
            author = ""
            metrics = {'likes': 0, 'comments': 0, 'views': 0, 'shares': 0}
            
            # Try to extract description/caption
            try:
                # Look for caption element
                caption_elem = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='post-caption']"))
                )
                content = caption_elem.text
                title = content[:100] + "..." if len(content) > 100 else content
            except:
                try:
                    # Alternative selector
                    caption_elem = self.driver.find_element(By.CSS_SELECTOR, "h1")
                    content = caption_elem.text
                    title = content[:100] + "..." if len(content) > 100 else content
                except:
                    pass
            
            # Try to extract author
            try:
                author_elem = self.driver.find_element(By.CSS_SELECTOR, "header a")
                author = author_elem.text
            except:
                pass
            
            # Try to extract metrics
            try:
                # Likes
                likes_elem = self.driver.find_elements(By.XPATH, "//span[contains(text(), 'likes') or contains(text(), 'like')]")
                if likes_elem:
                    likes_text = likes_elem[0].text
                    metrics['likes'] = self._parse_count(likes_text)
                
                # Comments (estimate from "X comments" text)
                comments_elem = self.driver.find_elements(By.XPATH, "//span[contains(text(), 'comments') or contains(text(), 'comment')]")
                if comments_elem:
                    comments_text = comments_elem[0].text
                    metrics['comments'] = self._parse_count(comments_text)
                
                # Views (for Reels)
                views_elem = self.driver.find_elements(By.XPATH, "//span[contains(text(), 'views') or contains(text(), 'view')]")
                if views_elem:
                    views_text = views_elem[0].text
                    metrics['views'] = self._parse_count(views_text)
            except:
                pass
            
            # Extract hashtags from content
            tags = re.findall(r'#\w+', content)
            tags = [tag[1:] for tag in tags]  # Remove # symbol
            
            return {
                'title': title or "Instagram Reel",
                'content': content,
                'url': reel_url,
                'author': author or 'Unknown',
                'date': datetime.now(),
                'metrics': metrics,
                'tags': tags
            }
        
        except Exception as e:
            print(f"Error extracting Instagram Reel data: {e}")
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
        """Validate if URL is an Instagram URL."""
        return 'instagram.com' in url.lower()
    
    def close(self):
        """Close the browser driver."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def __del__(self):
        """Cleanup on deletion."""
        self.close()

