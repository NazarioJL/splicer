# Image Splicer

A Python application for splicing two images together by alternating segments. Includes both a graphical user interface (GUI) and command-line interface (CLI).

## Features

- **Image Splicing**: Combine two images by alternating segments
- **Flexible Parameters**: 
  - Adjustable number of segments
  - Crop direction for different-sized images (left/right/none)
  - Option to start with either image
  - Custom slice widths for each image
- **Enhanced GUI Interface**: 
  - **Image Thumbnails**: Live thumbnails with detailed file information
  - **Tabbed Layout**: Organized interface with separate tabs for different functions
  - **Splice Information**: Detailed calculation breakdown and parameter analysis
  - **Real-time Preview**: Live preview with scrollable canvas
- **Command-Line Interface**: Full CLI support for batch processing
- **Detailed Information**: Comprehensive image and splice parameter analysis
- **Multiple Formats**: Supports PNG, JPEG, GIF, BMP, and TIFF

## Installation

1. Clone or download this repository
2. Install dependencies using uv (recommended) or pip:
   ```bash
   # Using uv (recommended)
   uv sync
   
   # Or using pip
   pip install -e .
   ```

## Usage

### GUI Application

Launch the graphical interface:
```bash
python main.py
# or
splicer-gui
# or
python -m splicer.gui
```

The GUI provides:
- **Image Thumbnails**: Live thumbnails of selected images with detailed information
- **Tabbed Interface**: 
  - **Splice Images**: Main interface with thumbnails, parameters, and preview
  - **Image Information**: Detailed file information for both images
  - **Splice Information**: Comprehensive calculation breakdown and analysis
- **Enhanced Layout**: Paned window design for optimal space usage
- **Parameter Controls**:
  - Numeric spinner for segment count
  - Radio buttons for crop direction (left/right/none)
  - Checkbox for switching start image
  - Custom slice width controls for each image with validation
- **Real-time Updates**: Live preview and information updates as parameters change
- **Save Functionality**: Export spliced images in various formats

### Command Line Interface

Use the CLI for batch processing or scripting:
```bash
# Basic usage
splicer image1.jpg image2.jpg output.jpg

# With custom parameters
splicer image1.jpg image2.jpg output.jpg --segments 6 --crop none --switch

# With custom slice widths
splicer image1.jpg image2.jpg output.jpg --slice-width1 50 --slice-width2 30

# Show help
splicer --help
```

CLI Options:
- `--segments, -n`: Number of segments (default: 4)
- `--crop, -c`: Crop direction - "left", "right", or "none" (default: "right")
- `--switch, -s`: Start with second image instead of first
- `--quality, -q`: JPEG quality 1-100 (default: 95)
- `--slice-width1`: Custom width for segments from first image (pixels)
- `--slice-width2`: Custom width for segments from second image (pixels)

### Python API

Use the splicing function directly in your code:

```python
from splicer import splice, CropType, get_image_info, calculate_splice_info

# Basic splicing
result = splice("image1.jpg", "image2.jpg", n=4)
result.save("output.jpg")

# With custom parameters
result = splice(
    "image1.jpg", 
    "image2.jpg", 
    n=6, 
    crop=CropType.NONE,  # No cropping
    switch=True,
    slice_width1=50,     # Custom slice width for first image
    slice_width2=30      # Custom slice width for second image
)

# Get image information
info = get_image_info("image1.jpg")
print(f"Dimensions: {info['dimensions']}")
print(f"File size: {info['file_size']}")

# Calculate splice information without performing the operation
splice_info = calculate_splice_info(
    "image1.jpg", "image2.jpg", n=4, 
    crop=CropType.NONE, slice_width1=40, slice_width2=30
)
print(f"Result dimensions: {splice_info['result_dimensions']}")
print(f"Segment widths: {splice_info['segment_info']}")
```

## How It Works

1. **Loading**: Both images are loaded and converted to RGB
2. **Sizing**: Images are resized to have the same height (using the larger height)
3. **Cropping**: 
   - **left/right**: Larger image is cropped according to the crop parameter
   - **none**: No cropping, original dimensions preserved
