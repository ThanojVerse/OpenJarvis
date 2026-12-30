import threading
import time
import math
import psutil
import customtkinter as ctk

# Import mee existing jarvis_desktop functions
import jarvis_desktop as jd

ctk.set_appearance_mode("dark")

class JarvisHUD(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("J.A.R.V.I.S. HUD")
        self.geometry("420x520+20+20")
        self.configure(fg_color="#050a14")
        self.attributes("-topmost", True)  # Screen meeda always on top
        self.resizable(False, False)

        # Header
        self.header = ctk.CTkLabel(
            self,
            text="J.A.R.V.I.S.  ONLINE",
            font=("Consolas", 18, "bold"),
            text_color="#00e5ff",
        )
        self.header.pack(pady=(12, 2))

        self.lang_badge = ctk.CTkLabel(
            self,
            text="MODE: EN  |  VOICE READY",
            font=("Consolas", 11),
            text_color="#7dd3fc",
        )
        self.lang_badge.pack(pady=(0, 8))

        # Arc Reactor Canvas
        self.canvas = ctk.CTkCanvas(
            self, width=170, height=170, bg="#050a14", highlightthickness=0
        )
        self.canvas.pack()
        self.pulse_angle = 0.0
        self.status = "LISTENING"

        self.status_label = ctk.CTkLabel(
            self,
            text="● LISTENING",
            font=("Consolas", 13, "bold"),
            text_color="#00e5ff",
        )
        self.status_label.pack(pady=(4, 10))

        # CPU & RAM Stats
        stats_frame = ctk.CTkFrame(self, fg_color="#0a1628", corner_radius=10)
        stats_frame.pack(fill="x", padx=18, pady=6)

        self.cpu_label = ctk.CTkLabel(
            stats_frame, text="CPU: 0%", font=("Consolas", 11), text_color="#e0f2fe"
        )
        self.cpu_label.grid(row=0, column=0, padx=12, pady=(8, 2), sticky="w")
        self.cpu_bar = ctk.CTkProgressBar(stats_frame, width=160, progress_color="#00e5ff")
        self.cpu_bar.grid(row=1, column=0, padx=12, pady=(0, 10))
        self.cpu_bar.set(0)

        self.ram_label = ctk.CTkLabel(
            stats_frame, text="RAM: 0%", font=("Consolas", 11), text_color="#e0f2fe"
        )
        self.ram_label.grid(row=0, column=1, padx=12, pady=(8, 2), sticky="w")
        self.ram_bar = ctk.CTkProgressBar(stats_frame, width=160, progress_color="#38bdf8")
        self.ram_bar.grid(row=1, column=1, padx=12, pady=(0, 10))
        self.ram_bar.set(0)

        # Command Log
        log_title = ctk.CTkLabel(
            self, text="COMMAND LOG", font=("Consolas", 11, "bold"), text_color="#7dd3fc"
        )
        log_title.pack(anchor="w", padx=20, pady=(10, 2))

        self.log_box = ctk.CTkTextbox(
            self,
            width=384,
            height=145,
            fg_color="#071222",
            text_color="#cffafe",
            font=("Consolas", 11),
            border_width=1,
            border_color="#0e7490",
        )
        self.log_box.pack(padx=18, pady=(0, 12))
        self.log_box.configure(state="disabled")

        self.running = True
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Start UI animations + background voice loop
        self.animate_arc()
        self.update_stats()
        threading.Thread(target=self.jarvis_loop, daemon=True).start()

    def add_log(self, text: str):
        def _append():
            self.log_box.configure(state="normal")
            self.log_box.insert("end", text + "\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        self.after(0, _append)

    def set_status(self, state: str):
        self.status = state
        colors = {
            "LISTENING": "#00e5ff",
            "THINKING": "#facc15",
            "SPEAKING": "#4ade80",
            "IDLE": "#64748b",
        }
        color = colors.get(state, "#00e5ff")
        self.after(0, lambda: self.status_label.configure(text=f"● {state}", text_color=color))

    def animate_arc(self):
        if not self.running:
            return
        self.canvas.delete("all")
        cx, cy = 85, 85
        self.pulse_angle += 0.15
        pulse = math.sin(self.pulse_angle) * (6 if self.status in ("LISTENING", "SPEAKING") else 2)

        color_map = {
            "LISTENING": "#00e5ff",
            "THINKING": "#facc15",
            "SPEAKING": "#4ade80",
            "IDLE": "#475569",
        }
        c = color_map.get(self.status, "#00e5ff")

        # Outer ring
        self.canvas.create_oval(cx - 72, cy - 72, cx + 72, cy + 72, outline="#0e7490", width=2)
        # Pulsing ring
        r = 52 + pulse
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=c, width=3)
        # Inner core
        r2 = 26 + pulse * 0.6
        self.canvas.create_oval(cx - r2, cy - r2, cx + r2, cy + r2, fill=c, outline="#e0f2fe", width=2)

        self.after(45, self.animate_arc)

    def update_stats(self):
        if not self.running:
            return
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        self.cpu_label.configure(text=f"CPU: {cpu:.0f}%")
        self.cpu_bar.set(cpu / 100.0)
        self.ram_label.configure(text=f"RAM: {ram:.0f}%")
        self.ram_bar.set(ram / 100.0)
        self.lang_badge.configure(text=f"MODE: {jd.CURRENT_LANG.upper()}  |  VOICE READY")
        self.after(1000, self.update_stats)

    def jarvis_loop(self):
        self.set_status("SPEAKING")
        self.add_log("JARVIS: Online and ready, Thanoj.")
        jd.speak("Jarvis HUD is online and ready, Thanoj.")

        while self.running:
            self.set_status("LISTENING")
            spoken = jd.listen_command()
            if spoken:
                self.add_log(f"YOU: {spoken}")
                self.set_status("THINKING")
                keep_going = jd.execute_command(spoken)
                if not keep_going:
                    self.add_log("JARVIS: Shutting down.")
                    self.on_close()
                    break
            time.sleep(0.1)

    def on_close(self):
        self.running = False
        self.destroy()


if __name__ == "__main__":
    app = JarvisHUD()
    app.mainloop()