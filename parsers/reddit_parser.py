"""
Reddit content parser using PRAW (Python Reddit API Wrapper).
"""

import praw
from typing import List, Dict, Optional
from datetime import datetime
from .base_parser import BaseParser


class RedditParser(BaseParser):
    """Parser for Reddit posts and comments."""
    
    def __init__(self, config: Optional[Dict] = None):
        super().__init__(config)
        
        # Initialize Reddit API client
        client_id = self.config.get('client_id') or ''
        client_secret = self.config.get('client_secret') or ''
        user_agent = self.config.get('user_agent', 'ContentAutomationBot/1.0')
        
        if client_id and client_secret:
            self.reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent
            )
        else:
            # Fallback: use read-only mode (limited functionality)
            self.reddit = praw.Reddit(
                client_id='',
                client_secret='',
                user_agent=user_agent,
                check_for_async=False
            )
            self.reddit.read_only = True
    
    def parse(self, query: str, max_results: int = 100) -> List[Dict]:
        """
        Parse Reddit posts based on search query or subreddit list.
        
        Args:
            query: Search query or subreddit name
            max_results: Maximum number of posts to retrieve
            
        Returns:
            List of parsed content dictionaries
        """
        results = []
        
        try:
            # Check if query is a subreddit name or search query
            subreddits = self.config.get('subreddits', [])
            
            if subreddits:
                # Search in specific subreddits
                for subreddit_name in subreddits:
                    try:
                        subreddit = self.reddit.subreddit(subreddit_name)
                        
                        # Search posts
                        search_results = subreddit.search(query, limit=max_results // len(subreddits) if subreddits else max_results)
                        
                        for submission in search_results:
                            content_dict = self._extract_submission_data(submission)
                            if content_dict:
                                results.append(self.normalize_content(content_dict))
                    except Exception as e:
                        print(f"Error parsing subreddit {subreddit_name}: {e}")
                        continue
            else:
                # Global search across Reddit
                try:
                    search_results = self.reddit.subreddit('all').search(query, limit=max_results)
                    
                    for submission in search_results:
                        content_dict = self._extract_submission_data(submission)
                        if content_dict:
                            results.append(self.normalize_content(content_dict))
                except Exception as e:
                    print(f"Error in global Reddit search: {e}")
        
        except Exception as e:
            print(f"Error parsing Reddit: {e}")
        
        return results
    
    def _extract_submission_data(self, submission) -> Dict:
        """Extract data from Reddit submission object."""
        try:
            # Convert Reddit timestamp to datetime
            post_date = datetime.fromtimestamp(submission.created_utc)
            
            # Get content (selftext or URL)
            content = submission.selftext if submission.selftext else submission.url
            
            # Extract tags/flair
            tags = []
            if submission.link_flair_text:
                tags.append(submission.link_flair_text)
            
            # Get metrics
            metrics = {
                'likes': submission.score,
                'comments': submission.num_comments,
                'views': submission.score + submission.num_comments,  # Estimate
                'shares': 0  # Reddit doesn't provide share count directly
            }
            
            return {
                'title': submission.title,
                'content': content,
                'url': f"https://reddit.com{submission.permalink}",
                'author': str(submission.author) if submission.author else 'deleted',
                'date': post_date,
                'metrics': metrics,
                'tags': tags,
                'subreddit': submission.subreddit.display_name
            }
        except Exception as e:
            print(f"Error extracting submission data: {e}")
            return None
    
    def validate_url(self, url: str) -> bool:
        """Validate if URL is a Reddit URL."""
        return 'reddit.com' in url.lower() or 'redd.it' in url.lower()

