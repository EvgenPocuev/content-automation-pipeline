"""
LinkedIn content parser.
Note: LinkedIn has strict anti-scraping measures. This parser uses unofficial methods.
"""

import time
import re
from typing import List, Dict, Optional
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup
import requests

from .base_parser import BaseParser


class LinkedInParser(BaseParser):
    """Parser for LinkedIn posts."""
    
    def __init__(self, config: Optional[Dict] = None):
        super().__init__(config)
        self.driver = None
        self.base_url = "https://www.linkedin.com"
        self.cloud_proxy_config = self.config.get('cloud_proxy', {})
        
    def _init_driver(self):
        """Initialize Selenium WebDriver."""
        if self.driver is None:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # User agent to avoid detection
            chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            
            self.driver = webdriver.Chrome(options=chrome_options)
    
    def _login(self, email: str, password: str):
        """Login to LinkedIn (use with caution - may violate ToS)."""
        if not self.driver:
            self._init_driver()
            
        self.driver.get(f"{self.base_url}/login")
        time.sleep(2)
        
        # Enter credentials
        email_field = self.driver.find_element(By.ID, "username")
        password_field = self.driver.find_element(By.ID, "password")
        
        email_field.send_keys(email)
        password_field.send_keys(password)
        
        login_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        login_button.click()
        
        time.sleep(5)
    
    def parse(self, query: str, max_results: int = 50) -> List[Dict]:
        """
        Parse LinkedIn posts based on search query.
        
        Args:
            query: Search keywords
            max_results: Maximum number of posts to retrieve
            
        Returns:
            List of parsed content dictionaries
        """
        results = []
        
        try:
            # For LinkedIn, we'll use search functionality
            # Note: This is a simplified implementation
            # In production, you might need more sophisticated approach
            
            search_url = f"{self.base_url}/search/results/content/?keywords={query}"
            
            # Try using requests first (simpler, but may not work without login)
            try:
                # Use proxy if configured
                if self.proxy_manager:
                    session = self.proxy_manager.get_requests_session()
                    response = session.get(search_url, timeout=10)
                else:
                    response = requests.get(search_url, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    posts = soup.find_all('div', class_='update-components-actor')
                    
                    for post in posts[:max_results]:
                        content_dict = self._extract_post_data(post)
                        if content_dict:
                            results.append(self.normalize_content(content_dict))
            except:
                # Fallback to Selenium if requests doesn't work
                if not self.driver:
                    self._init_driver()
                
                self.driver.get(search_url)
                time.sleep(3)
                
                # Scroll and collect posts
                posts = self.driver.find_elements(By.CSS_SELECTOR, "[data-id^='urn:li:activity']")
                
                for post in posts[:max_results]:
                    content_dict = self._extract_post_selenium(post)
                    if content_dict:
                        results.append(self.normalize_content(content_dict))
                        
        except Exception as e:
            print(f"Error parsing LinkedIn: {e}")
        
        return results
    
    def _extract_post_data(self, post_element) -> Optional[Dict]:
        """Extract data from BeautifulSoup element."""
        try:
            title = ""
            content = ""
            url = ""
            author = ""
            
            # Extract title/content
            content_elem = post_element.find('div', class_='update-components-text')
            if content_elem:
                content = content_elem.get_text(strip=True)
                title = content[:100] + "..." if len(content) > 100 else content
            
            # Extract author
            author_elem = post_element.find('span', class_='feed-shared-actor__name')
            if author_elem:
                author = author_elem.get_text(strip=True)
            
            # Extract URL
            link_elem = post_element.find('a', href=True)
            if link_elem:
                url = self.base_url + link_elem['href'] if link_elem['href'].startswith('/') else link_elem['href']
            
            # Extract metrics (simplified)
            metrics = {
                'likes': 0,
                'comments': 0,
                'views': 0,
                'shares': 0
            }
            
            return {
                'title': title,
                'content': content,
                'url': url,
                'author': author,
                'date': datetime.now(),
                'metrics': metrics,
                'tags': []
            }
        except:
            return None
    
    def _extract_post_selenium(self, post_element) -> Optional[Dict]:
        """Extract data from Selenium WebElement."""
        try:
            title = ""
            content = ""
            url = ""
            author = ""
            
            # Try to extract content
            try:
                content_elem = post_element.find_element(By.CSS_SELECTOR, ".feed-shared-update-v2__description")
                content = content_elem.text
                title = content[:100] + "..." if len(content) > 100 else content
            except:
                pass
            
            # Try to extract author
            try:
                author_elem = post_element.find_element(By.CSS_SELECTOR, ".feed-shared-actor__name")
                author = author_elem.text
            except:
                pass
            
            # Try to extract URL
            try:
                link_elem = post_element.find_element(By.CSS_SELECTOR, "a[data-control-name='feed_timestamp']")
                url = link_elem.get_attribute('href')
            except:
                pass
            
            # Extract metrics
            metrics = {'likes': 0, 'comments': 0, 'views': 0, 'shares': 0}
            try:
                reactions = post_element.find_elements(By.CSS_SELECTOR, "[data-control-name='social_actions_reactions']")
                if reactions:
                    reactions_text = reactions[0].text
                    numbers = re.findall(r'\d+', reactions_text)
                    if numbers:
                        metrics['likes'] = int(numbers[0])
            except:
                pass
            
            return {
                'title': title,
                'content': content,
                'url': url or "",
                'author': author,
                'date': datetime.now(),
                'metrics': metrics,
                'tags': []
            }
        except:
            return None
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is a LinkedIn URL."""
        return 'linkedin.com' in url.lower()
    
    def close(self):
        """Close the browser driver."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def __del__(self):
        """Cleanup on deletion."""
        self.close()

