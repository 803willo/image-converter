"""
main.py
Entry point for the Image to PDF Converter application.
"""

# HEIC registration must happen FIRST, before any other imports
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIC_SUPPORTED = True
except ImportError:
    HEIC_SUPPORTED = False

from app import ImageToPDFApp

if __name__ == "__main__":
    app = ImageToPDFApp(heic_supported=HEIC_SUPPORTED)
    app.mainloop()