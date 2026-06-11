"""Scheduled job orchestration"""

from apscheduler.schedulers.background import BackgroundScheduler
from loguru import logger
from src.utils.config import get_settings
from src.main import run_daily_scan


def start_scheduler():
    """
    Start the background scheduler for daily scans.
    """
    settings = get_settings()
    
    scheduler = BackgroundScheduler()
    
    # Schedule daily scan
    scheduler.add_job(
        run_daily_scan,
        'cron',
        hour=settings.schedule_hour,
        minute=settings.schedule_minute,
        timezone=settings.timezone,
        id='daily_scan',
        name='Daily Scottish Parliament Scan',
    )
    
    logger.info(
        f"Scheduler configured to run daily at {settings.schedule_hour:02d}:{settings.schedule_minute:02d} "
        f"({settings.timezone})"
    )
    
    scheduler.start()
    logger.info("Scheduler started")
    
    return scheduler
