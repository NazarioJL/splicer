"""
Demonstration script for enhanced splicer features.

This script showcases the new enhanced features:
1. Image thumbnails in GUI
2. Detailed splice information
3. Enhanced GUI layout with tabs
"""

import os

from splicer import calculate_splice_info
from splicer import get_image_info
from splicer.core import CropType


def demonstrate_splice_info():
    """Demonstrate the calculate_splice_info function."""
    print("🔍 SPLICE INFORMATION DEMO")
    print("=" * 50)

    if not (os.path.exists("demo_wide.png") and os.path.exists("demo_tall.png")):
        print("Demo images not found. Please run demo_new_features.py first.")
        return

    # Test different scenarios
    scenarios = [
        {
            "name": "Basic 4 segments with right crop",
            "params": {"n": 4, "crop": CropType.RIGHT},
        },
        {
            "name": "6 segments with no crop",
            "params": {"n": 6, "crop": CropType.NONE},
        },
        {
            "name": "Custom slice widths (40px + 25px)",
            "params": {
                "n": 5,
                "crop": CropType.NONE,
                "slice_width1": 40,
                "slice_width2": 25,
            },
        },
    ]

    for scenario in scenarios:
        print(f"\n📊 {scenario['name']}:")
        print("-" * 40)

        try:
            info = calculate_splice_info(
                "demo_wide.png", "demo_tall.png", **scenario["params"]
            )

            # Display key information
            orig1 = info["original_dimensions"]["image1"]
            orig2 = info["original_dimensions"]["image2"]
            result = info["result_dimensions"]
            seg_info = info["segment_info"]

            print(
                f"Original sizes: {orig1['width']}×{orig1['height']} + {orig2['width']}×{orig2['height']}"
            )
            print(f"Result size: {result['width']}×{result['height']}")
            print(f"Segments: {seg_info['segments_requested']}")
            print(f"Image 1 segment width: {seg_info['image1']['segment_width']}px")
            print(f"Image 2 segment width: {seg_info['image2']['segment_width']}px")

            if info["crop_info"]["cropping_applied"]:
                crop1 = info["crop_info"]["pixels_cropped"]["image1"]
                crop2 = info["crop_info"]["pixels_cropped"]["image2"]
                print(f"Pixels cropped: Image1={crop1}px, Image2={crop2}px")
            else:
                print("No cropping applied")

        except Exception as e:
            print(f"Error: {e}")


def demonstrate_gui_features():
    """Demonstrate the enhanced GUI features."""
    print("\n🖼️  ENHANCED GUI FEATURES")
    print("=" * 50)

    print("""
The enhanced GUI now includes:

1. 📸 IMAGE THUMBNAILS:
   - Live thumbnails of selected images
   - Displays image dimensions and file info
   - Updates automatically when images are selected

2. 📊 SPLICE INFORMATION TAB:
   - Detailed calculation breakdown
   - Shows original vs working dimensions
   - Segment width information per image
   - Result dimensions preview
   - Crop information details

3. 🎛️  IMPROVED LAYOUT:
   - Paned window layout for better space usage
   - Thumbnails integrated with file selection
   - Real-time parameter updates
   - Enhanced visual organization

4. 📋 DETAILED INFORMATION:
   - File size, format, and color mode
   - Pixel-perfect segment calculations
   - Custom slice width validation
   - Comprehensive error handling

To see these features in action:
   python main.py

The GUI will show:
- Thumbnails of your selected images
- Real-time splice calculations
- Detailed parameter information
- Enhanced preview capabilities
""")


def test_image_info_function():
    """Test the get_image_info function with demo images."""
    print("\n📋 IMAGE INFO FUNCTION DEMO")
    print("=" * 50)

    test_files = ["demo_wide.png", "demo_tall.png"]

    for filename in test_files:
        if os.path.exists(filename):
            print(f"\n📄 {filename}:")
            try:
                info = get_image_info(filename)
                print(f"  Dimensions: {info['dimensions']}")
                print(f"  Color Mode: {info['mode']}")
                print(f"  Format: {info['format']}")
                print(f"  File Size: {info['file_size']}")
            except Exception as e:
                print(f"  Error: {e}")
        else:
            print(f"\n📄 {filename}: Not found")


def main():
    """
    Run all enhanced feature demonstrations.
    """
    print("🚀 ENHANCED SPLICER FEATURES DEMONSTRATION")
    print("=" * 60)

    test_image_info_function()
    demonstrate_splice_info()
    demonstrate_gui_features()

    print("\n" + "=" * 60)
    print("🎉 ENHANCED FEATURES DEMONSTRATION COMPLETE!")
    print("=" * 60)

    print("""
Next steps:
1. Run 'python main.py' to see the enhanced GUI
2. Try the new splice information tab
3. Notice the image thumbnails and detailed info
4. Experiment with different parameters to see real-time updates
""")


if __name__ == "__main__":
    main()