4. **Segmentation**: Each image is divided into segments (equal width within each image)
5. **Splicing**: Segments are alternated to create the final image

## Cropping Options

- **right** (default): Crop from the right side of the larger image
- **left**: Crop from the left side of the larger image  
- **none**: No cropping - preserve original image dimensions

## Enhanced GUI Features

The enhanced GUI includes several powerful features for better user experience:

### Image Thumbnails
- **Live Thumbnails**: Automatically generated thumbnails of selected images
- **Detailed Information**: Shows filename, dimensions, color mode, format, and file size
- **Real-time Updates**: Thumbnails and information update immediately when images are selected

### Splice Information Tab
- **Calculation Breakdown**: Detailed analysis of splice parameters
- **Dimension Analysis**: Shows original vs working dimensions after cropping
- **Segment Information**: Per-image segment width calculations
- **Crop Details**: Information about pixels cropped and crop type applied
- **Result Preview**: Expected output dimensions before processing

### Enhanced Layout
- **Paned Window Design**: Optimal space usage with resizable panels
- **Organized Tabs**: Separate tabs for splicing, image info, and splice calculations
- **Integrated Controls**: Thumbnails and file selection in unified interface
- **Real-time Validation**: Parameter validation with immediate feedback

### Example Information Display
```
ORIGINAL DIMENSIONS:
  Image 1: 300 × 100 pixels
  Image 2: 150 × 200 pixels

WORKING DIMENSIONS (after cropping/scaling):
  Image 1: 150 × 200 pixels
  Image 2: 150 × 200 pixels

SEGMENT INFORMATION:
  Segments requested: 4
  Image 1 segments:
    Width per segment: 37 pixels
    Custom width: No
  Image 2 segments:
    Width per segment: 37 pixels
    Custom width: No

RESULT DIMENSIONS:
  Output size: 300 × 200 pixels
```

## Custom Slice Widths

You can specify custom widths for segments from each image:
- When custom widths are used, each segment maintains the specified width
- Result width = number of segments × (slice_width1 + slice_width2)
- If not specified, segments are automatically sized to divide the image equally

## Examples

### 4 Segments, No Switch, Equal Widths
```
Image1: [A][B][C][D]
Image2: [1][2][3][4]
Result: [A][1][B][2][C][3][D][4]
```

### 4 Segments, With Switch
```
Image1: [A][B][C][D]
Image2: [1][2][3][4]
Result: [1][A][2][B][3][C][4][D]
```

### Custom Slice Widths
```
Image1 (slice_width1=30): [A30][B30][C30][D30]
Image2 (slice_width2=20): [120][220][320][420]
Result: [A30][120][B30][220][C30][320][D30][420]
```

## Requirements

- Python 3.12+
- Pillow (PIL) for image processing
- Typer for CLI interface
- Tkinter for GUI (usually included with Python)

## Development

This project uses [uv](https://docs.astral.sh/uv/) for dependency management and [ruff](https://docs.astral.sh/ruff/) for linting and formatting.

### Setup Development Environment

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync

# Install development dependencies
uv sync --dev
```

### Development Commands

Use the included development script for common tasks:

```bash
# Run all quality checks (format, lint, test, verify)
python scripts.py all

# Individual commands
python scripts.py format    # Format code with ruff
python scripts.py lint      # Lint code with ruff
python scripts.py test      # Run tests with pytest
python scripts.py verify    # Verify installation
```

Or run commands directly with uv:

```bash
# Format code
uv run ruff format .

# Lint code
uv run ruff check .

# Run tests
uv run pytest

# Verify installation
uv run python verify_installation.py
```

### Running Examples

```bash
# Create sample images and test splicing
uv run python example.py

# Test CLI functionality
uv run splicer sample1.png sample2.png test_output.png --segments 8

# Test with no cropping and custom slice widths
uv run splicer sample1.png sample2.png test_custom.png --crop none --slice-width1 40 --slice-width2 60

# Demonstrate new features
uv run python demo_new_features.py

# Demonstrate enhanced GUI features
uv run python demo_enhanced_features.py
```

## License

This project is open source. See LICENSE file for details.