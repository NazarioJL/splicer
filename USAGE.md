 Usage Guide

## Quick Start

### GUI Application
```bash
python main.py
```
or
```bash
splicer-gui
```

### Command Line Interface
```bash
# Basic usage
splicer image1.jpg image2.jpg output.jpg

# Advanced usage
splicer image1.jpg image2.jpg output.jpg --segments 8 --crop left --switch --quality 90
```

### Python API
```python
from splicer import splice, CropType

# Basic splicing
result = splice("image1.jpg", "image2.jpg", n=4)
result.save("output.jpg")

# Advanced splicing
result = splice(
    "image1.jpg", 
    "image2.jpg", 
    n=6, 
    crop=CropType.LEFT, 
    switch=True
)
result.save("output.png")
```

## Parameters Explained

### n (segments)
- Number of equal segments to divide each image into
- Higher values create more alternating strips
- Minimum value: 1

### crop (CropType)
- `CropType.RIGHT` or `"right"`: Crop from the right side of the larger image
- `CropType.LEFT` or `"left"`: Crop from the left side of the larger image
- Only applies when images have different widths

### switch
- `False` (default): Start with the first image
- `True`: Start with the second image
- Changes which image appears in the first segment

## Examples

### 4 Segments, No Switch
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

### Different Image Sizes
When images have different dimensions:
1. **Width**: The smaller width is used, larger image is cropped
2. **Height**: The larger height is used, smaller image is stretched
3. **Result**: Always has width = (smaller_width × 2)

## File Formats Supported
- Input: PNG, JPEG, GIF, BMP, TIFF
- Output: PNG, JPEG (with quality control)

## Tips
- Use PNG for lossless output
- Use JPEG with quality 85-95 for smaller file sizes
- Higher segment counts create finer alternating patterns
- Preview in GUI before saving to disk
