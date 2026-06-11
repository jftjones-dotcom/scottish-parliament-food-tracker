"""RSS feed generation"""

from feedgen.feed import FeedGenerator
from typing import List, Dict
from loguru import logger
from datetime import datetime


class RSSFeedGenerator:
    """Generate RSS feed of food-related publications"""

    def __init__(self):
        self.fg = FeedGenerator()
        self._setup_feed()

    def _setup_feed(self):
        """Setup basic feed configuration"""
        self.fg.id("https://github.com/jftjones-dotcom/scottish-parliament-food-tracker")
        self.fg.title("Scottish Parliament Food Policy Tracker")
        self.fg.link(href="https://github.com/jftjones-dotcom/scottish-parliament-food-tracker", rel="alternate")
        self.fg.description("Daily updates on food-related Scottish Parliament publications")
        self.fg.language("en")

    def add_publications(self, publications: List[Dict]):
        """
        Add publications to feed.
        
        Args:
            publications: List of food-related publications
        """
        for pub in publications:
            fe = self.fg.add_entry()
            fe.id(pub.get("source_url", ""))
            fe.title(pub.get("title", "Untitled"))
            fe.link(href=pub.get("source_url", "#"))
            fe.description(pub.get("description", ""))
            
            # Add publication date
            try:
                pub_date = datetime.fromisoformat(pub.get("published_date", ""))
                fe.published(pub_date)
            except Exception as e:
                logger.warning(f"Could not parse date: {e}")
            
            # Add keywords as categories
            for keyword in pub.get("keywords", [])[:5]:
                fe.category(term=keyword)
            
            # Add author
            if pub.get("author"):
                fe.author(name=pub.get("author"))

    def generate_rss_string(self) -> str:
        """
        Generate RSS XML string.
        
        Returns:
            RSS XML as string
        """
        return self.fg.rss_str(pretty=True).decode("utf-8")

    def save_to_file(self, filepath: str):
        """
        Save RSS feed to file.
        
        Args:
            filepath: Path to save RSS file
        """
        self.fg.rss_file(filepath, pretty=True)
        logger.info(f"RSS feed saved to {filepath}")
