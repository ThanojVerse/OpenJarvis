import os
import random
import time
import threading
import ctypes
import psutil
import webview
import jarvis_desktop as jd


def force_window_on_top(title="J.A.R.V.I.S. THANOJ EDITION"):
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.FindWindowW(None, title) or user32.FindWindowW(None, "J.A.R.V.I.S.")
        if hwnd and not user32.IsIconic(hwnd):
            user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010)
    except Exception:
        pass


class JarvisAPI:
    def __init__(self):
        self.muted = False
        self.running = True
        self._window = None
        self._lock = threading.Lock()
        self._events = []

    def _push_event(self, payload: dict):
        with self._lock:
            self._events.append(payload)

    def poll_updates(self):
        with self._lock:
            if not self._events:
                return []
            batch = self._events[:]
            self._events.clear()
            return batch

    def set_lang(self, lang: str):
        jd.CURRENT_LANG = lang
        names = {"en": "English", "te": "Telugu", "ta": "Tamil"}
        self.log("JARVIS", f"Switched to {names.get(lang, lang)} mode.")

    def set_mute(self, muted: bool):
        self.muted = muted
        self.log("JARVIS", "Microphone muted." if muted else "Microphone active.")

    def run_command(self, cmd: str):
        threading.Thread(target=self._exec, args=(cmd,), daemon=True).start()

    def _exec(self, cmd: str):
        self.set_status("THINKING")
        try:
            keep = jd.execute_command(cmd)
        except Exception as e:
            self.log("JARVIS", f"Error: {e}")
            keep = True
        if not keep:
            self.shutdown()
        else:
            self.set_status("LISTENING")

    def shutdown(self):
        self.running = False
        if self._window:
            try:
                self._window.destroy()
            except Exception:
                pass
        os._exit(0)

    def log(self, who: str, text: str):
        self._push_event({"type": "log", "who": str(who), "text": str(text)})

    def set_status(self, state: str):
        self._push_event({"type": "status", "state": str(state)})

    def stats_loop(self):
        while self.running:
            try:
                cpu = int(psutil.cpu_percent(interval=None))
                ram = int(psutil.virtual_memory().percent)
                self._push_event({"type": "stats", "cpu": cpu, "ram": ram})
                force_window_on_top()
            except Exception:
                pass
            time.sleep(2.0)

    def voice_loop(self):
        time.sleep(1.0)
        if not self.running:
            return
        self.set_status("SPEAKING")

        greetings = [
            "Hey Thanoj, how are you? Ready when you are.",
            "Hey Thanoj, all systems online. How may I assist you?",
            "Welcome back, Thanoj. What's the plan today?",
            "Hey Boss, Thanoj Edition is live. Tell me what to do.",
        ]
        try:
            jd.speak(random.choice(greetings))
        except Exception as e:
            self.log("JARVIS", f"Voice init error: {e}")

        while self.running:
            if self.muted:
                self.set_status("IDLE")
                time.sleep(0.25)
                continue
            self.set_status("LISTENING")
            try:
                spoken = jd.listen_command()
            except Exception:
                spoken = ""

            if not self.running:
                break
            if spoken:
                self.log("YOU", spoken)
                self.set_status("THINKING")
                try:
                    keep = jd.execute_command(spoken)
                except Exception as e:
                    self.log("JARVIS", f"Error: {e}")
                    keep = True
                if not keep:
                    self.shutdown()
                    break
            time.sleep(0.05)


if __name__ == "__main__":
    api = JarvisAPI()

    _original_speak = jd.speak

    def hud_speak(text):
        try:
            api.log("JARVIS", text)
            api.set_status("SPEAKING")
        except Exception:
            pass
        _original_speak(text)

    jd.speak = hud_speak

    base_dir = os.path.dirname(os.path.abspath(__file__))
    html_path = os.path.join(base_dir, "jarvis_hud_pro.html")

    window = webview.create_window(
        "J.A.R.V.I.S. THANOJ EDITION",
        f"file:///{html_path.replace(os.sep, '/')}",
        js_api=api,
        width=1020,
        height=640,
        background_color="#03060d",
        on_top=True,
    )
    api._window = window

    def on_loaded():
        threading.Thread(target=api.stats_loop, daemon=True).start()
        threading.Thread(target=api.voice_loop, daemon=True).start()

    window.events.loaded += on_loaded
    webview.start(gui="edgechromium", debug=False)
    api.running = False
    os._exit(0)