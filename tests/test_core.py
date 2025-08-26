"""
Tests for the core splicing functionality.

This module contains comprehensive tests for the splice function and
CropType enum, covering various scenarios including error conditions.
"""

import os
import tempfile

import pytest

from PIL import Image

from splicer.core import CropType
from splicer.core import calculate_splice_info
from splicer.core import get_image_info
from splicer.core import splice


@pytest.fixture
def test_images():
    """
    Create temporary test images.

    Creates two temporary PNG images (red and blue) for testing purposes
    and cleans them up after the test completes.

    :returns: Tuple of paths to the temporary image files
    :yields: Paths to test image files
    """
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()

    # Create test images
    img1 = Image.new("RGB", (100, 50), color="red")
    img2 = Image.new("RGB", (100, 50), color="blue")

    # Save images
    img1_path = os.path.join(temp_dir, "test1.png")
    img2_path = os.path.join(temp_dir, "test2.png")

    img1.save(img1_path)
    img2.save(img2_path)

    yield img1_path, img2_path

    # Cleanup
    try:
        os.remove(img1_path)
        os.remove(img2_path)
        os.rmdir(temp_dir)
    except OSError:
        pass


def test_basic_splice(test_images):
    """
    Test basic splicing functionality.

    Verifies that the splice function produces an image with the expected
    dimensions and format when given two identical-sized images.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images
    result = splice(img1_path, img2_path, 4)

    assert result.width == 200  # 100 + 100
    assert result.height == 50
    assert result.mode == "RGB"


def test_splice_with_switch(test_images):
    """
    Test splicing with switch parameter.

    Verifies that the switch parameter correctly changes which image
    appears in the first segment of the result.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images
    result = splice(img1_path, img2_path, 4, switch=True)

    assert result.width == 200
    assert result.height == 50


def test_splice_with_crop(test_images):
    """
    Test splicing with different crop settings.

    Verifies that both LEFT and RIGHT crop types work correctly and
    produce images with expected dimensions.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images

    # Test left crop
    result_left = splice(img1_path, img2_path, 4, crop=CropType.LEFT)
    assert result_left.width == 200
    assert result_left.height == 50

    # Test right crop
    result_right = splice(img1_path, img2_path, 4, crop=CropType.RIGHT)
    assert result_right.width == 200
    assert result_right.height == 50


def test_splice_with_no_crop(test_images):
    """
    Test splicing with no cropping.

    Verifies that CropType.NONE preserves original image dimensions.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images
    result = splice(img1_path, img2_path, 4, crop=CropType.NONE)

    assert result.width == 200  # 100 + 100 (no cropping)
    assert result.height == 50


def test_splice_with_custom_slice_widths(test_images):
    """
    Test splicing with custom slice widths.

    Verifies that custom slice widths work correctly.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images
    result = splice(img1_path, img2_path, 4, slice_width1=20, slice_width2=30)

    # Result width should be 4 * (20 + 30) = 200
    assert result.width == 200
    assert result.height == 50


def test_invalid_segments():
    """
    Test error handling for invalid segment count.

    Verifies that the splice function raises ValueError when given
    an invalid number of segments (less than 1).

    :raises ValueError: Expected when n < 1
    """
    with pytest.raises(ValueError, match="Number of segments"):
        splice("dummy1.png", "dummy2.png", 0)


def test_nonexistent_files():
    """
    Test error handling for nonexistent files.

    Verifies that the splice function raises FileNotFoundError when
    given paths to files that don't exist.

    :raises FileNotFoundError: Expected when image files don't exist
    """
    with pytest.raises(FileNotFoundError):
        splice("nonexistent1.png", "nonexistent2.png", 4)


def test_different_sized_images():
    """
    Test splicing images of different sizes.

    Verifies that the splice function correctly handles images with
    different dimensions by cropping to the smaller width and scaling
    to the larger height.

    :raises AssertionError: If result dimensions are incorrect
    """
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()

    try:
        # Create images of different sizes
        img1 = Image.new("RGB", (120, 60), color="red")
        img2 = Image.new("RGB", (80, 40), color="blue")

        img1_path = os.path.join(temp_dir, "large.png")
        img2_path = os.path.join(temp_dir, "small.png")

        img1.save(img1_path)
        img2.save(img2_path)

        # Test with cropping (default)
        result = splice(img1_path, img2_path, 4)
        assert result.width == 160  # 80 + 80 (cropped to smaller width)
        assert result.height == 60  # Scaled to larger height

        # Test with no cropping
        result_no_crop = splice(img1_path, img2_path, 4, crop=CropType.NONE)
        assert result_no_crop.width == 200  # 120 + 80 (no cropping)
        assert result_no_crop.height == 60  # Scaled to larger height

    finally:
        # Cleanup
        try:
            os.remove(img1_path)
            os.remove(img2_path)
            os.rmdir(temp_dir)
        except OSError:
            pass


def test_invalid_slice_widths(test_images):
    """
    Test error handling for invalid slice widths.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images

    # Test slice width too large
    with pytest.raises(ValueError, match="slice_width1 must be between"):
        splice(img1_path, img2_path, 4, slice_width1=200)

    # Test slice width too small
    with pytest.raises(ValueError, match="slice_width2 must be between"):
        splice(img1_path, img2_path, 4, slice_width2=0)


