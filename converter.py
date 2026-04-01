"""
converter.py
Conversion logic for images to PDF.
"""

from pathlib import Path
from PIL import Image, ImageOps
import img2pdf
import io

def load_image_corrected(path):
    with Image.open(path) as img:
        img.load()  # force full decode while file is still open
        img = ImageOps.exif_transpose(img)
        if img.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            mask = img.split()[-1] if img.mode in ('RGBA', 'LA') else None
            background.paste(img, mask=mask)
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        # Return a copy so the file handle can safely close
        return img.copy()

def image_to_pdf_bytes(path):
    img = load_image_corrected(path)
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=95)
    buf.seek(0)
    return buf.read()

def convert_image_to_pdf(image_path: Path, output_path: Path, heic_supported=True) -> tuple[bool, str]:
    """
    Convert a single image to PDF.
    
    Args:
        image_path (Path): Path to the input image.
        output_path (Path): Path to the output PDF.
        heic_supported (bool): Whether HEIC support is available.
    
    Returns:
        tuple[bool, str]: (success, error_message)
    """
    if not heic_supported and image_path.suffix.lower() in ['.heic', '.heif']:
        return False, "HEIC support not available (pillow-heif not installed)"
    
    try:
        pdf_bytes = image_to_pdf_bytes(image_path)
        with open(output_path, 'wb') as f:
            f.write(img2pdf.convert(pdf_bytes))
        return True, ""
    except Exception as e:
        return False, f"Failed to convert {image_path.name}: {str(e)}"

def merge_images_to_pdf(image_paths: list[Path], output_path: Path, heic_supported=True) -> tuple[bool, str, list[str]]:
    """
    Merge multiple images into a single PDF.
    
    Args:
        image_paths (list[Path]): List of paths to input images.
        output_path (Path): Path to the output PDF.
        heic_supported (bool): Whether HEIC support is available.
    
    Returns:
        tuple[bool, str, list[str]]: (success, error_message, skipped_files)
    """
    if not image_paths:
        return False, "No images provided to merge.", []
    
    buffers = []
    skipped = []
    for p in image_paths:
        if not heic_supported and p.suffix.lower() in ['.heic', '.heif']:
            skipped.append(str(p))
            continue
        try:
            buffers.append(image_to_pdf_bytes(p))
        except Exception as e:
            skipped.append(f"{p}: {str(e)}")
    
    if not buffers:
        return False, "No valid images to convert.", skipped
    
    try:
        with open(output_path, 'wb') as f:
            f.write(img2pdf.convert(buffers))
        
        # Verify output
        if not output_path.exists() or output_path.stat().st_size == 0:
            return False, "Output file is empty or missing.", skipped
        
        return True, "", skipped
    except Exception as e:
        return False, f"Failed to merge images: {str(e)}", skipped

def convert_image(input_path: Path, output_path: Path, format: str, heic_supported=True) -> tuple[bool, str]:
    """
    Convert a single image to JPG or PNG.
    
    Args:
        input_path (Path): Path to the input image.
        output_path (Path): Path to the output image.
        format (str): 'JPG' or 'PNG'.
        heic_supported (bool): Whether HEIC support is available.
    
    Returns:
        tuple[bool, str]: (success, error_message)
    """
    if not heic_supported and input_path.suffix.lower() in ['.heic', '.heif']:
        return False, "HEIC support not available (pillow-heif not installed)"
    
    try:
        img = load_image_corrected(input_path)
        if format.upper() == 'JPG':
            img = img.convert('RGB')
            img.save(output_path, 'JPEG', quality=95)
        elif format.upper() == 'PNG':
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            img.save(output_path, 'PNG')
        else:
            return False, f"Unsupported format: {format}"
        return True, ""
    except Exception as e:
        return False, f"Failed to convert {input_path.name}: {str(e)}"