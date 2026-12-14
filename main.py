# ============================
# SECTION 1 - PERSON 1
# From Program Start to Grayscale Conversion
# ============================

# ============================
# Imports
# ============================

import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps
import os


# ============================
# Shared Variables
# ============================

BG, PANEL, CARD = "#171526", "#242238", "#302C48"
ACCENT, ACCENT_HOVER = "#8B5CF6", "#A78BFA"
TEXT, MUTED = "#FFFFFF", "#B8B4CC"

original_image = None
converted_image = None
current_conversion = None
channel_images = {}
photo_references = []


# ============================
# Main Window
# ============================

root = tk.Tk()
root.title("Multimedia Image Processing")
root.geometry("1200x900")
root.minsize(900, 650)
root.configure(bg=BG)

outer_frame = tk.Frame(root, bg=BG)
outer_frame.pack(fill="both", expand=True)

canvas = tk.Canvas(outer_frame, bg=BG, highlightthickness=0)
scrollbar = tk.Scrollbar(
    outer_frame, orient="vertical", command=canvas.yview
)
canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

app_frame = tk.Frame(canvas, bg=BG)
canvas_window = canvas.create_window(
    (0, 0), window=app_frame, anchor="nw"
)

app_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.bind(
    "<Configure>",
    lambda e: canvas.itemconfig(canvas_window, width=e.width)
)

canvas.bind_all(
    "<MouseWheel>",
    lambda e: canvas.yview_scroll(int(-e.delta / 120), "units")
)


# ============================
# Helper Functions
# ============================

def label(parent, text, font, bg, fg, **kwargs):
    return tk.Label(
        parent, text=text, font=font,
        bg=bg, fg=fg, **kwargs
    )


def button(parent, text, command, bg, hover, padx, pady):
    return tk.Button(
        parent, text=text, font=("Arial", 12, "bold"),
        bg=bg, fg=TEXT,
        activebackground=hover,
        activeforeground=TEXT,
        relief="flat",
        padx=padx, pady=pady,
        command=command
    )


def show_image(img, title):
    preview_frame.pack(fill="x", padx=25, pady=10)
    cmyk_frame.pack_forget()

    preview_title.config(text=title)

    preview = img.convert("RGB")
    preview.thumbnail((850, 450))

    photo = ImageTk.PhotoImage(preview)

    image_display.config(image=photo, text="")
    image_display.image = photo


# ============================
# Header
# ============================

header = tk.Frame(app_frame, bg=BG)
header.pack(fill="x", padx=25, pady=(25, 15))

label(
    header, "Multimedia Image Processing",
    ("Arial", 25, "bold"), BG, TEXT
).pack()

label(
    header, "Image Processing Toolkit",
    ("Arial", 12), BG, MUTED
).pack(pady=(5, 0))


# ============================
# Upload Frame
# ============================

upload_frame = tk.Frame(
    app_frame, bg=PANEL, padx=20, pady=18
)
upload_frame.pack(fill="x", padx=25, pady=10)

file_label = label(
    upload_frame, "No image selected",
    ("Arial", 10), PANEL, MUTED
)
file_label.pack(side="left", padx=15)


# ============================
# Image Preview
# ============================

preview_frame = tk.Frame(
    app_frame, bg=PANEL, padx=15, pady=15
)

preview_title = label(
    preview_frame, "Image Preview",
    ("Arial", 15, "bold"), PANEL, TEXT
)
preview_title.pack(pady=(0, 12))

image_display = label(
    preview_frame, "Upload an image to get started",
    ("Arial", 12), CARD, MUTED
)
image_display.pack(fill="both", expand=True, padx=5, pady=5)


# ==================================================
# SECTION 1 - GRAYSCALE CONVERSION
# PERSON 1: Responsible for the Grayscale conversion
# ==================================================

