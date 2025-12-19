#!/usr/bin/env python3
"""
Setup script for Playwright testing infrastructure.

This script installs Playwright browsers and sets up the testing environment
for the AI project controller test agent.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from typing import List, Optional


class PlaywrightSetup:
    """Setup class for Playwright testing infrastructure."""

    def __init__(self, base_dir: Optional[str] = None):
        """
        Initialize the setup.

        Args:
            base_dir: Base directory for the test agent (defaults to current directory)
        """
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent
        self.assets_dir = self.base_dir / "assets"
        self.config_file = self.base_dir / "playwright.config.py"

        print(f"Setting up Playwright infrastructure in: {self.base_dir}")

    def run_command(self, command: List[str], description: str) -> bool:
        """
        Run a command and return success status.

        Args:
            command: Command to run as list
            description: Description for logging

        Returns:
            bool: True if command succeeded
        """
        print(f"Running: {description}")
        print(f"Command: {' '.join(command)}")

        try:
            result = subprocess.run(
                command,
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                check=True
            )
            print(f"✓ {description} completed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ {description} failed:")
            print(f"Error: {e}")
            if e.stdout:
                print(f"Stdout: {e.stdout}")
            if e.stderr:
                print(f"Stderr: {e.stderr}")
            return False

    def install_playwright(self) -> bool:
        """Install Playwright and browsers."""
        print("\n=== Installing Playwright ===")

        # Install playwright package
        if not self.run_command(
            [sys.executable, "-m", "pip", "install", "playwright"],
            "Installing Playwright package"
        ):
            return False

        # Install browsers
        browsers = ["chromium", "firefox", "webkit"]
        for browser in browsers:
            if not self.run_command(
                [sys.executable, "-m", "playwright", "install", browser],
                f"Installing {browser} browser"
            ):
                print(f"Warning: Failed to install {browser}, continuing...")

        return True

    def create_assets_directory(self) -> bool:
        """Create the assets directory structure with test files."""
        print("\n=== Creating Assets Directory ===")

        try:
            # Create directory structure
            dirs = [
                self.assets_dir / "images",
                self.assets_dir / "videos",
                self.assets_dir / "documents",
                self.assets_dir / "invalid"
            ]

            for dir_path in dirs:
                dir_path.mkdir(parents=True, exist_ok=True)
                print(f"✓ Created directory: {dir_path}")

            # Create test files
            self._create_test_images()
            self._create_test_videos()
            self._create_test_documents()
            self._create_invalid_files()

            print("✓ Assets directory created successfully")
            return True

        except Exception as e:
            print(f"✗ Failed to create assets directory: {e}")
            return False

    def _create_test_images(self):
        """Create small test image files."""
        print("Creating test images...")

        # Create a simple 1x1 pixel PNG (minimal valid PNG)
        png_data = (
            b'\x89PNG\r\n\x1a\n'  # PNG signature
            b'\x00\x00\x00\rIHDR'  # IHDR chunk header
            b'\x00\x00\x00\x01\x00\x00\x00\x01'  # 1x1 dimensions
            b'\x08\x02\x00\x00\x00'  # bit depth, color type, etc.
            b'\x90wS\xde'  # CRC
            b'\x00\x00\x00\rIDAT'  # IDAT chunk header
            b'\x08\x99\x01\x01\x00\x00\x00'  # compressed data
            b'\xff\xff\x00\x00\x00\x01\x00\x01'  # more data
            b'\x00\x00\x00\x00IEND\xaeB`\x82'  # IEND chunk
        )

        # Create test PNG
        png_file = self.assets_dir / "images" / "test-image.png"
        with open(png_file, 'wb') as f:
            f.write(png_data)
        print(f"✓ Created: {png_file}")

        # Create a simple JPEG (minimal valid JPEG)
        jpg_data = (
            b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00'  # JPEG header
            b'\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x01\x01\x11\x00\x02\x11\x01'  # SOF0
            b'\x03\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00'  # DHT
            b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'  # Huffman tables
            b'\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00'  # SOS
            b'\x00\xff\xd9'  # EOI
        )

        # Create test JPG
        jpg_file = self.assets_dir / "images" / "test-image.jpg"
        with open(jpg_file, 'wb') as f:
            f.write(jpg_data)
        print(f"✓ Created: {jpg_file}")

        # Create a large dummy file (>10MB)
        large_file = self.assets_dir / "images" / "large-image.jpg"
        with open(large_file, 'wb') as f:
            # Write 10MB + 1 byte of zeros
            f.write(b'\x00' * (10 * 1024 * 1024 + 1))
        print(f"✓ Created large file: {large_file} ({large_file.stat().st_size} bytes)")

    def _create_test_videos(self):
        """Create small test video files."""
        print("Creating test videos...")

        # Create minimal MP4 file (this is a very basic MP4 structure)
        mp4_data = (
            b'\x00\x00\x00\x20ftypmp41\x00\x00\x00\x00mp41mp42iso2avc1iso6'  # ftyp box
            b'\x00\x00\x00\x08free'  # free box
            b'\x00\x00\x00\x08wide'  # wide box
        )

        mp4_file = self.assets_dir / "videos" / "test-video.mp4"
        with open(mp4_file, 'wb') as f:
            f.write(mp4_data)
        print(f"✓ Created: {mp4_file}")

        # Create minimal WebM file
        webm_data = (
            b'\x1a\x45\xdf\xa3'  # EBML header
            b'\x01\x00\x00\x00\x00\x00\x00\x00'  # EBML version
            b'\x42\x82\x84webm'  # DocType
        )

        webm_file = self.assets_dir / "videos" / "test-video.webm"
        with open(webm_file, 'wb') as f:
            f.write(webm_data)
        print(f"✓ Created: {webm_file}")

    def _create_test_documents(self):
        """Create small test document files."""
        print("Creating test documents...")

        # Create a minimal PDF
        pdf_data = (
            b'%PDF-1.4\n'  # PDF header
            b'1 0 obj\n'  # Object 1
            b'<<\n'
            b'/Type /Catalog\n'
            b'/Pages 2 0 R\n'
            b'>>\n'
            b'endobj\n'
            b'2 0 obj\n'  # Object 2
            b'<<\n'
            b'/Type /Pages\n'
            b'/Kids [3 0 R]\n'
            b'/Count 1\n'
            b'>>\n'
            b'endobj\n'
            b'3 0 obj\n'  # Object 3
            b'<<\n'
            b'/Type /Page\n'
            b'/Parent 2 0 R\n'
            b'/MediaBox [0 0 612 792]\n'
            b'/Contents 4 0 R\n'
            b'>>\n'
            b'endobj\n'
            b'4 0 obj\n'  # Object 4
            b'<<\n'
            b'/Length 44\n'
            b'>>\n'
            b'stream\n'
            b'BT\n'
            b'72 720 Td\n'
            b'/F1 12 Tf\n'
            b'(Test Document) Tj\n'
            b'ET\n'
            b'endstream\n'
            b'endobj\n'
            b'xref\n'
            b'0 5\n'
            b'0000000000 65535 f \n'
            b'0000000010 00000 n \n'
            b'0000000053 00000 n \n'
            b'0000000125 00000 n \n'
            b'0000000203 00000 n \n'
            b'trailer\n'
            b'<<\n'
            b'/Size 5\n'
            b'/Root 1 0 R\n'
            b'>>\n'
            b'startxref\n'
            b'329\n'
            b'%%EOF\n'
        )

        pdf_file = self.assets_dir / "documents" / "test-document.pdf"
        with open(pdf_file, 'wb') as f:
            f.write(pdf_data)
        print(f"✓ Created: {pdf_file}")

        # Create a simple DOCX (ZIP file with minimal structure)
        # For simplicity, just create a text file with .docx extension
        docx_file = self.assets_dir / "documents" / "test-document.docx"
        with open(docx_file, 'w') as f:
            f.write("This is a test document content.")
        print(f"✓ Created: {docx_file}")

    def _create_invalid_files(self):
        """Create invalid test files."""
        print("Creating invalid test files...")

        # Create a fake executable (just a text file with .exe extension)
        exe_file = self.assets_dir / "invalid" / "test-file.exe"
        with open(exe_file, 'w') as f:
            f.write("#!/bin/bash\necho 'This is not really an executable'")
        print(f"✓ Created: {exe_file}")

        # Create a fake ZIP file (just a text file with .zip extension)
        zip_file = self.assets_dir / "invalid" / "test-file.zip"
        with open(zip_file, 'w') as f:
            f.write("This is not a real ZIP file content.")
        print(f"✓ Created: {zip_file}")

    def create_playwright_config(self) -> bool:
        """Create the Playwright configuration file."""
        print("\n=== Creating Playwright Configuration ===")

        config_content = '''"""
