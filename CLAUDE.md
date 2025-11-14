# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Automated Public Audio Announcement System** is a lightweight Python desktop application that transforms any PC + PA system into an intelligent, programmable announcement system. The MVP runs on Windows and allows users to schedule announcements (hourly time announcements, custom TTS, or audio file playback) through a web-based Streamlit UI.

**Key Technology Stack:**
- **Frontend:** Streamlit (web-based UI)
- **Scheduling:** APScheduler (background job scheduling)
- **Audio:** pygame (playback), pyttsx3 (text-to-speech), sounddevice (device enumeration)
- **Config:** JSON-based persistence

## Getting Started

### Installation & Setup

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
# Start the Streamlit app (opens at http://localhost:8501)
streamlit run app.py
```

### Common Development Commands

```bash
# Run the scheduler with logging (for debugging)
python -c "from scheduler import announcement_scheduler; announcement_scheduler.start()"

# Check current Python version (requires 3.10+)
python --version

# View system logs while running
tail -f logs/system.log  # Linux/Mac
Get-Content logs/system.log -Wait  # PowerShell
```

## Architecture & Key Components

### Core Data Flow

1. **Streamlit UI** (`app.py`) → User creates/manages schedules
2. **Config Manager** (`config_manager.py`) → Persists schedules to `config/schedules.json`
3. **Scheduler** (`scheduler.py`) → APScheduler reads JSON config and executes jobs
4. **Audio Manager** (`audio_manager.py`) → Handles device selection and playback

### Key Files & Their Responsibilities

| File | Purpose | Key Classes/Functions |
|------|---------|----------------------|
| `app.py` | Streamlit UI with 3 pages (Device Setup, Schedule Manager, System Monitor) | `device_setup_page()`, `schedule_manager_page()`, `system_monitor_page()` |
| `scheduler.py` | APScheduler wrapper for job scheduling & execution | `AnnouncementScheduler._add_job()`, `_execute_announcement()` |
| `audio_manager.py` | Audio device enumeration, playback, and TTS | `AudioManager.play_tts()`, `play_audio_file()`, `set_device()` |
| `config_manager.py` | JSON config read/write with UUID-based schedule IDs | `ConfigManager.add_schedule()`, `get_enabled_schedules()` |
| `config/schedules.json` | Persistent schedule storage | N/A (data file) |
| `logs/system.log` | Centralized logging from scheduler and audio operations | N/A (log file) |

### Schedule Data Structure

```json
{
    "id": "uuid-string",
    "time": "09:00" or "hourly",
    "type": "audio_file" or "tts",
    "content": "path/to/file.mp3" or "Text to speak",
    "repeat": "daily" or "hourly" or "once",
    "enabled": true,
    "created_at": "ISO-8601 timestamp"
}
```

### Important Design Patterns

1. **Singleton Pattern:** `audio_manager`, `config_manager`, and `announcement_scheduler` are singleton instances imported across modules
2. **Cron Triggers:** APScheduler uses `CronTrigger` for scheduling (minute/hour-based for daily/hourly, specific date for one-time)
3. **Template Variables:** TTS content supports `{time}` and `{hour}` placeholders that are replaced at execution time
4. **Device Fallback:** If sounddevice unavailable (common on Linux), mock devices are returned for testing

## Common Development Tasks

### Adding a New Schedule Type

1. Add new radio option in `add_schedule_form()` (`app.py:189`)
2. Define schedule data structure with `type` field
3. Add execution logic in `_execute_announcement()` (`scheduler.py:148`)
4. Ensure device/content validation before adding to config

### Debugging Schedule Execution

- Check `logs/system.log` for timing and error details
- Verify schedule is in `config/schedules.json` and has `"enabled": true`
- Use "Play Now" button in UI to test schedule immediately (`scheduler.trigger_now()`)
- Confirm scheduler is running (check sidebar indicator in Streamlit)

### Audio Device Issues

- Call `audio_manager.get_audio_devices()` to enumerate available devices
- Test with `audio_manager.test_device(device_name)` (plays test TTS)
- Note: Device ID may change after system restart; re-save device selection if needed
- On Linux, sounddevice may not work without `portaudio19-dev` installation

### Modifying TTS Properties

- Speech rate: `AudioManager._init_tts()` line 44 (default 150, lower = slower)
- Volume: Line 45 (0.0-1.0 range)
- Voice: Use `set_tts_voice(voice_id)` to switch voices; call `get_tts_voices()` to list available

## Configuration Files

- **`config/schedules.json`**: Auto-created on first run; stores selected audio device and all schedules
- **`logs/system.log`**: Created on first scheduler start; contains all scheduler/audio operations
- **`requirements.txt`**: Dependencies managed here; update when adding new libraries

## Known Limitations & Future Improvements

### Current Limitations

- TTS device routing not fully implemented (uses OS default output)
- No multi-user authentication or schedule sharing
- No cloud sync or backup beyond local JSON file
- Hourly announcements run at minute 0 only (not configurable)
- One-time schedules skip if time is in the past (no rescheduling)

### Planned Enhancements (Per Project Plan)

- Raspberry Pi migration for 24/7 operation
- Dynamic content integration (weather, news via AI)
- Mobile app for remote control
- Multi-location cloud sync
- AI-powered contextual announcements

## Logging & Monitoring

All operations log to `logs/system.log` using Python's logging module:

- **INFO:** Schedule loaded, job executed, device set
- **WARNING:** One-time schedule in the past, sounddevice unavailable
- **ERROR:** Failed audio playback, scheduler errors, config save failures

View logs in real-time via the System Monitor page in the Streamlit UI, or tail the log file directly.

## Testing

There's no automated test suite currently. Manual testing should cover:

1. Device enumeration and selection
2. Schedule creation for each type (hourly, TTS, audio file)
3. Scheduler start/stop lifecycle
4. "Play Now" functionality
5. Schedule enable/disable and deletion
6. Log output for errors

Test with both `audio/samples/` audio files and TTS announcements to ensure all code paths work.
