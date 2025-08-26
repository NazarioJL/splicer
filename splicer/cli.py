"""
Command-line interface for the image splicer.

This module provides a typer-based CLI for splicing images from the command line
with support for all splicing parameters and output quality control.
"""

from pathlib import Path

import typer

from splicer.core import CropType
from splicer.core import splice

app = typer.Typer(
    help="Splice two images together by alternating segments",
    no_args_is_help=True,
)


@app.command()
def main(
    image1: Path = typer.Argument(..., help="Path to the first image"),
    image2: Path = typer.Argument(..., help="Path to the second image"),
    output: Path = typer.Argument(..., help="Output path for the spliced image"),
    n: int = typer.Option(
        4, "--segments", "-n", help="Number of segments to split images into"
    ),
    crop: str = typer.Option(
        "right",
        "--crop",
        "-c",
        help="Crop direction for larger image (left/right/none)",
    ),
    switch: bool = typer.Option(
        False, "--switch", "-s", help="Start with the second image instead of the first"
    ),
    quality: int = typer.Option(
        95, "--quality", "-q", help="JPEG quality (1-100, only for JPEG output)"
    ),
    slice_width1: int = typer.Option(
        None,
        "--slice-width1",
        help="Custom width for segments from first image (pixels)",
    ),
    slice_width2: int = typer.Option(
        None,
        "--slice-width2",
        help="Custom width for segments from second image (pixels)",
    ),
):
    """
    Splice two images together by alternating segments.

    This command takes two input images and creates a spliced output by
    alternating segments between them. The resulting image combines
    segments from both images.

    :param image1: Path to the first input image
    :param image2: Path to the second input image
    :param output: Path where the spliced image will be saved
    :param n: Number of segments to divide each image into
    :param crop: Direction to crop larger image ('left', 'right', or 'none')
    :param switch: Whether to start with the second image instead of first
    :param quality: JPEG quality setting (1-100, only affects JPEG output)
    :param slice_width1: Custom width for segments from first image
    :param slice_width2: Custom width for segments from second image
    :raises typer.Exit: If validation fails or processing encounters errors

    **Example:**
        splicer image1.jpg image2.jpg output.jpg --segments 6 --crop none --slice-width1 50 --slice-width2 30
    """
    # Validate inputs
    if not image1.exists():
        typer.echo(f"Error: First image '{image1}' not found", err=True)
        raise typer.Exit(1) from None

    if not image2.exists():
        typer.echo(f"Error: Second image '{image2}' not found", err=True)
        raise typer.Exit(1) from None

    if n < 1:
        typer.echo("Error: Number of segments must be at least 1", err=True)
        raise typer.Exit(1) from None

    if quality < 1 or quality > 100:
        typer.echo("Error: Quality must be between 1 and 100", err=True)
        raise typer.Exit(1) from None

    # Parse crop type
    try:
        crop_type = CropType(crop.lower())
    except ValueError:
        typer.echo(
            f"Error: Invalid crop type '{crop}'. Use 'left', 'right', or 'none'",
            err=True,
        )
        raise typer.Exit(1) from None

    # Create output directory if it doesn't exist
    output.parent.mkdir(parents=True, exist_ok=True)

    try:
        typer.echo(f"Splicing {image1} and {image2}...")

        # Build parameters display
        params = [f"Segments: {n}", f"Crop: {crop}", f"Switch: {switch}"]
        if slice_width1 is not None:
            params.append(f"Slice width 1: {slice_width1}px")
        if slice_width2 is not None:
            params.append(f"Slice width 2: {slice_width2}px")

        typer.echo(", ".join(params))

        # Perform splicing
        result = splice(
            image1,
            image2,
            n,
            crop=crop_type,
            switch=switch,
            slice_width1=slice_width1,
            slice_width2=slice_width2,
        )

        # Save result
        save_kwargs = {}
        if output.suffix.lower() in [".jpg", ".jpeg"]:
            save_kwargs["quality"] = quality
            save_kwargs["optimize"] = True

        result.save(output, **save_kwargs)

        typer.echo(f"✅ Spliced image saved to: {output}")
        typer.echo(f"   Dimensions: {result.width}x{result.height}")

    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(1) from e


if __name__ == "__main__":
    app()
