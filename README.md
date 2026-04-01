## Download

Go to the [Releases page](../../releases) and download:
- `ImageConverter-macOS.zip` — extract and run on macOS
- `ImageConverter.exe` — run directly on Windows

## For Developers

### Install dependencies
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Run locally
```bash
python main.py
```

### Build executable locally (macOS)
```bash
pip install pyinstaller
pyinstaller image_converter.spec
```

### Release a new version
Push a tag to GitHub to trigger an automated build:
```bash
git tag v1.0.0
git push origin v1.0.0
```

# Image to PDF Converter

A cross-platform desktop GUI application that converts images to PDF using Python and Tkinter.

## Features

- Convert individual images to separate PDFs
- Merge multiple images into a single PDF
- Support for JPG, PNG, HEIC/HEIF, BMP, TIFF, WEBP formats
- Reorderable file list
- Progress feedback and error handling

## Requirements

- Python 3.11+
- Dependencies listed in `requirements.txt`

## Setup

1. Clone or download this repository.

2. Navigate to the project directory:
   ```
   cd image_to_pdf
   ```

3. Create a virtual environment:
   ```
   python -m venv venv
   ```

4. Activate the virtual environment:
   - On macOS/Linux: `source venv/bin/activate`
   - On Windows: `venv\Scripts\activate`

5. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the App

With the virtual environment activated:
```
python main.py
```

## HEIC Support

HEIC/HEIF files require the `pillow-heif` package. On macOS, HEIC support works natively. On Windows, you may need to install the HEVC Video Extensions from the Microsoft Store for full compatibility.

If `pillow-heif` is not installed, the app will still run but HEIC files will be skipped with a note.

## Packaging

For creating a standalone executable, use PyInstaller (handled separately).

## Usage

1. Select a folder to scan for images or select individual files.
2. Reorder files if needed using the Move Up/Down buttons.
3. Choose an output folder.
4. Select conversion mode (individual PDFs or merge to one).
5. Click Convert and monitor progress.