# ============================================================================
# Multimedia Studio — Practical Project (GUI)
#
# One CustomTkinter GUI combining five practical sections:
#   Section 01 — Python Basics
#   Section 02 — Sound Loudness (sine wave + amplitude)
#   Section 03 — Open / Read Images (OpenCV + PIL + rotation)
#   Section 04 — Grayscale & Binary Threshold
#   Section 05 — Convert BGR Image to CMY
#
# Run:
#   pip install customtkinter matplotlib opencv-python pillow numpy
#   python main.py
# ============================================================================

import os
import shutil
import struct
import subprocess
import sys
import tempfile
import tkinter as tk
import wave
from tkinter import filedialog, messagebox

import cv2
import numpy as np
import customtkinter as ctk
import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from PIL import Image

APP_DIR = os.path.dirname(os.path.abspath(__file__))
THEME_FILE = os.path.join(APP_DIR, ".theme")
SPLASH_MS = 2600

ACCENT = ("#2563EB", "#3B82F6")
ACCENT_HOVER = ("#1D4ED8", "#2563EB")
ACCENT_TINT = ("#DBEAFE", "#1E3A5F")
BG = ("#F1F5F9", "#0F172A")
CARD = ("#FFFFFF", "#1E293B")
TEXT = ("#0F172A", "#F1F5F9")
MUTED = ("#64748B", "#94A3B8")
SOFT = ("#EAF0F8", "#334155")
SOFT_HOVER = ("#DCE6F2", "#475569")
BORDER = ("#E2E8F0", "#334155")
WHITE = "#FFFFFF"

SECTIONS = [
    ("s01", "01 · Basics"),
    ("s02", "02 · Loudness"),
    ("s03", "03 · Images"),
    ("s04", "04 · Gray/Binary"),
    ("s05", "05 · BGR → CMY"),
]
SECTION_TITLES = {
    "s01": (
        "Section 01 · Python Basics",
        "Variables, comparison, lists, while loop and functions",
    ),
    "s02": (
        "Section 02 · Sound Loudness",
        "Sine wave, frequency, amplitude and loudness",
    ),
    "s03": (
        "Section 03 · Open & Read Images",
        "OpenCV BGR→RGB, PIL thumbnail and 90° rotation",
    ),
    "s04": (
        "Section 04 · Grayscale & Binary",
        "RGB/BGR to grayscale, then threshold at 100 / 150",
    ),
    "s05": (
        "Section 05 · Convert BGR to CMY",
        "Subtractive colour model: C = 1−R, M = 1−G, Y = 1−B",
    ),
}


def load_theme():
    try:
        with open(THEME_FILE, encoding="utf-8") as f:
            name = f.read().strip().lower()
        return name if name in ("light", "dark") else "light"
    except OSError:
        return "light"


def save_theme(name):
    try:
        with open(THEME_FILE, "w", encoding="utf-8") as f:
            f.write(name)
    except OSError:
        pass


def mono_family():
    if sys.platform.startswith("win"):
        return "Consolas"
    if sys.platform == "darwin":
        return "Menlo"
    return "DejaVu Sans Mono"


def F(size=13, weight="normal", mono=False):
    return ctk.CTkFont(
        family=mono_family() if mono else None,
        size=size,
        weight=weight,
    )


# ============================================================================
# SAMPLE IMAGE (built in, so image sections work before opening a file)
# ============================================================================
def make_sample_image():
    """Colourful 640x420 BGR sample with shapes and a gradient."""
    h, w = 420, 640
    img = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        img[:, x] = (int(255 * x / w), 120, int(255 * (1 - x / w)))
    cv2.rectangle(img, (40, 40), (250, 200), (0, 0, 255), -1)      # red
    cv2.rectangle(img, (390, 40), (600, 200), (0, 255, 0), -1)     # green
    cv2.circle(img, (180, 310), 75, (255, 0, 0), -1)               # blue
    cv2.circle(img, (470, 310), 75, (0, 255, 255), -1)             # yellow
    cv2.circle(img, (320, 210), 55, (255, 255, 255), -1)
    cv2.putText(
        img, "MM", (292, 228), cv2.FONT_HERSHEY_SIMPLEX,
        1.4, (37, 99, 235), 4, cv2.LINE_AA
    )
    return img


# ============================================================================
# SECTION 01 — Python Basics
# ============================================================================
def s01_add(num1, num2):
    return f"{num1} + {num2} = {int(num1) + int(num2)}"


def greeting(name):
    return f"hello {name}"


def s01_variables():
    x = "Hello I'm using Python"
    y = 8
    z = 8.0
    return (
        f'x = "{x}"\ny = {y}\nz = {z}\n\n'
        f"print(x) -> {x}\nprint(y) -> {y}\nprint(z) -> {z}"
    )


def s01_welcome(name):
    return f"Welcome, your Name is {name}\n{name}"


def s01_compare(x, y):
    x, y = int(x), int(y)
    if x > y:
        result = "x is greater than y"
    elif x < y:
        result = "x is smaller than y"
    else:
        result = "X&Y are equal"
    return f"x = {x}, y = {y}\n{result}"


def s01_list_len():
    x = ["Apple", "Orange", "Pear", "Apple"]
    return f"x = {x}\nlen(x) -> {len(x)}"


def s01_for_loop():
    fruits = ["Apple", "Orange", "Pear", "Apple"]
    out = []
    for i in fruits:
        if i == "Pear":
            continue
        out.append(i)
    return "for i in list:  (skip 'Pear' with continue)\n" + "\n".join(out)


