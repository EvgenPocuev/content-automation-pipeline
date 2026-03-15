"""Content generator using Claude API."""

import anthropic
from datetime import datetime
from typing import Dict, List, Optional

from loguru import logger


class ClaudeGenerator:
    """Generates blog posts and video scripts using Claude API."""
    
    def __init__(self, api_key: str, config: Optional[Dict] = None):
        """
        Initialize Claude generator.
        
        Args:
            api_key: Anthropic Claude API key
            config: Configuration dictionary
        """
        self.client = anthropic.Anthropic(api_key=api_key)
        self.config = config or {}
        self.model = self.config.get('model', 'claude-3-opus-20240229')
        self.max_tokens = self.config.get('max_tokens', 4000)
        self.temperature = self.config.get('temperature', 0.7)
    
    def generate_blog_post(self, content: Dict, target_length: int = 800, 
                          style: str = "professional") -> str:
        """
        Generate a blog post from source content.
        
        Args:
            content: Source content dictionary
            target_length: Target length of blog post in words
            style: Writing style (professional, casual, engaging, etc.)
            
        Returns:
            Generated blog post text
        """
        title = content.get('title', '')
        source_content = content.get('content', '')
        url = content.get('url', '')
        
        prompt = f"""You are an expert content writer. Create a professional blog post based on the following source content.

Source Title: {title}
Source Content:
{source_content[:2000]}  # Limit input to avoid token limits
Source URL: {url}

Requirements:
- Write a blog post of approximately {target_length} words
- Style: {style}
- Make it engaging and valuable for readers
- Expand on the original content with insights and analysis
- Include a compelling introduction and conclusion
- Use proper formatting with paragraphs
- Do not simply rewrite the source content - add your own insights and perspective

Generate the blog post:"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            blog_post = message.content[0].text
            return blog_post.strip()
        
        except Exception as e:
            logger.warning("Blog post generation failed: {}", e)
            return ""
    
    def generate_video_script(self, content: Dict, target_length: int = 500,
                             style: str = "engaging") -> str:
        """
        Generate a video script from source content.
        
        Args:
            content: Source content dictionary
            target_length: Target length of script in words
            style: Script style (engaging, educational, entertaining, etc.)
            
        Returns:
            Generated video script text
        """
        title = content.get('title', '')
        source_content = content.get('content', '')
        url = content.get('url', '')
        
        prompt = f"""You are an expert video script writer. Create a video script based on the following source content.

Source Title: {title}
Source Content:
{source_content[:2000]}
Source URL: {url}

Requirements:
- Write a video script of approximately {target_length} words
- Style: {style}
- Format as a script with clear sections for:
  - Hook/Introduction (first 10-15 seconds)
  - Main content (body)
  - Call to action/Conclusion
- Make it engaging and suitable for video presentation
- Include timing suggestions if helpful
- Use conversational, natural language

Generate the video script:"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            script = message.content[0].text
            return script.strip()
        
        except Exception as e:
            logger.warning("Video script generation failed: {}", e)
            return ""
    
    def generate_content_batch(self, content_list: List[Dict], 
                              content_types: List[str] = ['blog_post', 'video_script']) -> List[Dict]:
        """
        Generate content for a batch of items.
        
        Args:
            content_list: List of source content dictionaries
            content_types: List of content types to generate ('blog_post', 'video_script')
            
        Returns:
            List of content dictionaries with generated content added
        """
        generated_items = []
        
        for content in content_list:
            generated_item = content.copy()
            generated_item['generated_content'] = {}
            
            if 'blog_post' in content_types:
                blog_post = self.generate_blog_post(
                    content,
                    target_length=self.config.get('blog_post_length', 800),
                    style=self.config.get('blog_post_style', 'professional')
                )
                if blog_post:
                    generated_item['generated_content']['blog_post'] = blog_post
            
            if 'video_script' in content_types:
                video_script = self.generate_video_script(
                    content,
                    target_length=self.config.get('video_script_length', 500),
                    style=self.config.get('video_script_style', 'engaging')
                )
                if video_script:
                    generated_item['generated_content']['video_script'] = video_script
            
            generated_item['generation_timestamp'] = datetime.now().isoformat()
            generated_items.append(generated_item)
        
        return generated_items

