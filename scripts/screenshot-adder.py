#!/usr/bin/env python3
"""
RepoCraft Screenshot Ingestion & Optimization Tool
Ingests, optimizes, strips EXIF metadata, resizes, and standardizes screenshots
into docs/assets/screenshots/, generating ready-to-use Markdown embedding snippets.
"""

import os
import sys
import re
import shutil
import argparse
from pathlib import Path

# Optional Pillow for high quality image resizing and EXIF stripping
try:
    from PIL import Image
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False


def sanitize_filename(name: str) -> str:
    # Lowercase, replace whitespace and underscores with hyphens
    clean = name.lower().strip()
    clean = re.sub(r"[\s_]+", "-", clean)
    clean = re.sub(r"[^a-z0-9\.\-]", "", clean)
    clean = re.sub(r"-+", "-", clean)
    return clean


def process_image(src_path: Path, dest_path: Path, max_width: int = 1920) -> tuple:
    dest_path.parent.mkdir(parents=True, exist_ok=True)

    if HAS_PILLOW:
        try:
            with Image.open(src_path) as img:
                orig_width, orig_height = img.size
                
                # Convert color mode if needed
                if img.mode in ("RGBA", "LA") and dest_path.suffix.lower() in (".jpg", ".jpeg"):
                    img = img.convert("RGB")

                # Resize if wider than max_width
                if orig_width > max_width:
                    scale = max_width / float(orig_width)
                    new_height = int(float(orig_height) * scale)
                    img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                
                # Save without EXIF metadata
                img.save(dest_path, optimize=True)
                final_width, final_height = img.size
                return final_width, final_height, True
        except Exception as e:
            # Fall back to direct copy if Pillow fails
            shutil.copy2(src_path, dest_path)
            return 0, 0, False
    else:
        # Direct copy fallback
        shutil.copy2(src_path, dest_path)
        return 0, 0, False


def inject_into_readme(readme_path: Path, markdown_snippet: str) -> bool:
    if not readme_path.is_file():
        return False

    content = readme_path.read_text(encoding="utf-8")
    
    # Check if section exists
    if "## Application Screenshots" in content:
        content = content.replace("## Application Screenshots", f"## Application Screenshots\n\n{markdown_snippet}")
    elif "## Architecture Overview" in content:
        content = content.replace("## Architecture Overview", f"## Application Preview\n\n{markdown_snippet}\n\n## Architecture Overview")
    else:
        content += f"\n\n## Screenshots\n\n{markdown_snippet}\n"

    readme_path.write_text(content, encoding="utf-8")
    return True


def main():
    parser = argparse.ArgumentParser(description="Ingest, sanitize, and embed documentation screenshots.")
    parser.add_argument("--source", "-s", required=True, help="Path to input screenshot file.")
    parser.add_argument("--name", "-n", help="Target filename slug (e.g. dashboard-view). Auto-derived if omitted.")
    parser.add_argument("--alt", "-a", default="Application Screenshot", help="Alt text description for the image.")
    parser.add_argument("--caption", "-c", help="Optional caption displayed beneath the image.")
    parser.add_argument("--max-width", type=int, default=1920, help="Maximum image width in pixels (default: 1920).")
    parser.add_argument("--dark-mode", action="store_true", help="Mark screenshot as a dark-mode variant.")
    parser.add_argument("--inject-readme", action="store_true", help="Automatically append screenshot snippet to README.md.")

    args = parser.parse_args()
    src = Path(args.source).resolve()

    if not src.is_file():
        print(f"[ERROR] Source file does not exist: {src}")
        return 1

    repo_root = Path(__file__).resolve().parent.parent
    screenshots_dir = repo_root / "docs" / "assets" / "screenshots"

    # Determine filename
    ext = src.suffix.lower()
    if ext not in (".png", ".webp", ".jpg", ".jpeg"):
        ext = ".png"

    if args.name:
        base_name = args.name
        if not base_name.endswith(ext):
            base_name += ext
    else:
        base_name = src.name

    filename = sanitize_filename(base_name)
    dest = screenshots_dir / filename

    print("========================================")
    print("   RepoCraft Screenshot Processor       ")
    print("========================================")
    print(f"Source:      {src}")
    print(f"Destination: {dest}")

    width, height, processed = process_image(src, dest, max_width=args.max_width)
    if processed:
        print(f"Optimized:   {width}x{height}px (EXIF metadata stripped)")
    else:
        print("Copied:      File saved directly (Pillow optimization skipped)")

    rel_path = os.path.relpath(dest, repo_root)

    # Generate Markdown snippet
    if args.caption:
        snippet = f'<figure>\n  <img src="{rel_path}" alt="{args.alt}">\n  <figcaption>{args.caption}</figcaption>\n</figure>'
    else:
        snippet = f"![{args.alt}]({rel_path})"

    print("\nGenerated Markdown Snippet:")
    print("----------------------------------------")
    print(snippet)
    print("----------------------------------------")

    if args.inject_readme:
        readme_path = repo_root / "README.md"
        if inject_into_readme(readme_path, snippet):
            print(f"[SUCCESS] Snippet successfully injected into {readme_path.name}")
        else:
            print(f"[WARN] Could not inject into {readme_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
