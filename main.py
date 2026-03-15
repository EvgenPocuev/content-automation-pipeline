"""
Main automation script for content parsing, evaluation, and generation.
"""

import os
import argparse
from typing import Dict, List
from dotenv import load_dotenv
from loguru import logger

from parsers import (
    LinkedInParser, RedditParser, RSSParser,
    YouTubeParser, TikTokParser, InstagramParser
)
from services import (
    GoogleSheetsService, ContentEvaluator, Deduplicator,
    ClaudeGenerator, Publisher
)
from utils import load_config, setup_logging


class ContentAutomation:
    """Main automation class that orchestrates all components."""
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize content automation system.
        
        Args:
            config_path: Path to configuration file
        """
        # Load environment variables
        load_dotenv()
        
        # Load configuration
        self.config = load_config(config_path)
        
        # Setup logging
        log_level = self.config.get('log_level', 'INFO')
        setup_logging(log_level)
        
        # Initialize Google Sheets service
        credentials_file = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE', 'credentials.json')
        spreadsheet_id = (
            os.getenv('GOOGLE_SPREADSHEET_ID')
            or self.config.get('output', {}).get('google_sheets', {}).get('spreadsheet_id')
        )
        
        if not spreadsheet_id:
            logger.info("GOOGLE_SPREADSHEET_ID not set; local niche configuration will be used if available")
        
        self.sheets_service = GoogleSheetsService(
            credentials_file=credentials_file,
            spreadsheet_id=spreadsheet_id
        )
        if not self.sheets_service.available:
            logger.info("Google Sheets integration is disabled for this run")
        
        # Initialize parsers
        self.parsers = self._initialize_parsers()
        
        # Initialize content evaluator
        content_config = self.config.get('content_processing', {})
        self.evaluator = ContentEvaluator(content_config)
        
        # Initialize deduplicator
        dedup_config = content_config.get('deduplication', {})
        similarity_threshold = dedup_config.get('similarity_threshold', 0.85)
        self.deduplicator = Deduplicator(similarity_threshold)
        
        # Initialize Claude generator
        generation_config = self.config.get('generation', {})
        claude_config = self.config.get('claude', {})
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if api_key:
            generator_config = {
                **claude_config,
                'blog_post_length': generation_config.get('blog_posts', {}).get('target_length', 800),
                'blog_post_style': generation_config.get('blog_posts', {}).get('style', 'professional'),
                'video_script_length': generation_config.get('video_scripts', {}).get('target_length', 500),
                'video_script_style': generation_config.get('video_scripts', {}).get('style', 'engaging')
            }
            self.claude_generator = ClaudeGenerator(api_key, generator_config)
        else:
            logger.warning("ANTHROPIC_API_KEY not set - content generation will be disabled")
            self.claude_generator = None
        
        # Initialize publisher
        pub_config = self.config.get('publication', {})
        self.publisher = Publisher(pub_config)
        
        logger.info("Content automation system initialized")
    
    def _initialize_parsers(self) -> Dict:
        """Initialize all parsers based on configuration."""
        parsers = {}
        sources_config = self.config.get('sources', {})
        
        # Cloud/Proxy configuration for all parsers
        cloud_proxy_config = self.config.get('cloud_proxy', {})
        if cloud_proxy_config.get('enabled', False):
            # Fill from env variables if not specified
            if not cloud_proxy_config.get('host'):
                cloud_proxy_config['host'] = os.getenv('PROXY_HOST')
            if not cloud_proxy_config.get('port'):
                cloud_proxy_config['port'] = os.getenv('PROXY_PORT')
            if not cloud_proxy_config.get('username'):
                cloud_proxy_config['username'] = os.getenv('PROXY_USERNAME')
            if not cloud_proxy_config.get('password'):
                cloud_proxy_config['password'] = os.getenv('PROXY_PASSWORD')
            if not cloud_proxy_config.get('selenium_grid_url'):
                cloud_proxy_config['selenium_grid_url'] = os.getenv('SELENIUM_GRID_URL')
            if cloud_proxy_config.get('browserstack', {}).get('enabled', False):
                browserstack = cloud_proxy_config.get('browserstack', {})
                if not browserstack.get('username'):
                    browserstack['username'] = os.getenv('BROWSERSTACK_USERNAME')
                if not browserstack.get('access_key'):
                    browserstack['access_key'] = os.getenv('BROWSERSTACK_ACCESS_KEY')
        
        # LinkedIn parser
        if sources_config.get('linkedin', {}).get('enabled', True):
            linkedin_config = sources_config.get('linkedin', {})
            linkedin_config.update({
                'email': os.getenv('LINKEDIN_EMAIL'),
                'password': os.getenv('LINKEDIN_PASSWORD'),
                'cloud_proxy': cloud_proxy_config
            })
            parsers['linkedin'] = LinkedInParser(linkedin_config)
        
        # Reddit parser
        if sources_config.get('reddit', {}).get('enabled', True):
            reddit_config = sources_config.get('reddit', {})
            reddit_config.update({
                'client_id': os.getenv('REDDIT_CLIENT_ID'),
                'client_secret': os.getenv('REDDIT_CLIENT_SECRET'),
                'user_agent': os.getenv('REDDIT_USER_AGENT', 'ContentAutomationBot/1.0'),
                'cloud_proxy': cloud_proxy_config
            })
            # Get subreddits from Google Sheets if available
            try:
                subreddits = self.sheets_service.read_subreddits()
                if subreddits:
                    reddit_config['subreddits'] = subreddits
            except Exception as exc:
                logger.debug("Unable to read subreddits from Google Sheets: {}", exc)
            parsers['reddit'] = RedditParser(reddit_config)
        
        # RSS parser
        if sources_config.get('rss', {}).get('enabled', True):
            rss_config = sources_config.get('rss', {})
            rss_config['cloud_proxy'] = cloud_proxy_config
            # Get RSS feeds from Google Sheets if available
            try:
                feeds = self.sheets_service.read_rss_feeds()
                if feeds:
                    rss_config['feeds'] = feeds
            except Exception as exc:
                logger.debug("Unable to read RSS feeds from Google Sheets: {}", exc)
            parsers['rss'] = RSSParser(rss_config)
        
        # YouTube parser
        if sources_config.get('youtube', {}).get('enabled', True):
            youtube_config = sources_config.get('youtube', {})
            youtube_config.update({
                'api_key': os.getenv('YOUTUBE_API_KEY'),
                'cloud_proxy': cloud_proxy_config
            })
            parsers['youtube'] = YouTubeParser(youtube_config)
        
        # TikTok parser
        if sources_config.get('tiktok', {}).get('enabled', True):
            tiktok_config = sources_config.get('tiktok', {})
            tiktok_config.update({
                'access_token': os.getenv('TIKTOK_ACCESS_TOKEN'),
                'cloud_proxy': cloud_proxy_config
            })
            parsers['tiktok'] = TikTokParser(tiktok_config)
        
        # Instagram parser
        if sources_config.get('instagram', {}).get('enabled', True):
            instagram_config = sources_config.get('instagram', {})
            instagram_config.update({
                'username': os.getenv('INSTAGRAM_USERNAME'),
                'password': os.getenv('INSTAGRAM_PASSWORD'),
                'cloud_proxy': cloud_proxy_config
            })
            parsers['instagram'] = InstagramParser(instagram_config)
        
        return parsers
    
    def get_niches(self) -> List[Dict]:
        """Load niches from Google Sheets first, then fall back to local config."""
        niches = self.sheets_service.get_niches()
        if niches:
            return niches
        
        local_niches = []
        for niche in self.config.get('niches', []):
            niche_name = (niche.get('niche') or '').strip()
            if not niche_name:
                continue
            
            keywords = niche.get('keywords', [])
            if isinstance(keywords, str):
                keywords = [item.strip() for item in keywords.split(',') if item.strip()]
            
            sources = niche.get('sources', [])
            if isinstance(sources, str):
                sources = [item.strip().lower() for item in sources.split(',') if item.strip()]
            
            if not sources:
                sources = list(self.parsers.keys())
            
            local_niches.append({
                'niche': niche_name,
                'keywords': keywords if keywords else [niche_name],
                'sources': sources
            })
        
        return local_niches
    
    def _get_max_results_for_source(self, source_name: str) -> int:
        """Return the configured limit for a source."""
        source_config = self.config.get('sources', {}).get(source_name, {})
        if source_name in {'youtube', 'tiktok'}:
            return source_config.get('max_videos_per_query', 50)
        return source_config.get('max_posts_per_query', 50)
    
    def _build_search_query(self, keywords: List[str], source_name: str) -> str:
        """Build a source-friendly search query from keywords."""
        if source_name == 'rss':
            return ', '.join(keywords)
        return ' '.join(keywords)
    
    def parse_content_for_niche(self, niche: Dict) -> List[Dict]:
        """
        Parse content from all enabled sources for a specific niche.
        
        Args:
            niche: Dictionary with 'niche', 'keywords', and 'sources' fields
            
        Returns:
            List of parsed content items
        """
        all_content = []
        niche_name = niche.get('niche', '')
        keywords = niche.get('keywords', [])
        enabled_sources = niche.get('sources', [])
        
        logger.info(f"Parsing content for niche: {niche_name}")
        logger.info(f"Keywords: {', '.join(keywords)}")
        logger.info(f"Sources: {', '.join(enabled_sources)}")
        
        for source_name in enabled_sources:
            if source_name not in self.parsers:
                logger.warning(f"Parser for {source_name} not available, skipping")
                continue
            
            parser = self.parsers[source_name]
            max_results = self._get_max_results_for_source(source_name)
            search_query = self._build_search_query(keywords, source_name)
            
            try:
                logger.info(f"Parsing {source_name}...")
                content_items = parser.parse(search_query, max_results=max_results)
                
                # Add niche info to each content item
                for item in content_items:
                    item['niche'] = niche_name
                    item['search_keywords'] = keywords
                
                all_content.extend(content_items)
                logger.info(f"Found {len(content_items)} items from {source_name}")
            
            except Exception as e:
                logger.error(f"Error parsing {source_name}: {e}")
                continue
        
        return all_content
    
    def process_content(self, content_list: List[Dict], keywords: List[str]) -> List[Dict]:
        """
        Process content: evaluate, filter, and deduplicate.
        
        Args:
            content_list: List of content items
            keywords: Keywords for relevance evaluation
            
        Returns:
            Processed and filtered content list
        """
        logger.info(f"Processing {len(content_list)} content items...")
        
        # Evaluate and filter content
        evaluated_content = self.evaluator.filter_content(content_list, keywords)
        logger.info(f"After evaluation: {len(evaluated_content)} items passed filters")
        
        # Deduplicate
        dedup_config = self.config.get('content_processing', {}).get('deduplication', {})
        if dedup_config.get('enabled', True):
            unique_content = self.deduplicator.deduplicate(evaluated_content)
            logger.info(f"After deduplication: {len(unique_content)} unique items")
        else:
            unique_content = evaluated_content
        
        # Limit to top N items
        max_content = self.config.get('content_processing', {}).get('max_content_per_niche', 10)
        if len(unique_content) > max_content:
            unique_content = unique_content[:max_content]
            logger.info(f"Limited to top {max_content} items")
        
        return unique_content
    
    def generate_content(self, content_list: List[Dict], content_types: List[str] = None) -> List[Dict]:
        """
        Generate blog posts and video scripts using Claude.
        
        Args:
            content_list: List of content items to generate from
            
        Returns:
            List of content items with generated content added
        """
        if not self.claude_generator:
            logger.warning("Claude generator not available, skipping content generation")
            return content_list
        
        logger.info(f"Generating content for {len(content_list)} items...")
        
        generation_config = self.config.get('generation', {})
        if content_types is None:
            content_types = []
            
            if generation_config.get('blog_posts', {}).get('enabled', True):
                content_types.append('blog_post')
            
            if generation_config.get('video_scripts', {}).get('enabled', True):
                content_types.append('video_script')
        
        if not content_types:
            logger.warning("No content types enabled for generation")
            return content_list
        
        generated_items = self.claude_generator.generate_content_batch(content_list, content_types)
        logger.info(f"Generated content for {len(generated_items)} items")
        
        return generated_items
    
    def export_to_sheets(self, content_list: List[Dict]):
        """Export generated content to Google Sheets."""
        sheets_output_config = self.config.get('output', {}).get('google_sheets', {})
        if not sheets_output_config.get('enabled', False):
            logger.info("Google Sheets export is disabled in config")
            return
        
        if not self.sheets_service.is_ready:
            logger.warning("Google Sheets export skipped because no spreadsheet is configured")
            return
        
        try:
            sheet_name = sheets_output_config.get('sheet_name', 'Generated Content')
            columns = sheets_output_config.get('columns', None)
            
            # Prepare content for export
            export_data = []
            for content in content_list:
                generated = content.get('generated_content', {})
                
                # Flatten generated content
                for content_type, generated_text in generated.items():
                    export_item = {
                        'timestamp': content.get('generation_timestamp', ''),
                        'niche': content.get('niche', ''),
                        'source': content.get('platform', ''),
                        'original_url': content.get('url', ''),
                        'title': content.get('title', ''),
                        'content_type': content_type,
                        'generated_content': generated_text,
                        'relevance_score': content.get('relevance_score', 0),
                        'popularity_score': content.get('popularity_score', 0),
                        'status': 'ready'
                    }
                    export_data.append(export_item)
            
            if export_data:
                self.sheets_service.export_content(export_data, sheet_name, columns)
                logger.info(f"Exported {len(export_data)} items to Google Sheets")
            else:
                logger.warning("No content to export")
        
        except Exception as e:
            logger.error(f"Error exporting to Google Sheets: {e}")
    
    def run(self, niche_filter: str = None):
        """
        Run the complete automation pipeline.
        
        Args:
            niche_filter: Optional niche name to process (if None, processes all niches)
        """
        logger.info("Starting content automation pipeline...")
        
        try:
            niches = self.get_niches()
            
            if not niches:
                logger.error("No niches found in Google Sheets or local config")
                return
            
            if niche_filter:
                niches = [n for n in niches if niche_filter.lower() in n.get('niche', '').lower()]
                if not niches:
                    logger.error(f"No niche found matching: {niche_filter}")
                    return
            
            logger.info(f"Processing {len(niches)} niche(s)...")
            
            all_processed_content = []
            
            for niche in niches:
                try:
                    # Parse content
                    parsed_content = self.parse_content_for_niche(niche)
                    
                    if not parsed_content:
                        logger.warning(f"No content found for niche: {niche.get('niche')}")
                        continue
                    
                    # Process content
                    keywords = niche.get('keywords', [])
                    processed_content = self.process_content(parsed_content, keywords)
                    
                    if not processed_content:
                        logger.warning(f"No content passed filters for niche: {niche.get('niche')}")
                        continue
                    
                    # Generate content
                    generated_content = self.generate_content(processed_content)
                    
                    # Add to overall list
                    all_processed_content.extend(generated_content)
                    
                except Exception as e:
                    logger.error(f"Error processing niche {niche.get('niche')}: {e}")
                    continue
            
            # Export to Google Sheets
            if all_processed_content:
                self.export_to_sheets(all_processed_content)
                
                # Optionally publish
                pub_config = self.config.get('publication', {})
                if pub_config.get('enabled', False) and pub_config.get('auto_publish', False):
                    logger.info("Auto-publishing enabled, but manual publishing recommended")
                    # Publishing would be handled separately for safety
            
            logger.info("Content automation pipeline completed successfully!")
        
        except Exception as e:
            logger.error(f"Error in automation pipeline: {e}")
            raise
    
    def cleanup(self):
        """Cleanup resources (close browsers, etc.)."""
        logger.info("Cleaning up resources...")
        
        for parser_name, parser in self.parsers.items():
            if hasattr(parser, 'close'):
                try:
                    parser.close()
                except Exception as exc:
                    logger.debug("Cleanup failed for parser {}: {}", parser_name, exc)
        
        logger.info("Cleanup complete")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Content Automation System')
    parser.add_argument('--config', type=str, default='config.yaml', help='Path to config file')
    parser.add_argument('--niche', type=str, help='Process only a specific niche')
    
    args = parser.parse_args()
    
    automation = ContentAutomation(config_path=args.config)
    
    try:
        automation.run(niche_filter=args.niche)
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise
    finally:
        automation.cleanup()


if __name__ == "__main__":
    main()

