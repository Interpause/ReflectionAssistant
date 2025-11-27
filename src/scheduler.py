"""Scheduler implementation."""

import asyncio

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from src.config import settings


class SchedulerManager:
    """Scheduler manager."""

    def __init__(self):
        """Initialize the scheduler."""
        self.scheduler = AsyncIOScheduler()

    def start(self):
        """Start the scheduler."""
        self.scheduler.start()

    def add_daily_job(self, func, hour: int = 21, minute: int = 0):
        """Adds a daily job at the specified time."""
        self.scheduler.add_job(
            func,
            CronTrigger(hour=hour, minute=minute),
            id="daily_reflection",
            replace_existing=True,
        )

    def add_weekly_job(
        self, func, day_of_week: str = "sun", hour: int = 21, minute: int = 0
    ):
        """Adds a weekly job at the specified time."""
        self.scheduler.add_job(
            func,
            CronTrigger(day_of_week=day_of_week, hour=hour, minute=minute),
            id="weekly_reflection",
            replace_existing=True,
        )


scheduler_manager = SchedulerManager()
