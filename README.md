# 🍽️ Restaurant Audio AI System

**AI-Powered Audio Content Generation for Restaurants**

An intelligent system that converts restaurant menus and announcements into high-quality audio using **Google's Gemini API** and **Google Cloud Text-to-Speech**.

---

## 🎯 Task Overview
### Objectives Achieved

✅ **Google AI Ecosystem Integration** - Gemini API and Google Cloud services  
✅ **Advanced Prompt Engineering** - PromptPerfect and Claude Prompt Builder techniques  
✅ **Autonomous Workflow** - Self-triggering audio regeneration on data updates  
✅ **Production-Ready Code** - Scalable, modular architecture  
✅ **Complete Documentation** - Setup guides and technical documentation

---

## ✨ Key Features

- 🤖 **Gemini API Integration** - AI-powered text processing for speech optimization
- 🎵 **Google Cloud TTS** - Professional, clear, and consistent audio generation
- 🔄 **Autonomous Workflow** - Auto-regenerates audio when menu/announcements update
- 🎯 **Prompt Engineering** - PromptPerfect & Claude Prompt Builder methodologies
- 📊 **Batch Processing** - Efficient processing of entire menus and announcements
- 🛠️ **Robust Architecture** - Modular design with comprehensive error handling

---

## 📋 Requirements

**System:** Python 3.10+, macOS/Linux/Windows, Internet connection

**APIs Required:**
1. **Gemini API** - Google AI Studio (https://makersuite.google.com/)
2. **Google Cloud TTS** - Text-to-Speech API (https://console.cloud.google.com/)

**Optional:** Firebase Studio, Gemini CLI

---

## 🚀 Quick Start

```bash
# Setup
bash setup.sh
source venv/bin/activate

# Configure API keys in .env
cp .env.template .env
nano .env  # Add GEMINI_API_KEY and GOOGLE_APPLICATION_CREDENTIALS

# Process menu and announcements
python main.py process --all

# Start autonomous monitoring
python main.py monitor
```

---

## 📖 Usage

```bash
# Process menu and announcements
python main.py process --all
python main.py process --menu
python main.py process --announcements

# Autonomous monitoring (auto-regenerates on file changes)
python main.py monitor

# Test system
python main.py test --all
python main.py test --gemini
python main.py test --audio

# System information
python main.py info
```

---

## 🏗️ Architecture

**Pipeline Flow:**
```
JSON Data → Data Loader → Gemini Processor → Audio Generator → MP3 Files
```

**Components:**
- `gemini_processor.py` - Gemini API integration & prompt engineering
- `audio_generator.py` - Google Cloud TTS integration
- `data_loader.py` - JSON validation & loading
- `workflow_manager.py` - Pipeline orchestration
- `file_monitor.py` - Autonomous file monitoring
- `config/prompts.py` - Prompt engineering templates

---

## 🎓 Prompt Engineering

**Techniques Applied:**
- System instructions engineering for AI behavior
- Context-aware prompting with menu/announcement details
- Speech optimization for natural pacing and clarity
- Tone consistency for restaurant-friendly language
- PromptPerfect & Claude Prompt Builder methodologies

**Implementation:** See `config/prompts.py` and `FINAL_DOCUMENTATION.md`

---

## ✅ Task Completion

**Assessment Criteria Met:**

✅ Google AI Ecosystem Integration (Gemini API + Google Cloud)  
✅ Prompt Engineering (PromptPerfect & Claude Prompt Builder techniques)  
✅ Autonomous Workflow (Self-triggering audio regeneration)  
✅ Working Solution (Delivered within 72-hour timeframe)  
✅ Complete Documentation (Setup, architecture, troubleshooting)

---

**Resources:**
- [Google AI Studio](https://ai.google.dev/)
- [Gemini API Guide](https://ai.google.dev/docs)
- [Google Cloud TTS](https://cloud.google.com/text-to-speech/docs)

---

**Candidate: Muhammad Aneeq | Task Duration: 72 Hours | December 2025**
