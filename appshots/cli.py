"""CLI entry point for appshots."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from appshots import __version__
from appshots.config import Config
from appshots.engine import run


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="appshots",
        description="Screenshot any web app for your README",
    )
    parser.add_argument(
        "-c", "--config",
        default="appshots.yml",
        help="Path to config file (default: ./appshots.yml)",
    )
    parser.add_argument(
        "--base-url",
        help="Override base URL from config",
    )
    parser.add_argument(
        "-o", "--output",
        help="Override output directory from config",
    )
    parser.add_argument(
        "--dark", action="store_true",
        help="Force dark mode",
    )
    parser.add_argument(
        "--install-browser", action="store_true",
        help="Install Chromium browser for Playwright and exit",
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"appshots {__version__}",
    )

    args = parser.parse_args()

    # Handle browser installation
    if args.install_browser:
        print("📦 Installing Chromium for Playwright...")
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            check=False,
        )
        sys.exit(result.returncode)

    # Load config
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"❌ Config file not found: {config_path}")
        print(f"   Create an appshots.yml in your project root.")
        print(f"   See: https://github.com/user/appshots#config-format")
        sys.exit(1)

    config = Config.from_file(config_path)

    # Apply CLI overrides
    if args.base_url:
        config.base_url = args.base_url
    if args.output:
        config.output_dir = args.output
    if args.dark:
        config.dark_mode = True

    # Run
    run(config)


if __name__ == "__main__":
    main()
