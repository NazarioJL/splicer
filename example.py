"""
Example script demonstrating the splicer functionality.

This script creates sample images and demonstrates various splicing
options to showcase the capabilities of the splicer package.
"""

import os

from PIL import Image

from splicer import CropType
from splicer import splice


def create_sample_images():
    """
    Create sample images for demonstration.

    Generates two gradient images (red and blue) that can be used
    to demonstrate the splicing functionality.

    :creates: sample1.png - Red gradient image
    :creates: sample2.png - Blue gradient image
    """
    # Create a red gradient image
    img1 = Image.new("RGB", (200, 100))
    pixels1 = img1.load()
    for x in range(200):
        for y in range(100):
            red_value = int((x / 200) * 255)
            pixels1[x, y] = (red_value, 0, 0)

    # Create a blue gradient image
    img2 = Image.new("RGB", (200, 100))
    pixels2 = img2.load()
    for x in range(200):
        for y in range(100):
            blue_value = int((x / 200) * 255)
            pixels2[x, y] = (0, 0, blue_value)

    img1.save("sample1.png")
    img2.save("sample2.png")
    print("Created sample1.png and sample2.png")


def demonstrate_splicing():
    """
    Demonstrate different splicing options.

    Creates sample images if they don't exist and then generates
    multiple spliced examples showing different parameter combinations.

    :creates: splice_basic.png - Basic 4-segment splice
    :creates: splice_8segments.png - 8-segment splice
    :creates: splice_switched.png - 4-segment splice with switch
    :creates: splice_leftcrop.png - 6-segment splice with left crop
    """
    if not os.path.exists("sample1.png") or not os.path.exists("sample2.png"):
        create_sample_images()

    print("Demonstrating image splicing...")

    # Basic splice with 4 segments
    result1 = splice("sample1.png", "sample2.png", n=4)
    result1.save("splice_basic.png")
    print("Created splice_basic.png (4 segments)")

    # Splice with 8 segments
    result2 = splice("sample1.png", "sample2.png", n=8)
    result2.save("splice_8segments.png")
    print("Created splice_8segments.png (8 segments)")

    # Splice with switch (start with second image)
    result3 = splice("sample1.png", "sample2.png", n=4, switch=True)
    result3.save("splice_switched.png")
    print("Created splice_switched.png (4 segments, switched)")

    # Splice with left crop (if images were different sizes)
    result4 = splice("sample1.png", "sample2.png", n=6, crop=CropType.LEFT)
    result4.save("splice_leftcrop.png")
    print("Created splice_leftcrop.png (6 segments, left crop)")

    print("\nAll examples created! Open the PNG files to see the results.")
    print("You can also try the GUI with: python main.py")
    print("Or the CLI with: python -m splicer.cli sample1.png sample2.png output.png")


if __name__ == "__main__":
    demonstrate_splicing()
