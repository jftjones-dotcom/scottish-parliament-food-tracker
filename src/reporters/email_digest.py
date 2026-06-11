"""Email digest generation and sending"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict
from loguru import logger
from datetime import datetime
from src.utils.config import get_settings


class EmailDigest:
    """Generate and send email digests of food-related publications"""

    def __init__(self):
        self.settings = get_settings()

    def generate_html(self, publications: List[Dict], summary: Dict) -> str:
        """
        Generate HTML email content.
        
        Args:
            publications: List of food-related publications
            summary: Summary statistics
            
        Returns:
            HTML string
        """
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; }}
                .header {{ background-color: #004B87; color: white; padding: 20px; text-align: center; }}
                .summary {{ background-color: #f5f5f5; padding: 15px; margin: 20px 0; }}
                .publication {{ border-left: 4px solid #004B87; padding: 15px; margin: 15px 0; }}
                .title {{ font-size: 16px; font-weight: bold; color: #004B87; }}
                .meta {{ font-size: 12px; color: #666; margin: 5px 0; }}
                .keywords {{ color: #888; font-size: 12px; }}
                .confidence {{ display: inline-block; background-color: #ddd; padding: 2px 6px; border-radius: 3px; font-size: 11px; }}
                .footer {{ text-align: center; color: #999; font-size: 12px; padding: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Scottish Parliament Food Policy Tracker</h1>
                    <p>Daily Digest - {datetime.now().strftime('%B %d, %Y')}</p>
                </div>

                <div class="summary">
                    <h2>Summary</h2>
                    <p>📊 Total publications reviewed: <strong>{summary.get('total_reviewed', 0)}</strong></p>
                    <p>🏛 Food-related publications: <strong>{summary.get('food_related_count', 0)}</strong></p>
                    <p>📈 Confidence score (average): <strong>{summary.get('avg_confidence', 0):.2f}</strong></p>
                    <p>🏷️ Most common keywords: {', '.join(summary.get('top_keywords', [])[:5])}</p>
                </div>

                <h2>Publications</h2>
        """

        for pub in publications:
            html += f"""
                <div class="publication">
                    <div class="title">{pub.get('title', 'Untitled')}</div>
                    <div class="meta">
                        <strong>Type:</strong> {pub.get('publication_type', 'Unknown').replace('_', ' ').title()} | 
                        <strong>Source:</strong> {pub.get('source', 'Unknown').replace('_', ' ').title()}
                    </div>
                    <div class="meta">
                        <strong>Date:</strong> {pub.get('published_date', 'N/A')}
                    </div>
                    <div class="meta">
                        {pub.get('description', '')[:200]}...
                    </div>
                    <div class="keywords">
                        <strong>Matched Keywords:</strong> {', '.join(pub.get('keywords', [])[:5])}
                        <span class="confidence">Confidence: {pub.get('confidence_score', 0):.0%}</span>
                    </div>
                    <a href="{pub.get('source_url', '#')}">View Full Publication →</a>
                </div>
            """

        html += """
                <div class="footer">
                    <p>This is an automated digest from the Scottish Parliament Food Policy Tracker.</p>
                    <p><a href="#unsubscribe">Unsubscribe</a> | <a href="#preferences">Preferences</a></p>
                </div>
            </div>
        </body>
        </html>
        """

        return html

    def send_email(
        self,
        recipients: List[str],
        subject: str,
        html_content: str,
        text_content: str = None,
    ) -> bool:
        """
        Send email digest.
        
        Args:
            recipients: List of recipient email addresses
            subject: Email subject
            html_content: HTML email body
            text_content: Plain text fallback
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.settings.enable_email:
                logger.info("Email sending is disabled")
                return True

            if not self.settings.sender_email or not self.settings.sender_password:
                logger.error("Email configuration missing")
                return False

            # Create message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.settings.sender_email
            msg["To"] = ", ".join(recipients)

            # Attach text and HTML
            if text_content:
                msg.attach(MIMEText(text_content, "plain"))
            msg.attach(MIMEText(html_content, "html"))

            # Send email
            with smtplib.SMTP(self.settings.smtp_server, self.settings.smtp_port) as server:
                if self.settings.smtp_use_tls:
                    server.starttls()
                server.login(self.settings.sender_email, self.settings.sender_password)
                server.send_message(msg)

            logger.info(f"Email sent to {len(recipients)} recipients")
            return True

        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
