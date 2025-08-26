"""
Main entry point for the splicer application.

This module provides the main entry point that can launch either the GUI
or CLI interface based on command line arguments.
"""

import sys

from splicer.cli import app as cli_app
from splicer.gui import main as gui_main


def main():
    """
    Main entry point - launches GUI by default, CLI with --cli flag.

    The application defaults to launching the GUI interface. If the --cli
    flag is provided as the first argument, it launches the CLI instead.

    :raises SystemExit: When CLI processing completes or encounters errors
    """
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        # Remove the --cli flag and run CLI
        sys.argv.pop(1)
        cli_app()
    else:
        # Run GUI
        gui_main()


if __name__ == "__main__":
    main()
