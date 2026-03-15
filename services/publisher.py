"""
Content publisher service for direct publishing to platforms.
"""

import requests
from typing import Dict, Optional, List
import os


class Publisher:
    """Publishes generated content to various platforms."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize publisher.
        
        Args:
            config: Configuration dictionary with API endpoints and credentials
        """
        self.config = config or {}
        self.enabled = self.config.get('enabled', False)
        self.auto_publish = self.config.get('auto_publish', False)
        self.platforms = self.config.get('platforms', [])
    
    def publish_blog_post(self, content: Dict, platform: str = 'wordpress') -> Dict:
        """
        Publish blog post to a blogging platform.
        
        Args:
            content: Content dictionary with generated blog post
            platform: Platform to publish to (wordpress, medium, etc.)
            
        Returns:
            Dictionary with publication result
        """
        if not self.enabled:
            return {'success': False, 'error': 'Publishing is disabled'}
        
        blog_post = content.get('generated_content', {}).get('blog_post', '')
        if not blog_post:
            return {'success': False, 'error': 'No blog post content found'}
        
        title = content.get('title', 'Untitled')
        
        if platform == 'wordpress':
            return self._publish_to_wordpress(title, blog_post, content)
        elif platform == 'medium':
            return self._publish_to_medium(title, blog_post, content)
        else:
            return {'success': False, 'error': f'Platform {platform} not supported'}
    
    def _publish_to_wordpress(self, title: str, content: str, metadata: Dict) -> Dict:
        """Publish to WordPress via REST API."""
        try:
            endpoint = self.config.get('blog_api_endpoint', '')
            api_key = self.config.get('blog_api_key', '')
            
            if not endpoint or not api_key:
                return {'success': False, 'error': 'WordPress API credentials not configured'}
            
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'title': title,
                'content': content,
                'status': 'draft' if not self.auto_publish else 'publish',
                'meta': {
                    'source_url': metadata.get('url', ''),
                    'source_platform': metadata.get('platform', ''),
                    'original_title': metadata.get('title', '')
                }
            }
            
            response = requests.post(
                f"{endpoint}/wp-json/wp/v2/posts",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code in [200, 201]:
                return {
                    'success': True,
                    'post_id': response.json().get('id'),
                    'url': response.json().get('link')
                }
            else:
                return {
                    'success': False,
                    'error': f"HTTP {response.status_code}: {response.text}"
                }
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _publish_to_medium(self, title: str, content: str, metadata: Dict) -> Dict:
        """Publish to Medium (would require Medium API integration)."""
        # Medium API integration would go here
        return {'success': False, 'error': 'Medium publishing not yet implemented'}
    
    def publish_video_script(self, content: Dict, platform: str = 'youtube') -> Dict:
        """
        Publish video script (for reference, actual video upload requires additional steps).
        
        Args:
            content: Content dictionary with generated video script
            platform: Platform name
            
        Returns:
            Dictionary with publication result
        """
        # Video script publishing would typically involve:
        # 1. Saving script to a file
        # 2. Possibly scheduling video creation
        # 3. Notifying about ready script
        
        return {
            'success': True,
            'message': 'Video script ready for use',
            'script': content.get('generated_content', {}).get('video_script', '')
        }

