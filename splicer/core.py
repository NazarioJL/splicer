"""
Core image splicing functionality.

This module provides the main splicing algorithm and supporting types
for combining two images by alternating segments.
"""

import os

from enum import Enum
from typing import TypedDict

from PIL import Image


class DimensionsDict(TypedDict):
    width: int
    height: int


class ImageDimensionsDict(TypedDict):
    image1: DimensionsDict
    image2: DimensionsDict


class WorkingDimensionsDict(TypedDict):
    image1: DimensionsDict
    image2: DimensionsDict


class SegmentInfoPerImageDict(TypedDict):
    segment_width: int
    segments_that_fit: int
    remainder_pixels: int
    custom_width: bool


class SegmentInfoDict(TypedDict):
    segments_requested: int
    image1: SegmentInfoPerImageDict
    image2: SegmentInfoPerImageDict


class ResultDimensionsDict(TypedDict):
    width: int
    height: int


class PixelsCroppedDict(TypedDict):
    image1: int
    image2: int


class CropInfoDict(TypedDict):
    crop_type: str  # Assuming CropType is an Enum, using str here
    cropping_applied: bool
    pixels_cropped: PixelsCroppedDict


class SpliceInfo(TypedDict):
    original_dimensions: ImageDimensionsDict
    working_dimensions: WorkingDimensionsDict
    segment_info: SegmentInfoDict
    result_dimensions: ResultDimensionsDict
    crop_info: CropInfoDict


class ImageInfo(TypedDict):
    filename: str
    dimensions: str
    width: int
    height: int
    mode: str
    format: str
    file_size: str
    file_size_bytes: int


class CropType(Enum):
    """
    Enum for crop direction when images have different widths.

    :cvar LEFT: Crop from the left side of the larger image
    :cvar RIGHT: Crop from the right side of the larger image
    :cvar NONE: Do not crop images, use original dimensions
    """

    LEFT = "left"
    RIGHT = "right"
    NONE = "none"


