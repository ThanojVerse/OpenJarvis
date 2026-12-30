import os
import re
import json
import time
import socket
import asyncio
import tempfile
import threading
import webbrowser
import urllib.parse
import subprocess
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests
import psutil
import speech_recognition as sr
import pyttsx3
import pyautogui
import edge_tts
import pygame
import winsound
import pytesseract

pyautogui.FAILSAFE = True
pygame.mixer.init()
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"

MEMORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jarvis_memory.json")
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CHROME_PROFILE = "Default"
DEFAULT_CITY = "Tirupati"

QUICK_SITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "maps": "https://maps.google.com",
    "github": "https://github.com",
    "instagram": "https://www.instagram.com",
    "whatsapp": "https://web.whatsapp.com",
    "chatgpt": "https://chatgpt.com",
    "amazon": "https://www.amazon.in",
    "flipkart": "https://www.flipkart.com",
    "unstop": "https://unstop.com",
    "spotify": "https://open.spotify.com",
}

QUICK_APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "paint": "mspaint.exe",
    "cmd": "cmd.exe",
    "command prompt": "cmd.exe",
    "powershell": "powershell.exe",
    "task manager": "taskmgr.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "settings": "start ms-settings:",
    "vs code": "code",
    "vscode": "code",
    "camera": "start microsoft.windows.camera:",
    "whatsapp": "start whatsapp:",
}

CLOSE_PROC_MAP = {
    "notepad": "notepad.exe",
    "chrome": "chrome.exe",
    "calculator": "CalculatorApp.exe",
    "calc": "CalculatorApp.exe",
    "paint": "mspaint.exe",
    "cmd": "cmd.exe",
    "camera": "WindowsCamera.exe",
    "explorer": "explorer.exe",
}

CURRENT_LANG = "en"  # "en", "te", "ta", "tenglish"
LAST_CMD = ""
LAST_CMD_TIME = 0
LAST_ACTION = ""
ACTIVE_UNTIL = 0
IS_SPEAKING = False
STOP_SPEAKING = False
CONVERSATION_HISTORY = []
REMOTE_SERVER = None
USE_OFFLINE_STT = False
WHISPER_MODEL = None

LANG_CONFIG = {
    "en": {"stt": "en-IN", "voice": "en-IN-NeerjaNeural", "reply_lang": "English"},
    "te": {"stt": "te-IN", "voice": "te-IN-MohanNeural", "reply_lang": "natural spoken Telugu"},
    "ta": {"stt": "ta-IN", "voice": "ta-IN-ValluvarNeural", "reply_lang": "natural spoken Tamil"},
    "tenglish": {
        "stt": "en-IN",
        "voice": "en-IN-NeerjaNeural",
        "reply_lang": "natural Tenglish (Telugu + English mixed in English letters)",
    },
}

tts_fallback = pyttsx3.init()
tts_fallback.setProperty("rate", 185)

# Long-sentence friendly mic settings (no short cutoffs)
RECOGNIZER = sr.Recognizer()
RECOGNIZER.energy_threshold = 200
RECOGNIZER.dynamic_energy_threshold = False
RECOGNIZER.pause_threshold = 1.5
RECOGNIZER.non_speaking_duration = 0.8


# ================= CORE HELPERS =================
def play_wake_chime():
    """Crisp dual-tone futuristic Iron Man-style activation chime."""
    def _beep():
        try:
            winsound.Beep(880, 65)   # High tech ping
            winsound.Beep(1320, 90)  # Smooth rising chime
        except Exception:
            pass
    threading.Thread(target=_beep, daemon=True).start()


def play_stop_chime():
    """Subtle low-tone confirmation chime when interrupted."""
    def _beep():
        try:
            winsound.Beep(520, 70)
            winsound.Beep(340, 80)
        except Exception:
            pass
    threading.Thread(target=_beep, daemon=True).start()


def get_desktop_path() -> str:
    onedrive_desktop = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop")
    if os.path.exists(onedrive_desktop):
        return onedrive_desktop
    return os.path.join(os.path.expanduser("~"), "Desktop")


def load_memory() -> list:
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []


def save_memory(items: list):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)


def get_clipboard_text() -> str:
    try:
        return subprocess.check_output(
            ["powershell", "-command", "Get-Clipboard"],
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        ).strip()
    except Exception:
        return ""