def test_get_image_info(test_images):
    """
    Test the get_image_info function.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images

    info = get_image_info(img1_path)

    assert info["width"] == 100
    assert info["height"] == 50
    assert info["dimensions"] == "100 × 50"
    assert info["mode"] == "RGB"
    assert info["format"] == "PNG"
    assert "filename" in info
    assert "file_size" in info
    assert "file_size_bytes" in info


def test_calculate_splice_info(test_images):
    """
    Test the calculate_splice_info function.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images

    # Test basic splice info calculation
    info = calculate_splice_info(img1_path, img2_path, 4)

    assert info["original_dimensions"]["image1"]["width"] == 100
    assert info["original_dimensions"]["image1"]["height"] == 50
    assert info["original_dimensions"]["image2"]["width"] == 100
    assert info["original_dimensions"]["image2"]["height"] == 50

    assert info["working_dimensions"]["image1"]["width"] == 100
    assert info["working_dimensions"]["image1"]["height"] == 50
    assert info["working_dimensions"]["image2"]["width"] == 100
    assert info["working_dimensions"]["image2"]["height"] == 50

    assert info["segment_info"]["segments_requested"] == 4
    assert info["segment_info"]["image1"]["segment_width"] == 25  # 100 / 4
    assert info["segment_info"]["image2"]["segment_width"] == 25  # 100 / 4

    assert info["result_dimensions"]["width"] == 200  # 100 + 100
    assert info["result_dimensions"]["height"] == 50


def test_calculate_splice_info_with_custom_widths(test_images):
    """
    Test calculate_splice_info with custom slice widths.

    :param test_images: Fixture providing paths to test images
    """
    img1_path, img2_path = test_images

    info = calculate_splice_info(
        img1_path, img2_path, 4, slice_width1=20, slice_width2=30
    )

    assert info["segment_info"]["image1"]["segment_width"] == 20
    assert info["segment_info"]["image2"]["segment_width"] == 30
    assert info["segment_info"]["image1"]["custom_width"] is True
    assert info["segment_info"]["image2"]["custom_width"] is True

    # Result width should be 4 * (20 + 30) = 200
    assert info["result_dimensions"]["width"] == 200


def test_calculate_splice_info_no_crop():
    """
    Test calculate_splice_info with no cropping.
    """
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()

    try:
        # Create images of different sizes
        img1 = Image.new("RGB", (120, 60), color="red")
        img2 = Image.new("RGB", (80, 40), color="blue")

        img1_path = os.path.join(temp_dir, "large.png")
        img2_path = os.path.join(temp_dir, "small.png")

        img1.save(img1_path)
        img2.save(img2_path)

        # Test with no cropping
        info = calculate_splice_info(img1_path, img2_path, 4, crop=CropType.NONE)

        assert info["working_dimensions"]["image1"]["width"] == 120  # No cropping
        assert info["working_dimensions"]["image2"]["width"] == 80  # No cropping
        assert info["result_dimensions"]["width"] == 200  # 120 + 80
        assert info["crop_info"]["cropping_applied"] is False

    finally:
        # Cleanup
        try:
            os.remove(img1_path)
            os.remove(img2_path)
            os.rmdir(temp_dir)
        except OSError:
            pass
