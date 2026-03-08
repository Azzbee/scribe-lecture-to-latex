"""Image processing utilities for Scribe."""

import base64
import io
import os
import sys
from pathlib import Path
from typing import List, Tuple

from PIL import Image

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
    HEIF_SUPPORTED = True
except ImportError:
    HEIF_SUPPORTED = False
    print("Warning: pillow-heif not installed, HEIC support disabled", file=sys.stderr)


# Supported image formats
SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".heic", ".heif"}
MAX_IMAGE_SIZE = 20 * 1024 * 1024  # 20MB in bytes


def get_image_files(directory: Path) -> List[Path]:
    """
    Get all image files from directory, sorted by filename.

    Args:
        directory: Path to directory containing images

    Returns:
        List of image file paths, sorted by filename

    Raises:
        ValueError: If directory doesn't exist or contains no images
    """
    if not directory.exists():
        raise ValueError(f"Directory does not exist: {directory}")

    if not directory.is_dir():
        raise ValueError(f"Path is not a directory: {directory}")

    # Get all files with supported extensions
    image_files = []
    for file in directory.iterdir():
        if file.is_file() and file.suffix.lower() in SUPPORTED_FORMATS:
            if not HEIF_SUPPORTED and file.suffix.lower() in {".heic", ".heif"}:
                print(f"Warning: Skipping {file.name} (HEIC support not available)", file=sys.stderr)
                continue
            image_files.append(file)

    if not image_files:
        raise ValueError(f"No supported image files found in: {directory}")

    # Sort by filename to preserve order
    return sorted(image_files)


def validate_image(file_path: Path) -> bool:
    """
    Validate that file is a valid image.

    Args:
        file_path: Path to image file

    Returns:
        True if valid, False otherwise
    """
    try:
        with Image.open(file_path) as img:
            img.verify()
        return True
    except Exception as e:
        print(f"Warning: Invalid image {file_path.name}: {e}", file=sys.stderr)
        return False


def resize_image_if_needed(img: Image.Image, max_size: int = MAX_IMAGE_SIZE) -> Image.Image:
    """
    Resize image if it exceeds max_size when encoded.

    Args:
        img: PIL Image object
        max_size: Maximum size in bytes

    Returns:
        Resized image if needed, original otherwise
    """
    # Try to estimate size
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    current_size = buffer.tell()

    if current_size <= max_size:
        return img

    # Calculate resize ratio
    ratio = (max_size / current_size) ** 0.5
    new_width = int(img.width * ratio * 0.9)  # 0.9 safety margin
    new_height = int(img.height * ratio * 0.9)

    print(f"Resizing large image from {img.width}x{img.height} to {new_width}x{new_height}", file=sys.stderr)
    return img.resize((new_width, new_height), Image.Resampling.LANCZOS)


def image_to_base64(file_path: Path) -> Tuple[str, str]:
    """
    Convert image to base64 string.

    Args:
        file_path: Path to image file

    Returns:
        Tuple of (base64_string, media_type)

    Raises:
        ValueError: If image cannot be processed
    """
    try:
        with Image.open(file_path) as img:
            # Convert RGBA to RGB if needed
            if img.mode == "RGBA":
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])
                img = background
            elif img.mode != "RGB":
                img = img.convert("RGB")

            # Resize if needed
            img = resize_image_if_needed(img)

            # Convert to PNG for consistent handling
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            buffer.seek(0)

            # Encode to base64
            base64_str = base64.b64encode(buffer.read()).decode("utf-8")

            return base64_str, "image/png"

    except Exception as e:
        raise ValueError(f"Failed to process image {file_path.name}: {e}")


def load_images(directory: Path) -> List[Tuple[str, str, str]]:
    """
    Load and process all images from directory.

    Args:
        directory: Path to directory containing images

    Returns:
        List of tuples: (filename, base64_data, media_type)

    Raises:
        ValueError: If no valid images found
    """
    image_files = get_image_files(directory)
    processed_images = []

    print(f"Found {len(image_files)} images", file=sys.stderr)

    for i, file_path in enumerate(image_files, 1):
        print(f"Processing image {i}/{len(image_files)}: {file_path.name}", file=sys.stderr)

        if not validate_image(file_path):
            continue

        try:
            base64_data, media_type = image_to_base64(file_path)
            processed_images.append((file_path.name, base64_data, media_type))
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            continue

    if not processed_images:
        raise ValueError("No valid images could be processed")

    print(f"Successfully processed {len(processed_images)} images", file=sys.stderr)
    return processed_images