def grayscale_conversion():
    global converted_image, current_conversion

    if original_image is None:
        messagebox.showwarning(
            "Warning", "Please upload an image first."
        )
        return

    converted_image = original_image.convert("L")
    current_conversion = "Grayscale"

    show_image(converted_image, "Grayscale Conversion")

    status_label.config(
        text="Grayscale conversion completed"
    )

# ============================
# Section 2 - Binary Conversion
# Person 2: One conversion only
# ============================

def binary_conversion():
    global converted_image, current_conversion

    if original_image is None:
        messagebox.showwarning(
            "Warning", "Please upload an image first."
        )
        return

    grayscale = original_image.convert("L")

    converted_image = grayscale.point(
        lambda p: 255 if p > 128 else 0,
        mode="1"
    )

    current_conversion = "Binary"

    show_image(converted_image, "Binary Conversion")

    status_label.config(
        text="Binary conversion completed using Threshold 128"
    )



# ============================
# Section 3 - CMY Conversion
# Person 3: One conversion only
# ============================

def cmy_conversion():
    global converted_image, current_conversion

    if original_image is None:
        messagebox.showwarning(
            "Warning", "Please upload an image first."
        )
        return

    R, G, B = original_image.convert("RGB").split()

    C = ImageOps.invert(R)
    M = ImageOps.invert(G)
    Y = ImageOps.invert(B)

    converted_image = Image.merge("RGB", (C, M, Y))

    current_conversion = "CMY"

    show_image(converted_image, "CMY Conversion")

    status_label.config(
        text="CMY conversion completed"
    )



# ============================
# Section 4 - CMYK Conversion
# Person 4: One conversion only
# ============================

def cmyk_conversion():
    global converted_image, current_conversion

    if original_image is None:
        messagebox.showwarning(
            "Warning", "Please upload an image first."
        )
        return

    converted_image = original_image.convert("CMYK")
    current_conversion = "CMYK"

    display_cmyk_channels(converted_image)

    status_label.config(
        text="CMYK conversion completed"
    )



channel_names = {
    "C": "Cyan Channel",
    "M": "Magenta Channel",
    "Y": "Yellow Channel",
    "K": "Black Channel",
    "ALL": "CMYK Combined",
    "ORIGINAL": "Original Image"
}


cmyk_frame = tk.Frame(
    app_frame, bg=PANEL, padx=15, pady=15
)

label(
    cmyk_frame, "CMYK Color Separation",
    ("Arial", 18, "bold"), PANEL, TEXT
).pack(pady=(0, 5))

label(
    cmyk_frame,
    "Individual channels and combined CMYK image",
    ("Arial", 10), PANEL, MUTED
).pack(pady=(0, 15))

results_grid = tk.Frame(cmyk_frame, bg=PANEL)
results_grid.pack(fill="both", expand=True)

channel_order = ["C", "M", "Y", "K", "ALL", "ORIGINAL"]
channel_labels = {}

for col in range(3):
    results_grid.grid_columnconfigure(col, weight=1)

for i, key in enumerate(channel_order):

    card = tk.Frame(
        results_grid, bg=CARD,
        padx=12, pady=12,
        highlightthickness=1,
        highlightbackground="#40395C"
    )

    card.grid(
        row=i // 3, column=i % 3,
        padx=8, pady=8, sticky="nsew"
    )

    label(
        card, channel_names[key],
        ("Arial", 13, "bold"), CARD, TEXT
    ).pack(pady=(0, 8))

    channel_labels[key] = label(
        card, "Waiting for conversion",
        ("Arial", 10), CARD, MUTED
    )

    channel_labels[key].pack(fill="both", expand=True)

for row in range(2):
    results_grid.grid_rowconfigure(row, weight=1)