def s01_while_loop():
    out, temp = [], 0
    while temp <= 6:
        out.append(str(temp))
        temp += 1
    return "while temp <= 6:\n" + "\n".join(out)


def s01_greetings():
    return "\n".join([
        greeting("Student"),
        greeting("Learner"),
        greeting("Friend"),
    ])


# ============================================================================
# SECTION 02 — Sound Loudness
# ============================================================================
FS = 44100


def make_tone(frequency=440, amplitude=0.2, duration=1.0, fs=FS):
    """sound = amplitude * sin(2*pi*frequency*t), as in the notebook."""
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)
    sound = amplitude * np.sin(2 * np.pi * frequency * t)
    return t, sound


def write_wav(path, sound, fs=FS):
    """Write a mono 16-bit WAV file (no extra audio library needed)."""
    clipped = np.clip(sound, -1.0, 1.0)
    frames = b"".join(struct.pack("<h", int(v * 32767)) for v in clipped)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(fs)
        wf.writeframes(frames)
    return path


# ============================================================================
# SECTIONS 03 / 04 / 05 — Images
# ============================================================================
def bgr_to_rgb(bgr_img):
    """Section 03: img2 = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)."""
    return cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)


def pil_thumbnail(bgr_img, size=(150, 100)):
    """Section 03 PIL part: img.thumbnail((150, 100)). Returns (rgb, before, after)."""
    img = Image.fromarray(bgr_to_rgb(bgr_img))
    before = img.size
    img.thumbnail(size)
    return np.asarray(img), before, img.size


def rotate_90_clockwise(bgr_img):
    """Section 03: cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE), shown as RGB."""
    rgb = bgr_to_rgb(bgr_img)
    return cv2.rotate(rgb, cv2.ROTATE_90_CLOCKWISE)


def to_grayscale(bgr_img):
    """Section 04: read/convert to a single-channel grayscale image."""
    return cv2.cvtColor(bgr_img, cv2.COLOR_BGR2GRAY)


def to_binary(gray_img, thresh=100):
    """Section 04: ret, binary = cv2.threshold(gray, thresh, 255, 0)."""
    _ret, binary = cv2.threshold(gray_img, thresh, 255, 0)
    return binary


def bgr_to_cmy(bgr_img):
    """Section 05: convert BGR to CMY."""
    image = bgr_to_rgb(bgr_img) / 255.0
    r, g, b = cv2.split(image)
    c = 1 - r
    m = 1 - g
    y = 1 - b
    cmy_image = cv2.merge((c, m, y))
    return (cmy_image * 255).astype(np.uint8)


def cmy_channel_panel(bgr_img):
    """2x2 panel: C, M, Y ink channels plus the merged CMY image."""
    cmy = bgr_to_cmy(bgr_img)
    c, m, y = cv2.split(cmy)
    h, w = c.shape
    panel = np.zeros((h * 2, w * 2, 3), dtype=np.uint8)
    panel[:h, :w] = cv2.merge(
        (255 - c, np.full_like(c, 255), np.full_like(c, 255))
    )
    panel[:h, w:] = cv2.merge(
        (np.full_like(m, 255), 255 - m, np.full_like(m, 255))
    )
    panel[h:, :w] = cv2.merge(
        (np.full_like(y, 255), np.full_like(y, 255), 255 - y)
    )
    panel[h:, w:] = cmy
    for text, org in (
        ("C", (18, 42)),
        ("M", (w + 18, 42)),
        ("Y", (18, h + 42)),
        ("CMY", (w + 18, h + 42)),
    ):
        cv2.putText(
            panel, text, org, cv2.FONT_HERSHEY_SIMPLEX, 1.1,
            (15, 23, 42), 3, cv2.LINE_AA
        )
    return panel


def fit_size(w, h, max_w=520, max_h=430):
    scale = min(max_w / max(w, 1), max_h / max(h, 1), 1.0)
    return max(1, int(w * scale)), max(1, int(h * scale))


def array_to_ctk_image(arr, max_w=520, max_h=430):
    """NumPy image (gray or RGB) -> CTkImage fitted into the preview pane."""
    if arr.ndim == 2:
        pil = Image.fromarray(arr, mode="L").convert("RGB")
    else:
        pil = Image.fromarray(arr)
    size = fit_size(pil.width, pil.height, max_w, max_h)
    return ctk.CTkImage(light_image=pil, dark_image=pil, size=size)


