"""
Demonstration script for new splicer features.

This script showcases the new features added to the splicer:
1. CropType.NONE for no cropping
2. Custom slice widths for each image
3. Image information function
"""

import os

from PIL import Image

from splicer import CropType
from splicer import get_image_info
from splicer import splice


def create_demo_images():
    """
    Create demonstration images with different sizes.

    :creates: demo_wide.png - Wide image (300x100)
    :creates: demo_tall.png - Tall image (150x200)
    """
    print("Creating demonstration images...")

    # Create a wide image with gradient
    wide_img = Image.new("RGB", (300, 100))
    for x in range(300):
        for y in range(100):
            # Red to yellow gradient
            red = 255
            green = int(255 * x / 300)
            blue = 0
            wide_img.putpixel((x, y), (red, green, blue))

    wide_img.save("demo_wide.png")
    print("✓ Created demo_wide.png (300×100)")

    # Create a tall image with different gradient
    tall_img = Image.new("RGB", (150, 200))
    for x in range(150):
        for y in range(200):
            # Blue to cyan gradient
            red = 0
            green = int(255 * y / 200)
            blue = 255
            tall_img.putpixel((x, y), (red, green, blue))

    tall_img.save("demo_tall.png")
    print("✓ Created demo_tall.png (150×200)")


def demonstrate_image_info():
    """Demonstrate the get_image_info function."""
    print("\n" + "=" * 50)
    print("IMAGE INFORMATION DEMO")
    print("=" * 50)

    for filename in ["demo_wide.png", "demo_tall.png"]:
        if os.path.exists(filename):
            print(f"\nInformation for {filename}:")
            info = get_image_info(filename)

            print(f"  Filename: {info['filename']}")
            print(f"  Dimensions: {info['dimensions']}")
            print(f"  Color Mode: {info['mode']}")
            print(f"  Format: {info['format']}")
            print(f"  File Size: {info['file_size']}")


def demonstrate_crop_options():
    """Demonstrate different crop options."""
    print("\n" + "=" * 50)
    print("CROP OPTIONS DEMO")
    print("=" * 50)

    if not (os.path.exists("demo_wide.png") and os.path.exists("demo_tall.png")):
        print("Demo images not found. Creating them first...")
        create_demo_images()

    # Demonstrate different crop options
    crop_options = [
        (CropType.RIGHT, "crop_right.png", "Right crop (default)"),
        (CropType.LEFT, "crop_left.png", "Left crop"),
        (CropType.NONE, "crop_none.png", "No crop - preserve dimensions"),
    ]

    for crop_type, output_file, description in crop_options:
        print(f"\n{description}:")
        result = splice("demo_wide.png", "demo_tall.png", 4, crop=crop_type)
        result.save(output_file)
        print(f"  ✓ Saved {output_file} - Dimensions: {result.width}×{result.height}")


def demonstrate_custom_slice_widths():
    """Demonstrate custom slice widths."""
    print("\n" + "=" * 50)
    print("CUSTOM SLICE WIDTHS DEMO")
    print("=" * 50)

    if not (os.path.exists("demo_wide.png") and os.path.exists("demo_tall.png")):
        print("Demo images not found. Creating them first...")
        create_demo_images()

    # Demonstrate different slice width combinations
    slice_combinations = [
        (None, None, "auto_slices.png", "Auto-calculated slice widths"),
        (50, 30, "custom_50_30.png", "Custom: 50px from wide, 30px from tall"),
        (25, 25, "custom_25_25.png", "Custom: 25px from each image"),
        (75, 40, "custom_75_40.png", "Custom: 75px from wide, 40px from tall"),
    ]

    for width1, width2, output_file, description in slice_combinations:
        print(f"\n{description}:")
        result = splice(
            "demo_wide.png",
            "demo_tall.png",
            4,
            crop=CropType.NONE,  # Use no crop to show full effect
            slice_width1=width1,
            slice_width2=width2,
        )
        result.save(output_file)

        if width1 and width2:
            expected_width = 4 * (width1 + width2)
            print(
                f"  ✓ Saved {output_file} - Dimensions: {result.width}×{result.height}"
            )
            print(
                f"    Expected width: {expected_width}px (4 segments × ({width1} + {width2}))"
            )
        else:
            print(
                f"  ✓ Saved {output_file} - Dimensions: {result.width}×{result.height}"
            )


def demonstrate_combined_features():
    """Demonstrate combining multiple new features."""
    print("\n" + "=" * 50)
    print("COMBINED FEATURES DEMO")
    print("=" * 50)

    if not (os.path.exists("demo_wide.png") and os.path.exists("demo_tall.png")):
        print("Demo images not found. Creating them first...")
        create_demo_images()

    # Complex example combining multiple features
    print("\nComplex example: No crop + custom slices + switch:")
    result = splice(
        "demo_wide.png",
        "demo_tall.png",
        6,  # 6 segments
        crop=CropType.NONE,  # No cropping
        switch=True,  # Start with second image
        slice_width1=40,  # 40px from wide image
        slice_width2=20,  # 20px from tall image
    )

    result.save("combined_features.png")
    expected_width = 6 * (40 + 20)  # 6 * 60 = 360
    print(
        f"  ✓ Saved combined_features.png - Dimensions: {result.width}×{result.height}"
    )
    print(f"    Expected width: {expected_width}px (6 segments × (40 + 20))")
    print("    Features used: No crop, custom slice widths, switch order")


def main():
    """
    Run all demonstrations.

    Creates demo images and showcases all new features of the splicer.
    """
    print("🎨 SPLICER NEW FEATURES DEMONSTRATION")
    print("=" * 50)

    # Create demo images if they don't exist
    if not (os.path.exists("demo_wide.png") and os.path.exists("demo_tall.png")):
        create_demo_images()

    # Run all demonstrations
    demonstrate_image_info()
    demonstrate_crop_options()
    demonstrate_custom_slice_widths()
    demonstrate_combined_features()

    print("\n" + "=" * 50)
    print("🎉 DEMONSTRATION COMPLETE!")
    print("=" * 50)
    print("\nGenerated files:")

    output_files = [
        "demo_wide.png",
        "demo_tall.png",
        "crop_right.png",
        "crop_left.png",
        "crop_none.png",
        "auto_slices.png",
        "custom_50_30.png",
        "custom_25_25.png",
        "custom_75_40.png",
        "combined_features.png",
    ]

    for filename in output_files:
        if os.path.exists(filename):
            print(f"  ✓ {filename}")

    print("\nTry opening these images to see the different splicing effects!")
    print("You can also run the GUI to experiment interactively: python main.py")


if __name__ == "__main__":
    main()
