"""
file_utils.py
Utility functions for file scanning and extension filtering.
"""

from pathlib import Path

# Supported image extensions
SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}
HEIC_EXTENSIONS = {'.heic', '.heif'}

def get_supported_extensions(heic_supported=True):
    exts = set(SUPPORTED_EXTENSIONS)
    if heic_supported:
        exts.update(HEIC_EXTENSIONS)
    return exts

def is_supported_image(file_path: Path, heic_supported=True) -> bool:
    """
    Check if the file has a supported image extension.
    
    Args:
        file_path (Path): The path to the file.
        heic_supported (bool): Whether HEIC support is available.
    
    Returns:
        bool: True if supported, False otherwise.
    """
    return file_path.suffix.lower() in get_supported_extensions(heic_supported)

def scan_folder_for_images(folder_path: Path, heic_supported=True) -> list[Path]:
    """
    Scan the given folder for supported image files.
    Only scans the current folder, no subfolders.
    
    Args:
        folder_path (Path): The path to the folder to scan.
        heic_supported (bool): Whether HEIC support is available.
    
    Returns:
        list[Path]: List of paths to supported image files.
    """
    if not folder_path.is_dir():
        return []
    
    image_files = []
    for file_path in folder_path.iterdir():
        if file_path.is_file() and is_supported_image(file_path, heic_supported):
            image_files.append(file_path)
    
    # Sort alphabetically for consistent ordering
    image_files.sort()
    return image_files