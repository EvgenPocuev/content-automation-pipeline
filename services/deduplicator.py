"""
Content deduplication service using SimHash algorithm.
"""

import hashlib
from typing import Dict, List, Set

from loguru import logger
from simhash import Simhash


class Deduplicator:
    """Deduplicates content using similarity hashing."""
    
    def __init__(self, similarity_threshold: float = 0.85):
        """
        Initialize deduplicator.
        
        Args:
            similarity_threshold: Similarity threshold (0-1) for considering content as duplicate
        """
        self.similarity_threshold = similarity_threshold
        self.seen_hashes: Set[int] = set()
        self.seen_urls: Set[str] = set()
    
    def generate_simhash(self, text: str) -> Simhash:
        """
        Generate SimHash for text content.
        
        Args:
            text: Text content to hash
            
        Returns:
            SimHash object
        """
        # Normalize text
        text = text.lower().strip()
        words = text.split()
        
        return Simhash(words)
    
    def calculate_similarity(self, hash1: Simhash, hash2: Simhash) -> float:
        """
        Calculate similarity between two SimHashes.
        
        Args:
            hash1: First SimHash
            hash2: Second SimHash
            
        Returns:
            Similarity score between 0 and 1
        """
        distance = hash1.distance(hash2)
        # Convert distance to similarity (0 = identical, 64 = completely different)
        similarity = 1 - (distance / 64.0)
        return max(0.0, min(1.0, similarity))
    
    def is_duplicate(self, content: Dict) -> tuple:
        """
        Check if content is a duplicate.
        
        Args:
            content: Content dictionary
            
        Returns:
            Tuple of (is_duplicate: bool, similar_hash: Optional[int])
        """
        # Quick check: same URL means duplicate
        url = content.get('url', '').strip()
        if url:
            url_hash = hashlib.md5(url.encode()).hexdigest()
            if url_hash in self.seen_urls:
                return True, None
            self.seen_urls.add(url_hash)
        
        # Check content similarity using SimHash
        title = content.get('title', '')
        text_content = content.get('content', '')
        combined_text = f"{title} {text_content}".strip()
        
        if not combined_text:
            return False, None
        
        content_hash = self.generate_simhash(combined_text)
        content_hash_value = content_hash.value
        
        # Check against seen hashes
        for seen_hash_value in self.seen_hashes:
            # Create Simhash object from stored integer value
            # We need to create a dummy Simhash and set its value
            seen_hash = Simhash([])
            seen_hash.value = seen_hash_value  # Set the hash value directly
            similarity = self.calculate_similarity(content_hash, seen_hash)
            
            if similarity >= self.similarity_threshold:
                return True, seen_hash_value
        
        # Not a duplicate, add to seen hashes
        self.seen_hashes.add(content_hash_value)
        return False, None
    
    def deduplicate(self, content_list: List[Dict]) -> List[Dict]:
        """
        Remove duplicates from content list.
        
        Args:
            content_list: List of content dictionaries
            
        Returns:
            Deduplicated list of content
        """
        unique_content = []
        duplicates_removed = 0
        
        for content in content_list:
            is_dup, _ = self.is_duplicate(content)
            
            if not is_dup:
                unique_content.append(content)
            else:
                duplicates_removed += 1
        
        logger.info("Removed {} duplicate(s) from {} items", duplicates_removed, len(content_list))
        return unique_content
    
    def reset(self):
        """Reset seen hashes and URLs (useful for new batch)."""
        self.seen_hashes.clear()
        self.seen_urls.clear()

