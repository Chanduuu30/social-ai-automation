"""
APScheduler AsyncIO Scheduler Engine.

Manages background scheduled workflow jobs (Daily, Weekly, Monthly, Cron, Manual),
handles misfire recovery, retries, and persistence tracking.
"""

import asyncio
from datetime import datetime, timezone
import time
from typing import Callable, Any
import uuid

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_session_factory
from backend.src.core.logging import logger
from backend.src.models.scheduler import JobExecutionLog, JobStatus, ScheduleType, ScheduledJob
from backend.src.models.workflow import WorkflowExecution
from backend.src.repositories.scheduler import ScheduledJobRepository
from backend.src.services.workflow_service import WorkflowService


class SchedulerEngine:
    """Singleton Manager wrapping APScheduler AsyncIOScheduler."""

    _instance: "SchedulerEngine | None" = None

    def __init__(self) -> None:
        self.scheduler = AsyncIOScheduler(
            timezone="UTC",
            job_defaults={
                "misfire_grace_time": 3600,  # 1 hour grace period for missed runs
                "coalesce": True,            # Combine multiple missed runs into single run
                "max_instances": 1,          # Prevent overlapping executions of same job
            },
        )
        self._is_started = False

    @classmethod
    def get_instance(cls) -> "SchedulerEngine":
        """Provides singleton instance of SchedulerEngine."""
        if cls._instance is None:
            cls._instance = SchedulerEngine()
        return cls._instance

    def start(self) -> None:
        """Starts the APScheduler background loop."""
        if not self._is_started:
            self.scheduler.start()
            self._is_started = True
            logger.info("APScheduler AsyncIOScheduler started successfully.")

    def shutdown(self) -> None:
        """Shuts down the APScheduler background loop."""
        if self._is_started:
            self.scheduler.shutdown(wait=False)
            self._is_started = False
            logger.info("APScheduler AsyncIOScheduler shutdown cleanly.")

    def register_job(self, job: ScheduledJob) -> None:
        """Registers or updates a ScheduledJob within APScheduler."""
        job_id_str = str(job.id)

        # Remove if existing to refresh schedule
        if self.scheduler.get_job(job_id_str):
            self.scheduler.remove_job(job_id_str)

        if job.status != JobStatus.ACTIVE or job.schedule_type == ScheduleType.MANUAL:
            logger.info(f"Scheduled job [{job.name} ({job.id})] is not ACTIVE or is MANUAL; skipping automatic trigger.")
            return

        trigger = self._build_trigger(job)
        if trigger:
            self.scheduler.add_job(
                func=self._job_execution_wrapper,
                trigger=trigger,
                id=job_id_str,
                args=[job.id],
                replace_existing=True,
            )
            logger.info(f"Registered job [{job.name}] with schedule type '{job.schedule_type.value}'.")

    def remove_job(self, job_id: uuid.UUID) -> None:
        """Removes a job from the active scheduler."""
        job_id_str = str(job_id)
        if self.scheduler.get_job(job_id_str):
            self.scheduler.remove_job(job_id_str)
            logger.info(f"Removed job [{job_id_str}] from scheduler.")

    def pause_job(self, job_id: uuid.UUID) -> None:
        """Pauses a scheduled job."""
        job_id_str = str(job_id)
        if self.scheduler.get_job(job_id_str):
            self.scheduler.pause_job(job_id_str)
            logger.info(f"Paused scheduled job [{job_id_str}].")

    def resume_job(self, job_id: uuid.UUID) -> None:
        """Resumes a paused scheduled job."""
        job_id_str = str(job_id)
        if self.scheduler.get_job(job_id_str):
            self.scheduler.resume_job(job_id_str)
            logger.info(f"Resumed scheduled job [{job_id_str}].")

    async def execute_job_now(self, job_id: uuid.UUID) -> None:
        """Triggers manual execution of a job immediately in background task."""
        asyncio.create_task(self._job_execution_wrapper(job_id))

    def _build_trigger(self, job: ScheduledJob) -> Any:
        """Constructs an APScheduler Trigger object based on ScheduleType."""
        if job.schedule_type == ScheduleType.DAILY:
            return CronTrigger(hour=job.hour, minute=job.minute, timezone="UTC")
        elif job.schedule_type == ScheduleType.WEEKLY:
            day_of_week = job.day_of_week or "mon"
            return CronTrigger(day_of_week=day_of_week, hour=job.hour, minute=job.minute, timezone="UTC")
        elif job.schedule_type == ScheduleType.MONTHLY:
            day_of_month = job.day_of_month or 1
            return CronTrigger(day=day_of_month, hour=job.hour, minute=job.minute, timezone="UTC")
        elif job.schedule_type == ScheduleType.CRON and job.cron_expression:
            return CronTrigger.from_crontab(job.cron_expression, timezone="UTC")
        return None

    async def _job_execution_wrapper(self, job_id: uuid.UUID) -> None:
        """Wrapper executed by APScheduler handling DB sessions, retries, and workflow execution."""
        logger.info(f"Executing scheduled job instance [{job_id}]...")
        session_factory = get_session_factory()
        start_time = time.perf_counter()

        async with session_factory() as session:
            job_repo = ScheduledJobRepository(session)
            job = await job_repo.get_by_id(job_id)
            if not job:
                logger.error(f"Scheduled job [{job_id}] not found in database.")
                return

            attempts = 0
            max_retries = job.max_retries
            last_err: Exception | None = None
            status_str = "SUCCESS"

            while attempts <= max_retries:
                attempts += 1
                try:
                    wf_service = WorkflowService(session)
                    await wf_service.execute_workflow(job.workflow_id, job.payload_context)
                    break
                except Exception as exc:
                    last_err = exc
                    logger.warning(f"Scheduled job [{job.name}] failed attempt {attempts}/{max_retries + 1}: {exc}")
                    if attempts <= max_retries:
                        await asyncio.sleep(2.0 * attempts)

            duration_ms = int((time.perf_counter() - start_time) * 1000)
            if last_err and attempts > max_retries:
                status_str = "FAILED"
                job.status = JobStatus.FAILED

            job.last_run_at = datetime.now(timezone.utc)
            
            # Record audit log
            log = JobExecutionLog(
                job_id=job.id,
                status=status_str,
                executed_at=datetime.now(timezone.utc),
                duration_ms=duration_ms,
                attempt_count=attempts,
                error_message=str(last_err) if last_err else None,
            )
            session.add(log)
            await session.commit()
            logger.info(f"Completed scheduled job [{job.name}] with status '{status_str}' in {duration_ms}ms.")
