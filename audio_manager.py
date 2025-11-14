"""
Audio Manager for Announcement System
Handles audio device enumeration, playback, and text-to-speech
"""

import os
from pathlib import Path
import threading
import time
import subprocess
import sys

# Try to import sounddevice (may not work in environments without PortAudio)
try:
    import sounddevice as sd
    SOUNDDEVICE_AVAILABLE = True
except (OSError, ImportError) as e:
    print(f"Warning: sounddevice not available: {e}")
    print("Audio device enumeration will be limited. Install portaudio19-dev on Linux.")
    SOUNDDEVICE_AVAILABLE = False
    sd = None

import pygame
import pyttsx3

# Initialize pygame mixer
try:
    pygame.mixer.init()
except Exception as e:
    print(f"Warning: pygame mixer init failed: {e}")


class AudioManager:
    """Manages audio device selection and playback"""

    def __init__(self):
        self.current_device = None
        self.tts_engine = None
        self.active_process = None  # Track current TTS subprocess
        self._init_tts()

    def _init_tts(self):
        """Initialize text-to-speech engine"""
        try:
            self.tts_engine = pyttsx3.init()
            # Set default properties
            self.tts_engine.setProperty('rate', 150)  # Speed of speech
            self.tts_engine.setProperty('volume', 1.0)  # Volume (0.0 to 1.0)
        except Exception as e:
            print(f"Error initializing TTS engine: {e}")
            self.tts_engine = None

    def get_audio_devices(self):
        """Get list of all available audio output devices"""
        try:
            if not SOUNDDEVICE_AVAILABLE or sd is None:
                # Return mock devices for testing when sounddevice is not available
                return [
                    {
                        'index': 0,
                        'name': 'Default Audio Device',
                        'channels': 2,
                        'sample_rate': 44100
                    },
                    {
                        'index': 1,
                        'name': 'USB Audio Interface (Mock)',
                        'channels': 2,
                        'sample_rate': 48000
                    }
                ]

            devices = sd.query_devices()
            output_devices = []

            for idx, device in enumerate(devices):
                # Only include output devices (max_output_channels > 0)
                if device['max_output_channels'] > 0:
                    output_devices.append({
                        'index': idx,
                        'name': device['name'],
                        'channels': device['max_output_channels'],
                        'sample_rate': device['default_samplerate']
                    })

            return output_devices
        except Exception as e:
            print(f"Error getting audio devices: {e}")
            return []

    def get_device_names(self):
        """Get simple list of device names for UI"""
        devices = self.get_audio_devices()
        return [f"{d['name']} (ID: {d['index']})" for d in devices]

    def set_device(self, device_name):
        """Set the current audio output device"""
        try:
            devices = self.get_audio_devices()
            for device in devices:
                if device_name.startswith(device['name']):
                    self.current_device = device['index']
                    return True
            return False
        except Exception as e:
            print(f"Error setting device: {e}")
            return False

    def play_audio_file(self, file_path, device_index=None):
        """
        Play an audio file (.mp3, .wav, etc.)

        Args:
            file_path: Path to audio file
            device_index: Optional device index to use (uses current_device if None)

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not os.path.exists(file_path):
                print(f"Audio file not found: {file_path}")
                return False

            # Use specified device or current device
            target_device = device_index if device_index is not None else self.current_device

            # Load and play the audio file
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()

            # Wait for playback to complete
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)

            return True

        except Exception as e:
            print(f"Error playing audio file: {e}")
            return False

    def play_tts(self, text, device_index=None):
        """
        Convert text to speech and play it

        Args:
            text: Text to convert to speech
            device_index: Optional device index (not fully implemented for TTS routing)

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Cancel any currently running TTS
            self.stop_audio()

            # Use subprocess to run TTS in an isolated process to avoid pyttsx3 event loop conflicts
            tts_script = f"""
import pyttsx3
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)
engine.say({repr(text)})
engine.runAndWait()
"""

            self.active_process = subprocess.Popen(
                [sys.executable, '-c', tts_script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # Wait for process with timeout
            try:
                stdout, stderr = self.active_process.communicate(timeout=30)
                self.active_process = None

                if self.active_process is None or self.active_process.returncode == 0:
                    return True
                else:
                    print(f"TTS subprocess error: {stderr}")
                    return False
            except subprocess.TimeoutExpired:
                print(f"TTS subprocess timeout (>30s), terminating...")
                self.active_process.kill()
                self.active_process = None
                return False

        except Exception as e:
            print(f"Error with TTS: {e}")
            self.active_process = None
            return False

    def stop_audio(self):
        """
        Stop any currently playing audio (TTS or file)

        Returns:
            bool: True if something was stopped, False otherwise
        """
        try:
            # Kill any active TTS subprocess
            if self.active_process and self.active_process.poll() is None:
                print("Stopping active TTS audio...")
                self.active_process.terminate()
                try:
                    self.active_process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    print("Force killing TTS process...")
                    self.active_process.kill()
                    self.active_process.wait()
                self.active_process = None
                return True

            # Stop pygame audio file playback
            if pygame.mixer.music.get_busy():
                print("Stopping audio file playback...")
                pygame.mixer.music.stop()
                return True

            return False
        except Exception as e:
            print(f"Error stopping audio: {e}")
            self.active_process = None
            return False

    def test_device(self, device_name=None):
        """
        Test audio output by playing a test tone or message

        Args:
            device_name: Optional device name to test (uses current if None)

        Returns:
            bool: True if test successful
        """
        try:
            if device_name:
                self.set_device(device_name)

            # Test with TTS
            test_message = "Audio test successful."
            return self.play_tts(test_message)

        except Exception as e:
            print(f"Error testing device: {e}")
            return False

    def get_tts_voices(self):
        """Get available TTS voices"""
        try:
            if not self.tts_engine:
                return []

            voices = self.tts_engine.getProperty('voices')
            return [{'id': v.id, 'name': v.name} for v in voices]

        except Exception as e:
            print(f"Error getting TTS voices: {e}")
            return []

    def set_tts_voice(self, voice_id):
        """Set TTS voice by ID"""
        try:
            if self.tts_engine:
                self.tts_engine.setProperty('voice', voice_id)
                return True
            return False
        except Exception as e:
            print(f"Error setting TTS voice: {e}")
            return False

    def validate_audio_file(self, file_path):
        """
        Validate if an audio file can be played

        Args:
            file_path: Path to audio file

        Returns:
            tuple: (bool: is_valid, str: error_message)
        """
        try:
            if not os.path.exists(file_path):
                return False, "File does not exist"

            # Check file extension
            valid_extensions = ['.mp3', '.wav', '.ogg', '.flac']
            file_ext = Path(file_path).suffix.lower()

            if file_ext not in valid_extensions:
                return False, f"Unsupported format. Use: {', '.join(valid_extensions)}"

            # Try to load the file
            try:
                pygame.mixer.music.load(file_path)
                return True, "Valid audio file"
            except Exception as e:
                return False, f"Cannot load audio file: {str(e)}"

        except Exception as e:
            return False, f"Validation error: {str(e)}"


# Singleton instance
audio_manager = AudioManager()