def splice(
    image1_path: str | os.PathLike,
    image2_path: str | os.PathLike,
    n: int,
    crop: CropType = CropType.RIGHT,
    switch: bool = False,
    slice_width1: int | None = None,
    slice_width2: int | None = None,
) -> Image.Image:
    """
    Splice two images together by alternating segments.

    This function takes two images and combines them by dividing each into
    segments and alternating between them to create a final image. Each
    segment maintains equal width within its source image.

    :param image1_path: Path to the first image file
    :param image2_path: Path to the second image file
    :param n: Number of equal segments to split images into
    :param crop: Direction to crop the larger image when widths differ, or NONE for no cropping
    :param switch: If True, start with the second image instead of the first
    :param slice_width1: Custom width for segments from first image (pixels)
    :param slice_width2: Custom width for segments from second image (pixels)
    :returns: PIL Image object of the spliced result
    :raises ValueError: If n is less than 1 or slice widths are invalid
    :raises FileNotFoundError: If either image file doesn't exist
    :raises ValueError: If files are not valid images or other processing errors occur
    """
    if n < 1:
        raise ValueError("Number of segments (n) must be at least 1")

    # Load images
    try:
        img1 = Image.open(image1_path).convert("RGB")
        img2 = Image.open(image2_path).convert("RGB")
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Image file not found: {e}") from e
    except Exception as e:
        raise ValueError(f"Error loading images: {e}") from e

    # Get original dimensions
    width1, height1 = img1.size
    width2, height2 = img2.size

    # Determine target height (use the larger height)
    target_height = max(height1, height2)

    # Handle cropping logic
    if crop == CropType.NONE:
        # No cropping - use original widths
        work_width1 = width1
        work_width2 = width2
    else:
        # Crop to same width
        target_width = min(width1, width2)

        if width1 != width2:
            if width1 > width2:
                # Crop img1
                if crop == CropType.LEFT:
                    img1 = img1.crop((width1 - target_width, 0, width1, height1))
                else:  # CropType.RIGHT
                    img1 = img1.crop((0, 0, target_width, height1))
            else:
                # Crop img2
                if crop == CropType.LEFT:
                    img2 = img2.crop((width2 - target_width, 0, width2, height2))
                else:  # CropType.RIGHT
                    img2 = img2.crop((0, 0, target_width, height2))

        work_width1 = work_width2 = target_width

    # Resize images to same height if needed
    if height1 != target_height:
        img1 = img1.resize((work_width1, target_height), Image.Resampling.LANCZOS)
    if height2 != target_height:
        img2 = img2.resize((work_width2, target_height), Image.Resampling.LANCZOS)

    # Calculate segment widths
    if slice_width1 is not None:
        if slice_width1 <= 0 or slice_width1 > work_width1:
            raise ValueError(f"slice_width1 must be between 1 and {work_width1}")
        segment_width1 = slice_width1
    else:
        segment_width1 = work_width1 // n
        remainder1 = work_width1 % n

    if slice_width2 is not None:
        if slice_width2 <= 0 or slice_width2 > work_width2:
            raise ValueError(f"slice_width2 must be between 1 and {work_width2}")
        segment_width2 = slice_width2
    else:
        segment_width2 = work_width2 // n
        remainder2 = work_width2 % n

    # Calculate result width
    if slice_width1 is not None or slice_width2 is not None:
        # Custom slice widths - result width is sum of all segments
        result_width = n * (segment_width1 + segment_width2)
    else:
        # Equal segments - result width is sum of original working widths
        result_width = work_width1 + work_width2

    # Create result image
    result = Image.new("RGB", (result_width, target_height))

    # Splice images
    current_x = 0

    for i in range(n):
        # Calculate actual segment widths (distribute remainder for equal segments)
        if slice_width1 is None:
            actual_segment_width1 = segment_width1 + (1 if i < remainder1 else 0)
            segment_start1 = sum(
                segment_width1 + (1 if j < remainder1 else 0) for j in range(i)
            )
        else:
            actual_segment_width1 = segment_width1
            segment_start1 = i * segment_width1

        if slice_width2 is None:
            actual_segment_width2 = segment_width2 + (1 if i < remainder2 else 0)
            segment_start2 = sum(
                segment_width2 + (1 if j < remainder2 else 0) for j in range(i)
            )
        else:
            actual_segment_width2 = segment_width2
            segment_start2 = i * segment_width2

        # Determine which image to use first for this segment
        if switch:
            first_img, first_start, first_width = (
                img2,
                segment_start2,
                actual_segment_width2,
            )
            second_img, second_start, second_width = (
                img1,
                segment_start1,
                actual_segment_width1,
            )
        else:
            first_img, first_start, first_width = (
                img1,
                segment_start1,
                actual_segment_width1,
            )
            second_img, second_start, second_width = (
                img2,
                segment_start2,
                actual_segment_width2,
            )

        # Extract and paste first segment
        if first_start + first_width <= first_img.width:
            first_segment = first_img.crop(
                (first_start, 0, first_start + first_width, target_height)
            )
            result.paste(first_segment, (current_x, 0))
            current_x += first_width

        # Extract and paste second segment
        if second_start + second_width <= second_img.width:
            second_segment = second_img.crop(
                (second_start, 0, second_start + second_width, target_height)
            )
            result.paste(second_segment, (current_x, 0))
            current_x += second_width

    return result


def get_image_info(image_path: str | os.PathLike) -> ImageInfo:
    """
    Get information about an image file.

    :param image_path: Path to the image file
    :returns: Dictionary containing image information
    :raises FileNotFoundError: If image file doesn't exist
    :raises ValueError: If file is not a valid image
    """
    try:
        with Image.open(image_path) as img:
            # Get file size in bytes
            file_size = os.path.getsize(image_path)

            # Format file size
            if file_size < 1024:
                size_str = f"{file_size} B"
            elif file_size < 1024 * 1024:
                size_str = f"{file_size / 1024:.1f} KB"
            else:
                size_str = f"{file_size / (1024 * 1024):.1f} MB"

            return {
                "filename": os.path.basename(image_path),
                "dimensions": f"{img.width} × {img.height}",
                "width": img.width,
                "height": img.height,
                "mode": img.mode,
                "format": img.format or "Unknown",
                "file_size": size_str,
                "file_size_bytes": file_size,
            }
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Image file not found: {e}") from e
    except Exception as e:
        raise ValueError(f"Error reading image info: {e}") from e


