import cv2
import numpy as np
import os
import re
import tkinter as tk
from tkinter import ttk
import threading
import sys
import requests
import speech_recognition as sr
from PIL import Image, ImageTk

# 1. FIX TERMINAL ENCODING
try:
    sys.stdout.reconfigure(encoding='utf-8')
except:
    pass

# --- CONFIGURATION ---
DATASET_ROOT = r"C:\Users\HP Envy 15M Bp\Desktop\DIP CURRENCY EXCHANGE\Reference_Notes"
MIN_MATCHES = 11      

# AI VOCABULARY
CURRENCY_MAP = {
    "dollar": ("USD", "$"), "dollars": ("USD", "$"), "usd": ("USD", "$"),
    "euro": ("EUR", "€"), "euros": ("EUR", "€"),
    "pound": ("GBP", "£"), "pounds": ("GBP", "£"),
    "yen": ("JPY", "¥"),
    "dirham": ("AED", "AED"),
    "riyal": ("SAR", "SAR")
}

# --- COLOR PALETTE (Modern FinTech) ---
COLOR_BG = "#0F172A"        # Deep Navy Background
COLOR_PANEL = "#1E293B"     # Lighter Panel Color
COLOR_ACCENT = "#38BDF8"    # Cyan Blue (Active Elements)
COLOR_TEXT = "#F8FAFC"      # Off-White Text
COLOR_SUBTEXT = "#94A3B8"   # Gray Text
COLOR_SUCCESS = "#22C55E"   # Green (Money)
COLOR_WARN = "#F59E0B"      # Amber (Scanning)
COLOR_DANGER = "#EF4444"    # Red (Exit)

