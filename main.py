#!/usr/bin/env python3
"""
CR2 to HEIC/PNG/WebP Converter
A Python script to convert Canon CR2 raw images to HEIC, PNG, or WebP format with batch processing and compression options.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
import rawpy
from PIL import Image
import pillow_heif
from tqdm import tqdm
from datetime import datetime

# Register HEIF opener
pillow_heif.register_heif_opener()

def get_image_date(image_path):
    """
    Extract the date the image was taken from EXIF data.
    Returns a datetime object or None if not found.
    """
    try:
        with Image.open(image_path) as img:
            exif_data = img.getexif()
            if exif_data:
                # Try DateTimeOriginal first, then DateTime
                date_str = exif_data.get(36867) or exif_data.get(306)
                if date_str:
                    return datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
    except Exception:
        pass
    # Fallback to file modification time
    return datetime.fromtimestamp(image_path.stat().st_mtime)

def organize_images(directory, batch_size):
    """
    Organize images in the given directory into subfolders by batch size.
    """
    directory = Path(directory)
    if not directory.is_dir():
        print(f"Directory does not exist: {directory}")
        return

    image_extensions = {'.jpg', '.jpeg', '.png', '.heic', '.webp', '.tiff', '.tif'}
    images = [f for f in directory.iterdir() if f.is_file() and f.suffix.lower() in image_extensions]

    if not images:
        print("No images found to organize.")
        return

    print(f"Found {len(images)} images to organize.")

    for i, image in enumerate(tqdm(images, desc="Organizing", unit="file")):
        batch_num = (i // batch_size) + 1
        batch_dir = directory / f"batch_{batch_num:03d}"
        batch_dir.mkdir(exist_ok=True)
        target_path = batch_dir / image.name

        # Avoid overwriting
        counter = 1
        while target_path.exists():
            stem = image.stem
            suffix = image.suffix
            target_path = batch_dir / f"{stem}_{counter}{suffix}"
            counter += 1

        image.rename(target_path)

    print("Organization complete.")

def convert_cr2_to_image(cr2_path, output_path, format_type, quality=90, max_size=None):
    """
    Convert a single CR2 file to the specified format (HEIC, PNG, or WebP).
    """
    try:
        with rawpy.imread(str(cr2_path)) as raw:
            # Postprocess the raw image to RGB
            rgb = raw.postprocess(
                use_camera_wb=True,  # Use camera white balance
                use_auto_wb=False,
                output_bps=8  # 8-bit output for smaller files
            )

        # Create PIL Image from numpy array
        img = Image.fromarray(rgb)

        # Adjust quality if max_size is specified
        current_quality = quality
        if max_size and format_type.lower() in ['heic', 'webp']:
            while current_quality > 10:  # Minimum quality
                # Save temporarily to check size
                temp_path = output_path.with_suffix('.temp')
                if format_type.lower() == 'heic':
                    img.save(str(temp_path), format='HEIF', quality=current_quality)
                elif format_type.lower() == 'webp':
                    img.save(str(temp_path), format='WebP', quality=current_quality)
                
                if temp_path.stat().st_size <= max_size:
                    break
                current_quality -= 5
                temp_path.unlink(missing_ok=True)
            else:
                # If still too big, save at minimum quality
                pass

        # Save in the specified format
        if format_type.lower() == 'heic':
            img.save(str(output_path), format='HEIF', quality=current_quality)
        elif format_type.lower() == 'png':
            img.save(str(output_path), format='PNG')  # Lossless PNG
        elif format_type.lower() == 'webp':
            img.save(str(output_path), format='WebP', quality=current_quality)
        else:
            raise ValueError(f"Unsupported format: {format_type}")

        return True, None

    except Exception as e:
        error_msg = f"Error converting {cr2_path}: {e}"
        return False, error_msg

def main():
    parser = argparse.ArgumentParser(description='Convert CR2 images to HEIC, PNG, or WebP format, or organize existing images into batch folders')
    parser.add_argument('input', help='Input directory containing CR2 files or images to organize')
    parser.add_argument('output', nargs='?', help='Output directory for converted files (not used for organize)')
    parser.add_argument('--recursive', '-r', action='store_true', help='Process subdirectories recursively')
    parser.add_argument('--format', '-f', choices=['heic', 'png', 'webp'], default='heic', help='Output format (default: heic)')
    parser.add_argument('--quality', '-q', type=int, default=90, help='Compression quality (1-100, default: 90)')
    parser.add_argument('--max-size', '-s', type=int, help='Maximum file size in bytes (adjusts quality automatically)')
    parser.add_argument('--batch-size', '-b', type=int, help='Group files into folders with max N files per folder')
    parser.add_argument('--organize', action='store_true', help='Organize existing images in input directory into batch folders instead of converting (requires --batch-size)')

    args = parser.parse_args()

    if args.organize:
        if not args.batch_size:
            print("Error: --batch-size is required when using --organize")
            sys.exit(1)
        organize_images(args.input, args.batch_size)
        return

    if not args.output:
        print("Output directory is required for conversion.")
        sys.exit(1)

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"Input path does not exist: {input_path}")
        sys.exit(1)

    # Setup error logging
    error_log_path = output_path / "conversion_errors.txt"
    error_log = []

    if input_path.is_file():
        output_path = output_path.parent
        output_file = Path(args.output)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path.mkdir(parents=True, exist_ok=True)
        output_file = None

    cr2_files = []

    if input_path.is_file():
        if input_path.suffix.lower() == '.cr2':
            cr2_files = [input_path]
        else:
            print(f"Input file is not a CR2 file: {input_path}")
            sys.exit(1)
    else:
        # Find all CR2 files
        pattern = '**/*' if args.recursive else '*'
        all_files = list(input_path.glob(pattern))
        cr2_files = [f for f in all_files if f.is_file() and f.suffix.lower() == '.cr2']

    if not cr2_files:
        print("No CR2 files found.")
        sys.exit(1)

    print(f"Found {len(cr2_files)} CR2 files to convert.")

    success_count = 0
    extension = {'heic': '.heic', 'png': '.png', 'webp': '.webp'}[args.format.lower()]

    with tqdm(total=len(cr2_files), desc="Converting", unit="file") as pbar:
        for i, cr2_file in enumerate(cr2_files):
            # Determine output path with batching
            if input_path.is_file():
                output_file_path = Path(args.output)
            else:
                output_filename = cr2_file.name.replace(cr2_file.suffix, extension)
                if args.batch_size:
                    batch_num = (i // args.batch_size) + 1
                    batch_dir = output_path / f"batch_{batch_num:03d}"
                    batch_dir.mkdir(exist_ok=True)
                    output_file_path = batch_dir / output_filename
                else:
                    output_file_path = output_path / output_filename

            success, error = convert_cr2_to_image(cr2_file, output_file_path, args.format, args.quality, args.max_size)
            if success:
                success_count += 1
            else:
                error_log.append(error)

            pbar.update(1)

    # Write error log if there were errors
    if error_log:
        with open(error_log_path, 'w') as f:
            f.write("Conversion Errors:\n\n")
            for error in error_log:
                f.write(error + "\n")
        print(f"Errors logged to: {error_log_path}")

    print(f"Conversion complete. {success_count}/{len(cr2_files)} files converted successfully.")

if __name__ == '__main__':
    main()