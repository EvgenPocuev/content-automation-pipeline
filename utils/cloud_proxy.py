"""
Утилиты для работы с облачными прокси и сервисами.
"""

import os
from typing import Optional, Dict
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


class CloudProxyManager:
    """Менеджер для работы с облачными прокси и сервисами."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Инициализация менеджера прокси.
        
        Args:
            config: Конфигурация прокси/облачных сервисов
        """
        self.config = config or {}
        
        # Proxy settings
        self.proxy_enabled = self.config.get('enabled', False)
        self.proxy_type = self.config.get('type', 'http')  # http, https, socks5
        self.proxy_host = self.config.get('host') or os.getenv('PROXY_HOST')
        self.proxy_port = self.config.get('port') or os.getenv('PROXY_PORT')
        self.proxy_username = self.config.get('username') or os.getenv('PROXY_USERNAME')
        self.proxy_password = self.config.get('password') or os.getenv('PROXY_PASSWORD')
        
        # Cloud Selenium services
        self.selenium_grid_url = self.config.get('selenium_grid_url') or os.getenv('SELENIUM_GRID_URL')
        self.browserstack_enabled = self.config.get('browserstack', {}).get('enabled', False)
        self.browserstack_config = self.config.get('browserstack', {})
        
    def get_proxy_dict(self) -> Optional[Dict]:
        """
        Получить словарь прокси для requests.
        
        Returns:
            Словарь с настройками прокси или None
        """
        if not self.proxy_enabled or not self.proxy_host:
            return None
        
        proxy_url = f"{self.proxy_type}://"
        
        if self.proxy_username and self.proxy_password:
            proxy_url += f"{self.proxy_username}:{self.proxy_password}@"
        
        proxy_url += f"{self.proxy_host}"
        
        if self.proxy_port:
            proxy_url += f":{self.proxy_port}"
        
        return {
            'http': proxy_url,
            'https': proxy_url
        }
    
    def get_requests_session(self) -> requests.Session:
        """
        Создать requests Session с прокси.
        
        Returns:
            Настроенный requests.Session
        """
        session = requests.Session()
        
        proxies = self.get_proxy_dict()
        if proxies:
            session.proxies.update(proxies)
            session.trust_env = False  # Don't use system proxies
        
        return session
    
    def configure_selenium_proxy(self, options: Options):
        """
        Настроить прокси для Selenium WebDriver.
        
        Args:
            options: ChromeOptions объект
        """
        if not self.proxy_enabled or not self.proxy_host:
            return
        
        proxy_string = f"{self.proxy_host}"
        if self.proxy_port:
            proxy_string += f":{self.proxy_port}"
        
        options.add_argument(f'--proxy-server={self.proxy_type}://{proxy_string}')
    
    def get_selenium_driver(self, headless: bool = True, use_grid: bool = False):
        """
        Создать Selenium WebDriver с облачной конфигурацией.
        
        Args:
            headless: Запускать в headless режиме
            use_grid: Использовать Selenium Grid
            
        Returns:
            Настроенный WebDriver
        """
        options = Options()
        
        if headless:
            options.add_argument('--headless')
        
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        # Configure proxy
        self.configure_selenium_proxy(options)
        
        # BrowserStack configuration
        if self.browserstack_enabled:
            return self._get_browserstack_driver(options)
        
        # Selenium Grid
        if use_grid and self.selenium_grid_url:
            from selenium.webdriver.remote.webdriver import WebDriver as RemoteWebDriver
            from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
            
            capabilities = DesiredCapabilities.CHROME.copy()
            return RemoteWebDriver(
                command_executor=self.selenium_grid_url,
                options=options,
                desired_capabilities=capabilities
            )
        
        # Local driver
        return webdriver.Chrome(options=options)
    
    def _get_browserstack_driver(self, options: Options):
        """Создать драйвер для BrowserStack."""
        from selenium.webdriver.remote.webdriver import WebDriver as RemoteWebDriver
        
        username = self.browserstack_config.get('username') or os.getenv('BROWSERSTACK_USERNAME')
        access_key = self.browserstack_config.get('access_key') or os.getenv('BROWSERSTACK_ACCESS_KEY')
        
        if not username or not access_key:
            raise ValueError("BrowserStack username and access_key required")
        
        browserstack_url = f"https://{username}:{access_key}@hub.browserstack.com/wd/hub"
        
        desired_cap = {
            'browser': 'Chrome',
            'browser_version': self.browserstack_config.get('browser_version', 'latest'),
            'os': self.browserstack_config.get('os', 'Windows'),
            'os_version': self.browserstack_config.get('os_version', '10'),
            'name': 'Content Automation'
        }
        
        return RemoteWebDriver(
            command_executor=browserstack_url,
            options=options,
            desired_capabilities=desired_cap
        )