Playwright configuration for AI Project Controller test agent.

This configuration sets up Playwright for automated testing of web interfaces
and browser-based functionality.
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Playwright configuration
def get_playwright_config():
    """Get Playwright configuration dictionary."""

    return {
        # Browser settings
        "browser_name": "chromium",  # Default browser
        "headless": True,  # Run in headless mode
        "slow_mo": 0,  # Slow down operations by ms

        # Viewport settings
        "viewport": {
            "width": 1280,
            "height": 720
        },

        # Timeout settings (in milliseconds)
        "timeouts": {
            "navigation": 30000,  # Page navigation timeout
            "action": 10000,      # Action timeout (click, type, etc.)
            "expect": 5000,       # Expect timeout
        },

        # Screenshot settings
        "screenshot": {
            "enabled": True,
            "mode": "only-on-failure",  # "always", "only-on-failure", "never"
            "full_page": True,
            "dir": str(BASE_DIR / "screenshots"),
        },

        # Video recording settings
        "video": {
            "enabled": False,  # Enable for debugging
            "mode": "retain-on-failure",  # "always", "retain-on-failure", "never"
            "dir": str(BASE_DIR / "videos"),
            "size": {
                "width": 1280,
                "height": 720
            }
        },

        # Test settings
        "test": {
            "workers": 1,  # Number of parallel workers
            "retries": 2,  # Number of retries on failure
            "timeout": 60000,  # Test timeout in ms
            "expect_timeout": 5000,  # Expect timeout in ms
        },

        # Base URL for tests
        "base_url": "http://localhost:8000",  # Default dev server URL

        # Test directories
        "test_dir": str(BASE_DIR / "tests"),
        "output_dir": str(BASE_DIR / "test-results"),

        # Asset directories
        "assets": {
            "images": str(BASE_DIR / "assets" / "images"),
            "videos": str(BASE_DIR / "assets" / "videos"),
            "documents": str(BASE_DIR / "assets" / "documents"),
            "invalid": str(BASE_DIR / "assets" / "invalid"),
        },

        # Report settings
        "reporter": [
            ["html", {"outputFolder": str(BASE_DIR / "playwright-report")}],
            ["json", {"outputFile": str(BASE_DIR / "test-results.json")}],
        ],

        # Global setup/teardown
        "global_setup": None,
        "global_teardown": None,

        # Project-specific settings
        "projects": [
            {
                "name": "chromium",
                "use": {
                    "browser_name": "chromium",
                    "headless": True,
                    "viewport": {"width": 1280, "height": 720},
                    "base_url": "http://localhost:8000",
                },
            },
            {
                "name": "firefox",
                "use": {
                    "browser_name": "firefox",
                    "headless": True,
                    "viewport": {"width": 1280, "height": 720},
                    "base_url": "http://localhost:8000",
                },
            },
            {
                "name": "webkit",
                "use": {
                    "browser_name": "webkit",
                    "headless": True,
                    "viewport": {"width": 1280, "height": 720},
                    "base_url": "http://localhost:8000",
                },
            },
        ],
    }


