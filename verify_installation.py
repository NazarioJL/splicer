"""
Verify that the splicer installation is working correctly.

This script performs comprehensive checks to ensure all dependencies
are installed and the splicer package is functioning properly.
"""

import importlib.util
import sys


def check_dependencies():
    """
    Check if all required dependencies are available.

    Verifies that Pillow, typer, and tkinter are installed and accessible.

    :returns: List of missing dependencies
    """
    dependencies = {
        "PIL": "Pillow",
        "typer": "typer",
        "tkinter": "tkinter (usually built-in)",
    }

    missing = []

    for module, package in dependencies.items():
        try:
            if module == "PIL":
                import PIL

                print(f"✓ {package} - version {PIL.__version__}")
            elif module == "typer":
                import typer

                print(f"✓ {package} - version {typer.__version__}")
            elif module == "tkinter":
                import tkinter  # noqa: F401

                print(f"✓ {package} - available")
        except ImportError:
            print(f"✗ {package} - MISSING")
            missing.append(package)

    return missing


def check_splicer_modules():
    """
    Check if splicer modules can be imported.

    Attempts to import all main splicer modules to verify they
    are properly installed and accessible.

    :returns: True if all modules import successfully, False otherwise
    """
    modules = ["splicer", "splicer.core", "splicer.gui", "splicer.cli"]

    for module in modules:
        try:
            importlib.import_module(module)
            print(f"✓ {module} - OK")
        except ImportError as e:
            print(f"✗ {module} - FAILED: {e}")
            return False

    return True


def test_core_functionality():
    """
    Test basic splicing functionality.

    Creates temporary test images and performs a basic splice operation
    to verify that the core functionality works correctly.

    :returns: True if core functionality works, False otherwise
    """
    try:
        import os
        import tempfile

        from PIL import Image

        # Create temporary test images
        temp_dir = tempfile.mkdtemp()

        img1 = Image.new("RGB", (50, 25), color="red")
        img2 = Image.new("RGB", (50, 25), color="blue")

        img1_path = os.path.join(temp_dir, "test1.png")
        img2_path = os.path.join(temp_dir, "test2.png")

        img1.save(img1_path)
        img2.save(img2_path)

        # Test splicing
        from splicer.core import splice

        result = splice(img1_path, img2_path, n=2)

        # Verify result
        if result.size == (100, 25) and result.mode == "RGB":
            print("✓ Core splicing functionality - OK")
            success = True
        else:
            print(
                f"✗ Core splicing functionality - FAILED: unexpected result size {result.size}"
            )
            success = False

        # Cleanup
        os.unlink(img1_path)
        os.unlink(img2_path)
        os.rmdir(temp_dir)

        return success

    except Exception as e:
        print(f"✗ Core splicing functionality - FAILED: {e}")
        return False


def main():
    """
    Run all verification checks.

    Executes dependency checks, module import tests, and core functionality
    tests to provide a comprehensive verification of the installation.

    :returns: True if all checks pass, False otherwise
    """
    print("Verifying Splicer Installation")
    print("=" * 40)

    print("\n1. Checking dependencies...")
    missing_deps = check_dependencies()

    print("\n2. Checking splicer modules...")
    modules_ok = check_splicer_modules()

    print("\n3. Testing core functionality...")
    core_ok = test_core_functionality()

    print("\n" + "=" * 40)

    if missing_deps:
        print("❌ INSTALLATION INCOMPLETE")
        print(f"Missing dependencies: {', '.join(missing_deps)}")
        print("Run: pip install -e .")
        return False
    elif not modules_ok:
        print("❌ MODULE IMPORT FAILED")
        print("Check your Python path and installation.")
        return False
    elif not core_ok:
        print("❌ CORE FUNCTIONALITY FAILED")
        print("There may be an issue with the implementation.")
        return False
    else:
        print("✅ INSTALLATION VERIFIED")
        print("\nYou can now use:")
        print("  - GUI: python main.py")
        print("  - CLI: python -m splicer.cli --help")
        print("  - API: from splicer import splice, CropType")
        return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
