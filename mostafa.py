import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk, ImageOps
import os

# =========================
# Main Window
# =========================
window = tk.Tk()
window.title("Multimedia Image Processing")
window.geometry("900x700")
window.configure(bg="#1e1e2f")
window.resizable(False, False)

# =========================
# Colors
# =========================
BG = "#1e1e2f"
PANEL = "#2b2b40"
ACCENT = "#6c63ff"
TEXT = "#ffffff"
MUTED = "#b8b8cc"

selected_image = None
preview_photo = None
converted_image = None

# =========================
# Header
# =========================
header = tk.Frame(window, bg=BG)
header.pack(pady=(20, 10))

title = tk.Label(
    header,
    text="Multimedia Image Processing",
    font=("Arial", 24, "bold"),
    fg=TEXT,
    bg=BG
)
title.pack()

subtitle = tk.Label(
    header,
    text="Image Processing Toolkit",
    font=("Arial", 11),
    fg=MUTED,
    bg=BG
)
subtitle.pack(pady=5)

# =========================
# Main Panel
# =========================
main_panel = tk.Frame(
    window,
    bg=PANEL,
    width=760,
    height=480
)
main_panel.pack(pady=15)
main_panel.pack_propagate(False)

# =========================
# Preview Area
# =========================
preview_label = tk.Label(
    main_panel,
    text="Your image preview will appear here",
    font=("Arial", 14),
    fg=MUTED,
    bg=PANEL
)
preview_label.pack(pady=(15, 5))

# =========================
# Image Information
# =========================
image_label = tk.Label(
    main_panel,
    text="No image selected",
    font=("Arial", 10),
    fg=MUTED,
    bg=PANEL
)
image_label.pack(pady=5)

# =========================
# Status Message
# =========================
status_label = tk.Label(
    window,
    text="Ready",
    font=("Arial", 10),
    fg=MUTED,
    bg=BG
)
status_label.pack(pady=5)


# =========================
# Display Image Function
# =========================
def display_image(image):
    global preview_photo

    # Convert to RGB for Tkinter preview only
    display_img = image.convert("RGB")

    # Resize image
    display_img.thumbnail((500, 220))

    # Create Tkinter image
    preview_photo = ImageTk.PhotoImage(display_img)

    # Display image
    preview_label.config(
        image=preview_photo,
        text="",
        width=500,
        height=220
    )

    # Keep reference
    preview_label.image = preview_photo


# =========================
# Upload Image Function
# =========================
def upload_image():
    global selected_image, converted_image

    file_path = filedialog.askopenfilename(
        title="Select an Image",
        filetypes=[
            ("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif"),
            ("All Files", "*.*")
        ]
    )

    if not file_path:
        return

    try:
        selected_image = file_path
        converted_image = None

        image = Image.open(file_path)
        image = ImageOps.exif_transpose(image)

        # Display original image
        display_image(image)

        # Display filename
        image_label.config(
            text=os.path.basename(file_path),
            fg=TEXT
        )

        status_label.config(
            text="Image uploaded successfully!"
        )

    except Exception as e:
        messagebox.showerror(
            "Upload Error",
            f"Could not open image:\n\n{e}"
        )

        status_label.config(
            text="Error uploading image"
        )


