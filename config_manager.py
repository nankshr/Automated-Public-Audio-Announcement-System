"""
Configuration Manager for Announcement System
Handles reading/writing schedules and settings to JSON files
"""

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
import uuid

CONFIG_DIR = Path("config")
SCHEDULES_FILE = CONFIG_DIR / "schedules.json"
CONFIG_DIR.mkdir(exist_ok=True)

DEFAULT_CONFIG = {
    "audio_device": None,
    "schedules": []
}


class ConfigManager:
    """Manages configuration persistence"""

    def __init__(self):
        self.config_file = SCHEDULES_FILE
        self._ensure_config_exists()

    def _ensure_config_exists(self):
        """Create default config if it doesn't exist"""
        if not self.config_file.exists():
            self.save_config(DEFAULT_CONFIG)

    def load_config(self):
        """Load configuration from JSON file"""
        try:
            with open(self.config_file, 'r') as f:
                config = json.load(f)
                # Ensure all required keys exist
                for key in DEFAULT_CONFIG:
                    if key not in config:
                        config[key] = DEFAULT_CONFIG[key]
                return config
        except Exception as e:
            print(f"Error loading config: {e}")
            return DEFAULT_CONFIG.copy()

    def save_config(self, config):
        """Save configuration to JSON file with backup"""
        try:
            # Create backup if file exists
            if self.config_file.exists():
                backup_file = self.config_file.with_suffix('.json.bak')
                shutil.copy2(self.config_file, backup_file)

            # Write new config
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False

    def get_audio_device(self):
        """Get selected audio device"""
        config = self.load_config()
        return config.get("audio_device")

    def set_audio_device(self, device_name):
        """Set audio device"""
        config = self.load_config()
        config["audio_device"] = device_name
        return self.save_config(config)

    def get_schedules(self):
        """Get all schedules"""
        config = self.load_config()
        return config.get("schedules", [])

    def add_schedule(self, schedule):
        """Add a new schedule"""
        config = self.load_config()

        # Add unique ID if not present
        if "id" not in schedule:
            schedule["id"] = str(uuid.uuid4())

        # Add created timestamp
        schedule["created_at"] = datetime.now().isoformat()

        config["schedules"].append(schedule)
        return self.save_config(config)

    def update_schedule(self, schedule_id, updated_schedule):
        """Update an existing schedule"""
        config = self.load_config()
        schedules = config["schedules"]

        for i, schedule in enumerate(schedules):
            if schedule.get("id") == schedule_id:
                updated_schedule["id"] = schedule_id
                updated_schedule["updated_at"] = datetime.now().isoformat()
                schedules[i] = updated_schedule
                config["schedules"] = schedules
                return self.save_config(config)

        return False

    def delete_schedule(self, schedule_id):
        """Delete a schedule"""
        config = self.load_config()
        schedules = config["schedules"]

        config["schedules"] = [s for s in schedules if s.get("id") != schedule_id]
        return self.save_config(config)

    def get_enabled_schedules(self):
        """Get only enabled schedules"""
        schedules = self.get_schedules()
        return [s for s in schedules if s.get("enabled", True)]


# Singleton instance
config_manager = ConfigManager()
