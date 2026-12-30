<div align="center">
  <img alt="OpenJarvis" src="assets/OpenJarvis_Horizontal_Logo.png" width="420">

  <h3>J.A.R.V.I.S. Edition — Personal AI, On Personal Devices</h3>
  <p><i>Local-first OpenJarvis framework supercharged with a Windows HUD, <b>Tenglish</b> voice mode, chimes, air mouse &amp; Arc Reactor icon by <b>Etteri Thanoj (<code>ThanojVerse</code>)</b>.</i></p>

  <p>
    <a href="https://arxiv.org/abs/2605.17172"><img src="https://img.shields.io/badge/arXiv-2605.17172-b31b1b.svg?style=for-the-badge" alt="arXiv"></a>
    <a href="https://openjarvis.stanford.edu/"><img src="https://img.shields.io/badge/project-OpenJarvis-2563eb?style=for-the-badge" alt="Project"></a>
    <a href="https://open-jarvis.github.io/OpenJarvis/"><img src="https://img.shields.io/badge/docs-mkdocs-0ea5e9?style=for-the-badge" alt="Docs"></a>
    <img src="https://img.shields.io/badge/python-%3E%3D3.11-3b82f6?style=for-the-badge&logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/voice-EN%20%7C%20TE%20%7C%20TA%20%7C%20Tenglish-06b6d4?style=for-the-badge" alt="Languages">
    <img src="https://img.shields.io/badge/license-Apache%202.0-16a34a?style=for-the-badge" alt="License">
  </p>

  <p>
    <a href="https://discord.gg/CMVBmDQ5Fj"><img src="https://img.shields.io/badge/discord-join-5865F2?logo=discord&logoColor=white" alt="Discord"></a>
    <a href="https://x.com/OpenJarvisAI"><img src="https://img.shields.io/badge/X-@OpenJarvisAI-000000?logo=x&logoColor=white" alt="X / Twitter"></a>
    <a href="https://github.com/ThanojVerse/OpenJarvis"><img src="https://img.shields.io/badge/fork-ThanojVerse-111827?logo=github&logoColor=white" alt="Fork"></a>
  </p>
</div>

<br>

<div align="center">
  <img alt="OpenJarvis demo reel" src="assets/openjarvis_demo_reel.webp" width="82%">
</div>

<br>

<div align="center">

**[Documentation](https://open-jarvis.github.io/OpenJarvis/)** •
**[Project Site](https://openjarvis.stanford.edu/)** •
**[Paper](https://arxiv.org/abs/2605.17172)** •
**[Leaderboard](https://open-jarvis.github.io/OpenJarvis/leaderboard/)** •
**[Roadmap](https://open-jarvis.github.io/OpenJarvis/development/roadmap/)**

</div>

---

## Custom J.A.R.V.I.S. Desktop Layer (`ThanojVerse`)

Built directly on top of the OpenJarvis stack for daily Windows desktop control—combining **Ollama (`qwen2.5:3b`)**, interruptible speech, OCR screen reading, and a glowing HUD.

| Module | Role | Highlights |
|---|---|---|
| `jarvis_desktop.py` | Core Voice & Brain | Multilingual dispatcher (**English, Tenglish, Telugu, Tamil**), `edge-tts` + `pygame` speech, `winsound` chimes, Ollama (`qwen2.5:3b`) |
| `jarvis_hud_pro.py` & `.html` | Futuristic HUD | Desktop launcher & glowing HUD interface |
| `air_mouse.py` | Gesture Control | Air-mouse pointer & gesture automation |
| `make_icon.py` & `jarvis_icon.ico` | Brand Identity | Custom Arc Reactor Windows shortcut icon |
| `jarvis_hud.py` | HUD Variant | Lightweight HUD entry point |

### What J.A.R.V.I.S. Can Do
- **Live Language Switching**: Jump between `english mode`, `tenglish mode` (Telugu + English in Latin script), `telugu mode` (`తెలుగు`), and `tamil mode` (`தமிழ்`).
- **Screen Read & Explain**: Grabs the screen, runs **Tesseract OCR**, and explains what is visible in your active language.
- **Interruptible Voice Feedback**: Wake/stop chimes via `winsound` and speech via `edge-tts` + `pygame` (with Kokoro / `pyttsx3` fallbacks) that you can cut off mid-sentence.
- **Desktop & Browser Automation**: Open sites (YouTube, GitHub, WhatsApp, Spotify, etc.), auto-play the first matching YouTube video, adjust volume/media/tabs, create Desktop folders, take screenshots, and recover with `"no I meant <X>"`.

### Quick Launch (J.A.R.V.I.S. HUD)

```bash
ollama run qwen2.5:3b
python jarvis_hud_pro.py