# ============================================================================
# GUI
# ============================================================================
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.theme = load_theme()
        ctk.set_appearance_mode(self.theme)
        ctk.set_default_color_theme("blue")

        self.title("Multimedia Studio")
        self.geometry("1280x820")
        self.minsize(1080, 700)
        self.configure(fg_color=BG)

        self.section = "s01"
        self.bgr = make_sample_image()
        self.image_name = "sample_image (built in)"
        self.result_rgb = bgr_to_rgb(self.bgr)
        self.result_title = "Original (RGB)"
        self._preview_images = []
        self._plot_canvas = None
        self._audio_proc = None
        self._splash = None
        self.entries = {}
        self.sliders = {}
        self.last_text = ""

        self._build_topbar()
        self._build_tabbar()
        self._build_workspace()
        self._build_statusbar()
        self._bind_shortcuts()

        self.select_section("s01")
        self.withdraw()
        self.after(60, self._show_splash)

    # ---- top bar ---------------------------------------------------------
    def _build_topbar(self):
        bar = ctk.CTkFrame(
            self, fg_color=CARD, corner_radius=0,
            border_width=0, height=64
        )
        bar.pack(fill="x")
        bar.pack_propagate(False)

        badge = ctk.CTkFrame(
            bar, fg_color=ACCENT, corner_radius=10,
            width=40, height=40
        )
        badge.pack(side="left", padx=(16, 10), pady=12)
        badge.pack_propagate(False)
        ctk.CTkLabel(
            badge, text="MM", font=F(14, "bold"),
            text_color=WHITE
        ).pack(expand=True)

        titles = ctk.CTkFrame(bar, fg_color="transparent")
        titles.pack(side="left", pady=8)
        ctk.CTkLabel(
            titles, text="Multimedia Studio", font=F(17, "bold"),
            text_color=TEXT, anchor="w"
        ).pack(anchor="w")
        ctk.CTkLabel(
            titles,
            text="Sections 01 · 02 · 03 · 04 · 05",
            font=F(12), text_color=MUTED, anchor="w"
        ).pack(anchor="w")

        self.theme_btn = ctk.CTkButton(
            bar,
            text="Dark" if self.theme == "light" else "Light",
            width=76,
            height=36,
            corner_radius=9,
            font=F(13, "bold"),
            fg_color=SOFT,
            hover_color=SOFT_HOVER,
            text_color=TEXT,
            command=self.toggle_theme,
        )
        self.theme_btn.pack(side="right", padx=(8, 16), pady=14)

        ctk.CTkButton(
            bar,
            text="Save Result",
            width=112,
            height=36,
            corner_radius=9,
            font=F(13, "bold"),
            fg_color=SOFT,
            hover_color=SOFT_HOVER,
            text_color=TEXT,
            command=self.save_result,
        ).pack(side="right", pady=14)

        ctk.CTkButton(
            bar,
            text="Open Image",
            width=112,
            height=36,
            corner_radius=9,
            font=F(13, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color=WHITE,
            command=self.open_image,
        ).pack(side="right", padx=8, pady=14)

    def _build_tabbar(self):
        bar = ctk.CTkFrame(self, fg_color=CARD, corner_radius=0, height=52)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        self.tab_buttons = {}
        for key, label in SECTIONS:
            btn = ctk.CTkButton(
                bar,
                text=label,
                height=36,
                corner_radius=9,
                font=F(13, "bold"),
                fg_color=SOFT,
                hover_color=SOFT_HOVER,
                text_color=TEXT,
                command=lambda k=key: self.select_section(k),
            )
            btn.pack(side="left", padx=(10 if key == "s01" else 4, 0), pady=8)
            self.tab_buttons[key] = btn

    def _build_workspace(self):
        ws = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        ws.pack(fill="both", expand=True, padx=14, pady=12)
        ws.grid_columnconfigure(0, weight=0, minsize=336)
        ws.grid_columnconfigure(1, weight=1)
        ws.grid_rowconfigure(0, weight=1)

        self.tools = ctk.CTkScrollableFrame(
            ws,
            fg_color=CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER,
            width=320,
        )
        self.tools.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        right = ctk.CTkFrame(ws, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=0, minsize=158)

        self.preview = ctk.CTkFrame(
            right, fg_color=CARD, corner_radius=14,
            border_width=1, border_color=BORDER
        )
        self.preview.grid(row=0, column=0, sticky="nsew", pady=(0, 12))

        dock = ctk.CTkFrame(
            right, fg_color=CARD, corner_radius=14,
            border_width=1, border_color=BORDER
        )
        dock.grid(row=1, column=0, sticky="nsew")
        dock.grid_columnconfigure(0, weight=1)
        dock.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(dock, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 2))
        ctk.CTkLabel(
            head, text="Section Code", font=F(13, "bold"), text_color=TEXT
        ).pack(side="left")
        self.dock_note = ctk.CTkLabel(
            head, text="", font=F(12), text_color=MUTED
        )
        self.dock_note.pack(side="left", padx=10)
        ctk.CTkButton(
            head,
            text="Copy",
            width=64,
            height=28,
            corner_radius=8,
            font=F(12, "bold"),
            fg_color=SOFT,
            hover_color=SOFT_HOVER,
            text_color=TEXT,
            command=self.copy_code,
        ).pack(side="right")

        self.code_box = ctk.CTkTextbox(
            dock,
            font=F(12, mono=True),
            fg_color=SOFT,
            text_color=TEXT,
            corner_radius=10,
            wrap="none",
        )
        self.code_box.grid(row=1, column=0, sticky="nsew", padx=14, pady=(2, 12))
        self.code_box.configure(state="disabled")

    def _build_statusbar(self):
        bar = ctk.CTkFrame(self, fg_color=CARD, corner_radius=0, height=42)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        self.status = ctk.CTkLabel(
            bar, text="Ready", font=F(12), text_color=MUTED, anchor="w"
        )
        self.status.pack(side="left", padx=16, pady=10)
        ctk.CTkLabel(
            bar,
            text="Ctrl+1…5 sections · Ctrl+O open · Ctrl+S save · Ctrl+D theme",
            font=F(12),
            text_color=MUTED,
        ).pack(side="right", padx=16, pady=10)

    def _bind_shortcuts(self):
        for i, (key, _label) in enumerate(SECTIONS, start=1):
            self.bind(
                f"<Control-{i}>",
                lambda _e, k=key: self.select_section(k)
            )
        self.bind("<Control-o>", lambda _e: self.open_image())
        self.bind("<Control-s>", lambda _e: self.save_result())
        self.bind("<Control-d>", lambda _e: self.toggle_theme())

    # ---- splash -----------------------------------------------------------
    def _show_splash(self):
        splash = tk.Toplevel(self)
        self._splash = splash
        splash.overrideredirect(True)
        w, h = 560, 380
        x = (splash.winfo_screenwidth() - w) // 2
        y = (splash.winfo_screenheight() - h) // 2
        splash.geometry(f"{w}x{h}+{x}+{y}")
        dark = self.theme == "dark"
        splash.configure(bg="#1E293B" if dark else "#FFFFFF")

        badge = tk.Label(
            splash, text="MM", font=("TkDefaultFont", 26, "bold"),
            fg="#FFFFFF", bg="#2563EB", width=4, height=2
        )
        badge.pack(pady=(42, 14))
        tk.Label(
            splash,
            text="Multimedia Studio",
            font=("TkDefaultFont", 26, "bold"),
            fg="#F1F5F9" if dark else "#0F172A",
            bg=splash.cget("bg"),
        ).pack()
        tk.Label(
            splash,
            text="Yousef Hasanin\nFawzy Mohamed\nAdham Abdelrahman",
            font=("TkDefaultFont", 13, "bold"),
            fg="#94A3B8" if dark else "#64748B",
            bg=splash.cget("bg"),
            justify="center",
        ).pack(pady=(12, 0))
        splash.bind("<Button-1>", lambda _e: self._dismiss_splash())
        self.after(SPLASH_MS, self._dismiss_splash)

    def _dismiss_splash(self):
        if self._splash is not None:
            try:
                self._splash.destroy()
            except tk.TclError:
                pass
            self._splash = None
        self.deiconify()
        self.lift()
        self.focus_force()

    # ---- helpers ----------------------------------------------------------
    def set_status(self, text):
        self.status.configure(text=text)

    def set_code(self, code, note=""):
        self.code_box.configure(state="normal")
        self.code_box.delete("1.0", "end")
        self.code_box.insert("1.0", code.strip())
        self.code_box.configure(state="disabled")
        self.dock_note.configure(text=note)

    def copy_code(self):
        self.clipboard_clear()
        self.clipboard_append(self.code_box.get("1.0", "end").strip())
        self.set_status("Section code copied")

    def toggle_theme(self):
        self.theme = "dark" if self.theme == "light" else "light"
        ctk.set_appearance_mode(self.theme)
        save_theme(self.theme)
        self.theme_btn.configure(
            text="Dark" if self.theme == "light" else "Light"
        )
        if self.section == "s02":
            self.plot_tone()
        self.set_status(f"{self.theme.capitalize()} theme")

    def _clear_preview(self):
        for child in self.preview.winfo_children():
            child.destroy()
        self._preview_images = []
        self._plot_canvas = None

    def show_text(self, title, text):
        self.last_text = f"{title}\n\n{text}"
        self._clear_preview()
        ctk.CTkLabel(
            self.preview, text=title, font=F(15, "bold"),
            text_color=TEXT, anchor="w"
        ).pack(fill="x", padx=18, pady=(14, 6))
        box = ctk.CTkTextbox(
            self.preview, font=F(14, mono=True),
            fg_color=SOFT, text_color=TEXT,
            corner_radius=12, wrap="word"
        )
        box.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        box.insert("1.0", text)
        box.configure(state="disabled")

    def show_images(self, input_rgb, output_arr, input_label, output_label):
        self._clear_preview()
        panes = ctk.CTkFrame(self.preview, fg_color="transparent")
        panes.pack(fill="both", expand=True, padx=14, pady=14)
        panes.grid_columnconfigure(0, weight=1)
        panes.grid_columnconfigure(1, weight=1)
        panes.grid_rowconfigure(0, weight=1)
        for col, (arr, label) in enumerate(
            ((input_rgb, input_label), (output_arr, output_label))
        ):
            pane = ctk.CTkFrame(panes, fg_color=SOFT, corner_radius=12)
            pane.grid(
                row=0, column=col, sticky="nsew",
                padx=(0, 7) if col == 0 else (7, 0)
            )
            ctk.CTkLabel(
                pane, text=label, font=F(13, "bold"), text_color=TEXT
            ).pack(pady=(12, 4))
            img = array_to_ctk_image(arr)
            self._preview_images.append(img)
            ctk.CTkLabel(pane, text="", image=img).pack(
                expand=True, padx=12, pady=(0, 8)
            )
            shape = "×".join(str(v) for v in arr.shape)
            ctk.CTkLabel(
                pane, text=f"shape: {shape}", font=F(11, mono=True),
                text_color=MUTED
            ).pack(pady=(0, 12))

    def show_plot(self, fig):
        self._clear_preview()
        canvas = FigureCanvasTkAgg(fig, master=self.preview)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=14, pady=14)
        self._plot_canvas = canvas

    # ---- tools panel building blocks --------------------------------------
    def _panel_head(self):
        title, subtitle = SECTION_TITLES[self.section]
        ctk.CTkLabel(
            self.tools, text=title, font=F(16, "bold"),
            text_color=TEXT, anchor="w", wraplength=292,
            justify="left"
        ).pack(fill="x", padx=16, pady=(16, 2))
        ctk.CTkLabel(
            self.tools, text=subtitle, font=F(12),
            text_color=MUTED, anchor="w", wraplength=292,
            justify="left"
        ).pack(fill="x", padx=16, pady=(0, 10))

    def _op_button(self, text, command, primary=False):
        btn = ctk.CTkButton(
            self.tools,
            text=text,
            height=40,
            corner_radius=10,
            font=F(13, "bold"),
            anchor="w",
            fg_color=ACCENT if primary else SOFT,
            hover_color=ACCENT_HOVER if primary else SOFT_HOVER,
            text_color=WHITE if primary else TEXT,
            command=command,
        )
        btn.pack(fill="x", padx=16, pady=4)
        return btn

    def _entry(self, key, label, default):
        ctk.CTkLabel(
            self.tools, text=label, font=F(12, "bold"),
            text_color=MUTED, anchor="w"
        ).pack(fill="x", padx=16, pady=(10, 2))
        entry = ctk.CTkEntry(
            self.tools, height=38, corner_radius=9,
            font=F(13), fg_color=SOFT, text_color=TEXT,
            border_color=BORDER
        )
        entry.insert(0, str(default))
        entry.pack(fill="x", padx=16, pady=(0, 4))
        self.entries[key] = entry
        return entry

    def _slider(self, key, label, low, high, default, fmt="{:.0f}",
                on_change=None):
        row = ctk.CTkFrame(self.tools, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(12, 0))
        ctk.CTkLabel(
            row, text=label, font=F(12, "bold"), text_color=MUTED
        ).pack(side="left")
        value = ctk.CTkLabel(
            row, text=fmt.format(default),
            font=F(12, "bold", mono=True), text_color=TEXT
        )
        value.pack(side="right")
        slider = ctk.CTkSlider(
            self.tools,
            from_=low,
            to=high,
            height=18,
            fg_color=SOFT,
            progress_color=ACCENT,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
            command=lambda v: (
                value.configure(text=fmt.format(v)),
                on_change(v) if on_change else None,
            ),
        )
        slider.set(default)
        slider.pack(fill="x", padx=16, pady=(2, 4))
        self.sliders[key] = slider
        return slider

    def _value(self, key, fallback=""):
        entry = self.entries.get(key)
        text = entry.get().strip() if entry is not None else ""
        return text or fallback

    def _int_value(self, key, fallback=0):
        try:
            return int(float(self._value(key, str(fallback))))
        except ValueError:
            messagebox.showwarning("Invalid number", "Please enter a whole number.")
            return None

    # ---- section switching -------------------------------------------------
    def select_section(self, key):
        self.section = key
        for k, btn in self.tab_buttons.items():
            active = k == key
            btn.configure(
                fg_color=ACCENT if active else SOFT,
                hover_color=ACCENT_HOVER if active else SOFT_HOVER,
                text_color=WHITE if active else TEXT,
            )
        for child in self.tools.winfo_children():
            child.destroy()
        self.entries, self.sliders = {}, {}
        self._panel_head()
        builder = {
            "s01": self._tools_s01,
            "s02": self._tools_s02,
            "s03": self._tools_s03,
            "s04": self._tools_s04,
            "s05": self._tools_s05,
        }[key]
        builder()
        self.set_status(SECTION_TITLES[key][0])

    def _run_text_op(self, title, output, code, note=""):
        self.show_text(title, output)
        self.set_code(code, note)
        self.set_status(title)

    # ---- Section 01 ---------------------------------------------------------
    def _tools_s01(self):
        self._entry("name", "Your name  (input)", "Student")
        self._entry("num1", "First number", "10")
        self._entry("num2", "Second number", "20")
        self._entry("x", "x  (comparison)", "8")
        self._entry("y", "y  (comparison)", "5")
        self._op_button(
            "1 · Variables & print",
            lambda: self._run_text_op(
                "Variables & print",
                s01_variables(),
                'print(8)\n\nx = "Hello I\'m using Python"\ny = 8\nz = 8.0\n'
                "print(x)\nprint(y)\nprint(z)",
            ),
        )
        self._op_button("2 · Welcome by name", self.s01_welcome_op)
        self._op_button("3 · Add two numbers", self.s01_add_op)
        self._op_button(
            "4 · type(True)",
            lambda: self._run_text_op(
                "Data type",
                f"type(True) -> {type(True)}",
                "print(type(True))",
            ),
        )
        self._op_button("5 · Compare x and y", self.s01_compare_op)
        self._op_button(
            "6 · List length",
            lambda: self._run_text_op(
                "List length",
                s01_list_len(),
                'x = ["Apple", "Orange", "Pear", "Apple"]\nprint(len(x))',
            ),
        )
        self._op_button(
            "7 · For loop + continue",
            lambda: self._run_text_op(
                "For loop + continue",
                s01_for_loop(),
                'list = ["Apple", "Orange", "Pear", "Apple"]\n'
                "for i in list:\n"
                '    if i == "Pear":\n        continue\n    print(i)',
            ),
        )
        self._op_button(
            "8 · While loop",
            lambda: self._run_text_op(
                "While loop",
                s01_while_loop(),
                "temp = 0\nwhile temp <= 6:\n    print(temp)\n    temp += 1",
            ),
        )
        self._op_button(
            "9 · Greeting function ×3",
            lambda: self._run_text_op(
                "Greeting function",
                s01_greetings(),
                "def greeting(name):\n"
                '    print("hello", name)\n\n'
                'greeting("Student")\ngreeting("Learner")\n'
                'greeting("Friend")',
            ),
        )
        self._op_button("Run all of Section 01", self.s01_run_all, primary=True)
        self.s01_welcome_op()

    def s01_welcome_op(self):
        name = self._value("name", "Student")
        self._run_text_op(
            "Welcome",
            s01_welcome(name),
            'name = input("Enter your Name: ")\n'
            'print("Welcome, your Name is", name)\nprint(name)',
            "input() became the name field",
        )

    def s01_add_op(self):
        a, b = self._int_value("num1", 10), self._int_value("num2", 20)
        if a is None or b is None:
            return
        self._run_text_op(
            "Add two numbers",
            s01_add(a, b),
            'num1 = input("Enter first Number:")\n'
            'num2 = input("Enter second Number:")\n'
            "print(int(num1) + int(num2))",
        )

    def s01_compare_op(self):
        x, y = self._int_value("x", 8), self._int_value("y", 5)
        if x is None or y is None:
            return
        self._run_text_op(
            "Compare x and y",
            s01_compare(x, y),
            'x = int(input("Enter x: "))\n'
            'y = int(input("Enter y: "))\n\n'
            "if x > y:\n"
            '    print("x is greater than y")\n'
            "elif x < y:\n"
            '    print("x is smaller than y")\n'
            "else:\n"
            '    print("X&Y are equal")',
        )

    def s01_run_all(self):
        name = self._value("name", "Student")
        a, b = self._int_value("num1", 10), self._int_value("num2", 20)
        x, y = self._int_value("x", 8), self._int_value("y", 5)
        if None in (a, b, x, y):
            return
        parts = [
            "8",
            s01_variables(),
            s01_welcome(name),
            s01_add(a, b),
            f"type(True) -> {type(True)}",
            s01_compare(x, y),
            s01_list_len(),
            s01_for_loop(),
            s01_while_loop(),
            s01_greetings(),
        ]
        self._run_text_op(
            "Section 01 — all outputs",
            "\n\n".join(parts),
            "# Every Section 01 cell, in order.\n"
            "# Pick an operation on the left to see its code.",
        )

    # ---- Section 02 ---------------------------------------------------------
    def _tools_s02(self):
        self._slider(
            "freq", "Frequency (Hz)", 100, 1000, 440,
            on_change=lambda _v: self.plot_tone()
        )
        self._slider(
            "amp", "Amplitude (loudness)", 0.0, 1.0, 0.2,
            fmt="{:.2f}", on_change=lambda _v: self.plot_tone()
        )
        self._op_button("▶  Play sound", self.play_tone, primary=True)
        self._op_button("■  Stop sound", self.stop_tone)
        self._op_button("Plot current wave", self.plot_tone)
        self._op_button("Compare amplitudes 0.1 / 0.5 / 1.0", self.plot_amplitudes)
        self._op_button("Save as WAV", self.save_wav)
        ctk.CTkLabel(
            self.tools,
            text=(
                "Higher amplitude = louder sound. The notebook "
                "uses 440 Hz at amplitude 0.2, then compares "
                "0.1, 0.5 and 1.0."
            ),
            font=F(12),
            text_color=MUTED,
            wraplength=292,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=16, pady=12)
        self.plot_tone()

    def _tone_params(self):
        freq = self.sliders["freq"].get() if "freq" in self.sliders else 440
        amp = self.sliders["amp"].get() if "amp" in self.sliders else 0.2
        return float(freq), float(amp)

    def _styled_fig(self):
        dark = self.theme == "dark"
        fig = Figure(figsize=(7.2, 4.6), dpi=110)
        fig.patch.set_facecolor("#1E293B" if dark else "#FFFFFF")
        ax = fig.add_subplot(111)
        ax.set_facecolor("#1E293B" if dark else "#FFFFFF")
        colour = "#F1F5F9" if dark else "#0F172A"
        ax.tick_params(colors=colour)
        for spine in ax.spines.values():
            spine.set_color("#475569" if dark else "#CBD5E1")
        ax.title.set_color(colour)
        ax.xaxis.label.set_color(colour)
        ax.yaxis.label.set_color(colour)
        return fig, ax

    def plot_tone(self):
        freq, amp = self._tone_params()
        t, sound = make_tone(freq, amp)
        fig, ax = self._styled_fig()
        ax.plot(
            t[:500], sound[:500], color="#2563EB", linewidth=2,
            label=f"Amplitude = {amp:.2f}"
        )
        ax.set_ylim(-1.05, 1.05)
        ax.set_title(f"Sound Wave — {freq:.0f} Hz")
        ax.set_xlabel("Time (seconds)")
        ax.set_ylabel("Amplitude")
        ax.legend()
        ax.grid(alpha=0.35)
        fig.tight_layout()
        self.show_plot(fig)
        self.set_code(
            "import numpy as np\n"
            "from IPython.display import Audio, display\n\n"
            "fs = 44100\n"
            "t = np.linspace(0, 1, fs, endpoint=False)\n"
            f"amplitude = {amp:.2f}\n"
            f"frequency = {freq:.0f}\n\n"
            "sound = amplitude * np.sin(2 * np.pi * frequency * t)\n"
            "display(Audio(sound, rate=fs))",
            "Play uses the same generated wave",
        )
        self.set_status(f"Tone {freq:.0f} Hz · amplitude {amp:.2f}")

    def plot_amplitudes(self):
        freq, _amp = self._tone_params()
        fig, ax = self._styled_fig()
        for a in (0.1, 0.5, 1.0):
            t, sound = make_tone(freq, a)
            ax.plot(t[:500], sound[:500], linewidth=2, label=f"Amplitude = {a}")
        ax.set_ylim(-1.05, 1.05)
        ax.set_title("Effect of Amplitude on Sound Waves")
        ax.set_xlabel("Time (seconds)")
        ax.set_ylabel("Amplitude")
        ax.legend()
        ax.grid(alpha=0.35)
        fig.tight_layout()
        self.show_plot(fig)
        self.set_code(
            "amplitudes = [0.1, 0.5, 1.0]\n"
            "plt.figure(figsize=(10, 6))\n\n"
            "for A in amplitudes:\n"
            "    sound = A * np.sin(2 * np.pi * frequency * t)\n"
            "    plt.plot(t[:500], sound[:500],\n"
            "             label=f'Amplitude = {A}')\n\n"
            'plt.title("Effect of Amplitude on Sound Waves")\n'
            'plt.xlabel("Time (seconds)")\n'
            'plt.ylabel("Amplitude")\n'
            "plt.legend()\nplt.grid()\nplt.show()"
        )
        self.set_status("Comparing amplitudes 0.1 / 0.5 / 1.0")

    def play_tone(self):
        freq, amp = self._tone_params()
        _t, sound = make_tone(freq, amp)
        path = os.path.join(tempfile.gettempdir(), "multimedia_tone.wav")
        write_wav(path, sound)
        self.stop_tone(quiet=True)
        try:
            if sys.platform.startswith("win"):
                import winsound
                winsound.PlaySound(
                    path, winsound.SND_FILENAME | winsound.SND_ASYNC
                )
            else:
                player = next(
                    (p for p in ("aplay", "paplay", "ffplay") if shutil.which(p)),
                    None,
                )
                if player is None:
                    messagebox.showinfo(
                        "No audio player",
                        "No system audio player was found. "
                        "Use “Save as WAV” and open the file instead.",
                    )
                    return
                args = (
                    [player, "-nodisp", "-autoexit", path]
                    if player == "ffplay"
                    else [player, path]
                )
                self._audio_proc = subprocess.Popen(
                    args,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            self.set_status(f"Playing {freq:.0f} Hz · amplitude {amp:.2f}")
        except Exception as exc:
            messagebox.showerror("Playback failed", str(exc))

    def stop_tone(self, quiet=False):
        if sys.platform.startswith("win"):
            try:
                import winsound
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
        if self._audio_proc is not None:
            try:
                self._audio_proc.terminate()
            except Exception:
                pass
            self._audio_proc = None
        if not quiet:
            self.set_status("Sound stopped")

    def save_wav(self):
        freq, amp = self._tone_params()
        path = filedialog.asksaveasfilename(
            title="Save sound",
            defaultextension=".wav",
            filetypes=[("WAV audio", "*.wav")],
            initialfile=f"tone_{freq:.0f}hz.wav",
        )
        if not path:
            return
        _t, sound = make_tone(freq, amp)
        write_wav(path, sound)
        self.set_status(f"Saved {os.path.basename(path)}")

    # ---- image sections (03 / 04 / 05) --------------------------------------
    def _image_note(self):
        ctk.CTkLabel(
            self.tools,
            text=f"Image: {self.image_name}",
            font=F(12),
            text_color=MUTED,
            wraplength=292,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=16, pady=(10, 2))
        self._op_button("Open another image…", self.open_image)
        self._op_button("Show result with Matplotlib", self.show_matplotlib)
        self._op_button("Save result image", self.save_result)

    def _show_image_result(self, output_arr, output_label, code, note=""):
        self.result_rgb = output_arr
        self.result_title = output_label
        self.show_images(
            bgr_to_rgb(self.bgr), output_arr,
            "Input (RGB)", output_label
        )
        self.set_code(code, note)
        self.set_status(output_label)

    def _tools_s03(self):
        self._op_button("1 · Read with OpenCV (BGR → RGB)", self.s03_read_op)
        self._op_button("2 · PIL thumbnail (150×100)", self.s03_pil_op)
        self._op_button("3 · Rotate 90° clockwise", self.s03_rotate_op)
        self._image_note()
        self.s03_read_op()

    def s03_read_op(self):
        self._show_image_result(
            bgr_to_rgb(self.bgr),
            "OpenCV image shown as RGB",
            "import cv2\nimport matplotlib.pyplot as plt\n\n"
            'img = cv2.imread("image.jpg")   # OpenCV reads BGR\n'
            "img2 = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)\n"
            "plt.figure(figsize=[5, 5])\n"
            "plt.imshow(img2)\nplt.show()",
            f"shape {self.bgr.shape} — picker replaces the Colab path",
        )

    def s03_pil_op(self):
        thumb, before, after = pil_thumbnail(self.bgr)
        display = cv2.resize(
            thumb,
            fit_size(thumb.shape[1], thumb.shape[0], 460, 380),
            interpolation=cv2.INTER_NEAREST,
        )
        self._show_image_result(
            display,
            f"PIL thumbnail {after[0]}×{after[1]}",
            "from PIL import Image\nimport matplotlib.pyplot as plt\n\n"
            'img = Image.open("image.jpg")\n'
            'print("Image size before:", img.size)\n'
            "plt.imshow(img)\nplt.show()\n\n"
            "img.thumbnail((150, 100))\n"
            'print("Image size after resizing:", img.size)\n'
            "plt.imshow(img)\nplt.show()",
            f"size {before[0]}×{before[1]} → {after[0]}×{after[1]} (preview enlarged)",
        )

    def s03_rotate_op(self):
        self._show_image_result(
            rotate_90_clockwise(self.bgr),
            "Rotated 90° clockwise",
            "import cv2\nimport matplotlib.pyplot as plt\n\n"
            'img = cv2.imread("image.jpg")\n'
            "img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)\n"
            "r_image = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)\n"
            "plt.imshow(img)\nplt.show()\n"
            "plt.imshow(r_image)\nplt.show()",
        )

    def _tools_s04(self):
        self._op_button("1 · Convert to grayscale", self.s04_gray_op)
        self._op_button("2 · Binary — threshold 100", lambda: self.s04_binary_op(100))
        self._op_button("3 · Binary — threshold 150", lambda: self.s04_binary_op(150))
        self._slider("thresh", "Custom threshold", 0, 255, 100)
        self._op_button(
            "Apply custom threshold",
            lambda: self.s04_binary_op(int(self.sliders["thresh"].get())),
        )
        self._image_note()
        self.s04_gray_op()

    def s04_gray_op(self):
        self._show_image_result(
            to_grayscale(self.bgr),
            "Grayscale image",
            "import cv2\nimport matplotlib.pyplot as plt\n\n"
            'image1 = cv2.imread("image.jpg", cv2.IMREAD_GRAYSCALE)\n'
            "plt.imshow(image1, cmap='gray')\nplt.show()",
            "gray is 1 channel — no BGR→RGB conversion needed",
        )

    def s04_binary_op(self, thresh):
        binary = to_binary(to_grayscale(self.bgr), thresh)
        white = int(np.count_nonzero(binary))
        pct = 100.0 * white / binary.size
        self._show_image_result(
            binary,
            f"Binary image — threshold {thresh}",
            "import cv2\nimport matplotlib.pyplot as plt\n\n"
            'image1 = cv2.imread("image.jpg", cv2.IMREAD_GRAYSCALE)\n'
            f"thresh = {thresh}\n"
            "ret, binary_image = cv2.threshold(\n"
            "    image1, thresh, 255, 0)\n"
            "plt.imshow(binary_image, cmap='gray')\nplt.show()",
            f"white pixels {pct:.1f}% · black {100 - pct:.1f}%",
        )

    def _tools_s05(self):
        self._op_button("1 · Convert BGR → CMY", self.s05_cmy_op, primary=True)
        self._op_button("2 · C / M / Y channels panel", self.s05_panel_op)
        self._op_button("3 · Original RGB (for comparison)", self.s05_rgb_op)
        ctk.CTkLabel(
            self.tools,
            text=(
                "CMY is the subtractive model used in printing: "
                "each ink removes one colour from white light."
            ),
            font=F(12),
            text_color=MUTED,
            wraplength=292,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=16, pady=12)
        self._image_note()
        self.s05_cmy_op()

    def s05_cmy_op(self):
        self._show_image_result(
            bgr_to_cmy(self.bgr),
            "CMY image",
            "import cv2\nimport matplotlib.pyplot as plt\n"
            "import numpy as np\n\n"
            'image = cv2.imread("image.jpg")\n'
            "image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)\n"
            "plt.imshow(image)\nplt.show()\n\n"
            "image = image / 255\n"
            "r, g, b = cv2.split(image)\n"
            "C = 1 - r\nM = 1 - g\nY = 1 - b\n"
            "cmy_image = cv2.merge((C, M, Y))\n"
            "cmy_image = (cmy_image * 255).astype(np.uint8)\n"
            "plt.imshow(cmy_image)\nplt.show()",
            "CMY formulas corrected (see README)",
        )

    def s05_panel_op(self):
        self._show_image_result(
            cmy_channel_panel(self.bgr),
            "C · M · Y · CMY panel",
            "c, m, y = cv2.split(cmy_image)\n"
            "# Each tile shows one ink channel;\n"
            "# the fourth tile is the merged CMY image.",
        )

    def s05_rgb_op(self):
        self._show_image_result(
            bgr_to_rgb(self.bgr),
            "Original (RGB)",
            "image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)\n"
            "plt.imshow(image)\nplt.show()",
        )

    # ---- file actions --------------------------------------------------------
    def open_image(self):
        path = filedialog.askopenfilename(
            title="Open image",
            filetypes=[
                ("Images", "*.jpg *.jpeg *.png *.bmp *.webp *.tif *.tiff *.jfif"),
                ("All files", "*.*"),
            ],
        )
        if not path:
            return
        data = np.fromfile(path, dtype=np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if img is None:
            messagebox.showerror(
                "Could not open image",
                "OpenCV could not read that file.",
            )
            return
        self.bgr = img
        self.image_name = os.path.basename(path)
        self.result_rgb = bgr_to_rgb(img)
        if self.section in ("s03", "s04", "s05"):
            self.select_section(self.section)
        else:
            self.select_section("s03")
        self.set_status(f"Opened {self.image_name} · shape {img.shape}")

    def save_result(self):
        if self.section == "s02":
            self.save_wav()
            return
        if self.section == "s01":
            path = filedialog.asksaveasfilename(
                title="Save output",
                defaultextension=".txt",
                filetypes=[("Text", "*.txt")],
                initialfile="section_output.txt",
            )
            if not path:
                return
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.last_text + "\n")
            self.set_status(f"Saved {os.path.basename(path)}")
            return
        path = filedialog.asksaveasfilename(
            title="Save result image",
            defaultextension=".png",
            filetypes=[("PNG image", "*.png"), ("JPEG image", "*.jpg")],
            initialfile="result.png",
        )
        if not path:
            return
        arr = self.result_rgb
        if arr.ndim == 3:
            arr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
        ext = os.path.splitext(path)[1].lower() or ".png"
        ok, buf = cv2.imencode(ext, arr)
        if not ok:
            messagebox.showerror("Save failed", "Could not encode image.")
            return
        buf.tofile(path)
        self.set_status(f"Saved {os.path.basename(path)}")

    def show_matplotlib(self):
        if self.section == "s02":
            self.plot_amplitudes()
            return
        if self.section == "s01":
            messagebox.showinfo(
                "Matplotlib",
                "Matplotlib is used in Sections 02–05.",
            )
            return
        plt.figure(figsize=(6, 5))
        if self.result_rgb.ndim == 2:
            plt.imshow(self.result_rgb, cmap="gray")
        else:
            plt.imshow(self.result_rgb)
        plt.title(self.result_title)
        plt.axis("off")
        plt.show()


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