def calculate_splice_info(
    image1_path: str | os.PathLike,
    image2_path: str | os.PathLike,
    n: int,
    crop: CropType = CropType.RIGHT,
    slice_width1: int | None = None,
    slice_width2: int | None = None,
) -> SpliceInfo:
    """
    Calculate detailed information about a splice operation without performing it.

    :param image1_path: Path to the first image file
    :param image2_path: Path to the second image file
    :param n: Number of segments
    :param crop: Crop type
    :param slice_width1: Custom width for first image segments
    :param slice_width2: Custom width for second image segments
    :returns: a dictionary containing splice calculation details
    :raises FileNotFoundError: If either image file doesn't exist
    :raises ValueError: If parameters are invalid
    """
    if n < 1:
        raise ValueError("Number of segments (n) must be at least 1")

    # Load images to get dimensions
    try:
        with Image.open(image1_path) as img1, Image.open(image2_path) as img2:
            width1, height1 = img1.size
            width2, height2 = img2.size
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Image file not found: {e}") from e
    except Exception as e:
        raise ValueError(f"Error loading images: {e}") from e

    # Calculate working dimensions after cropping
    target_height = max(height1, height2)

    if crop == CropType.NONE:
        work_width1 = width1
        work_width2 = width2
    else:
        target_width = min(width1, width2)
        work_width1 = work_width2 = target_width

    # Calculate segment widths
    if slice_width1 is not None:
        if slice_width1 <= 0 or slice_width1 > work_width1:
            raise ValueError(f"slice_width1 must be between 1 and {work_width1}")
        segment_width1 = slice_width1
        segments_fit1 = work_width1 // slice_width1
        remainder1 = 0
    else:
        segment_width1 = work_width1 // n
        remainder1 = work_width1 % n
        segments_fit1 = n

    if slice_width2 is not None:
        if slice_width2 <= 0 or slice_width2 > work_width2:
            raise ValueError(f"slice_width2 must be between 1 and {work_width2}")
        segment_width2 = slice_width2
        segments_fit2 = work_width2 // slice_width2
        remainder2 = 0
    else:
        segment_width2 = work_width2 // n
        remainder2 = work_width2 % n
        segments_fit2 = n

    # Calculate result dimensions
    if slice_width1 is not None or slice_width2 is not None:
        result_width = n * (segment_width1 + segment_width2)
    else:
        result_width = work_width1 + work_width2

    return {
        "original_dimensions": {
            "image1": {"width": width1, "height": height1},
            "image2": {"width": width2, "height": height2},
        },
        "working_dimensions": {
            "image1": {"width": work_width1, "height": target_height},
            "image2": {"width": work_width2, "height": target_height},
        },
        "segment_info": {
            "segments_requested": n,
            "image1": {
                "segment_width": segment_width1,
                "segments_that_fit": segments_fit1,
                "remainder_pixels": remainder1,
                "custom_width": slice_width1 is not None,
            },
            "image2": {
                "segment_width": segment_width2,
                "segments_that_fit": segments_fit2,
                "remainder_pixels": remainder2,
                "custom_width": slice_width2 is not None,
            },
        },
        "result_dimensions": {
            "width": result_width,
            "height": target_height,
        },
        "crop_info": {
            "crop_type": crop.value,
            "cropping_applied": crop != CropType.NONE and width1 != width2,
            "pixels_cropped": {
                "image1": max(0, width1 - work_width1),
                "image2": max(0, width2 - work_width2),
            },
        },
    }
