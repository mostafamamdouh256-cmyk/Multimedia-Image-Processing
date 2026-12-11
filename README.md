# Multimedia Image Processing

A Python desktop application for image processing and color conversion, featuring a modern graphical user interface built with Tkinter and image manipulation capabilities powered by Pillow.

## Project Overview

Multimedia Image Processing is a desktop application designed to perform basic image processing operations and color model conversions.

The application allows users to upload images, select a conversion method, preview the results, and save the processed images in different formats.

## Features

- **Image Upload:** Load images from your local computer.
- **Grayscale Conversion:** Convert RGB images into grayscale.
- **Binary Conversion:** Convert grayscale images into black-and-white binary images using a threshold value.
- **CMY Conversion:** Perform CMY color conversion using RGB channel inversion.
- **CMYK Conversion:** Convert images into the CMYK color model.
- **CMYK Channel Separation:** Display Cyan, Magenta, Yellow, and Black channels individually.
- **Combined CMYK Preview:** View the combined CMYK image alongside the individual channels.
- **Original Image Comparison:** Display the uploaded original image with the CMYK results.
- **Image Preview:** Preview the original and processed images.
- **Image Saving:** Save converted images in supported formats.
- **Modern GUI:** Interactive desktop interface with a dark theme and organized controls.

## Technologies Used

- Python 3
- Tkinter
- Pillow (PIL)
- OS Module

## Requirements

Python 3 and the Pillow library are required.

Install Pillow using pip:

```bash
pip install Pillow
```

Tkinter is included with most standard Python installations.

## How to Run

1. Download or clone the repository.
2. Install Python 3.
3. Install Pillow:

   ```bash
   pip install Pillow
   ```

4. Run the application:

   ```bash
   python main.py
   ```

5. Click **Upload Image** to select an image.
6. Choose a conversion method.
7. Click **Convert Image**.
8. Preview the result and click **Save Image** to export it.

## Supported Image Formats

### Input Formats
- PNG
- JPG / JPEG
- BMP
- GIF
- TIFF

### Output Formats
- PNG
- JPG / JPEG
- BMP
- TIFF

## Project Structure

```text
Multimedia-Image-Processing/
│
├── main.py
├── mostafa.py
└── README.md
```

## Educational Purpose

This project demonstrates fundamental image processing techniques, RGB and CMYK color models, image channel separation, and graphical user interface development using Python.

## Author

**Mostafa Mamdouh**

## License

This project was developed for educational and academic purposes.