def set_clipboard_text(text: str):
    try:
        p = subprocess.Popen(
            ["clip"],
            stdin=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        p.communicate(input=text.encode("utf-16le"))
    except Exception:
        pass


def start_timer(seconds: int, label: str):
    def _worker():
        time.sleep(seconds)
        speak(f"Thanoj, your {label} timer is up!")
    threading.Thread(target=_worker, daemon=True).start()


def get_weather(city: str = DEFAULT_CITY) -> str:
    try:
        url = f"https://wttr.in/{urllib.parse.quote(city)}?format=%C,+%t,+humidity+%h"
        r = requests.get(url, timeout=6)
        if r.status_code == 200 and r.text.strip():
            return f"Weather in {city}: {r.text.strip()}."
    except Exception:
        pass
    return f"Sorry Thanoj, could not fetch weather for {city} right now."


def get_tech_news() -> str:
    try:
        url = "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en-IN&gl=IN&ceid=IN:en"
        r = requests.get(url, timeout=6)
        root = ET.fromstring(r.content)
        titles = [item.find("title").text for item in root.findall("./channel/item")[:3]]
        return "Here are the top tech headlines: " + "; ".join(titles)
    except Exception:
        return "Sorry Thanoj, could not fetch tech news right now."


def enable_windows_autostart():
    startup_dir = os.path.join(
        os.environ.get("APPDATA", ""),
        r"Microsoft\Windows\Start Menu\Programs\Startup",
    )
    bat_path = os.path.join(startup_dir, "Start_JARVIS.bat")
    proj_dir = os.path.dirname(os.path.abspath(__file__))
    py_exe = os.path.join(proj_dir, ".venv", "Scripts", "python.exe")
    hud_py = os.path.join(proj_dir, "jarvis_hud_pro.py")
    with open(bat_path, "w", encoding="utf-8") as f:
        f.write(f'@echo off\ncd /d "{proj_dir}"\nstart "" "{py_exe}" "{hud_py}"\n')
    return bat_path


def start_system_tray():
    def _tray_worker():
        import pystray
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (64, 64), (10, 20, 40))
        d = ImageDraw.Draw(img)
        d.ellipse((12, 12, 52, 52), outline=(0, 255, 255), width=4)
        menu = pystray.Menu(
            pystray.MenuItem("Quit JARVIS", lambda icon, item: (icon.stop(), os._exit(0))),
        )
        icon = pystray.Icon("JARVIS", img, "JARVIS AI Agent", menu)
        icon.run()
    threading.Thread(target=_tray_worker, daemon=True).start()


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def click_text_on_screen(target_text: str) -> bool:
    try:
        img = pyautogui.screenshot()
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        target_l = target_text.lower().strip()
        for i, word in enumerate(data["text"]):
            if target_l in word.lower() and int(data["conf"][i]) > 40:
                x = data["left"][i] + data["width"][i] // 2
                y = data["top"][i] + data["height"][i] // 2
                pyautogui.click(x, y)
                return True
    except Exception as e:
        print(f"Click text error: {e}")
    return False


def open_latest_screenshot() -> bool:
    desktop_path = get_desktop_path()
    shots = [
        os.path.join(desktop_path, f)
        for f in os.listdir(desktop_path)
        if f.startswith("jarvis_shot_") and f.endswith(".png")
    ]
    if not shots:
        return False
    latest = max(shots, key=os.path.getmtime)
    os.startfile(latest)
    return True


def find_and_open_file(query: str) -> bool:
    home = os.path.expanduser("~")
    search_dirs = [
        get_desktop_path(),
        os.path.join(home, "Desktop"),
        os.path.join(home, "Documents"),
        os.path.join(home, "Downloads"),
    ]
    q = query.lower().strip()
    for d in search_dirs:
        if not os.path.exists(d):
            continue
        for root, _, files in os.walk(d):
            for f in files:
                if q in f.lower():
                    os.startfile(os.path.join(root, f))
                    return True
    return False


def take_photo() -> str:
    try:
        import cv2
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            return ""
        for _ in range(10):
            cap.read()
        ret, frame = cap.read()
        cap.release()
        if ret:
            desktop_path = get_desktop_path()
            file_path = os.path.join(desktop_path, f"jarvis_photo_{int(time.time())}.jpg")
            cv2.imwrite(file_path, frame)
            return file_path
    except Exception as e:
        print(f"Camera error: {e}")
    return ""


