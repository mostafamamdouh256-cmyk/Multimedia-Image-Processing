# ============================================================
# MULTIMEDIA IMAGE PROCESSING
# Organized Python source — each section is kept together
# ============================================================

# SECTION 1 — IMPORTS
# ------------------------------------------------------------
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps
import os


# SECTION 2 — APPLICATION SETTINGS, COLORS, AND SHARED STATE
# ------------------------------------------------------------
BG, PANEL, CARD = "#171526", "#242238", "#302C48"
ACCENT, ACCENT_HOVER = "#8B5CF6", "#A78BFA"
TEXT, MUTED = "#FFFFFF", "#B8B4CC"

original_image = converted_image = current_conversion = None
channel_images, photo_references = {}, []


# SECTION 3 — REUSABLE GUI HELPER FUNCTIONS
# ------------------------------------------------------------
def label(parent, text, font, bg, fg, **kwargs):
    return tk.Label(parent, text=text, font=font, bg=bg, fg=fg, **kwargs)


def button(parent, text, command, bg, hover, padx, pady):
    return tk.Button(
        parent,
        text=text,
        font=("Arial", 12, "bold"),
        bg=bg,
        fg=TEXT,
        activebackground=hover,
        activeforeground=TEXT,
        relief="flat",
        padx=padx,
        pady=pady,
        command=command,
    )


# SECTION 4 — IMAGE PROCESSING: DISPLAY AND PREVIEW FUNCTIONS
# ------------------------------------------------------------
def display_image(img, title="Image Preview"):
    preview_frame.pack(fill="x", padx=25, pady=10)
    cmyk_frame.pack_forget()
    preview_title.config(text=title)

    preview = img.convert("RGB")
    preview.thumbnail((850, 450))

    photo = ImageTk.PhotoImage(preview)
    image_display.config(image=photo, text="")
    image_display.image = photo


def display_cmyk_channels(cmyk_image):
    global channel_images, photo_references

    C, M, Y, K = cmyk_image.split()

    channel_images = {
        "C": C,
        "M": M,
        "Y": Y,
        "K": K,
        "ALL": cmyk_image.convert("CMYK"),
        "ORIGINAL": original_image.copy(),
    }

    photo_references.clear()

    for key in channel_order:
        img = channel_images[key].copy()

        if key in ("C", "M", "Y", "K"):
            img = img.convert("L")
        elif key in ("ALL", "ORIGINAL"):
            img = img.convert("RGB")

        img.thumbnail((360, 260))
        photo = ImageTk.PhotoImage(img)

        channel_labels[key].config(image=photo, text="")
        channel_labels[key].image = photo
        photo_references.append(photo)

    preview_frame.pack_forget()
    cmyk_frame.pack(fill="x", padx=25, pady=10)


# SECTION 5 — IMAGE OPERATIONS: UPLOAD, CONVERT, AND SAVE
# ------------------------------------------------------------
def upload_image():
    global original_image, converted_image, channel_images
    global photo_references, current_conversion

    path = filedialog.askopenfilename(
        title="Select Image",
        filetypes=[
            ("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff"),
            ("All Files", "*.*"),
        ],
    )
    if not path:
        return

    try:
        original_image = Image.open(path).convert("RGB")
        converted_image = original_image.copy()
        channel_images.clear()
        photo_references.clear()
        current_conversion = None
        cmyk_frame.pack_forget()

        display_image(original_image, "Original Image")
        file_label.config(text=os.path.basename(path))
        status_label.config(text="Image uploaded successfully")

    except Exception as e:
        messagebox.showerror("Upload Error", f"Could not open image:\\n{e}")


