"""Google Sheets integration service."""

import os
from datetime import datetime
from typing import Dict, List, Optional

import gspread
from google.oauth2.service_account import Credentials
from loguru import logger


class GoogleSheetsService:
    """Service for interacting with Google Sheets."""
    
    def __init__(self, credentials_file: str, spreadsheet_id: Optional[str] = None):
        """
        Initialize Google Sheets service.
        
        Args:
            credentials_file: Path to Google service account credentials JSON file
            spreadsheet_id: ID of the Google Spreadsheet to work with
        """
        self.credentials_file = credentials_file
        self.spreadsheet_id = spreadsheet_id
        self.client = None
        self.spreadsheet = None
        self.available = False
        
        self._initialize_client()
        if spreadsheet_id:
            self._open_spreadsheet(spreadsheet_id)
    
    def _initialize_client(self):
        """Initialize Google Sheets client."""
        if not self.credentials_file:
            logger.info("Google Sheets credentials file is not configured")
            return
        
        if not os.path.exists(self.credentials_file):
            logger.info(
                "Google Sheets credentials file not found at '{}'; spreadsheet integration is disabled",
                self.credentials_file
            )
            return
        
        try:
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            
            creds = Credentials.from_service_account_file(
                self.credentials_file,
                scopes=scope
            )
            
            self.client = gspread.authorize(creds)
            self.available = True
        
        except Exception as e:
            self.available = False
            logger.warning("Failed to initialize Google Sheets client: {}", e)
    
    def _open_spreadsheet(self, spreadsheet_id: str):
        """Open a spreadsheet by ID."""
        if not self.client:
            logger.info("Skipping Google Sheets connection because the client is unavailable")
            return
        
        try:
            self.spreadsheet = self.client.open_by_key(spreadsheet_id)
            self.spreadsheet_id = spreadsheet_id
        except Exception as e:
            logger.warning("Failed to open Google Spreadsheet '{}': {}", spreadsheet_id, e)
    
    def set_spreadsheet(self, spreadsheet_id: str):
        """Set the active spreadsheet."""
        self._open_spreadsheet(spreadsheet_id)
    
    @property
    def is_ready(self) -> bool:
        """Return True when a spreadsheet is configured and accessible."""
        return self.spreadsheet is not None
    
    def get_niches(self, sheet_name: str = "Niches") -> List[Dict]:
        """
        Get niches and keywords from Google Sheet.
        
        Args:
            sheet_name: Name of the sheet containing niches
            
        Returns:
            List of dictionaries with niche data:
            {
                'niche': str,
                'keywords': List[str],
                'sources': List[str]  # e.g., ['linkedin', 'reddit']
            }
        """
        niches = []
        if not self.spreadsheet:
            return niches
        
        try:
            worksheet = self.spreadsheet.worksheet(sheet_name)
            records = worksheet.get_all_records()
            
            for record in records:
                niche = record.get('niche', '').strip()
                if not niche:
                    continue
                
                # Parse keywords (can be comma-separated)
                keywords_str = record.get('keywords', '').strip()
                keywords = [k.strip() for k in keywords_str.split(',') if k.strip()] if keywords_str else []
                
                # Parse sources (can be comma-separated)
                sources_str = record.get('sources', '').strip()
                sources = [s.strip().lower() for s in sources_str.split(',') if s.strip()] if sources_str else []
                
                # If no sources specified, use all available
                if not sources:
                    sources = ['linkedin', 'reddit', 'rss', 'youtube', 'tiktok', 'instagram']
                
                niches.append({
                    'niche': niche,
                    'keywords': keywords if keywords else [niche],  # Use niche as keyword if no keywords provided
                    'sources': sources
                })
        
        except Exception as e:
            logger.warning("Failed to read niches from Google Sheets: {}", e)
        
        return niches
    
    def export_content(self, content_list: List[Dict], sheet_name: str = "Generated Content", 
                      columns: Optional[List[str]] = None):
        """
        Export generated content to Google Sheet.
        
        Args:
            content_list: List of content dictionaries to export
            sheet_name: Name of the sheet to write to
            columns: List of column names (if None, uses default)
        """
        if not content_list:
            return
        
        if not self.spreadsheet:
            logger.info("Skipping Google Sheets export because no spreadsheet is configured")
            return
        
        try:
            # Default columns
            if columns is None:
                columns = [
                    'timestamp',
                    'niche',
                    'source',
                    'original_url',
                    'title',
                    'content_type',
                    'generated_content',
                    'relevance_score',
                    'popularity_score',
                    'status'
                ]
            
            # Check if sheet exists, create if not
            try:
                worksheet = self.spreadsheet.worksheet(sheet_name)
            except:
                worksheet = self.spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=20)
                # Write headers
                worksheet.append_row(columns)
            
            # Prepare data rows
            rows = []
            for content in content_list:
                row = []
                for col in columns:
                    value = content.get(col, '')
                    # Handle different data types
                    if isinstance(value, datetime):
                        value = value.strftime('%Y-%m-%d %H:%M:%S')
                    elif isinstance(value, (list, dict)):
                        value = str(value)
                    elif value is None:
                        value = ''
                    row.append(str(value))
                rows.append(row)
            
            # Append rows to sheet
            if rows:
                worksheet.append_rows(rows)
                logger.info("Exported {} rows to Google Sheet '{}'", len(rows), sheet_name)
        
        except Exception as e:
            logger.warning("Failed to export content to Google Sheets: {}", e)
            raise
    
    def read_rss_feeds(self, sheet_name: str = "RSS Feeds") -> List[str]:
        """
        Read RSS feed URLs from Google Sheet.
        
        Args:
            sheet_name: Name of the sheet containing RSS feeds
            
        Returns:
            List of RSS feed URLs
        """
        feeds = []
        if not self.spreadsheet:
            return feeds
        
        try:
            worksheet = self.spreadsheet.worksheet(sheet_name)
            records = worksheet.get_all_records()
            
            for record in records:
                feed_url = record.get('url', '').strip()
                if feed_url:
                    feeds.append(feed_url)
        
        except Exception as e:
            logger.warning("Failed to read RSS feeds from Google Sheets: {}", e)
        
        return feeds
    
    def read_subreddits(self, sheet_name: str = "Subreddits") -> List[str]:
        """
        Read subreddit names from Google Sheet.
        
        Args:
            sheet_name: Name of the sheet containing subreddits
            
        Returns:
            List of subreddit names
        """
        subreddits = []
        if not self.spreadsheet:
            return subreddits
        
        try:
            worksheet = self.spreadsheet.worksheet(sheet_name)
            records = worksheet.get_all_records()
            
            for record in records:
                subreddit = record.get('subreddit', '').strip()
                if subreddit:
                    # Remove 'r/' prefix if present
                    subreddit = subreddit.replace('r/', '').replace('R/', '')
                    subreddits.append(subreddit)
        
        except Exception as e:
            logger.warning("Failed to read subreddits from Google Sheets: {}", e)
        
        return subreddits

