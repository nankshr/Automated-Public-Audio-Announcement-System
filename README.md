# 🔊 Automated Public Audio Announcement System

A lightweight Python desktop application that transforms any PC + PA system into an intelligent, programmable announcement system.

## Features

- **Web-based UI** - Easy-to-use Streamlit interface
- **Flexible Scheduling** - Hourly announcements or custom times
- **Dual Audio Modes** - Pre-recorded files OR text-to-speech
- **Device Selection** - Choose specific audio output (USB/3.5mm)
- **Zero Hardware Cost** - Uses existing PC and PA infrastructure

## Quick Start

### 1. Installation

```bash
# Install Python 3.10+ (if not already installed)

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Setup Audio Files (Optional)

Add your audio files (.mp3, .wav) to the `audio/samples/` directory for use in scheduled announcements.

### 3. Run the Application

```bash
streamlit run app.py
```

The application will open in your web browser at `http://localhost:8501`

## Usage Guide

### Step 1: Device Setup

1. Navigate to **🎛️ Device Setup** page
2. Select your audio output device from the dropdown
   - Choose USB device for PA system
   - Or 3.5mm for testing with speakers
3. Click **🔊 Test Audio** to verify the device works
4. Click **💾 Save Device** to save your selection

### Step 2: Create Schedules

1. Navigate to **📅 Schedule Manager** page
2. Click **➕ Add New Schedule**
3. Choose schedule type:
   - **Hourly Time Announcement** - Announces time every hour automatically
   - **Custom Time - TTS** - Speak custom text at specific times
   - **Custom Time - Audio File** - Play audio files at specific times
4. Fill in the details and click **Add Schedule**

### Step 3: Start the Scheduler

1. In the sidebar, click **▶️ Start** to start the scheduler
2. Announcements will now play at scheduled times
3. Monitor status on **📊 System Monitor** page

## Example Use Cases

### Hourly Time Announcements
Perfect for temples, ashrams, or communities that need regular time announcements.

### Custom Scheduled Messages
- Morning bell at 6:00 AM
- Lunch announcement at 12:00 PM
- Closing announcement at 6:00 PM

### Text-to-Speech Announcements
- "Good morning, it is now {time}"
- "Attention please, meeting starts in 5 minutes"

## Project Structure

```
announcement-system/
├── app.py                 # Streamlit UI
├── scheduler.py           # APScheduler logic
├── audio_manager.py       # Audio playback handler
├── config_manager.py      # JSON config management
├── requirements.txt       # Python dependencies
├── config/
│   └── schedules.json    # Schedule storage
├── audio/
│   └── samples/          # Audio files
└── logs/
    └── system.log        # System logs
```

## Troubleshooting

### Audio not playing

1. Check that the correct device is selected in Device Setup
2. Verify the device is connected and powered on
3. Test with the "Test Audio" button
4. Check system logs in System Monitor

### Schedules not running

1. Ensure the scheduler is started (green status in sidebar)
2. Check that schedules are enabled
3. Verify schedule times are in the future
4. Check logs for error messages

### No audio devices shown

1. Check system audio settings
2. Ensure audio drivers are installed
3. Try restarting the application

## Configuration

All configuration is stored in `config/schedules.json`:

```json
{
    "audio_device": "USB Audio Device (ID: 1)",
    "schedules": [
        {
            "id": "unique-id",
            "time": "09:00",
            "type": "tts",
            "content": "Good morning",
            "repeat": "daily",
            "enabled": true
        }
    ]
}
```

## System Requirements

- **OS:** Windows 10/11, Linux, or macOS
- **Python:** 3.10 or higher
- **RAM:** 150MB minimum
- **Disk:** 50MB + audio files

## Auto-Start on Boot (Optional)

### Windows

1. Create a batch file `start_announcer.bat`:
```batch
@echo off
cd /d "C:\path\to\announcement-system"
call venv\Scripts\activate
streamlit run app.py
```

2. Add to Windows Task Scheduler:
   - Open Task Scheduler
   - Create Basic Task
   - Set trigger to "At startup"
   - Set action to run `start_announcer.bat`

### Linux

Add to crontab:
```bash
@reboot cd /path/to/announcement-system && /path/to/venv/bin/streamlit run app.py
```

## Future Enhancements

- Raspberry Pi migration for 24/7 operation
- AI-powered dynamic content (weather, news)
- Mobile app for remote control
- Multi-location cloud sync
- Voice cloning for personalized announcements

## Support

For issues or questions, check the logs in `logs/system.log` for detailed error messages.

## License

This project is open source. Feel free to modify and distribute as needed.

---

**Version:** 1.0
**Last Updated:** November 13, 2025