def convert_image():
    global original_image, converted_image, current_conversion

    if original_image is None:
        messagebox.showwarning("Warning", "Please upload an image first.")
        return

    conversion = conversion_var.get()

    try:
        current_conversion = conversion
        cmyk_frame.pack_forget()

        if conversion == "Grayscale":
            result = original_image.convert("L")

        elif conversion == "Binary":
            result = original_image.convert("L").point(
                lambda p: 255 if p > 128 else 0, mode="1"
            )

        elif conversion == "CMY":
            R, G, B = original_image.convert("RGB").split()
            result = Image.merge(
                "RGB",
                (ImageOps.invert(R), ImageOps.invert(G), ImageOps.invert(B)),
            )

        elif conversion == "CMYK":
            result = original_image.convert("CMYK")
            converted_image = result
            display_cmyk_channels(result)
            status_label.config(
                text="CMYK completed: 4 channels + combined + original image"
            )
            return

        converted_image = result
        display_image(result, f"{conversion} Conversion")
        status_label.config(text=f"{conversion} conversion completed")

    except Exception as e:
        messagebox.showerror("Conversion Error", f"Conversion failed:\\n{e}")


def save_image():
    global converted_image, current_conversion

    if converted_image is None or current_conversion is None:
        messagebox.showwarning("Warning", "Please convert an image first.")
        return

    is_cmyk = current_conversion == "CMYK"

    path = filedialog.asksaveasfilename(
        title="Save CMYK Image" if is_cmyk else "Save Converted Image",
        defaultextension=".tiff" if is_cmyk else ".png",
        filetypes=[
            ("TIFF - CMYK", "*.tiff"),
            ("TIFF", "*.tif"),
            ("JPEG", "*.jpg"),
            ("PNG", "*.png"),
        ] if is_cmyk else [
            ("PNG", "*.png"),
            ("JPEG", "*.jpg"),
            ("BMP", "*.bmp"),
            ("TIFF", "*.tiff"),
        ],
    )

    if not path:
        return

    try:
        ext = os.path.splitext(path)[1].lower()

        if is_cmyk:
            (converted_image if ext in (".tif", ".tiff")
             else converted_image.convert("RGB")).save(path)

        elif current_conversion == "Binary" or ext in (".jpg", ".jpeg", ".bmp"):
            converted_image.convert("RGB").save(path)

        else:
            converted_image.save(path)

        status_label.config(text=f"Saved successfully: {os.path.basename(path)}")
        messagebox.showinfo("Success", "Image saved successfully!")

    except Exception as e:
        messagebox.showerror("Save Error", f"Could not save image:\\n{e}")


# SECTION 6 — MAIN WINDOW AND SCROLLABLE APPLICATION LAYOUT
# ------------------------------------------------------------
root = tk.Tk()
root.title("Multimedia Image Processing")
root.geometry("1200x900")
root.minsize(900, 650)
root.configure(bg=BG)

outer_frame = tk.Frame(root, bg=BG)
outer_frame.pack(fill="both", expand=True)

canvas = tk.Canvas(outer_frame, bg=BG, highlightthickness=0)
scrollbar = tk.Scrollbar(outer_frame, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)
scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

app_frame = tk.Frame(canvas, bg=BG)
canvas_window = canvas.create_window((0, 0), window=app_frame, anchor="nw")

app_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_window, width=e.width))
canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-e.delta / 120), "units"))


# SECTION 7 — HEADER AND IMAGE UPLOAD CONTROLS
# ------------------------------------------------------------
header = tk.Frame(app_frame, bg=BG)
header.pack(fill="x", padx=25, pady=(25, 15))

label(header, "Multimedia Image Processing", ("Arial", 25, "bold"), BG, TEXT).pack()
label(header, "Image Processing Toolkit", ("Arial", 12), BG, MUTED).pack(pady=(5, 0))

upload_frame = tk.Frame(app_frame, bg=PANEL, padx=20, pady=18)
upload_frame.pack(fill="x", padx=25, pady=10)

button(upload_frame, "Upload Image", lambda: upload_image(),
       ACCENT, ACCENT_HOVER, 25, 10).pack(side="left")

file_label = label(upload_frame, "No image selected", ("Arial", 10), PANEL, MUTED)
file_label.pack(side="left", padx=15)


# SECTION 8 — CONVERSION MENU AND ACTION BUTTONS
# ------------------------------------------------------------
control_frame = tk.Frame(app_frame, bg=PANEL, padx=20, pady=18)
control_frame.pack(fill="x", padx=25, pady=10)

