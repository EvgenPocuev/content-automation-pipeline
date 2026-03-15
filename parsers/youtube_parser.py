"""
YouTube content parser using yt-dlp and YouTube API.
"""

import yt_dlp
from typing import List, Dict, Optional
from datetime import datetime
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from .base_parser import BaseParser


class YouTubeParser(BaseParser):
    """Parser for YouTube videos."""
    
    def __init__(self, config: Optional[Dict] = None):
        super().__init__(config)
        self.api_key = self.config.get('api_key')
        self.youtube_service = None
        
        if self.api_key:
            try:
                self.youtube_service = build('youtube', 'v3', developerKey=self.api_key)
            except Exception as e:
                print(f"Error initializing YouTube API: {e}")
    
    def parse(self, query: str, max_results: int = 20) -> List[Dict]:
        """
        Parse YouTube videos based on search query.
        
        Args:
            query: Search keywords
            max_results: Maximum number of videos to retrieve
            
        Returns:
            List of parsed content dictionaries
        """
        results = []
        
        try:
            if self.youtube_service:
                # Use official YouTube API
                results = self._parse_with_api(query, max_results)
            else:
                # Fallback to yt-dlp for searching
                results = self._parse_with_ytdlp(query, max_results)
        
        except Exception as e:
            print(f"Error parsing YouTube: {e}")
        
        return results
    
    def _parse_with_api(self, query: str, max_results: int) -> List[Dict]:
        """Parse using YouTube Data API v3."""
        results = []
        
        try:
            # Search for videos
            search_response = self.youtube_service.search().list(
                q=query,
                part='id,snippet',
                type='video',
                maxResults=max_results,
                order='relevance'
            ).execute()
            
            video_ids = [item['id']['videoId'] for item in search_response.get('items', [])]
            
            if not video_ids:
                return results
            
            # Get detailed video information
            videos_response = self.youtube_service.videos().list(
                part='snippet,statistics,contentDetails',
                id=','.join(video_ids)
            ).execute()
            
            for video in videos_response.get('items', []):
                content_dict = self._extract_api_video_data(video)
                if content_dict:
                    # Check video duration if configured
                    max_duration = self.config.get('max_video_duration_minutes', 10)
                    if max_duration:
                        duration_str = video['contentDetails']['duration']
                        duration_minutes = self._parse_duration(duration_str)
                        if duration_minutes > max_duration:
                            continue
                    
                    results.append(self.normalize_content(content_dict))
        
        except HttpError as e:
            print(f"YouTube API error: {e}")
        
        return results
    
    def _parse_with_ytdlp(self, query: str, max_results: int) -> List[Dict]:
        """Parse using yt-dlp (fallback method)."""
        results = []
        
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Search for videos
                search_url = f"ytsearch{max_results}:{query}"
                info = ydl.extract_info(search_url, download=False)
                
                if 'entries' in info:
                    for entry in info['entries']:
                        if entry:
                            content_dict = self._extract_ytdlp_video_data(entry)
                            if content_dict:
                                results.append(self.normalize_content(content_dict))
        
        except Exception as e:
            print(f"Error parsing with yt-dlp: {e}")
        
        return results
    
    def _extract_api_video_data(self, video: Dict) -> Dict:
        """Extract data from YouTube API video object."""
        try:
            snippet = video['snippet']
            statistics = video.get('statistics', {})
            
            # Parse published date
            published_str = snippet.get('publishedAt', '')
            post_date = datetime.now()
            if published_str:
                try:
                    post_date = datetime.fromisoformat(published_str.replace('Z', '+00:00'))
                except:
                    pass
            
            # Get content (description)
            content = snippet.get('description', '')
            if len(content) > 500:
                content = content[:500] + "..."
            
            # Extract tags
            tags = snippet.get('tags', [])
            
            # Get metrics
            metrics = {
                'likes': int(statistics.get('likeCount', 0)),
                'comments': int(statistics.get('commentCount', 0)),
                'views': int(statistics.get('viewCount', 0)),
                'shares': 0  # Not available in API
            }
            
            video_id = video['id']
            url = f"https://www.youtube.com/watch?v={video_id}"
            
            return {
                'title': snippet.get('title', ''),
                'content': content,
                'url': url,
                'author': snippet.get('channelTitle', 'Unknown'),
                'date': post_date,
                'metrics': metrics,
                'tags': tags[:10],  # Limit tags
                'channel_id': snippet.get('channelId', '')
            }
        except Exception as e:
            print(f"Error extracting API video data: {e}")
            return None
    
    def _extract_ytdlp_video_data(self, entry: Dict) -> Dict:
        """Extract data from yt-dlp entry."""
        try:
            video_id = entry.get('id', '')
            url = entry.get('url', f"https://www.youtube.com/watch?v={video_id}")
            
            return {
                'title': entry.get('title', ''),
                'content': entry.get('description', '')[:500] if entry.get('description') else '',
                'url': url,
                'author': entry.get('uploader', 'Unknown'),
                'date': datetime.now(),
                'metrics': {
                    'likes': entry.get('like_count', 0),
                    'comments': entry.get('comment_count', 0),
                    'views': entry.get('view_count', 0),
                    'shares': 0
                },
                'tags': entry.get('tags', [])[:10]
            }
        except Exception as e:
            print(f"Error extracting yt-dlp video data: {e}")
            return None
    
    def _parse_duration(self, duration_str: str) -> float:
        """Parse ISO 8601 duration to minutes."""
        import re
        pattern = r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?'
        match = re.match(pattern, duration_str)
        
        if match:
            hours = int(match.group(1) or 0)
            minutes = int(match.group(2) or 0)
            seconds = int(match.group(3) or 0)
            return hours * 60 + minutes + seconds / 60
        
        return 0
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is a YouTube URL."""
        return 'youtube.com' in url.lower() or 'youtu.be' in url.lower()

