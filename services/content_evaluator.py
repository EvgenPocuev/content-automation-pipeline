"""Content evaluator for relevance and popularity scoring."""

import re
from typing import List, Dict, Optional


class ContentEvaluator:
    """Evaluates content relevance and popularity."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize content evaluator.
        
        Args:
            config: Configuration dictionary with thresholds and weights
        """
        self.config = config or {}
        filtering_config = self.config.get('filtering', {})
        
        self.min_relevance_score = self.config.get('min_relevance_score', 0.7)
        self.min_popularity_score = self.config.get('min_popularity_score', 100)
        self.exclude_keywords = filtering_config.get(
            'exclude_keywords',
            self.config.get('exclude_keywords', [])
        )
        self.min_likes = filtering_config.get('min_likes', self.config.get('min_likes', 10))
        self.min_comments = filtering_config.get('min_comments', self.config.get('min_comments', 2))
        self.min_views = filtering_config.get('min_views', self.config.get('min_views', 100))
        self.allow_sources_without_metrics = self.config.get('allow_sources_without_metrics', True)
    
    def evaluate_relevance(self, content: Dict, keywords: List[str]) -> float:
        """
        Evaluate relevance of content to keywords.
        
        Args:
            content: Content dictionary with 'title' and 'content' fields
            keywords: List of keywords to match against
            
        Returns:
            Relevance score between 0 and 1
        """
        if not keywords:
            return 0.5  # Neutral score if no keywords
        
        title = content.get('title', '').lower()
        text_content = content.get('content', '').lower()
        tags = [tag.lower() for tag in content.get('tags', [])]
        
        # Combine all text for matching
        all_text = f"{title} {text_content} {' '.join(tags)}"
        
        # Count keyword matches
        matches = 0
        total_keywords = len(keywords)
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            # Check for exact word matches (better) or substring matches
            word_pattern = r'\b' + re.escape(keyword_lower) + r'\b'
            if re.search(word_pattern, all_text):
                matches += 1
            elif keyword_lower in all_text:
                matches += 0.5  # Partial match
        
        # Calculate relevance score
        relevance_score = matches / total_keywords if total_keywords > 0 else 0
        
        return min(1.0, relevance_score)  # Cap at 1.0
    
    def evaluate_popularity(self, content: Dict) -> float:
        """
        Evaluate popularity score based on metrics.
        
        Args:
            content: Content dictionary with 'metrics' field
            
        Returns:
            Popularity score
        """
        metrics = content.get('metrics', {})
        
        likes = metrics.get('likes', 0)
        comments = metrics.get('comments', 0)
        views = metrics.get('views', 0)
        shares = metrics.get('shares', 0)
        
        # Weighted calculation (weights can be configured)
        weights = {
            'likes': 1.0,
            'comments': 2.0,
            'views': 0.1,
            'shares': 1.5
        }
        
        popularity_score = (
            likes * weights['likes'] +
            comments * weights['comments'] +
            views * weights['views'] +
            shares * weights['shares']
        )
        
        return popularity_score
    
    def evaluate_content(self, content: Dict, keywords: List[str]) -> Dict:
        """
        Evaluate content for both relevance and popularity.
        
        Args:
            content: Content dictionary
            keywords: Keywords to evaluate relevance against
            
        Returns:
            Dictionary with evaluation results:
            {
                'relevance_score': float,
                'popularity_score': float,
                'is_relevant': bool,
                'is_popular': bool,
                'passes_filters': bool
            }
        """
        relevance_score = self.evaluate_relevance(content, keywords)
        popularity_score = self.evaluate_popularity(content)
        has_engagement_data = self._has_engagement_data(content.get('metrics', {}))
        
        # Check if content passes filters
        passes_filters = self._passes_filters(content)
        
        # Determine if content is relevant and popular enough
        is_relevant = relevance_score >= self.min_relevance_score
        is_popular = (
            popularity_score >= self.min_popularity_score
            or (self.allow_sources_without_metrics and not has_engagement_data)
        )
        
        return {
            'relevance_score': relevance_score,
            'popularity_score': popularity_score,
            'is_relevant': is_relevant,
            'is_popular': is_popular,
            'passes_filters': passes_filters,
            'has_engagement_data': has_engagement_data,
            'overall_score': (relevance_score * 0.6 + (min(popularity_score / 1000, 1.0) * 0.4))  # Combined score
        }
    
    def _has_engagement_data(self, metrics: Dict) -> bool:
        """Return True when at least one engagement metric is present."""
        return any((metrics.get(metric, 0) or 0) > 0 for metric in ('likes', 'comments', 'views', 'shares'))
    
    def _passes_filters(self, content: Dict) -> bool:
        """
        Check if content passes exclusion filters.
        
        Args:
            content: Content dictionary
            
        Returns:
            True if content passes all filters
        """
        # Check exclude keywords
        title = content.get('title', '').lower()
        text_content = content.get('content', '').lower()
        all_text = f"{title} {text_content}"
        
        for exclude_keyword in self.exclude_keywords:
            if exclude_keyword.lower() in all_text:
                return False
        
        # Check minimum metrics
        metrics = content.get('metrics', {})
        
        if self.allow_sources_without_metrics and not self._has_engagement_data(metrics):
            return True
        
        if metrics.get('likes', 0) < self.min_likes:
            return False
        
        if metrics.get('comments', 0) < self.min_comments:
            return False
        
        if metrics.get('views', 0) < self.min_views:
            return False
        
        return True
    
    def filter_content(self, content_list: List[Dict], keywords: List[str]) -> List[Dict]:
        """
        Filter and evaluate a list of content items.
        
        Args:
            content_list: List of content dictionaries
            keywords: Keywords to evaluate relevance against
            
        Returns:
            Filtered list of content with evaluation scores added
        """
        evaluated_content = []
        
        for content in content_list:
            evaluation = self.evaluate_content(content, keywords)
            
            # Add evaluation results to content
            content['relevance_score'] = evaluation['relevance_score']
            content['popularity_score'] = evaluation['popularity_score']
            content['overall_score'] = evaluation['overall_score']
            content['evaluation'] = evaluation
            
            # Only include if passes all checks
            if (evaluation['is_relevant'] and 
                evaluation['is_popular'] and 
                evaluation['passes_filters']):
                evaluated_content.append(content)
        
        # Sort by overall score (descending)
        evaluated_content.sort(key=lambda x: x.get('overall_score', 0), reverse=True)
        
        return evaluated_content

