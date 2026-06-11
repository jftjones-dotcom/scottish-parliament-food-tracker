"""Slack notification handler"""

import requests
from typing import List, Dict
from loguru import logger
from src.utils.config import get_settings


class SlackNotifier:
    """Send notifications to Slack"""

    def __init__(self):
        self.settings = get_settings()

    def send_summary(self, publications: List[Dict], summary: Dict) -> bool:
        """
        Send summary notification to Slack.
        
        Args:
            publications: List of food-related publications
            summary: Summary statistics
            
        Returns:
            True if successful, False otherwise
        """
        if not self.settings.enable_slack or not self.settings.slack_webhook_url:
            logger.info("Slack notifications disabled")
            return True

        try:
            # Build message blocks
            blocks = [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Scottish Parliament Food Policy Update",
                    },
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"""*Daily Summary*
📊 Total publications: {summary.get('total_reviewed', 0)}
🏛 Food-related: {summary.get('food_related_count', 0)}
📈 Avg confidence: {summary.get('avg_confidence', 0):.2f}""",
                    },
                },
            ]

            # Add top publications
            if publications:
                pub_text = "*Top Publications:*\n"
                for pub in publications[:5]:
                    pub_text += f"\n• <{pub.get('source_url', '#')}|{pub.get('title', 'Untitled')[:50]}>"
                    pub_text += f"\n  Keywords: {', '.join(pub.get('keywords', [])[:3])}"

                blocks.append({
                    "type": "section",
                    "text": {"type": "mrkdwn", "text": pub_text},
                })

            # Send to Slack
            response = requests.post(
                self.settings.slack_webhook_url,
                json={"blocks": blocks},
                timeout=10,
            )
            response.raise_for_status()

            logger.info("Slack notification sent successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to send Slack notification: {e}")
            return False
