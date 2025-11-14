"""
Automated Public Audio Announcement System
Main Streamlit Application
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path
import os

from audio_manager import audio_manager
from config_manager import config_manager
from scheduler import announcement_scheduler

# Page configuration
st.set_page_config(
    page_title="Audio Announcement System",
    page_icon="🔊",
    layout="wide"
)

# Initialize session state
if 'scheduler_running' not in st.session_state:
    st.session_state.scheduler_running = False


def main():
    """Main application"""
    st.title("🔊 Automated Audio Announcement System")

    # Sidebar navigation
    page = st.sidebar.selectbox(
        "Navigation",
        ["🎛️ Device Setup", "📅 Schedule Manager", "📊 System Monitor"]
    )

    # Start/Stop scheduler in sidebar
    st.sidebar.markdown("---")
    st.sidebar.subheader("Scheduler Control")

    col1, col2 = st.sidebar.columns(2)

    with col1:
        if st.button("▶️ Start", use_container_width=True):
            if announcement_scheduler.start():
                st.session_state.scheduler_running = True
                st.sidebar.success("Scheduler started!")
            else:
                st.sidebar.error("Already running")

    with col2:
        if st.button("⏹️ Stop", use_container_width=True):
            if announcement_scheduler.stop():
                st.session_state.scheduler_running = False
                st.sidebar.success("Scheduler stopped!")
            else:
                st.sidebar.error("Not running")

    # Show scheduler status
    if st.session_state.scheduler_running:
        st.sidebar.info("🟢 Scheduler is RUNNING")
    else:
        st.sidebar.warning("🔴 Scheduler is STOPPED")

    # Route to selected page
    if page == "🎛️ Device Setup":
        device_setup_page()
    elif page == "📅 Schedule Manager":
        schedule_manager_page()
    elif page == "📊 System Monitor":
        system_monitor_page()


def device_setup_page():
    """Audio device setup page"""
    st.header("Audio Device Setup")

    st.info("Select the audio output device for announcements (e.g., USB interface to PA system)")

    # Get available devices
    devices = audio_manager.get_device_names()

    if not devices:
        st.error("No audio devices found. Please check your system audio settings.")
        return

    # Get current device
    current_device = config_manager.get_audio_device()

    # Device selection
    selected_device = st.selectbox(
        "Select Audio Output Device",
        devices,
        index=devices.index(current_device) if current_device in devices else 0
    )

    # Test and save buttons
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("🔊 Test Audio", use_container_width=True):
            with st.spinner("Testing audio output..."):
                if audio_manager.test_device(selected_device):
                    st.success("✅ Audio test successful! Device is working.")
                else:
                    st.error("❌ Audio test failed. Please check device connection.")

    with col2:
        if st.button("💾 Save Device", use_container_width=True):
            if audio_manager.set_device(selected_device):
                config_manager.set_audio_device(selected_device)
                st.success(f"✅ Device saved: {selected_device}")
            else:
                st.error("❌ Failed to set device")

    with col3:
        if st.button("⏹️ Stop Audio", use_container_width=True):
            if audio_manager.stop_audio():
                st.success("✅ Audio stopped!")
            else:
                st.info("ℹ️ No audio playing")

    # Show device details
    st.markdown("---")
    st.subheader("Available Devices")

    device_list = audio_manager.get_audio_devices()
    if device_list:
        df = pd.DataFrame(device_list)
        st.dataframe(df, use_container_width=True)


def schedule_manager_page():
    """Schedule management page"""
    st.header("Schedule Manager")

    # Add new schedule section
    with st.expander("➕ Add New Schedule", expanded=False):
        add_schedule_form()

    st.markdown("---")

    # Show existing schedules
    st.subheader("Current Schedules")

    schedules = config_manager.get_schedules()

    if not schedules:
        st.info("No schedules configured yet. Add your first schedule above!")
        return

    # Display schedules in a table with actions
    for idx, schedule in enumerate(schedules):
        col1, col2, col3, col4, col5, col6, col7 = st.columns([1.5, 1.5, 1.5, 2, 1, 1, 1])

        with col1:
            st.write(f"**{schedule.get('time', 'N/A')}**")

        with col2:
            schedule_type = schedule.get('type', 'N/A')
            st.write(f"*{schedule_type.upper()}*")

        with col3:
            repeat_count = schedule.get('repeat_count', 1)
            order = schedule.get('order', 1)
            st.write(f"🔔 x{repeat_count} | 📍 #{order}")

        with col4:
            content = schedule.get('content', 'N/A')
            # Truncate long content
            if len(content) > 30:
                content = content[:30] + "..."
            st.write(content)

        with col5:
            # Play now button
            if st.button("▶️", key=f"play_{idx}"):
                announcement_scheduler.trigger_now(schedule.get('id'))
                st.success("Played!")

        with col6:
            # Edit button (placeholder for future edit functionality)
            if st.button("✏️", key=f"edit_{idx}"):
                st.info("Edit functionality coming soon")

        with col7:
            # Delete button
            if st.button("🗑️", key=f"delete_{idx}"):
                config_manager.delete_schedule(schedule.get('id'))
                announcement_scheduler.load_schedules()
                st.rerun()

        # Show enabled/disabled status and details
        enabled = schedule.get('enabled', True)
        status_color = "🟢" if enabled else "🔴"
        repeat = schedule.get('repeat', 'N/A')
        st.caption(f"{status_color} {'Enabled' if enabled else 'Disabled'} | 🔁 {repeat}")

        st.markdown("---")


def add_schedule_form():
    """Form to add a new schedule"""

    schedule_type = st.radio(
        "Schedule Type",
        ["Hourly Time Announcement (TTS)", "Custom Time - TTS", "Custom Time - Audio File"],
        horizontal=False
    )

    schedule_data = {}

    if schedule_type == "Hourly Time Announcement (TTS)":
        st.info("This will announce the current time every hour on the hour (e.g., 'It is now 3 PM')")

        col1, col2 = st.columns(2)
        with col1:
            repeat_count = st.number_input("Play Count", min_value=1, value=1, help="How many times to play (e.g., 5 for 5 o'clock)")
        with col2:
            order = st.number_input("Order", min_value=1, value=1, help="Execution order when multiple schedules trigger at same time")

        schedule_data = {
            "time": "hourly",
            "type": "tts",
            "content": "hourly",
            "repeat": "hourly",
            "repeat_count": int(repeat_count),
            "order": int(order),
            "enabled": True
        }

    elif schedule_type == "Custom Time - TTS":
        col1, col2 = st.columns(2)

        with col1:
            time_input = st.time_input("Select Time", value=None)

        with col2:
            repeat = st.selectbox("Repeat", ["daily", "once"])

        text_input = st.text_area(
            "Text to Speak",
            placeholder="Enter the text to announce. Use {time} for current time, {hour} for hour.",
            help="Example: 'Attention please, it is now {time}'"
        )

        col1, col2 = st.columns(2)
        with col1:
            repeat_count = st.number_input("Play Count", min_value=1, value=1, help="How many times to play", key="tts_count")
        with col2:
            order = st.number_input("Order", min_value=1, value=1, help="Execution order when multiple schedules trigger at same time", key="tts_order")

        if time_input and text_input:
            schedule_data = {
                "time": time_input.strftime("%H:%M"),
                "type": "tts",
                "content": text_input,
                "repeat": repeat,
                "repeat_count": int(repeat_count),
                "order": int(order),
                "enabled": True
            }

    elif schedule_type == "Custom Time - Audio File":
        col1, col2 = st.columns(2)

        with col1:
            time_input = st.time_input("Select Time", value=None)

        with col2:
            repeat = st.selectbox("Repeat", ["daily", "once"])

        # File browser (simplified - show audio folder contents)
        audio_folder = Path("audio/samples")
        audio_files = []

        if audio_folder.exists():
            audio_files = [str(f) for f in audio_folder.glob("*") if f.suffix.lower() in ['.mp3', '.wav', '.ogg']]

        if audio_files:
            selected_file = st.selectbox("Select Audio File", audio_files)

            if time_input and selected_file:
                # Validate audio file
                is_valid, message = audio_manager.validate_audio_file(selected_file)

                if is_valid:
                    st.success(f"✅ {message}")
                else:
                    st.error(f"❌ {message}")

                col1, col2 = st.columns(2)
                with col1:
                    repeat_count = st.number_input("Play Count", min_value=1, value=1, help="How many times to play (e.g., 5 for bell ringing)", key="audio_count")
                with col2:
                    order = st.number_input("Order", min_value=1, value=1, help="Execution order when multiple schedules trigger at same time", key="audio_order")

                schedule_data = {
                    "time": time_input.strftime("%H:%M"),
                    "type": "audio_file",
                    "content": selected_file,
                    "repeat": repeat,
                    "repeat_count": int(repeat_count),
                    "order": int(order),
                    "enabled": True
                }
        else:
            st.warning("No audio files found in audio/samples/ folder. Please add some .mp3 or .wav files.")

    # Add schedule button
    if st.button("➕ Add Schedule", use_container_width=True):
        if schedule_data:
            config_manager.add_schedule(schedule_data)
            announcement_scheduler.load_schedules()
            st.success("✅ Schedule added successfully!")
            st.rerun()
        else:
            st.error("Please fill in all required fields")


def system_monitor_page():
    """System monitoring page"""
    st.header("System Monitor")

    # Scheduler status
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Scheduler Status",
            "🟢 Running" if st.session_state.scheduler_running else "🔴 Stopped"
        )

    with col2:
        schedules = config_manager.get_schedules()
        enabled_count = sum(1 for s in schedules if s.get('enabled', True))
        st.metric("Active Schedules", enabled_count)

    with col3:
        current_device = config_manager.get_audio_device()
        st.metric("Audio Device", current_device if current_device else "Not Set")

    st.markdown("---")

    # Last announcement
    st.subheader("Last Announcement")
    if announcement_scheduler.last_announcement:
        last = announcement_scheduler.last_announcement
        st.info(f"""
        **Time:** {last.get('time', 'N/A')}
        **Type:** {last.get('type', 'N/A')}
        **Schedule ID:** {last.get('schedule_id', 'N/A')}
        """)
    else:
        st.info("No announcements have been played yet")

    st.markdown("---")

    # Next scheduled jobs
    st.subheader("Upcoming Announcements")
    jobs = announcement_scheduler.get_all_jobs()

    if jobs:
        df = pd.DataFrame(jobs)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No upcoming announcements scheduled")

    st.markdown("---")

    # System logs
    st.subheader("Recent Logs")

    log_file = Path("logs/system.log")
    if log_file.exists():
        with open(log_file, 'r') as f:
            lines = f.readlines()
            recent_logs = lines[-50:]  # Last 50 lines

        log_text = "".join(recent_logs)
        st.text_area("Log Output", log_text, height=300)

        if st.button("🔄 Refresh Logs"):
            st.rerun()
    else:
        st.info("No logs available yet")


if __name__ == "__main__":
    main()
