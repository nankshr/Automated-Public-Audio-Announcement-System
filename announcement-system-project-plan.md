# 🎯 Automated Public Audio Announcement System - Comprehensive Project Plan

**Project Type:** Desktop Application for Public Address System Automation  
**Target Platform:** Windows PC (MVP) → Raspberry Pi (Future)  
**Development Timeline:** 12 days MVP + Future Phases  
**Developer:** Solo Builder with 15 years experience  
**Tech Stack:** Python, Streamlit, APScheduler, pyttsx3, pygame

---

## Table of Contents

1. [Idea Summary & End Product Vision](#1-idea-summary--end-product-vision)
2. [Task Breakdown](#2-task-breakdown)
3. [Deployment Strategy](#3-deployment-strategy)
4. [Dependencies](#4-dependencies)
5. [Technical Considerations](#5-technical-considerations)
6. [Development Timeline & Milestones](#6-development-timeline--milestones)
7. [Post-MVP Roadmap](#7-post-mvp-roadmap)
8. [Business Model Considerations](#8-business-model-considerations)
9. [Next Steps - Implementation Order](#9-next-steps---implementation-order)
10. [Critical Success Factors](#10-critical-success-factors)

---

## 1. Idea Summary & End Product Vision

### Problem Statement

**Current Pain Point:**  
Organizations and communities (spiritual communities, offices, residential complexes) need reliable, programmable public address systems for time announcements and scheduled broadcasts. Existing solutions are:

- **Expensive:** ₹50,000 - ₹5,00,000+ for commercial PA systems
- **Complex to program:** Require specialized technicians
- **Inflexible:** Hard-coded schedules, difficult to modify
- **Require dedicated hardware investment**

**Target Users:**
- **Primary:** Spiritual communities (temples, ashrams, monasteries)
- **Secondary:** Residential communities, schools, offices, factories
- **Admin Profile:** Non-technical community managers who can use basic web interfaces

### Solution Overview

A **lightweight Python-based desktop application** that transforms any existing PC + PA system setup into an intelligent, programmable announcement system with:

- **Zero hardware investment** (uses existing PC and PA infrastructure)
- **Web-based scheduling interface** (Streamlit GUI - no coding required)
- **Flexible audio options** (pre-recorded files OR text-to-speech)
- **Precise audio routing** (choose specific output device - USB/3.5mm)
- **Reliable scheduling** (runs independently when PC is on)

### End Product Vision

#### MVP (Weeks 1-2): PC-Based Scheduler

- Runs on Windows PC whenever system is active
- Streamlit web interface for schedule management
- Plays audio files OR generates TTS announcements at scheduled times
- Admin selects audio output device (USB vs 3.5mm to avoid interference)
- JSON-based configuration with file browser for audio selection
- Simple start/stop controls

#### Future Evolution (Post-MVP)

- **Phase 2:** Raspberry Pi migration for 24/7 standalone operation
- **Phase 3:** Dynamic content integration (weather, news via Perplexity AI)
- **Phase 4:** Multi-location cloud sync for franchise/chain operations
- **Phase 5:** Mobile app for remote schedule control
- **Phase 6:** AI-powered contextual announcements (adaptive messaging based on time/weather/events)

### Success Metrics

- **MVP Success:** Successfully plays scheduled announcements for 7 consecutive days without manual intervention
- **User Success:** Non-technical admin can modify schedule in <5 minutes
- **Technical Success:** Zero audio conflicts with regular PC usage
- **Business Success:** Cost <₹5,000 vs ₹50,000+ commercial solutions

### Scope Boundaries

#### ✅ MVP Includes:

- Hourly time announcements (configurable)
- Custom time-based scheduling (any time, any frequency)
- Pre-recorded audio playback (.mp3, .wav)
- Text-to-Speech engine for dynamic announcements
- Audio output device selection
- Schedule CRUD operations via web UI
- Auto-start on boot capability
- Schedule persistence (JSON storage)

#### ❌ MVP Excludes (Future Features):

- Mobile app control
- Cloud sync/backup
- Multi-user authentication
- AI-generated dynamic content
- Remote access from outside network
- Volume automation based on time
- Analytics/usage tracking

---

## 2. Task Breakdown

### Phase 1: Foundation & Setup (Days 1-2)

#### Task 1.1: Development Environment Setup
- Install Python 3.10+ environment
- Setup virtual environment with dependencies
- Install core libraries: Streamlit, APScheduler, pyttsx3, pygame, pyaudio
- **Complexity:** Simple
- **Dependencies:** None

#### Task 1.2: Audio System Research & Testing
- Test Windows audio device enumeration (pyaudio/sounddevice)
- Verify exclusive audio routing to specific devices
- Test pre-recorded file playback on selected device
- Test TTS output routing
- **Blocker Risk:** USB device driver compatibility issues
- **Complexity:** Moderate
- **Dependencies:** Task 1.1

#### Task 1.3: Project Structure Setup

```
announcement-system/
├── app.py                 # Streamlit UI
├── scheduler.py           # APScheduler logic
├── audio_manager.py       # Audio playback handler
├── config_manager.py      # JSON config read/write
├── requirements.txt
├── config/
│   └── schedules.json    # Schedule storage
├── audio/
│   └── samples/          # Sample audio files
└── logs/
    └── system.log        # Error logging
```

- **Complexity:** Simple
- **Dependencies:** Task 1.1

---

### Phase 2: Core Development (Days 3-7)

#### Task 2.1: Audio Device Selection Module ⭐ CRITICAL PATH

**Key Functionality:**
```python
# audio_manager.py - Key functionality
- List all available audio output devices
- Filter USB vs 3.5mm devices
- Play test sound on selected device
- Validate device availability before playback
```

**Why Critical:** If wrong device selected, interferes with regular PC audio

- **Complexity:** Complex
- **Dependencies:** Task 1.2

#### Task 2.2: Audio Playback Engine

**Dual-mode playback system:**

**Mode 1: Pre-recorded audio (pygame mixer)**
- Load .mp3/.wav files
- Play on specific device
- Handle playback errors gracefully

**Mode 2: Text-to-Speech (pyttsx3)**
- Generate speech on-the-fly
- Support multiple voices (male/female)
- Adjust speed/volume programmatically
- Route to specific device

- **Complexity:** Moderate
- **Dependencies:** Task 2.1

#### Task 2.3: Scheduling Engine

```python
# scheduler.py using APScheduler
- Cron-style scheduling (hourly, custom times)
- Job persistence across restarts
- Job modification without restart
- Timezone handling
- Missed job handling (if PC was off)
```

**Key Features:**
- Hourly announcements: `schedule.every().hour.at(":00").do(play_audio)`
- Custom times: Multiple jobs for different times
- Dynamic job addition/removal

- **Complexity:** Moderate
- **Dependencies:** Task 2.2

#### Task 2.4: Configuration Management

```python
# config_manager.py
- Read/write schedules.json
- Validate schedule entries
- Backup config before modifications
```

**Schema Example:**
```json
{
    "audio_device": "USB Audio Device",
    "schedules": [
        {
            "id": "uuid",
            "time": "09:00",
            "type": "audio_file",
            "content": "path/to/file.mp3",
            "repeat": "daily",
            "enabled": true
        },
        {
            "id": "uuid",
            "time": "hourly",
            "type": "tts",
            "content": "It is {hour} o'clock",
            "repeat": "hourly",
            "enabled": true
        }
    ]
}
```

- **Complexity:** Simple
- **Dependencies:** None

#### Task 2.5: Streamlit Web Interface ⭐ USER-FACING

**Page 1: Device Setup**
- Dropdown to select audio output device
- "Test Audio" button
- Save device preference

**Page 2: Schedule Manager**
- Table view of all schedules (sortable by time)
- Add New Schedule form:
  - Time picker (hourly OR specific time)
  - Type selector (Audio File / TTS)
  - File browser for audio files
  - Text input for TTS content
  - Repeat pattern (once, daily, weekly)
  - Enable/Disable toggle
- Edit/Delete buttons for each schedule
- "Play Now" button to test

**Page 3: System Monitor**
- Last played announcement (timestamp)
- Next scheduled announcement
- System logs (last 50 entries)
- Start/Stop scheduler button

- **Complexity:** Moderate
- **Dependencies:** Tasks 2.1-2.4

---

### Phase 3: Refinement & Polish (Days 8-10)

#### Task 3.1: Error Handling & Logging
- Audio device disconnected → fallback to default + log error
- File not found → skip + log error
- Schedule conflict handling
- Comprehensive logging to file
- **Complexity:** Moderate
- **Dependencies:** All Phase 2 tasks

#### Task 3.2: Auto-Start on Boot
- Create Windows batch script
- Add to Task Scheduler OR startup folder
- Graceful shutdown handling
- **Complexity:** Simple
- **Dependencies:** Task 2.5

#### Task 3.3: Testing & Bug Fixes
- Test all schedule types (hourly, custom, one-time)
- Test audio file formats (.mp3, .wav, .ogg)
- Test TTS with various texts
- Test device switching while running
- Stress test: 50+ schedules
- **Complexity:** Moderate
- **Dependencies:** All previous tasks

#### Task 3.4: Documentation
- User manual (with screenshots)
- Installation guide
- Troubleshooting guide
- Sample schedules JSON
- **Complexity:** Simple
- **Dependencies:** Task 3.3

---

### Phase 4: MVP Launch Preparation (Days 11-12)

#### Task 4.1: Package Application
- Create requirements.txt
- Package as executable using PyInstaller (optional)
- Create installer script
- **Complexity:** Simple
- **Dependencies:** Task 3.4

#### Task 4.2: Pilot Testing
- Deploy on actual PA system
- Run for 48 hours continuously
- Collect feedback from 1-2 users
- **Complexity:** Simple
- **Dependencies:** Task 4.1

---

## 3. Deployment Strategy

### Hosting & Infrastructure

#### MVP Deployment: Local PC

- **Platform:** Windows 10/11 PC (user-provided)
- **Runtime:** Python 3.10+ with virtual environment
- **Storage:** Local JSON files (config/schedules.json)
- **Audio Output:** Direct to USB/3.5mm PA system
- **Cost:** ₹0 (uses existing hardware)

**Why This Approach:**
- ✅ Zero infrastructure cost
- ✅ No internet dependency for basic operation
- ✅ Low latency (instant audio playback)
- ✅ Full control over audio routing
- ✅ Easy debugging and iteration

**Alternative Considered but Rejected for MVP:**
- ❌ **Cloud-based solution:** Adds latency, internet dependency, cost
- ❌ **Mobile app:** Unnecessary complexity for MVP
- ❌ **Raspberry Pi:** Good for future, but adds hardware dependency now

### Deployment Pipeline

#### MVP Phase: Manual Deployment

```
1. Development → Testing on dev PC
2. Package → Create distributable folder
3. Install → Copy to target PC + install dependencies
4. Configure → User selects audio device + sets schedules
5. Monitor → Check logs for 48 hours
```

#### Post-MVP: Automated Updates

```
1. GitHub repository for version control
2. Auto-update checker (optional)
3. One-click update script
```

### Pre-Launch Checklist

#### ✅ Technical Setup
- [ ] Python 3.10+ installed on target PC
- [ ] Virtual environment created
- [ ] All dependencies installed successfully
- [ ] Audio device enumeration working
- [ ] Test audio plays on correct device
- [ ] Streamlit launches without errors

#### ✅ Configuration
- [ ] schedules.json validates against schema
- [ ] At least 2 test schedules configured
- [ ] Audio files copied to audio/ folder
- [ ] Device selection persists across restarts

#### ✅ Audio System
- [ ] PA system powered on and connected
- [ ] USB/3.5mm connection verified
- [ ] Volume level tested (not too loud/soft)
- [ ] No audio interference with other PC sounds

#### ✅ Reliability
- [ ] Scheduler runs for 24+ hours without crash
- [ ] Missed schedule handling tested (PC off during scheduled time)
- [ ] Auto-start on boot working
- [ ] Logs are readable and informative

#### ✅ User Readiness
- [ ] Admin trained on using Streamlit interface
- [ ] User manual provided (with screenshots)
- [ ] Sample schedules documented
- [ ] Troubleshooting guide available

### Post-Launch Monitoring

#### Week 1: Daily Monitoring
- Check logs daily for errors
- Verify all scheduled announcements played
- Collect user feedback on interface usability
- Monitor PC resource usage (CPU, memory)

#### Week 2-4: Weekly Check-ins
- Review missed schedules (if any)
- User satisfaction survey
- Performance optimization if needed
- Bug fixes based on real usage

#### Scaling Triggers (Future)
- User requests remote access → Build mobile app
- User wants AI content → Integrate Perplexity API
- User needs 24/7 reliability → Migrate to Raspberry Pi
- Multiple locations → Build cloud sync

---

## 4. Dependencies

### Technical Dependencies

#### Python Libraries (requirements.txt)

```txt
streamlit==1.31.0          # Web UI framework
APScheduler==3.10.4        # Job scheduling
pyttsx3==2.90              # Text-to-Speech (offline)
pygame==2.5.2              # Audio playback
pyaudio==0.2.14            # Audio device enumeration
python-dotenv==1.0.0       # Environment config
pandas==2.1.4              # Data handling for UI
```

#### System Dependencies
- Windows Audio Drivers (pre-installed)
- USB Audio Device Drivers (if using USB PA)
- Microsoft Visual C++ Redistributable (for pyaudio)

#### External Services (None for MVP)
- ❌ No API keys required
- ❌ No internet connection required (except for setup)
- ❌ No database server required

#### Future Dependencies (Post-MVP)
- Perplexity API key (for dynamic content)
- Firebase/Supabase (for cloud sync)
- ngrok/Cloudflare Tunnel (for remote access)

### Team Dependencies

#### Solo Builder Skills Required
- ✅ Python development (you have this)
- ✅ Streamlit basics (easy to learn - 2 hours)
- ✅ Audio library usage (moderate learning curve)
- ✅ Windows system configuration (auto-start scripts)

#### Optional External Help
- Beta tester (1-2 users for pilot)
- UI/UX feedback (optional - Streamlit is functional by default)

### External Dependencies

#### Setup Requirements
- Windows PC (user-provided)
- PA system with audio input (user-provided)
- USB audio interface OR 3.5mm cable (user-provided)
- Sample audio files for testing (you create these)

#### Legal/Compliance
- ⚠️ Audio file licensing (if using copyrighted music/sounds)
- ⚠️ Privacy considerations (if storing user data in future)

---

## 5. Technical Considerations

### Architecture Overview

```
┌─────────────────────────────────────────────────┐
│           STREAMLIT WEB INTERFACE               │
│  (User configures schedules & audio settings)   │
└───────────────┬─────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────┐
│         CONFIG MANAGER (config_manager.py)      │
│    Reads/Writes schedules.json                  │
└───────────────┬─────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────┐
│       SCHEDULER ENGINE (scheduler.py)           │
│    APScheduler - Triggers jobs at set times     │
└───────────────┬─────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────┐
│      AUDIO MANAGER (audio_manager.py)           │
│  - Enumerates devices                           │
│  - Routes audio to selected device              │
│  - Plays files OR generates TTS                 │
└───────────────┬─────────────────────────────────┘
                │
                ▼
        ┌───────────────┐
        │  USB AUDIO    │───► PA SYSTEM ───► 🔊
        │  INTERFACE    │
        └───────────────┘
```

### Key Technology Choices & Rationale

#### 1. Streamlit for UI
- **Why:** Rapid development (hours vs days for Qt/Tkinter), web-based (accessible from any device on network), responsive design built-in
- **Trade-off:** Less customizable than React, but 95% faster to build
- **Justification:** For MVP, speed-to-market > custom UI

#### 2. APScheduler over Cron/Windows Task Scheduler
- **Why:** Pure Python (no OS dependency), dynamic job modification, in-process (no separate daemon)
- **Trade-off:** Requires Python process to be running
- **Justification:** Simpler than external schedulers, perfect for PC-based MVP

#### 3. pyttsx3 (Offline TTS) as Primary, Online TTS as Future
- **Why:** No internet required, zero cost, instant response, privacy-friendly
- **Trade-off:** Voice quality less natural than Google Cloud TTS
- **Justification:** Reliability > voice quality for time announcements

#### 4. pygame for Audio Playback over vlc/mpv
- **Why:** Lightweight, cross-platform, easy device routing, supports all common formats
- **Trade-off:** Less features than VLC, but we don't need them
- **Justification:** Minimal dependencies, battle-tested library

#### 5. JSON for Config over SQLite
- **Why:** Human-readable, easy to backup/edit manually, no database overhead
- **Trade-off:** Not ideal for 1000+ schedules, but fine for <100
- **Justification:** Simplicity > scalability for MVP (can migrate later)

### Security Considerations

#### MVP Security Posture
- ✅ **No authentication** (local-only access, admin is trusted)
- ✅ **No network exposure** (Streamlit binds to localhost only)
- ✅ **File path validation** (prevent directory traversal attacks)
- ✅ **Input sanitization** (TTS text length limits, special character filtering)

#### Future Security (Post-MVP)
- Add basic auth when exposing to network
- HTTPS for remote access
- Rate limiting for API calls (when adding dynamic content)
- Audit logs for schedule changes

#### Current Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Malicious audio file execution | Low | Whitelist file extensions (.mp3, .wav only) |
| TTS injection (offensive language) | Medium | Profanity filter on TTS input |
| Disk space exhaustion (logs) | Low | Log rotation (keep last 30 days) |
| Unauthorized schedule changes | Low | Physical access control to PC |

### Performance Considerations

#### Load Time Targets
- Streamlit app launch: <5 seconds
- Schedule load: <1 second (for 100 schedules)
- Audio playback initiation: <500ms
- Device enumeration: <2 seconds

#### Resource Usage (Expected)
- CPU: <5% idle, <15% during audio playback
- RAM: <150MB
- Disk: <50MB for application + audio files

#### Optimization Strategies
- Lazy load audio files (load only when playing)
- Cache device enumeration (refresh on demand)
- Efficient JSON parsing (use ijson for large configs)
- Audio file pre-loading for critical announcements

### Scalability Considerations

#### Current Design Limits
- Max schedules: ~500 (JSON performance degradation beyond this)
- Max audio file size: 50MB per file (memory constraints)
- Max concurrent announcements: 1 (sequential playback)

#### Future Scaling Path

| Scale Factor | Solution |
|--------------|----------|
| 1,000+ schedules | Migrate to SQLite database |
| Multiple PA zones | Multi-threaded playback |
| 50+ locations | Cloud-based control panel |
| AI-generated content | Queue-based processing |

#### Raspberry Pi Migration Considerations
- Python code 90% compatible (minor audio library changes)
- Smaller form factor, lower power consumption
- More reliable 24/7 operation
- Easier to deploy as standalone product
- Estimated migration effort: 2-3 days

### Potential Issues & Mitigations

#### 🚨 Critical Risks

**1. Audio Device Disappears Mid-Operation**
- **Scenario:** USB audio device unplugged or driver crash
- **Impact:** Announcements play on wrong device (3.5mm) or fail silently
- **Mitigation:**
  - Validate device availability before each playback
  - Fallback to default device + send admin notification
  - Log device disconnection events
  - UI shows device connection status

**2. PC Enters Sleep Mode**
- **Scenario:** Windows power settings put PC to sleep
- **Impact:** Missed announcements
- **Mitigation:**
  - Installer modifies power settings (prevent sleep when plugged in)
  - Use Windows ctypes to prevent sleep during schedule window
  - Document manual power setting configuration

**3. Schedule Conflicts**
- **Scenario:** Two announcements scheduled at same time
- **Impact:** Audio overlap or second announcement skipped
- **Mitigation:**
  - Scheduler detects conflicts at save time (warn user)
  - Queue system: play second announcement 5 seconds after first
  - UI validation: prevent same-time scheduling

**4. Audio File Corruption**
- **Scenario:** .mp3 file corrupted or wrong format
- **Impact:** Playback fails, user unaware
- **Mitigation:**
  - Validate audio files on upload (try to load first 5 seconds)
  - Graceful error handling + log
  - TTS fallback for critical announcements

**5. System Clock Drift**
- **Scenario:** PC clock becomes inaccurate over time
- **Impact:** Announcements play at wrong times
- **Mitigation:**
  - Use Windows Time Service (sync with internet time servers)
  - Document importance of accurate system time
  - Future: Add NTP sync check in monitoring page

#### ⚠️ Medium Risks

**6. Log File Growth**
- **Mitigation:** Implement log rotation (keep last 100MB)

**7. JSON Corruption**
- **Mitigation:** Backup config before every write, validate JSON schema

**8. TTS Voice Quality Issues**
- **Mitigation:** Allow user to test and choose from available voices

**9. Streamlit Port Conflict**
- **Mitigation:** Allow custom port configuration, default to 8501

**10. Multi-User Concurrent Edits**
- **Mitigation:** File locking during JSON write operations

---

## 6. Development Timeline & Milestones

### Sprint 1 (Days 1-4): Core Foundation
**Deliverable:** Working audio playback on selected device

- ✅ Environment setup
- ✅ Audio device selection working
- ✅ Can play test audio file on USB device
- ✅ Basic scheduler runs (even if just console log)

### Sprint 2 (Days 5-8): Scheduling + UI
**Deliverable:** Streamlit interface can add/edit schedules

- ✅ Schedule CRUD operations
- ✅ File browser for audio selection
- ✅ TTS text input
- ✅ Schedules persist to JSON

### Sprint 3 (Days 9-12): Integration + Polish
**Deliverable:** End-to-end working MVP

- ✅ Scheduler triggers audio playback
- ✅ Error handling robust
- ✅ Auto-start on boot
- ✅ User documentation complete

### Success Criteria for MVP Launch

- [ ] System runs for 72 hours without intervention
- [ ] Non-technical user can modify 5 schedules in <10 minutes
- [ ] Zero audio conflicts with regular PC usage
- [ ] All scheduled announcements play within 2-second accuracy

---

## 7. Post-MVP Roadmap (Future Product Evolution)

### Phase 2: Intelligence Layer (Weeks 4-6)
- Integrate Perplexity API for weather, news
- Dynamic announcement templates: "Good morning, it's {time}, temperature is {weather}"
- Conditional logic: "If raining, announce umbrella reminder"

### Phase 3: Hardware Independence (Weeks 7-9)
- Migrate to Raspberry Pi 4
- Custom PCB for audio interface (optional)
- Enclosure design for standalone product

### Phase 4: Remote Management (Weeks 10-12)
- Mobile app (Flutter) for schedule control
- Cloud sync via Firebase
- Multi-location management dashboard

### Phase 5: Market Product (Month 4+)
- White-label solution for different verticals
- Analytics dashboard (announcement effectiveness)
- Voice cloning for personalized announcements
- Integration with existing building automation systems

---

## 8. Business Model Considerations (Future)

### Target Markets

1. **Spiritual Communities** (10,000+ in India alone)
   - Price point: ₹5,000-₹15,000 one-time

2. **Residential Complexes** (300,000+ apartments in metros)
   - Price point: ₹10,000-₹25,000 + ₹500/month cloud

3. **Schools & Colleges** (250,000+ institutions)
   - Price point: ₹8,000-₹20,000

### Revenue Models

- **Freemium:** Basic features free, AI content = paid
- **One-time Purchase:** ₹5,000-₹15,000 for software
- **Subscription:** ₹500-₹1,000/month for cloud features
- **Hardware Bundle:** ₹25,000-₹50,000 (Raspberry Pi + PA system + software)

### Competitive Advantages

- 10x cheaper than commercial PA systems
- No technical expertise required
- Works with existing infrastructure
- AI-powered dynamic content (future USP)
- Easy remote management (future USP)

---

## 9. Next Steps - Implementation Order

### This Week (Focus on MVP Core)

1. ✅ Setup development environment
2. ✅ Get audio device selection working (THIS IS CRITICAL)
3. ✅ Basic Streamlit page with device dropdown
4. ✅ Test audio playback on selected device

### Next Week (Build Scheduler)

5. ✅ Implement APScheduler with hourly announcements
6. ✅ Add TTS integration
7. ✅ Build schedule CRUD in Streamlit
8. ✅ JSON persistence

### Week 3 (Polish & Deploy)

9. ✅ Error handling + logging
10. ✅ Auto-start script
11. ✅ User documentation
12. ✅ 48-hour pilot test

---

## 10. Critical Success Factors

### What Will Make This MVP Succeed

1. ✅ **Rock-solid audio device routing** (no interference with PC audio)
2. ✅ **Dead-simple UI** (non-technical admin can use it)
3. ✅ **Reliability** (runs for days without crashes)
4. ✅ **Fast iteration** (build, test, fix within days, not weeks)

### What Could Kill This MVP

1. ❌ Over-engineering (adding AI features before basic scheduling works)
2. ❌ Audio conflicts (plays on wrong device, disrupts user's work)
3. ❌ Complex UI (admin can't figure out how to add schedule)
4. ❌ Poor error handling (fails silently, user doesn't know why)

### Your Unique Advantages

- ✅ 15 years dev experience = fast debugging
- ✅ Python + prompt engineering expertise = can use AI assistants effectively
- ✅ Knowledge of n8n/Flowise = understand workflow automation deeply
- ✅ Solo builder = fast decision-making, no bureaucracy

---

## Recommended Starting Point

**Begin with Task 1.2 (Audio System Research)** - This is the highest-risk technical component. Once audio routing is confirmed to work perfectly, the rest is straightforward Python development.

### First Code to Write

1. **Audio Device Enumeration Script** (Proof of Concept)
2. **Test Audio Playback on Selected Device**
3. **Verify No Interference with System Audio**

Only after these three work flawlessly should you proceed to building the Streamlit interface and scheduler.

---

**Document Version:** 1.0  
**Last Updated:** November 13, 2025  
**Status:** Ready for Implementation
