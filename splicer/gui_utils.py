"""
GUI utility functions for the image splicer.

This module provides helper functions for the GUI including thumbnail creation
and information display formatting.
"""

import tkinter as tk

from tkinter import ttk

from PIL import Image
from PIL import ImageTk


def create_thumbnail(
    image_path: str, max_size: tuple[int, int] = (150, 150)
) -> ImageTk.PhotoImage | None:
    """
    Create a thumbnail image for display in the GUI.

    :param image_path: Path to the image file
    :param max_size: Maximum size for the thumbnail (width, height)
    :returns: PhotoImage object for tkinter display, or None if error
    """
    try:
        with Image.open(image_path) as img:
            # Calculate thumbnail size maintaining aspect ratio
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
    except Exception:
        return None


def format_splice_info(splice_info: dict) -> str:
    """
    Format splice information for display in the GUI.

    :param splice_info: Dictionary containing splice calculation details
    :returns: Formatted string for display
    """
    if not splice_info:
        return "No splice information available"

    lines = []

    # Original dimensions
    orig1 = splice_info["original_dimensions"]["image1"]
    orig2 = splice_info["original_dimensions"]["image2"]
    lines.append("ORIGINAL DIMENSIONS:")
    lines.append(f"  Image 1: {orig1['width']} × {orig1['height']} pixels")
    lines.append(f"  Image 2: {orig2['width']} × {orig2['height']} pixels")
    lines.append("")

    # Working dimensions (after cropping)
    work1 = splice_info["working_dimensions"]["image1"]
    work2 = splice_info["working_dimensions"]["image2"]
    lines.append("WORKING DIMENSIONS (after cropping/scaling):")
    lines.append(f"  Image 1: {work1['width']} × {work1['height']} pixels")
    lines.append(f"  Image 2: {work2['width']} × {work2['height']} pixels")
    lines.append("")

    # Crop information
    crop_info = splice_info["crop_info"]
    lines.append("CROP INFORMATION:")
    lines.append(f"  Crop type: {crop_info['crop_type']}")
    lines.append(
        f"  Cropping applied: {'Yes' if crop_info['cropping_applied'] else 'No'}"
    )
    if crop_info["cropping_applied"]:
        crop1 = crop_info["pixels_cropped"]["image1"]
        crop2 = crop_info["pixels_cropped"]["image2"]
        if crop1 > 0:
            lines.append(f"  Image 1 cropped: {crop1} pixels")
        if crop2 > 0:
            lines.append(f"  Image 2 cropped: {crop2} pixels")
    lines.append("")

    # Segment information
    seg_info = splice_info["segment_info"]
    lines.append("SEGMENT INFORMATION:")
    lines.append(f"  Segments requested: {seg_info['segments_requested']}")

    seg1 = seg_info["image1"]
    seg2 = seg_info["image2"]

    lines.append("  Image 1 segments:")
    lines.append(f"    Width per segment: {seg1['segment_width']} pixels")
    lines.append(f"    Segments that fit: {seg1['segments_that_fit']}")
    if seg1["remainder_pixels"] > 0:
        lines.append(
            f"    Remainder pixels: {seg1['remainder_pixels']} (distributed across first segments)"
        )
    lines.append(f"    Custom width: {'Yes' if seg1['custom_width'] else 'No'}")

    lines.append("  Image 2 segments:")
    lines.append(f"    Width per segment: {seg2['segment_width']} pixels")
    lines.append(f"    Segments that fit: {seg2['segments_that_fit']}")
    if seg2["remainder_pixels"] > 0:
        lines.append(
            f"    Remainder pixels: {seg2['remainder_pixels']} (distributed across first segments)"
        )
    lines.append(f"    Custom width: {'Yes' if seg2['custom_width'] else 'No'}")
    lines.append("")

    # Result dimensions
    result = splice_info["result_dimensions"]
    lines.append("RESULT DIMENSIONS:")
    lines.append(f"  Output size: {result['width']} × {result['height']} pixels")

    return "\n".join(lines)


class ImageThumbnailFrame(ttk.Frame):
    """
    A frame that displays an image thumbnail with information.

    :param parent: Parent widget
    :param title: Title for the frame
    """

    def __init__(self, parent, title: str):
        super().__init__(parent)
        self.title = title
        self.thumbnail_photo = None
        self.setup_ui()

    def setup_ui(self):
        """Set up the thumbnail frame UI."""
        # Title
        title_label = ttk.Label(
            self, text=self.title, font=("TkDefaultFont", 10, "bold")
        )
        title_label.pack(pady=(0, 5))

        # Thumbnail container
        self.thumbnail_frame = ttk.Frame(self, relief="sunken", borderwidth=1)
        self.thumbnail_frame.pack(pady=(0, 5))

        # Thumbnail label
        self.thumbnail_label = ttk.Label(
            self.thumbnail_frame, text="No image selected", width=20, anchor="center"
        )
        self.thumbnail_label.pack(padx=10, pady=10)

        # Info text
        self.info_text = tk.Text(
            self, height=6, width=25, state="disabled", font=("TkDefaultFont", 8)
        )
        self.info_text.pack(fill="both", expand=True)

    def update_image(self, image_path: str, image_info: dict):
        """
        Update the thumbnail and information display.

        :param image_path: Path to the image file
        :param image_info: Dictionary containing image information
        """
        # Update thumbnail
        self.thumbnail_photo = create_thumbnail(image_path)
        if self.thumbnail_photo:
            self.thumbnail_label.config(image=self.thumbnail_photo, text="")
        else:
            self.thumbnail_label.config(image="", text="Failed to load image")

        # Update info text
        self.info_text.config(state="normal")
        self.info_text.delete(1.0, tk.END)

        info_lines = [
            f"File: {image_info['filename']}",
            f"Size: {image_info['dimensions']}",
            f"Width: {image_info['width']} px",
            f"Height: {image_info['height']} px",
            f"Mode: {image_info['mode']}",
            f"Format: {image_info['format']}",
            f"File Size: {image_info['file_size']}",
        ]

        self.info_text.insert(1.0, "\n".join(info_lines))
        self.info_text.config(state="disabled")

    def clear(self):
        """Clear the thumbnail and information."""
        self.thumbnail_photo = None
        self.thumbnail_label.config(image="", text="No image selected")
        self.info_text.config(state="normal")
        self.info_text.delete(1.0, tk.END)
        self.info_text.config(state="disabled")