# =========================
# Image Conversion Function
# =========================
def convert_image():
    global selected_image, converted_image

    # Check if image was uploaded
    if selected_image is None:
        messagebox.showwarning(
            "No Image",
            "Please upload an image first!"
        )
        status_label.config(
            text="Please upload an image first!"
        )
        return

    try:
        # Open original image
        image = Image.open(selected_image)
        image = ImageOps.exif_transpose(image)

        conversion = conversion_menu.get()

        # =========================
        # Grayscale Conversion
        # =========================
        if conversion == "Grayscale":

            converted_image = image.convert("L")

        # =========================
        # Binary Conversion
        # =========================
        elif conversion == "Binary":

            grayscale = image.convert("L")

            converted_image = grayscale.point(
                lambda pixel: 255 if pixel >= 128 else 0,
                mode="1"
            )

        # =========================
        # CMY Conversion
        # =========================
        elif conversion == "CMY":

            # Convert original image to RGB
            rgb_image = image.convert("RGB")

            # Split RGB channels
            red, green, blue = rgb_image.split()

            # Calculate CMY values
            cyan = ImageOps.invert(red)
            magenta = ImageOps.invert(green)
            yellow = ImageOps.invert(blue)

            # Merge channels into RGB image
            converted_image = Image.merge(
                "RGB",
                (cyan, magenta, yellow)
            )

        # =========================
        # CMYK Conversion
        # =========================
        elif conversion == "CMYK":

            # Convert image to RGB first
            rgb_image = image.convert("RGB")

            # Perform actual CMYK conversion
            converted_image = rgb_image.convert("CMYK")

        else:
            messagebox.showwarning(
                "Conversion Error",
                "Please select a conversion method."
            )
            return

        # =========================
        # Preview Conversion Result
        # =========================
        # CMYK cannot be displayed directly by Tkinter.
        # Convert it to RGB ONLY for preview.
        if conversion == "CMYK":
            preview_image = converted_image.convert("RGB")
        else:
            preview_image = converted_image

        display_image(preview_image)

        status_label.config(
            text=f"{conversion} conversion completed!"
        )

        # =========================
        # Save Converted Image
        # =========================
        save_path = filedialog.asksaveasfilename(
            title="Save Converted Image",
            defaultextension=".png",
            filetypes=[
                ("PNG Image", "*.png"),
                ("JPEG Image", "*.jpg"),
                ("BMP Image", "*.bmp"),
                ("TIFF Image", "*.tiff")
            ]
        )

        # User canceled saving
        if not save_path:
            status_label.config(
                text=f"{conversion} preview completed."
            )
            return

        extension = os.path.splitext(save_path)[1].lower()

        # =========================
        # Save According to Format
        # =========================

        if conversion == "CMYK":

            # CMYK should be saved in a format
            # that supports CMYK color mode.
            if extension in [".jpg", ".jpeg", ".tiff", ".tif"]:

                converted_image.save(save_path)

            else:

                # PNG and BMP do not properly preserve
                # the CMYK mode in the same way as JPEG/TIFF.
                converted_image.convert("RGB").save(save_path)

        elif conversion == "Binary":

            # Save Binary as grayscale for compatibility
            if extension in [".jpg", ".jpeg", ".bmp"]:

                converted_image.convert("L").save(save_path)

            else:

                converted_image.save(save_path)

        else:

            # Save other conversions
            if extension in [".jpg", ".jpeg"]:

                converted_image.convert("RGB").save(save_path)

            else:

                converted_image.save(save_path)

        # =========================
        # Success Message
        # =========================
        status_label.config(
            text=f"{conversion} converted and saved successfully!"
        )

        messagebox.showinfo(
            "Success",
            f"{conversion} conversion completed successfully!\n\n"
            f"Saved at:\n{save_path}"
        )

    except Exception as e:

        messagebox.showerror(
            "Conversion Error",
            f"An error occurred during conversion:\n\n{e}"
        )

        status_label.config(
            text="Conversion failed!"
        )


# =========================
# Upload Button
# =========================
upload_button = tk.Button(
    main_panel,
    text="Upload Image",
    font=("Arial", 12, "bold"),
    bg=ACCENT,
    fg="white",
    activebackground="#574ee0",
    activeforeground="white",
    width=18,
    relief="flat",
    cursor="hand2",
    command=upload_image
)
upload_button.pack(pady=10)

# =========================
# Conversion Controls
# =========================
controls = tk.Frame(
    main_panel,
    bg=PANEL
)
controls.pack(pady=10)

conversion_label = tk.Label(
    controls,
    text="Choose Conversion:",
    font=("Arial", 11),
    fg=TEXT,
    bg=PANEL
)
conversion_label.grid(
    row=0,
    column=0,
    padx=10
)

conversion_options = [
    "Grayscale",
    "Binary",
    "CMY",
    "CMYK"
]

conversion_menu = ttk.Combobox(
    controls,
    values=conversion_options,
    state="readonly",
    width=18,
    font=("Arial", 11)
)
conversion_menu.grid(
    row=0,
    column=1,
    padx=10
)

conversion_menu.set("Grayscale")

# =========================
# Convert Button
# =========================
convert_button = tk.Button(
    main_panel,
    text="Convert Image",
    font=("Arial", 12, "bold"),
    bg="#28a745",
    fg="white",
    activebackground="#218838",
    activeforeground="white",
    width=18,
    relief="flat",
    cursor="hand2",
    command=convert_image
)
convert_button.pack(pady=10)

# =========================
# Start Application
# =========================
window.mainloop()