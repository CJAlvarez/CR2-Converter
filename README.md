# CR2 to HEIC/PNG/WebP Converter

A Python script to convert Canon CR2 raw image files to HEIC, PNG, or WebP format efficiently with batch processing and advanced compression options.

## Features

- Converts CR2 files to HEIC, PNG, or WebP formats
- Batch processing of directories with progress bar
- Recursive processing of subdirectories
- Batch grouping into folders with configurable file limits
- Organize existing images into batch folders
- Adjustable compression quality (1-100%)
- Automatic quality adjustment for maximum file size limits
- Error logging to file (continues processing on errors)
- Preserves image quality with camera white balance
- Command-line interface

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic conversion:
```bash
python main.py /path/to/input.cr2 /path/to/output.heic
```

### Convert directory to WebP with custom quality:
```bash
python main.py /path/to/input_directory /path/to/output_directory --format webp --quality 80
```

### Convert with batch grouping (50 files per folder):
```bash
python main.py /path/to/input_directory /path/to/output_directory --batch-size 50
```

### Convert with maximum file size limit (500KB):
```bash
python main.py /path/to/input_directory /path/to/output_directory --max-size 512000
```

### Full example with all options:
```bash
python main.py /path/to/input_directory /path/to/output_directory \
  --format webp \
  --quality 85 \
  --max-size 1024000 \
  --batch-size 100 \
  --recursive
```

### Organize existing images by batch size:
```bash
python main.py /path/to/images_directory --organize --batch-size 50
```

### Options:
- `--format, -f`: Output format (heic, png, webp) - default: heic
- `--quality, -q`: Compression quality (1-100) - default: 90
- `--max-size, -s`: Maximum file size in bytes (auto-adjusts quality)
- `--batch-size, -b`: Group files into folders with max N files per folder
- `--recursive, -r`: Process subdirectories recursively
- `--organize`: Organize existing images in input directory by date instead of converting

## Notes

- **HEIC**: Better compression than JPEG while maintaining quality
- **PNG**: Lossless compression, results in larger files but perfect quality
- **WebP**: Modern format with excellent compression and quality balance
- The script uses camera white balance for accurate colors
- Progress bar shows conversion progress in real-time
- Errors are logged to `conversion_errors.txt` in the output directory
- Batch folders are named `batch_001`, `batch_002`, etc.
- Organization creates batch folders with the specified number of files per folder
- Quality is automatically reduced if `--max-size` is exceeded

## Dependencies

- `rawpy`: For reading CR2 raw files
- `Pillow`: Image processing and format support
- `pillow-heif`: HEIC format support
- `tqdm`: Progress bar display