# ================= PHONE-TO-LAPTOP LOCAL REMOTE =================
class _RemoteHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        cmd = params.get("cmd", [""])[0].strip()
        if cmd:
            threading.Thread(target=execute_command, args=(cmd.lower(),), daemon=True).start()
        html = (
            "<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>JARVIS Remote</title><style>body{background:#0b1020;color:#0ff;font-family:sans-serif;text-align:center;padding:20px}"
            "button,input{padding:12px;margin:6px;border-radius:8px;border:1px solid #0ff;background:#111a33;color:#fff;font-size:16px}"
            "</style></head><body><h2>JARVIS Phone Remote</h2>"
            "<form><input name='cmd' placeholder='Type command...'><button type='submit'>Send</button></form><br>"
            "<a href='/?cmd=pause'><button>Play/Pause</button></a>"
            "<a href='/?cmd=volume up'><button>Vol +</button></a>"
            "<a href='/?cmd=volume down'><button>Vol -</button></a>"
            "<a href='/?cmd=screenshot'><button>Screenshot</button></a>"
            "<a href='/?cmd=start study mode'><button>Study Mode</button></a>"
            "<a href='/?cmd=lock screen'><button>Lock PC</button></a>"
            "</body></html>"
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def log_message(self, format, *args):
        return


def start_phone_remote(port: int = 5050) -> str:
    global REMOTE_SERVER
    if REMOTE_SERVER is None:
        REMOTE_SERVER = HTTPServer(("0.0.0.0", port), _RemoteHandler)
        threading.Thread(target=REMOTE_SERVER.serve_forever, daemon=True).start()
    return f"http://{get_local_ip()}:{port}"


# ================= SPEECH & LLM =================
def stop_speaking():
    global STOP_SPEAKING, IS_SPEAKING
    STOP_SPEAKING = True
    try:
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
    except Exception:
        pass
    IS_SPEAKING = False


def open_in_chrome(url: str):
    if os.path.exists(CHROME_PATH):
        subprocess.Popen([CHROME_PATH, f"--profile-directory={CHROME_PROFILE}", url])
    else:
        webbrowser.open(url)


def get_first_youtube_video_url(query: str) -> str:
    search_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
    try:
        r = requests.get(search_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
        match = re.search(r'"videoId":"([a-zA-Z0-9_-]{11})"', r.text)
        if match:
            return f"https://www.youtube.com/watch?v={match.group(1)}"
    except Exception:
        pass
    return search_url


async def _edge_speak(text: str, voice: str, out_path: str):
    communicate = edge_tts.Communicate(text, voice, rate="+10%")
    await communicate.save(out_path)


def speak(text: str):
    global IS_SPEAKING, STOP_SPEAKING
    print(f"\nJARVIS ({CURRENT_LANG.upper()}): {text}")
    STOP_SPEAKING = False

    try:
        voice = LANG_CONFIG[CURRENT_LANG]["voice"]
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            mp3_path = f.name
        asyncio.run(_edge_speak(text, voice, mp3_path))
        if STOP_SPEAKING:
            if os.path.exists(mp3_path):
                os.remove(mp3_path)
            return
        IS_SPEAKING = True
        pygame.mixer.music.load(mp3_path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy() and not STOP_SPEAKING:
            time.sleep(0.03)
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
        IS_SPEAKING = False
        if os.path.exists(mp3_path):
            os.remove(mp3_path)
        return
    except Exception as e:
        IS_SPEAKING = False
        print(f"TTS Error: {e}")

    if not STOP_SPEAKING:
        tts_fallback.say(text)
        tts_fallback.runAndWait()


def ask_ollama(prompt: str, max_tokens: int = 120, use_history: bool = False) -> str:
    global CONVERSATION_HISTORY
    full_prompt = prompt
    if use_history and CONVERSATION_HISTORY:
        hist_text = "\n".join(CONVERSATION_HISTORY[-6:])
        full_prompt = f"Recent conversation:\n{hist_text}\n\nUser: {prompt}"
    try:
        r = requests.post(
            OLLAMA_URL,
            json={
                "model": "qwen2.5:3b",
                "system": (
                    "You are JARVIS, an advanced local AI assistant for Thanoj. "
                    "Speak warmly, naturally, and concisely like a smart friend. "
                    "When asked to reply in Tenglish, use casual natural Telugu words mixed with English in English letters (like 'bro', 'cheppu', 'set ayyindi'). "
                    "Avoid robotic jargon."
                ),
                "prompt": full_prompt,
                "stream": False,
                "keep_alive": "10m",
                "options": {"num_predict": max_tokens},
            },
            timeout=18,
        )
        if r.status_code == 200:
            reply = r.json().get("response", "I could not get an answer right now.")
            if use_history:
                CONVERSATION_HISTORY.append(f"User: {prompt}")
                CONVERSATION_HISTORY.append(f"JARVIS: {reply}")
                if len(CONVERSATION_HISTORY) > 12:
                    CONVERSATION_HISTORY = CONVERSATION_HISTORY[-12:]
            return reply
    except Exception:
        pass
    return "Sorry Thanoj, Ollama server is not responding right now."


def listen_command() -> str:
    global WHISPER_MODEL
    text = ""
    try:
        with sr.Microphone() as source:
            print("\nListening...")
            audio_data = RECOGNIZER.listen(source, timeout=8, phrase_time_limit=20)
        if USE_OFFLINE_STT:
            from faster_whisper import WhisperModel
            if WHISPER_MODEL is None:
                WHISPER_MODEL = WhisperModel("tiny", device="cpu", compute_type="int8")
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
                f.write(audio_data.get_wav_data())
                wav_path = f.name
            segments, _ = WHISPER_MODEL.transcribe(wav_path, language=None)
            text = " ".join(s.text for s in segments).strip().lower()
            if os.path.exists(wav_path):
                os.remove(wav_path)
            print(f"YOU (Offline): {text}")
        else:
            stt_code = LANG_CONFIG[CURRENT_LANG]["stt"]
            text = RECOGNIZER.recognize_google(audio_data, language=stt_code).lower()
            print(f"YOU: {text}")
    except sr.WaitTimeoutError:
        pass
    except sr.UnknownValueError:
        pass
    except Exception as e:
        print(f"Mic/STT Error: {e}")
    return text


# ================= AGENT TOOL EXECUTOR =================
def run_tool(tool: str, value: str = ""):
    global LAST_ACTION
    v = str(value).strip()
    vl = v.lower()

    if tool == "play_youtube" and v:
        LAST_ACTION = "play"
        open_in_chrome(get_first_youtube_video_url(v))
        speak(f"Playing {v}.")
    elif tool == "open_app" and v:
        LAST_ACTION = "open"
        if vl in QUICK_APPS:
            subprocess.Popen(QUICK_APPS[vl], shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
            speak(f"Opening {v}.")
        elif vl in ["chrome", "browser"]:
            if os.path.exists(CHROME_PATH):
                subprocess.Popen([CHROME_PATH, f"--profile-directory={CHROME_PROFILE}"])
            else:
                subprocess.Popen("start chrome", shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
            speak("Opening Chrome.")
        elif vl in QUICK_SITES:
            open_in_chrome(QUICK_SITES[vl])
            speak(f"Opening {v}.")
        else:
            open_in_chrome(f"https://www.google.com/search?q={urllib.parse.quote(v)}")
            speak(f"Searching {v}.")
    elif tool == "close_app" and v:
        proc = CLOSE_PROC_MAP.get(vl)
        if proc:
            subprocess.Popen(f"taskkill /f /im {proc}", shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
            speak(f"Closed {v}.")
    elif tool == "take_photo":
        speak("Taking your photo in 3 seconds.")
        time.sleep(2.5)
        path = take_photo()
        if path:
            speak("Photo saved on your Desktop.")
        else:
            subprocess.Popen("start microsoft.windows.camera:", shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
            speak("Opening Camera app.")
    elif tool == "screenshot":
        desktop_path = get_desktop_path()
        pyautogui.screenshot(os.path.join(desktop_path, f"jarvis_shot_{int(time.time())}.png"))
        speak("Screenshot saved on your Desktop.")
    elif tool == "read_screen":
        LAST_ACTION = "ask"
        speak("Scanning your screen.")
        img = pyautogui.screenshot().convert("L")
        text = pytesseract.image_to_string(img).strip()
        if not text:
            speak("No readable text found on your screen.")
            return
        reply_lang = LANG_CONFIG[CURRENT_LANG]["reply_lang"]
        ans = ask_ollama(f"Explain the main point clearly in 2 to 3 short sentences in {reply_lang}:\n\n{text[:1200]}")
        speak(ans)
    elif tool == "volume":
        if "up" in vl:
            for _ in range(5):
                pyautogui.press("volumeup")
            speak("Volume up.")
        elif "down" in vl:
            for _ in range(5):
                pyautogui.press("volumedown")
            speak("Volume down.")
        else:
            pyautogui.press("volumemute")
            speak("Muted.")
    elif tool == "type_text" and v:
        time.sleep(0.3)
        pyautogui.write(v, interval=0.03)
    elif tool == "create_folder" and v:
        LAST_ACTION = "folder"
        desktop_path = get_desktop_path()
        os.makedirs(os.path.join(desktop_path, v), exist_ok=True)
        speak(f"Created folder {v} on your Desktop.")
    elif tool == "memory_save" and v:
        items = load_memory()
        items.append({"note": v, "time": time.strftime("%Y-%m-%d %H:%M")})
        save_memory(items)
        speak(f"Got it, I'll remember {v}.")
    elif tool == "memory_read":
        items = load_memory()
        if not items:
            speak("No saved notes yet.")
        else:
            speak("Latest notes: " + "; ".join([i["note"] for i in items[-3:]]))
    elif tool == "chat" and v:
        LAST_ACTION = "ask"
        reply_lang = LANG_CONFIG[CURRENT_LANG]["reply_lang"]
        ans = ask_ollama(
            f"Explain clearly and simply in 2 to 4 short sentences in {reply_lang}: {v}",
            use_history=True,
        )
        speak(ans)


def plan_and_execute_agent(cmd: str):
    prompt = (
        "You are an autonomous PC agent. Convert the user's request into a JSON array of steps ONLY.\n"
        "Each step: {\"tool\": \"...\", \"value\": \"...\"}.\n"
        "Tools: play_youtube, open_app, close_app, take_photo, screenshot, read_screen, "
        "volume (up/down/mute), type_text, create_folder, memory_save, memory_read, chat.\n"
        "Examples:\n"
        "\"open notepad and type hello\" -> [{\"tool\":\"open_app\",\"value\":\"notepad\"},{\"tool\":\"type_text\",\"value\":\"hello\"}]\n"
        "\"take my photo and close camera\" -> [{\"tool\":\"take_photo\",\"value\":\"\"},{\"tool\":\"close_app\",\"value\":\"camera\"}]\n"
        "\"sound penchu\" -> [{\"tool\":\"volume\",\"value\":\"up\"}]\n"
        "\"what is recursion\" -> [{\"tool\":\"chat\",\"value\":\"what is recursion\"}]\n"
        f"User request: \"{cmd}\"\nJSON array:"
    )
    raw = ask_ollama(prompt, max_tokens=160).strip()
    try:
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if match:
            steps = json.loads(match.group(0))
            if isinstance(steps, list) and steps:
                for step in steps[:5]:
                    run_tool(step.get("tool", "chat"), step.get("value", ""))
                    time.sleep(0.3)
                return
    except Exception:
        pass
    run_tool("chat", cmd)


# ================= MAIN COMMAND DISPATCHER =================
def execute_command(cmd: str) -> bool:
    global CURRENT_LANG, LAST_CMD, LAST_CMD_TIME, LAST_ACTION, USE_OFFLINE_STT, ACTIVE_UNTIL
    if not cmd:
        return True

    now = time.time()
    if cmd == LAST_CMD and (now - LAST_CMD_TIME) < 2.5:
        return True
    LAST_CMD = cmd
    LAST_CMD_TIME = now

    # Instant Interrupt / Stop Talking
    if any(w in cmd for w in ["stop talking", "shut up", "be quiet", "wait jarvis", "jarvis stop"]):
        stop_speaking()
        play_stop_chime()
        print("JARVIS: Interrupted by user.")
        return True

    # Strict Wake-Word Lock + 10-second Follow-up Window
    wake_words = ["jarvis", "hey jarvis", "ok jarvis", "okay jarvis"]
    has_wake = any(w in cmd for w in wake_words)

    if not has_wake and now > ACTIVE_UNTIL:
        print(f"Ignored (talking to others): {cmd}")
        return True

    if has_wake:
        play_wake_chime()

    for w in wake_words:
        cmd = cmd.replace(w, "").strip()

    ACTIVE_UNTIL = now + 10.0

    if not cmd:
        speak("Yes Thanoj?")
        return True

    # Instant Clean Exit
    exit_words = [
        "stop jarvis", "exit jarvis", "quit jarvis", "close jarvis",
        "exit", "quit", "bye", "good bye", "goodbye", "shut down jarvis", "shutdown jarvis"
    ]
    if any(cmd == w or w in cmd for w in exit_words):
        print("JARVIS: Shutting down...")
        stop_speaking()
        try:
            import air_mouse
            air_mouse.stop_air_mouse()
        except Exception:
            pass
        return False

    # Direct Create Folder on Desktop (Zero Lag, OneDrive Desktop supported)
    folder_match = re.search(
        r"(?:create|make)\s+(?:a\s+)?folder\s+(?:named\s+|called\s+)?([a-zA-Z0-9_\-\s]+?)(?:\s+on\s+(?:my\s+)?desktop)?$",
        cmd,
    )
    if folder_match:
        folder_name = folder_match.group(1).strip()
        if folder_name:
            target_dir = os.path.join(get_desktop_path(), folder_name)
            os.makedirs(target_dir, exist_ok=True)
            speak(f"Created folder {folder_name} on your Desktop.")
            return True

    # Fast Media Controls (Zero Lag, No Ollama — YouTube, Spotify & Windows)
    if any(p in cmd for p in [
        "stop the song", "stop song", "pause the song", "pause song",
        "stop music", "pause music", "stop video", "pause video",
        "pause", "play song", "resume song", "resume music", "resume", "play video"
    ]):
        pyautogui.press("playpause")
        speak("Done.")
        return True
    if any(p in cmd for p in ["next song", "skip song", "next track"]):
        pyautogui.press("nexttrack")
        speak("Skipped to next.")
        return True
    if any(p in cmd for p in ["previous song", "prev song", "last song"]):
        pyautogui.press("prevtrack")
        speak("Playing previous.")
        return True

    # Fast Keyboard / Window Shortcuts (Zero Lag, No Ollama)
    if "full screen" in cmd or "fullscreen" in cmd:
        pyautogui.press("f")
        return True
    if "close" in cmd and "tab" in cmd:
        pyautogui.hotkey("ctrl", "w")
        speak("Closed the tab.")
        return True
    if "new tab" in cmd:
        pyautogui.hotkey("ctrl", "t")
        speak("Opened a new tab.")
        return True
    if "scroll down" in cmd:
        pyautogui.scroll(-600)
        speak("Scrolled down.")
        return True
    if "scroll up" in cmd:
        pyautogui.scroll(600)
        speak("Scrolled up.")
        return True
    if "refresh" in cmd:
        pyautogui.press("f5")
        speak("Refreshed.")
        return True
    if "minimize window" in cmd:
        pyautogui.hotkey("win", "down")
        return True
    if "maximize window" in cmd:
        pyautogui.hotkey("win", "up")
        return True
    if "show desktop" in cmd:
        pyautogui.hotkey("win", "d")
        return True
    if "switch window" in cmd:
        pyautogui.hotkey("alt", "tab")
        return True
    if "lock screen" in cmd or "lock laptop" in cmd:
        speak("Locking your laptop.")
        subprocess.Popen("rundll32.exe user32.dll,LockWorkStation", shell=True)
        return True

    # Strict Volume Controls (No accidental mute)
    if "volume up" in cmd or "increase volume" in cmd or "sound penchu" in cmd:
        for _ in range(5):
            pyautogui.press("volumeup")
        speak("Volume up.")
        return True
    if "volume down" in cmd or "decrease volume" in cmd or "sound tagginchu" in cmd:
        for _ in range(5):
            pyautogui.press("volumedown")
        speak("Volume down.")
        return True
    if cmd in ["mute", "mute volume", "unmute", "mute laptop"]:
        pyautogui.press("volumemute")
        speak("Toggled mute.")
        return True

    # Air Mouse / Hand Gesture Controls
    if any(p in cmd for p in ["start air mouse", "air mouse on", "hand control", "gesture control"]):
        try:
            import air_mouse
            air_mouse.start_air_mouse()
            speak("Air mouse activated. Move your index finger, pinch to click.")
        except Exception as e:
            print(f"Air mouse error: {e}")
            speak("Could not start air mouse.")
        return True
    if any(p in cmd for p in ["stop air mouse", "air mouse off", "close air mouse"]):
        try:
            import air_mouse
            air_mouse.stop_air_mouse()
            speak("Air mouse stopped.")
        except Exception:
            pass
        return True

    # Phone-to-Laptop Remote Control
    if any(p in cmd for p in ["start phone control", "phone remote", "remote control on"]):
        url = start_phone_remote()
        print(f"JARVIS Phone Remote URL: {url}")
        speak(f"Phone remote started. Open {url} on your phone browser.")
        return True

    # Self-Healing Coding Mode
    if any(p in cmd for p in ["fix this error", "fix error", "ee error fix cheyi", "debug screen"]):
        speak("Scanning the error on your screen.")
        img = pyautogui.screenshot().convert("L")
        err_text = pytesseract.image_to_string(img).strip()
        if not err_text:
            speak("I could not read any error text on your screen.")
            return True
        solution = ask_ollama(
            f"Identify the error in this text and provide the exact fix and corrected code snippet:\n\n{err_text[:1500]}",
            max_tokens=220,
        )
        set_clipboard_text(solution)
        speak("I found a fix and copied the solution to your clipboard. Press Control V to paste it.")
        return True

    # Smart Screen Vision (Click Text by Voice)
    if cmd.startswith("click "):
        target = cmd.replace("click ", "", 1).strip()
        if target:
            ok = click_text_on_screen(target)
            speak(f"Clicked {target}." if ok else f"Could not find {target} on the screen.")
            return True

    # Focus / Study Mode
    if any(p in cmd for p in ["start study mode", "study mode on", "focus mode"]):
        speak("Activating study mode. Starting 25 minute timer and opening your workspace.")
        start_timer(25 * 60, "25 minute study")
        open_in_chrome(get_first_youtube_video_url("lofi study beats no lyrics"))
        subprocess.Popen("notepad.exe", shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
        return True

    # Weather (Free wttr.in)
    if "weather" in cmd:
        city = DEFAULT_CITY
        m = re.search(r"weather\s+(?:in|at|for)\s+([a-zA-Z\s]+)", cmd)
        if m:
            city = m.group(1).strip()
        speak(get_weather(city))
        return True

    # Offline / Online STT Switch (faster-whisper)
    if "offline mode" in cmd or "offline voice" in cmd:
        USE_OFFLINE_STT = True
        speak("Switched to offline voice recognition using faster whisper.")
        return True
    if "online mode" in cmd or "online voice" in cmd:
        USE_OFFLINE_STT = False
        speak("Switched back to online voice recognition.")
        return True

    # Tech News (Free RSS)
    if "tech news" in cmd or "news enti" in cmd or "today's news" in cmd:
        speak(get_tech_news())
        return True

    # Windows Auto-Start & System Tray
    if "enable auto start" in cmd or "auto start on" in cmd:
        enable_windows_autostart()
        speak("Auto start enabled. JARVIS will launch automatically when your laptop boots.")
        return True
    if "start tray" in cmd or "system tray" in cmd:
        start_system_tray()
        speak("System tray icon added.")
        return True

    # File & Latest Screenshot Finder (OneDrive Desktop supported)
    if "latest screenshot" in cmd or "open screenshot" in cmd:
        ok = open_latest_screenshot()
        speak("Opened your latest screenshot." if ok else "No screenshots found on your Desktop.")
        return True
    if cmd.startswith(("find file ", "open file ")):
        fname = cmd.replace("find file ", "", 1).replace("open file ", "", 1).strip()
        if fname:
            ok = find_and_open_file(fname)
            speak(f"Opened {fname}." if ok else f"Could not find any file matching {fname}.")
            return True

    # WhatsApp Quick Draft Helper
    if cmd.startswith("draft whatsapp "):
        msg = cmd.replace("draft whatsapp ", "", 1).strip()
        if msg:
            set_clipboard_text(msg)
            subprocess.Popen("start whatsapp:", shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
            speak("Message copied to clipboard and WhatsApp opened. Just paste and send.")
            return True

    # Daily Routine Briefings
    if any(p in cmd for p in ["good morning", "morning briefing", "daily briefing", "briefing"]):
        batt = psutil.sensors_battery()
        batt_str = f"{batt.percent} percent" if batt else "unavailable"
        weather_str = get_weather(DEFAULT_CITY)
        news_str = get_tech_news()
        if CURRENT_LANG == "tenglish":
            msg = (
                f"Good morning Thanoj! Time {time.strftime('%I:%M %p')}. "
                f"Battery {batt_str} undi. {weather_str} {news_str}"
            )
        else:
            msg = (
                f"Good morning Thanoj. It is {time.strftime('%I:%M %p')}. "
                f"Battery is at {batt_str}. {weather_str} {news_str}"
            )
        speak(msg)
        return True

    if any(p in cmd for p in ["good night", "night mode"]):
        if CURRENT_LANG == "tenglish":
            speak("Good night Thanoj! Rest theesko, repu malli kaluddam.")
        else:
            speak("Good night Thanoj. Have a great rest. Shutting down.")
        stop_speaking()
        return False

    # Language Switching
    if "tenglish" in cmd or "telugu english" in cmd or "telugu plus english" in cmd:
        CURRENT_LANG = "tenglish"
        speak("Sure Thanoj, ippudu nunchi manam Telugu plus English lo matladukundam.")
        return True
    if "telugu mode" in cmd or "తెలుగు" in cmd or "speak telugu" in cmd:
        CURRENT_LANG = "te"
        speak("సరే తనోజ్, ఇకపై తెలుగులో మాట్లాడతాను.")
        return True
    if "tamil mode" in cmd or "தமிழ்" in cmd or "speak tamil" in cmd:
        CURRENT_LANG = "ta"
        speak("சரி தனோஜ், இனிமேல் தமிழில் பேசுகிறேன்.")
        return True
    if "english mode" in cmd or "speak english" in cmd:
        CURRENT_LANG = "en"
        speak("Sure Thanoj, switching back to English.")
        return True

    # Universal Correction
    for trig in ["no i meant ", "i meant ", "not that ", "wrong, ", "wrong ", "no, "]:
        if cmd.startswith(trig) or f" {trig}" in cmd:
            fixed = cmd.split(trig, 1)[1].strip()
            if fixed:
                if LAST_ACTION == "play":
                    run_tool("play_youtube", fixed)
                elif LAST_ACTION == "open":
                    run_tool("open_app", fixed)
                elif LAST_ACTION == "folder":
                    run_tool("create_folder", fixed)
                else:
                    plan_and_execute_agent(fixed)
                return True

    # Ultra-Fast Direct System Checks
    if any(p in cmd for p in ["what time", "current time", "time now"]):
        speak(f"It is {time.strftime('%I:%M %p')}.")
        return True
    if any(p in cmd for p in ["today's date", "what date", "date today"]):
        speak(f"Today is {time.strftime('%A, %B %d, %Y')}.")
        return True
    if "battery" in cmd:
        batt = psutil.sensors_battery()
        speak(f"Battery is at {batt.percent} percent." if batt else "Battery status unavailable.")
        return True
    if "cpu" in cmd or "ram" in cmd or "system status" in cmd:
        speak(f"CPU {int(psutil.cpu_percent(interval=0.2))} percent, RAM {int(psutil.virtual_memory().percent)} percent.")
        return True
    if "read clipboard" in cmd or "what did i copy" in cmd:
        clip = get_clipboard_text()
        speak(clip[:250] if clip else "Your clipboard is empty.")
        return True
    if "clear notes" in cmd or "forget everything" in cmd:
        save_memory([])
        speak("All saved notes cleared.")
        return True

    timer_match = re.search(r"timer\s+(?:for\s+)?(\d+)\s*(second|seconds|minute|minutes|hour|hours)", cmd)
    if timer_match:
        qty, unit = int(timer_match.group(1)), timer_match.group(2)
        secs = qty * 3600 if "hour" in unit else (qty * 60 if "minute" in unit else qty)
        start_timer(secs, f"{qty} {unit}")
        speak(f"Timer set for {qty} {unit}.")
        return True

    # Route everything else through the 2027 Multi-Step Agent Brain!
    plan_and_execute_agent(cmd)
    return True