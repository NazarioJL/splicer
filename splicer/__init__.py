"""
Image splicing tool with GUI and CLI interfaces.

This package provides functionality to splice two images together by alternating
segments, with both graphical and command-line interfaces.
"""

from splicer.core import CropType
from splicer.core import calculate_splice_info
from splicer.core import get_image_info
from splicer.core import splice

__version__ = "0.1.0"
__all__ = ["splice", "CropType", "get_image_info", "calculate_splice_info"]