def display_cmyk_channels(cmyk_image):
    global channel_images, photo_references

    C, M, Y, K = cmyk_image.split()

    channel_images = {
        "C": C,
        "M": M,
        "Y": Y,
        "K": K,
        "ALL": cmyk_image,
        "ORIGINAL": original_image.copy()
    }

    photo_references.clear()

    for key in channel_order:

        img = channel_images[key].copy()

        if key in ("C", "M", "Y", "K"):
            img = img.convert("L")
        else:
            img = img.convert("RGB")

        img.thumbnail((360, 260))

        photo = ImageTk.PhotoImage(img)

        channel_labels[key].config(
            image=photo, text=""
        )

        channel_labels[key].image = photo
        photo_references.append(photo)

    preview_frame.pack_forget()

    cmyk_frame.pack(
        fill="x", padx=25, pady=10
    )



control_frame = tk.Frame(
    app_frame, bg=PANEL, padx=20, pady=18
)
control_frame.pack(fill="x", padx=25, pady=10)

label(
    control_frame, "Choose Conversion:",
    ("Arial", 12, "bold"), PANEL, TEXT
).pack(anchor="w", pady=(0, 10))


button(
    control_frame, "Grayscale",
    grayscale_conversion,
    ACCENT, ACCENT_HOVER, 15, 10
).pack(side="left", padx=5)

button(
    control_frame, "Binary",
    binary_conversion,
    ACCENT, ACCENT_HOVER, 15, 10
).pack(side="left", padx=5)

button(
    control_frame, "CMY",
    cmy_conversion,
    ACCENT, ACCENT_HOVER, 15, 10
).pack(side="left", padx=5)

button(
    control_frame, "CMYK",
    cmyk_conversion,
    ACCENT, ACCENT_HOVER, 15, 10
).pack(side="left", padx=5)



def upload_image():
    global original_image, converted_image
    global current_conversion, channel_images

    path = filedialog.askopenfilename(
        title="Select Image",
        filetypes=[
            ("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff"),
            ("All Files", "*.*")
        ]
    )

    if not path:
        return

    try:
        original_image = Image.open(path).convert("RGB")
        converted_image = None
        current_conversion = None

        channel_images.clear()
        photo_references.clear()

        cmyk_frame.pack_forget()

        show_image(original_image, "Original Image")

        file_label.config(
            text=os.path.basename(path)
        )

        status_label.config(
            text="Image uploaded successfully"
        )

    except Exception as e:
        messagebox.showerror(
            "Upload Error",
            f"Could not open image:\n{e}"
        )


button(
    upload_frame, "Upload Image",
    upload_image,
    ACCENT, ACCENT_HOVER, 25, 10
).pack(side="left")



def save_image():
    if converted_image is None or current_conversion is None:
        messagebox.showwarning(
            "Warning", "Please convert an image first."
        )
        return

    is_cmyk = current_conversion == "CMYK"

    path = filedialog.asksaveasfilename(
        title="Save Converted Image",
        defaultextension=".tiff" if is_cmyk else ".png",
        filetypes=[
            ("TIFF", "*.tiff"),
            ("PNG", "*.png"),
            ("JPEG", "*.jpg"),
            ("BMP", "*.bmp")
        ]
    )

    if not path:
        return

    try:
        ext = os.path.splitext(path)[1].lower()

        if is_cmyk:
            if ext in (".tif", ".tiff"):
                converted_image.save(path)
            else:
                converted_image.convert("RGB").save(path)

        elif current_conversion == "Binary" or ext in (".jpg", ".jpeg", ".bmp"):
            converted_image.convert("RGB").save(path)

        else:
            converted_image.save(path)

        status_label.config(
            text=f"Saved successfully: {os.path.basename(path)}"
        )

        messagebox.showinfo(
            "Success", "Image saved successfully!"
        )

    except Exception as e:
        messagebox.showerror(
            "Save Error", f"Could not save image:\n{e}"
        )


button(
    control_frame, "Save Image",
    save_image,
    "#3D365A", "#514775", 20, 10
).pack(side="left", padx=10)



status_frame = tk.Frame(app_frame, bg=BG)
status_frame.pack(fill="x", padx=25, pady=(10, 25))

status_label = label(
    status_frame, "Ready",
    ("Arial", 10), BG, MUTED, anchor="w"
)

status_label.pack(fill="x")

root.mainloop()