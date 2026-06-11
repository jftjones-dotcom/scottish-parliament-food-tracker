"""Main application entry point"""

from loguru import logger
from src.utils.logger import setup_logging
from src.utils.config import get_settings
from src.db.connection import init_db
from src.scrapers.scottish_parliament import ScottishParliamentScraper
from src.classifiers.food_classifier import FoodClassifier
from src.reporters.email_digest import EmailDigest
from src.reporters.slack_notifier import SlackNotifier
from src.reporters.rss_feed import RSSFeedGenerator
from datetime import datetime, timedelta
import sys


def setup():
    """Initialize application"""
    # Setup logging
    setup_logging()
    
    # Initialize database
    init_db()
    
    logger.info("Application initialized")


def run_daily_scan():
    """
    Execute daily scan for food-related publications.
    """
    logger.info("Starting daily scan...")
    
    settings = get_settings()
    
    try:
        # Initialize components
        scraper = ScottishParliamentScraper()
        classifier = FoodClassifier(settings.confidence_threshold)
        email_digest = EmailDigest()
        slack_notifier = SlackNotifier()
        rss_gen = RSSFeedGenerator()
        
        # Fetch publications from last 7 days
        logger.info("Fetching publications...")
        publications = scraper.fetch_all_publications(days=7)
        
        if not publications:
            logger.warning("No publications fetched")
            return
        
        # Classify publications
        logger.info(f"Classifying {len(publications)} publications...")
        food_related_publications = []
        total_confidence = 0
        all_keywords = {}
        
        for pub, pub_type in publications:
            text = f"{pub.get('title', '')} {pub.get('description', '')}"
            is_food, confidence, keywords = classifier.classify(
                text,
                title=pub.get('title', '')
            )
            
            if is_food:
                pub["publication_type"] = pub_type
                pub["is_food_related"] = True
                pub["confidence_score"] = confidence
                pub["matched_keywords"] = keywords
                pub["source"] = "scottish_parliament"
                food_related_publications.append(pub)
                
                total_confidence += confidence
                for kw in keywords:
                    all_keywords[kw] = all_keywords.get(kw, 0) + 1
        
        logger.info(f"Found {len(food_related_publications)} food-related publications")
        
        if not food_related_publications:
            logger.info("No food-related publications found")
            return
        
        # Generate summary
        summary = {
            "total_reviewed": len(publications),
            "food_related_count": len(food_related_publications),
            "avg_confidence": total_confidence / len(food_related_publications) if food_related_publications else 0,
            "top_keywords": sorted(all_keywords.items(), key=lambda x: x[1], reverse=True)[:10],
        }
        
        logger.info(f"Summary: {summary}")
        
        # Send reports
        logger.info("Generating reports...")
        
        # Email digest
        if settings.enable_email and settings.default_email_recipients:
            recipients = [e.strip() for e in settings.default_email_recipients.split(",")]
            html = email_digest.generate_html(food_related_publications, summary)
            email_digest.send_email(
                recipients,
                "Daily Food Policy Update - Scottish Parliament",
                html,
            )
        
        # Slack notification
        if settings.enable_slack:
            slack_notifier.send_summary(food_related_publications, summary)
        
        # RSS feed
        if settings.enable_rss:
            rss_gen.add_publications(food_related_publications)
            rss_gen.save_to_file("data/feed.rss")
        
        logger.info("Daily scan completed successfully")
        
    except Exception as e:
        logger.error(f"Error during daily scan: {e}", exc_info=True)


def main():
    """Main entry point"""
    setup()
    
    if len(sys.argv) > 1 and sys.argv[1] == "scan":
        # Run single scan
        run_daily_scan()
    else:
        # Start scheduler
        from src.scheduler import start_scheduler
        scheduler = start_scheduler()
        
        try:
            logger.info("Application running. Press Ctrl+C to stop.")
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            scheduler.shutdown()
            logger.info("Application stopped")


if __name__ == "__main__":
    main()
