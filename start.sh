#!/bin/bash
# Startup script for Linux/Mac

echo "🔊 Starting Audio Announcement System..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
echo "Checking dependencies..."
pip install -q -r requirements.txt

# Start the application
echo "Launching Streamlit application..."
streamlit run app.py
