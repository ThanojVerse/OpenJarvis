# J.A.R.V.I.S. — Personal Desktop AI Assistant

A futuristic, voice-controlled desktop AI assistant built with Python, **Ollama (`qwen2.5:3b`)**, **edge-tts**, and a glowing custom HUD — customized on top of [OpenJarvis](https://github.com/open-jarvis/OpenJarvis) by **Etteri Thanoj (`ThanojVerse`)**.

Designed for fast, everyday desktop automation with multilingual voice support including **English, Telugu, Tamil, and Tenglish**.

---

## Features

- **Multilingual Voice Support**: Switch effortlessly between:
  - **English** (`"english mode"`)
  - **Tenglish** — Telugu + English mixed in Latin script (`"tenglish"`, `"tenglish mode"`)
  - **Telugu** (`"telugu mode"`, `"తెలుగు"`)
  - **Tamil** (`"tamil mode"`, `"தமிழ்"`)
- **Local AI Brain**: Powered by **Ollama (`qwen2.5:3b`)** for offline-capable question answering and smart explanations.
- **Screen Read & Explain**: Captures your screen, runs OCR via **Tesseract**, and explains what's on screen concisely in your active language.
- **Natural Speech & Interruptible Playback**: Uses **edge-tts** + **pygame** (with OpenJarvis Kokoro support for English and `pyttsx3` fallback) so you can interrupt JARVIS mid-sentence anytime.
- **Futuristic Desktop HUD & Custom Icon**: Includes a custom HUD (`jarvis_hud_pro.py` / `jarvis_hud_pro.html`) and a custom Arc Reactor desktop icon (`jarvis_icon.ico`).
- **Air Mouse**: Gesture-based mouse control script (`air_mouse.py`).
- **Desktop & Browser Automation**:
  - Open quick websites (YouTube, Google, GitHub, Instagram, WhatsApp, ChatGPT, Amazon, Flipkart, Unstop, Spotify)
  - Auto-play the first matching YouTube video (`"play <song/video>"`)
  - Volume & media controls (up, down, mute, pause/resume, fullscreen)
  - Browser tab controls (new tab, close tab, scroll up/down, refresh)
  - Create folders on the Desktop (`"create folder <name>"`)
  - Take and save screenshots (`"screenshot"`)
- **Universal Correction**: Say `"no I meant <X>"` or `"I meant <X>"` to instantly correct the last song, website, or folder command.

---

## Tech Stack

- **Core**: Python 3
- **Local LLM**: Ollama (`qwen2.5:3b`)
- **Speech-to-Text**: `SpeechRecognition` (Google Speech API)
- **Text-to-Speech**: `edge-tts`, `pygame`, `pyttsx3`, `winsound`
- **OCR**: `pytesseract` (Tesseract-OCR)
- **Automation**: `pyautogui`, `webbrowser`, `subprocess`
- **UI**: `jarvis_hud_pro.py`, `jarvis_hud_pro.html`

---

## Key Files

| File | Description |
| --- | --- |
| `jarvis_desktop.py` | Main voice loop, command dispatcher, multilingual switching, TTS/STT, and Ollama integration |
| `jarvis_hud_pro.py` | Desktop HUD launcher for JARVIS |
| `jarvis_hud_pro.html` | Futuristic HUD interface |
| `air_mouse.py` | Air mouse gesture control script |
| `make_icon.py` | Script used to generate the custom icon |
| `jarvis_icon.ico` | Custom Windows desktop shortcut icon |

---

## Setup & Usage

1. **Install dependencies** inside your virtual environment (`.venv`):
   ```bash
   pip install speechrecognition pyttsx3 pyautogui edge-tts pygame pytesseract requests