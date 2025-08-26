#!/usr/bin/env python3
"""
Development scripts for the splicer project.

This module provides convenient commands for running common development
tasks like linting, formatting, testing, and verification.
"""

import subprocess
import sys


def run_command(cmd: list[str], description: str) -> bool:
    """
    Run a command and return success status.

    :param cmd: Command and arguments to execute
    :param description: Human-readable description of the command
    :returns: True if command succeeded, False otherwise
    """
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False


def lint():
    """
    Run ruff linting.

    :returns: True if linting passes, False otherwise
    """
    return run_command(["uv", "run", "ruff", "check", "."], "Linting with ruff")


def format_code():
    """
    Format code with ruff.

    :returns: True if formatting succeeds, False otherwise
    """
    return run_command(
        ["uv", "run", "ruff", "format", "."], "Formatting code with ruff"
    )


def test():
    """
    Run tests.

    :returns: True if all tests pass, False otherwise
    """
    return run_command(["uv", "run", "python", "-m", "pytest"], "Running tests")


def verify():
    """
    Run installation verification.

    :returns: True if verification passes, False otherwise
    """
    return run_command(
        ["uv", "run", "python", "verify_installation.py"], "Verifying installation"
    )


def all_checks():
    """
    Run all quality checks.

    Executes formatting, linting, testing, and verification in sequence
    and provides a summary of results.

    :returns: True if all checks pass, False otherwise
    """
    print("🚀 Running all quality checks...\n")

    checks = [
        ("Format", format_code),
        ("Lint", lint),
        ("Test", test),
        ("Verify", verify),
    ]

    results = []
    for name, func in checks:
        success = func()
        results.append((name, success))
        print()  # Add spacing between checks

    print("📊 Summary:")
    all_passed = True
    for name, success in results:
        status = "✅" if success else "❌"
        print(f"  {status} {name}")
        if not success:
            all_passed = False

    if all_passed:
        print("\n🎉 All checks passed!")
        return True
    else:
        print("\n💥 Some checks failed!")
        return False


def main():
    """
    Main entry point.

    Parses command line arguments and executes the requested development
    command (lint, format, test, verify, or all).

    :raises SystemExit: With code 0 on success, 1 on failure
    """
    if len(sys.argv) < 2:
        print("Usage: python scripts.py <command>")
        print("Commands: lint, format, test, verify, all")
        sys.exit(1)

    command = sys.argv[1]

    commands = {
        "lint": lint,
        "format": format_code,
        "test": test,
        "verify": verify,
        "all": all_checks,
    }

    if command not in commands:
        print(f"Unknown command: {command}")
        print(f"Available commands: {', '.join(commands.keys())}")
        sys.exit(1)

    success = commands[command]()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