class CurrencyConverterApp:
    def __init__(self, window, window_title):
        self.window = window
        self.window.title(window_title)
        self.window.geometry("1200x750")
        self.window.configure(bg=COLOR_BG)

        # --- VARIABLES ---
        self.cap = None
        self.known_features = []
        self.is_running = False
        self.target_code = "USD"
        self.target_symbol = "$"
        self.current_rate = 278.50 
        self.listening_animation_state = False

        # --- LAYOUT FRAMES ---
        # 1. Header
        self.header_frame = tk.Frame(window, bg=COLOR_BG, height=60)
        self.header_frame.pack(fill=tk.X, side=tk.TOP, pady=(10, 0))
        
        tk.Label(self.header_frame, text="SmartVision FX", font=("Segoe UI", 24, "bold"), 
                 bg=COLOR_BG, fg=COLOR_ACCENT).pack()
        tk.Label(self.header_frame, text="AI CURRENCY ASSISTANT", font=("Segoe UI", 10, "bold"), 
                 bg=COLOR_BG, fg=COLOR_SUBTEXT).pack()

        # 2. Main Container
        self.container = tk.Frame(window, bg=COLOR_BG)
        self.container.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        # 3. Left Side: Camera View
        self.video_panel = tk.Frame(self.container, bg="#000000", bd=2, relief=tk.FLAT)
        self.video_panel.pack(side=tk.LEFT, padx=(0, 20))
        
        self.video_frame = tk.Label(self.video_panel, bg="black", text="Initializing Sensor...", 
                                   fg="white", font=("Segoe UI", 14))
        self.video_frame.pack(fill=tk.BOTH, expand=True)

        # 4. Right Side: Dashboard
        self.dashboard = tk.Frame(self.container, bg=COLOR_PANEL, padx=20, pady=20)
        self.dashboard.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # --- DASHBOARD WIDGETS ---
        
        # A. Voice Section
        self.create_dashboard_section("VOICE COMMAND CENTER")
        
        self.lbl_mic_status = tk.Label(self.dashboard, text="● MIC OFFLINE", font=("Segoe UI", 10, "bold"), 
                                      bg=COLOR_PANEL, fg=COLOR_SUBTEXT)
        self.lbl_mic_status.pack(pady=(5, 0))

        self.lbl_command = tk.Label(self.dashboard, text="Try saying: 'Convert to Euro'", 
                                   font=("Segoe UI", 11, "italic"), bg=COLOR_PANEL, fg=COLOR_ACCENT)
        self.lbl_command.pack(pady=(5, 20))

        # B. Target Currency Section
        self.create_dashboard_section("CONVERSION TARGET")
        
        self.lbl_target_currency = tk.Label(self.dashboard, text="USD ($)", font=("Segoe UI", 32, "bold"), 
                                           bg=COLOR_PANEL, fg="white")
        self.lbl_target_currency.pack(pady=(5, 5))
        
        self.lbl_rate_info = tk.Label(self.dashboard, text=f"1 USD ≈ {self.current_rate} PKR", 
                                     font=("Segoe UI", 10), bg=COLOR_PANEL, fg=COLOR_SUBTEXT)
        self.lbl_rate_info.pack(pady=(0, 20))

        # C. Detection Section
        self.create_dashboard_section("LIVE DETECTION")
        
        self.lbl_detected = tk.Label(self.dashboard, text="Searching...", font=("Segoe UI", 14), 
                                    bg=COLOR_PANEL, fg=COLOR_WARN)
        self.lbl_detected.pack(pady=(10, 0))

        # ✅ NEW: Show front/back side label
        self.lbl_side = tk.Label(self.dashboard, text="", font=("Segoe UI", 10, "italic"),
                                bg=COLOR_PANEL, fg=COLOR_SUBTEXT)
        self.lbl_side.pack(pady=(0, 5))

        self.lbl_value = tk.Label(self.dashboard, text="$0.00", font=("Segoe UI", 48, "bold"), 
                                 bg=COLOR_PANEL, fg=COLOR_SUCCESS)
        self.lbl_value.pack(pady=(5, 30))

        # D. Exit Button
        self.btn_exit = tk.Button(self.dashboard, text="SHUT DOWN SYSTEM", command=window.destroy, 
                                 font=("Segoe UI", 11, "bold"), bg=COLOR_DANGER, fg="white", 
                                 relief=tk.FLAT, activebackground="#DC2626", activeforeground="white", cursor="hand2")
        self.btn_exit.pack(side=tk.BOTTOM, fill=tk.X, pady=10)

        # --- INIT SYSTEMS ---
        self.recognizer = sr.Recognizer()
        self.load_system()
        
        threading.Thread(target=self.voice_listener_thread, daemon=True).start()
        threading.Thread(target=self.fetch_live_rate, daemon=True).start()
        
        self.animate_mic()

    def create_dashboard_section(self, title):
        frame = tk.Frame(self.dashboard, bg=COLOR_PANEL)
        frame.pack(fill=tk.X)
        lbl = tk.Label(frame, text=title, font=("Segoe UI", 9, "bold"), bg=COLOR_PANEL, fg=COLOR_SUBTEXT)
        lbl.pack(anchor="center")
        tk.Frame(frame, bg=COLOR_SUBTEXT, height=1).pack(fill=tk.X, pady=(2, 5), padx=40)

    def animate_mic(self):
        if self.listening_animation_state:
            current_color = self.lbl_mic_status.cget("fg")
            new_color = COLOR_SUCCESS if current_color == "white" else "white"
            self.lbl_mic_status.config(fg=new_color)
        self.window.after(800, self.animate_mic)

    # ✅ FIXED: Now correctly parses ALL folder name formats:
    #    "10Rs"      → value=10, name="10 Rupee", side="Front"
    #    "10Rsback"  → value=10, name="10 Rupee", side="Back"
    #    "100Rs"     → value=100, name="100 Rupee", side="Front"
    #    "1000Rsback"→ value=1000, name="1000 Rupee", side="Back"
    def get_note_info(self, folder_name):
        # Match: digits + "Rs" + optional "back" (case-insensitive)
        match = re.match(r"^(\d+)[Rr][Ss](back)?$", folder_name, re.IGNORECASE)
        if match:
            value = int(match.group(1))
            is_back = match.group(2) is not None          # True if "back" suffix present
            side = "Back" if is_back else "Front"
            name = f"{value} Rupee"
            return value, name, side
        return None, None, None

    def load_system(self):
        self.lbl_detected.config(text="Loading Database...")
        self.window.update()
        
        self.orb = cv2.ORB_create(nfeatures=2000)
        self.bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
        self.clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8,8))

        loaded_count = 0  # ✅ Track how many reference images load successfully

        if os.path.exists(DATASET_ROOT):
            for folder in os.listdir(DATASET_ROOT):
                folder_path = os.path.join(DATASET_ROOT, folder)
                if os.path.isdir(folder_path):
                    # ✅ FIXED: unpack 3 values now (value, name, side)
                    value, name, side = self.get_note_info(folder)
                    if value:
                        for filename in os.listdir(folder_path):
                            if "aug" in filename.lower():
                                continue   # Skip augmented images
                            img = cv2.imread(os.path.join(folder_path, filename), cv2.IMREAD_GRAYSCALE)
                            if img is not None:
                                kp, des = self.orb.detectAndCompute(img, None)
                                if des is not None:
                                    self.known_features.append({
                                        "descriptors": des,
                                        "keypoints": kp,
                                        "image_shape": img.shape,
                                        "value_pkr": value,
                                        "name": name,
                                        "side": side   # ✅ NEW: store front/back
                                    })
                                    loaded_count += 1
                    else:
                        # Warn about unrecognized folder names
                        print(f"[WARN] Skipping unrecognized folder: '{folder}'")
        
        print(f"[INFO] Loaded {loaded_count} reference images from {DATASET_ROOT}")

        # 2. START CAMERA
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        if self.cap.isOpened():
            self.is_running = True
            self.lbl_detected.config(text=f"System Active ({loaded_count} refs loaded)")
            self.window.update()
            self.window.after(2000, lambda: self.lbl_detected.config(text="Searching..."))
            self.update_video()
        else:
            self.lbl_detected.config(text="❌ Camera not found!", fg=COLOR_DANGER)

    def fetch_live_rate(self):
        try:
            url = "https://api.exchangerate-api.com/v4/latest/USD"
            response = requests.get(url, timeout=5)
            data = response.json()
            pkr_rate = data['rates']['PKR']
            target_rate = data['rates'][self.target_code]
            self.current_rate = pkr_rate / target_rate
            
            self.window.after(0, lambda: self.lbl_rate_info.config(
                text=f"Live Rate: 1 {self.target_code} = {self.current_rate:.2f} PKR"))
        except:
            print("[WARN] Live rate fetch failed — using fallback rate")

    def voice_listener_thread(self):
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source)
                self.window.after(0, lambda: self.lbl_mic_status.config(text="● MIC LISTENING", fg=COLOR_SUCCESS))
                self.listening_animation_state = True
                
                while True:
                    try:
                        audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)
                        command = self.recognizer.recognize_google(audio).lower()
                        print(f"[MIC] Heard: {command}")
                        
                        self.window.after(0, lambda c=command: self.lbl_command.config(text=f"Heard: '{c}'", fg="white"))
                        self.process_voice_command(command)
                        
                    except sr.WaitTimeoutError:
                        pass
                    except sr.UnknownValueError:
                        pass
                    except Exception as e:
                        print(f"[Voice Error] {e}")
        except Exception as e:
            print(f"[MIC INIT ERROR] {e}")
            self.window.after(0, lambda: self.lbl_mic_status.config(text="● MIC ERROR", fg=COLOR_DANGER))

    def process_voice_command(self, text):
        for word, (code, symbol) in CURRENCY_MAP.items():
            if word in text:
                self.target_code = code
                self.target_symbol = symbol
                self.window.after(0, lambda c=code, s=symbol: self.lbl_target_currency.config(text=f"{c} ({s})"))
                self.window.after(0, lambda c=code: self.lbl_command.config(text=f"Switched to {c}!", fg=COLOR_ACCENT))
                threading.Thread(target=self.fetch_live_rate, daemon=True).start()
                return

    def update_video(self):
        if not self.is_running:
            return
        
        try:
            ret, frame = self.cap.read()
            if not ret:
                self.window.after(10, self.update_video)
                return

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            enhanced = self.clahe.apply(gray)
            kp_live, des_live = self.orb.detectAndCompute(enhanced, None)
            
            final_homography = None
            final_note = None
            highest_score = 0
            
            if des_live is not None and len(des_live) > 2:
                for ref in self.known_features:
                    matches = self.bf.knnMatch(ref["descriptors"], des_live, k=2)
                    good = []
                    for m_n in matches:
                        if len(m_n) == 2:
                            m, n = m_n
                            if m.distance < 0.75 * n.distance:
                                good.append(m)
                    
                    if len(good) > highest_score:
                        highest_score = len(good)
                        if len(good) > MIN_MATCHES:
                            src_pts = np.float32([ref["keypoints"][m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
                            dst_pts = np.float32([kp_live[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
                            matrix, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 10.0)
                            if matrix is not None:
                                final_homography = matrix
                                final_note = ref

            # DRAW RESULTS
            final_name = "Scanning..."
            final_side = ""
            final_display_val = f"{self.target_symbol}0.00"

            if final_homography is not None and final_note:
                h, w = final_note["image_shape"]
                pts = np.float32([[0, 0], [0, h-1], [w-1, h-1], [w-1, 0]]).reshape(-1, 1, 2)
                try:
                    dst = cv2.perspectiveTransform(pts, final_homography)
                    frame = cv2.polylines(frame, [np.int32(dst)], True, (248, 189, 56), 4)
                    final_name = final_note["name"]
                    final_side = final_note.get("side", "")   # ✅ Show front/back
                    converted_val = final_note['value_pkr'] / self.current_rate
                    final_display_val = f"{self.target_symbol}{converted_val:.2f}"
                except Exception as e:
                    print(f"[Draw Error] {e}")
            
            # ✅ Update both detection label AND side label
            self.lbl_detected.config(
                text=final_name,
                fg="white" if final_name != "Scanning..." else COLOR_WARN
            )
            self.lbl_side.config(text=f"({final_side})" if final_side else "")
            self.lbl_value.config(text=final_display_val)

            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_frame.imgtk = imgtk
            self.video_frame.configure(image=imgtk)
            
        except Exception as e:
            print(f"[Loop Error] {e}")

        self.window.after(10, self.update_video)

if __name__ == "__main__":
    root = tk.Tk()
    app = CurrencyConverterApp(root, "SmartVision FX: AI Currency Assistant")
    root.mainloop()