# Export configuration
playwright_config = get_playwright_config()

# For direct import
__all__ = ["playwright_config", "get_playwright_config"]
'''

        try:
            with open(self.config_file, 'w') as f:
                f.write(config_content)
            print(f"✓ Created Playwright config: {self.config_file}")
            return True
        except Exception as e:
            print(f"✗ Failed to create Playwright config: {e}")
            return False

    def verify_setup(self) -> bool:
        """Verify that the setup was successful."""
        print("\n=== Verifying Setup ===")

        checks = [
            ("Playwright package", self._check_playwright_installed()),
            ("Assets directory", self.assets_dir.exists()),
            ("Config file", self.config_file.exists()),
            ("Test images", (self.assets_dir / "images" / "test-image.png").exists()),
            ("Test videos", (self.assets_dir / "videos" / "test-video.mp4").exists()),
            ("Test documents", (self.assets_dir / "documents" / "test-document.pdf").exists()),
            ("Invalid files", (self.assets_dir / "invalid" / "test-file.exe").exists()),
        ]

        all_passed = True
        for check_name, passed in checks:
            status = "✓" if passed else "✗"
            print(f"{status} {check_name}")
            if not passed:
                all_passed = False

        return all_passed

    def _check_playwright_installed(self) -> bool:
        """Check if Playwright is installed."""
        try:
            result = subprocess.run(
                [sys.executable, "-c", "import playwright; print('installed')"],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip() == "installed"
        except subprocess.CalledProcessError:
            return False


def main():
    """Main setup function."""
    print("Playwright Testing Infrastructure Setup")
    print("=" * 50)

    setup = PlaywrightSetup()

    # Run setup steps
    steps = [
        ("Install Playwright", setup.install_playwright),
        ("Create assets directory", setup.create_assets_directory),
        ("Create Playwright config", setup.create_playwright_config),
        ("Verify setup", setup.verify_setup),
    ]

    success = True
    for step_name, step_func in steps:
        print(f"\n--- {step_name} ---")
        if not step_func():
            print(f"✗ {step_name} failed!")
            success = False
            break
        print(f"✓ {step_name} completed!")

    print("\n" + "=" * 50)
    if success:
        print("🎉 Playwright testing infrastructure setup completed successfully!")
        print("\nNext steps:")
        print("1. Run your tests with: python -m pytest")
        print("2. View HTML reports in: playwright-report/")
        print("3. Check test results in: test-results/")
        print("4. Test assets are available in: assets/")
    else:
        print("❌ Setup failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
