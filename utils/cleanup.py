"""Cleanup utilities"""
import asyncio
from database import db
import config

async def cleanup_old_data():
    """Periodic cleanup task"""
    while True:
        await asyncio.sleep(config.CLEANUP_INTERVAL)
        db.cleanup_expired_links()
        db.cleanup_old_clicks(config.ANALYTICS_RETENTION_DAYS)
