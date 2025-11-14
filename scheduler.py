"""
Scheduler for Announcement System
Manages scheduled announcements using APScheduler
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import logging
from pathlib import Path

from audio_manager import audio_manager
from config_manager import config_manager

# Setup logging
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / 'system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class AnnouncementScheduler:
    """Manages scheduled announcements"""

    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.is_running = False
        self.last_announcement = None
        self.next_announcement = None

    def start(self):
        """Start the scheduler"""
        try:
            if not self.is_running:
                self.scheduler.start()
                self.is_running = True
                self.load_schedules()
                logger.info("Scheduler started successfully")
                return True
            return False
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
            return False

    def stop(self):
        """Stop the scheduler"""
        try:
            if self.is_running:
                self.scheduler.shutdown()
                self.is_running = False
                logger.info("Scheduler stopped")
                return True
            return False
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")
            return False

    def load_schedules(self):
        """Load schedules from config and add to scheduler"""
        try:
            # Clear existing jobs
            self.scheduler.remove_all_jobs()

            # Get enabled schedules from config
            schedules = config_manager.get_enabled_schedules()

            # Sort schedules by time, then by order for execution
            # This groups schedules by trigger time and orders them
            schedules_by_time = {}
            for schedule in schedules:
                time_key = schedule.get('time')
                if time_key not in schedules_by_time:
                    schedules_by_time[time_key] = []
                schedules_by_time[time_key].append(schedule)

            # Sort each time group by order
            for time_key in schedules_by_time:
                schedules_by_time[time_key].sort(key=lambda x: x.get('order', 1))

            # Flatten back to list while maintaining order
            ordered_schedules = []
            for time_key in sorted(schedules_by_time.keys()):
                ordered_schedules.extend(schedules_by_time[time_key])

            for schedule in ordered_schedules:
                self._add_job(schedule)

            logger.info(f"Loaded {len(schedules)} schedules")
            return True

        except Exception as e:
            logger.error(f"Error loading schedules: {e}")
            return False

    def _add_job(self, schedule):
        """
        Add a job to the scheduler

        Schedule format:
        {
            "id": "unique_id",
            "time": "09:00" or "hourly",
            "type": "audio_file" or "tts",
            "content": "path/to/file.mp3" or "Text to speak",
            "repeat": "daily" or "hourly" or "once",
            "enabled": true
        }
        """
        try:
            schedule_id = schedule.get('id')
            schedule_time = schedule.get('time')
            repeat = schedule.get('repeat', 'daily')

            # Create trigger based on schedule type
            trigger = None

            if repeat == 'hourly' or schedule_time == 'hourly':
                # Run every hour at minute 0
                trigger = CronTrigger(minute=0)
            elif repeat == 'daily' and schedule_time:
                # Run daily at specific time
                hour, minute = map(int, schedule_time.split(':'))
                trigger = CronTrigger(hour=hour, minute=minute)
            elif repeat == 'once' and schedule_time:
                # Run once at specific time (today)
                hour, minute = map(int, schedule_time.split(':'))
                run_time = datetime.now().replace(hour=hour, minute=minute, second=0)
                # If time has passed today, skip
                if run_time < datetime.now():
                    logger.warning(f"One-time schedule {schedule_id} is in the past, skipping")
                    return False
                trigger = CronTrigger(
                    year=run_time.year,
                    month=run_time.month,
                    day=run_time.day,
                    hour=run_time.hour,
                    minute=run_time.minute
                )

            if trigger:
                self.scheduler.add_job(
                    func=self._execute_announcement,
                    trigger=trigger,
                    args=[schedule],
                    id=schedule_id,
                    replace_existing=True
                )
                logger.info(f"Added job: {schedule_id} - {schedule.get('type')} at {schedule_time}")
                return True

            return False

        except Exception as e:
            logger.error(f"Error adding job: {e}")
            return False

    def _execute_announcement(self, schedule):
        """
        Execute an announcement

        Args:
            schedule: Schedule dictionary with announcement details
        """
        try:
            schedule_id = schedule.get('id')
            announcement_type = schedule.get('type')
            content = schedule.get('content')
            repeat_count = schedule.get('repeat_count', 1)

            logger.info(f"Executing announcement: {schedule_id} - {announcement_type} (x{repeat_count})")

            # Update last announcement time
            self.last_announcement = {
                'time': datetime.now().isoformat(),
                'schedule_id': schedule_id,
                'type': announcement_type,
                'repeat_count': repeat_count
            }

            # Execute based on type - repeat based on repeat_count
            for play_count in range(repeat_count):
                if play_count > 0:
                    # Add small delay between repeats (500ms)
                    import time as time_module
                    time_module.sleep(0.5)

                if announcement_type == 'audio_file':
                    success = audio_manager.play_audio_file(content)
                    if success:
                        logger.info(f"Successfully played audio file [{play_count + 1}/{repeat_count}]: {content}")
                    else:
                        logger.error(f"Failed to play audio file [{play_count + 1}/{repeat_count}]: {content}")

                elif announcement_type == 'tts':
                    # For hourly announcements, generate time message
                    if schedule.get('time') == 'hourly' or schedule.get('repeat') == 'hourly':
                        current_hour = datetime.now().hour
                        current_minute = datetime.now().minute

                        # Convert 24-hour to 12-hour format
                        if current_hour == 0:
                            hour_12 = 12
                            period = "AM"
                        elif current_hour < 12:
                            hour_12 = current_hour
                            period = "AM"
                        elif current_hour == 12:
                            hour_12 = 12
                            period = "PM"
                        else:
                            hour_12 = current_hour - 12
                            period = "PM"

                        # Generate time announcement
                        if current_minute == 0:
                            text = f"It is now {hour_12} {period}"
                        else:
                            text = f"It is now {hour_12}:{current_minute:02d} {period}"
                    else:
                        # Use provided text, support template variables
                        text = content
                        if '{hour}' in text or '{time}' in text:
                            current_time = datetime.now().strftime('%I:%M %p')
                            text = text.replace('{time}', current_time)
                            text = text.replace('{hour}', str(datetime.now().hour))

                    success = audio_manager.play_tts(text)
                    if success:
                        logger.info(f"Successfully played TTS [{play_count + 1}/{repeat_count}]: {text}")
                    else:
                        logger.error(f"Failed to play TTS [{play_count + 1}/{repeat_count}]: {text}")

                else:
                    logger.error(f"Unknown announcement type: {announcement_type}")

        except Exception as e:
            logger.error(f"Error executing announcement: {e}")

    def get_next_run_time(self, schedule_id):
        """Get next run time for a specific schedule"""
        try:
            job = self.scheduler.get_job(schedule_id)
            if job:
                return job.next_run_time
            return None
        except Exception as e:
            logger.error(f"Error getting next run time: {e}")
            return None

    def get_all_jobs(self):
        """Get all scheduled jobs"""
        try:
            jobs = self.scheduler.get_jobs()
            return [{
                'id': job.id,
                'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
                'trigger': str(job.trigger)
            } for job in jobs]
        except Exception as e:
            logger.error(f"Error getting jobs: {e}")
            return []

    def trigger_now(self, schedule_id):
        """Manually trigger a schedule immediately"""
        try:
            schedules = config_manager.get_schedules()
            schedule = next((s for s in schedules if s.get('id') == schedule_id), None)

            if schedule:
                self._execute_announcement(schedule)
                logger.info(f"Manually triggered schedule: {schedule_id}")
                return True

            return False

        except Exception as e:
            logger.error(f"Error triggering schedule: {e}")
            return False


# Singleton instance
announcement_scheduler = AnnouncementScheduler()
