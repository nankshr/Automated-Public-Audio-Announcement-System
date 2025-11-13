# Audio Samples Directory

This directory contains audio files that can be used for scheduled announcements.

## Supported Formats

- `.mp3` - MP3 audio files
- `.wav` - WAV audio files
- `.ogg` - OGG audio files
- `.flac` - FLAC audio files

## Adding Your Own Audio Files

1. Copy your audio files into this directory
2. The files will automatically appear in the "Schedule Manager" page
3. Select them when creating a new "Custom Time - Audio File" schedule

## Sample Audio Files

You can add any audio files you want here. Common examples:

- Time announcements (e.g., "bell.mp3")
- Event notifications (e.g., "meeting_reminder.wav")
- Music or chimes
- Pre-recorded messages

## File Naming Tips

Use descriptive names for easy identification:
- `morning_bell.mp3`
- `lunch_announcement.wav`
- `closing_chime.mp3`

## Maximum File Size

For best performance, keep individual files under 50MB.

## Creating Test Audio Files

Run the `generate_test_audio.py` script in the root directory to generate sample audio files using text-to-speech:

```bash
python generate_test_audio.py
```

This will create several test announcement files in this directory.