label(control_frame, "Conversion Type:", ("Arial", 12, "bold"), PANEL, TEXT).pack(
    side="left", padx=(0, 10)
)

conversion_var = tk.StringVar(value="Grayscale")

conversion_menu = tk.OptionMenu(
    control_frame, conversion_var, "Grayscale", "Binary", "CMY", "CMYK"
)
conversion_menu.config(
    bg=CARD, fg=TEXT, font=("Arial", 11), relief="flat", highlightthickness=0
)
conversion_menu["menu"].config(
    bg=CARD, fg=TEXT, activebackground=ACCENT, activeforeground=TEXT
)
conversion_menu.pack(side="left", padx=5)

button(control_frame, "Convert Image", lambda: convert_image(),
       ACCENT, ACCENT_HOVER, 20, 10).pack(side="left", padx=10)

button(control_frame, "Save Image", lambda: save_image(),
       "#3D365A", "#514775", 20, 10).pack(side="left", padx=10)


# SECTION 9 — STANDARD IMAGE PREVIEW PANEL
# ------------------------------------------------------------
preview_frame = tk.Frame(app_frame, bg=PANEL, padx=15, pady=15)

preview_title = label(preview_frame, "Image Preview", ("Arial", 15, "bold"), PANEL, TEXT)
preview_title.pack(pady=(0, 12))

image_display = label(
    preview_frame, "Upload an image to get started", ("Arial", 12), CARD, MUTED
)
image_display.pack(fill="both", expand=True, padx=5, pady=5)


# SECTION 10 — CMYK CHANNEL SEPARATION AND RESULTS PANEL
# ------------------------------------------------------------
cmyk_frame = tk.Frame(app_frame, bg=PANEL, padx=15, pady=15)

label(cmyk_frame, "CMYK Color Separation",
      ("Arial", 18, "bold"), PANEL, TEXT).pack(pady=(0, 5))

label(cmyk_frame, "Four individual channels and the combined CMYK image",
      ("Arial", 10), PANEL, MUTED).pack(pady=(0, 15))

results_grid = tk.Frame(cmyk_frame, bg=PANEL)
results_grid.pack(fill="both", expand=True)

channel_names = {
    "C": "Cyan (C)", "M": "Magenta (M)", "Y": "Yellow (Y)",
    "K": "Black (K)", "ALL": "CMYK Combined", "ORIGINAL": "Original Image",
}

channel_descriptions = {
    "C": "Cyan Channel", "M": "Magenta Channel", "Y": "Yellow Channel",
    "K": "Black Channel", "ALL": "Full Color Output",
    "ORIGINAL": "Uploaded Original",
}

channel_order = ["C", "M", "Y", "K", "ALL", "ORIGINAL"]
channel_labels = {}

for col in range(3):
    results_grid.grid_columnconfigure(col, weight=1)

for i, key in enumerate(channel_order):
    card = tk.Frame(
        results_grid, bg=CARD, padx=12, pady=12,
        highlightthickness=1, highlightbackground="#40395C",
    )
    card.grid(row=i // 3, column=i % 3, padx=8, pady=8, sticky="nsew")

    label(card, channel_names[key], ("Arial", 13, "bold"), CARD, TEXT).pack(pady=(0, 5))
    label(card, channel_descriptions[key], ("Arial", 9), CARD, MUTED).pack(pady=(0, 8))

    channel_labels[key] = label(card, "Waiting for conversion", ("Arial", 10), CARD, MUTED)
    channel_labels[key].pack(fill="both", expand=True)

for row in range(2):
    results_grid.grid_rowconfigure(row, weight=1)


# SECTION 11 — STATUS BAR
# ------------------------------------------------------------
status_frame = tk.Frame(app_frame, bg=BG)
status_frame.pack(fill="x", padx=25, pady=(10, 25))

status_label = label(status_frame, "Ready", ("Arial", 10), BG, MUTED, anchor="w")
status_label.pack(fill="x")


# SECTION 12 — APPLICATION ENTRY POINT
# ------------------------------------------------------------
root.mainloop()
