#!/usr/bin/env python3
"""
scripts/banner-generator.py

Automated repository banner and social preview generator for RepoCraft.
Supports two complementary workflows for any AI coding agent (Claude Code, Cursor, Codex, Antigravity, etc.):
1. Generating structured design briefs for the active host AI agent or its visual tools.
2. Programmatically rendering high-resolution, branded PNG banners (1280x640 social
   preview or 1280x360 header) using Pillow with dark theme, typography, and badges.

Usage:
    # Print the host AI agent delegation brief:
    python3 scripts/banner-generator.py --brief

    # Render a social preview banner directly and save to docs/assets/banner.png:
    python3 scripts/banner-generator.py --render

    # Render header banner and inject into README.md:
    python3 scripts/banner-generator.py --render --type header --inject-readme
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def extract_repo_info(repo_root):
    """Extract project name, tagline, and stack indicators from repo files."""
    info = {
        "name": repo_root.name,
        "tagline": "Universal Repository Engineering",
        "topics": [],
    }

    # 1. Check SKILL.md
    skill_file = repo_root / "SKILL.md"
    if skill_file.exists():
        try:
            with open(skill_file, "r", encoding="utf-8") as f:
                content = f.read()
            m_name = re.search(r"^name:\s*([^\n\r]+)", content, re.MULTILINE)
            if m_name:
                raw_name = m_name.group(1).strip().strip('"\'')
                info["name"] = raw_name.title() if raw_name == raw_name.lower() else raw_name

            m_desc = re.search(r"^description:\s*([^\n\r]+)", content, re.MULTILINE)
            if m_desc:
                desc = m_desc.group(1).strip().strip('"\'')
                # Take first sentence or up to 80 chars
                first_sentence = desc.split(".")[0].strip()
                if len(first_sentence) > 80:
                    first_sentence = first_sentence[:77] + "..."
                info["tagline"] = first_sentence
        except Exception:
            pass

    # 2. Check package.json if available
    pkg_json = repo_root / "package.json"
    if pkg_json.exists():
        try:
            with open(pkg_json, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "name" in data and not info["name"]:
                    info["name"] = data["name"]
                if "description" in data and info["tagline"] == "Universal Repository Engineering":
                    info["tagline"] = data["description"]
        except Exception:
            pass

    # 3. Check README.md first header
    readme = repo_root / "README.md"
    if readme.exists():
        try:
            with open(readme, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line.startswith("# ") and len(line) > 2:
                        header_title = line[2:].strip()
                        if not info["name"] or info["name"] == repo_root.name:
                            info["name"] = header_title
                        break
        except Exception:
            pass

    # 4. Detect ecosystem badges
    badges = []
    if (repo_root / "package.json").exists():
        badges.append("TypeScript / Node.js")
    if (repo_root / "pyproject.toml").exists() or (repo_root / "setup.py").exists():
        badges.append("Python")
    if (repo_root / "Cargo.toml").exists():
        badges.append("Rust")
    if (repo_root / "go.mod").exists():
        badges.append("Go")
    if (repo_root / "SKILL.md").exists():
        badges.append("Agent Skills")

    if not badges:
        badges = ["Open Source", "Developer Tools"]

    info["badges"] = badges[:3]
    return info


def build_agent_brief(info, banner_type="social"):
    """Build a structured delegation prompt for whichever AI coding agent is currently running."""
    dims = "1280x640 (2:1 aspect ratio, GitHub Social Preview card)" if banner_type == "social" else "1280x360 (Header Banner)"

    brief = (
        f"Generate a professional, high-resolution repository banner for '{info['name']}'.\n"
        f"Specifications:\n"
        f"- Target Dimensions: {dims}\n"
        f"- Style: Sleek modern developer tools, dark aesthetic, dark slate background (#0b0f19 to #111827)\n"
        f"- Typography: Centered, high-contrast, elegant typography featuring the project title '{info['name']}'\n"
        f"- Subtitle: '{info['tagline']}'\n"
        f"- Visual Elements: Subtle glowing geometric accents, clean architectural wireframe motifs, soft cyber-blue and violet rim highlights\n"
        f"- Badges / Tags: {', '.join(info['badges'])}\n"
        f"- Prohibitions: No pseudo-text, no blurry artifacts, no cluttered clip-art. Clean, legible, production quality.\n"
        f"- Output Target: docs/assets/banner.png\n"
    )
    return brief


def render_banner(info, output_path, banner_type="social", width=1280, height=None):
    """Render a clean, high-resolution PNG banner programmatically using Pillow."""
    if not HAS_PIL:
        print("Error: Pillow is required to render banners programmatically.", file=sys.stderr)
        print("Install it with: pip install pillow", file=sys.stderr)
        return False

    if height is None:
        height = 640 if banner_type == "social" else 360

    # Create image with dark gradient background
    img = Image.new("RGBA", (width, height), (11, 15, 25, 255))
    draw = ImageDraw.Draw(img)

    # Draw subtle background gradient / rectangles
    for y in range(height):
        ratio = y / float(height)
        r = int(11 + (17 - 11) * ratio)
        g = int(15 + (24 - 15) * ratio)
        b = int(25 + (39 - 25) * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b, 255))

    # Draw subtle modern grid lines
    grid_color = (255, 255, 255, 12)
    grid_size = 40
    for x in range(0, width, grid_size):
        draw.line([(x, 0), (x, height)], fill=grid_color, width=1)
    for y in range(0, height, grid_size):
        draw.line([(0, y), (width, y)], fill=grid_color, width=1)

    # Draw glowing accent lines at top and bottom borders
    accent_blue = (59, 130, 246, 200)
    accent_purple = (147, 51, 234, 180)
    for i in range(3):
        alpha = int(220 / (i + 1))
        draw.line([(0, i), (width // 2, i)], fill=(59, 130, 246, alpha), width=1)
        draw.line([(width // 2, i), (width, i)], fill=(147, 51, 234, alpha), width=1)
        draw.line([(0, height - 1 - i), (width // 2, height - 1 - i)], fill=(59, 130, 246, alpha), width=1)
        draw.line([(width // 2, height - 1 - i), (width, height - 1 - i)], fill=(147, 51, 234, alpha), width=1)

    # Load fonts
    font_bold_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:\\Windows\\Fonts\\arialbd.ttf",
    ]
    font_regular_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]

    title_font = None
    tagline_font = None
    badge_font = None

    for path in font_bold_candidates:
        if os.path.exists(path):
            try:
                title_font = ImageFont.truetype(path, 64 if banner_type == "social" else 48)
                badge_font = ImageFont.truetype(path, 16)
                break
            except Exception:
                pass

    for path in font_regular_candidates:
        if os.path.exists(path):
            try:
                tagline_font = ImageFont.truetype(path, 26 if banner_type == "social" else 20)
                break
            except Exception:
                pass

    if title_font is None:
        title_font = ImageFont.load_default()
    if tagline_font is None:
        tagline_font = ImageFont.load_default()
    if badge_font is None:
        badge_font = ImageFont.load_default()

    # Center text vertically & horizontally
    title_text = info["name"]
    tagline_text = info["tagline"]

    # Calculate text bounding boxes
    tb = draw.textbbox((0, 0), title_text, font=title_font)
    title_w = tb[2] - tb[0]
    title_h = tb[3] - tb[1]

    sub_tb = draw.textbbox((0, 0), tagline_text, font=tagline_font)
    sub_w = sub_tb[2] - sub_tb[0]
    sub_h = sub_tb[3] - sub_tb[1]

    if banner_type == "social":
        center_y = height // 2 - 40
    else:
        center_y = height // 2 - 25

    title_x = (width - title_w) // 2
    title_y = center_y - (title_h // 2)

    # Draw Title with subtle shadow
    draw.text((title_x + 2, title_y + 2), title_text, fill=(0, 0, 0, 180), font=title_font)
    draw.text((title_x, title_y), title_text, fill=(255, 255, 255, 255), font=title_font)

    # Draw Tagline
    sub_x = (width - sub_w) // 2
    sub_y = title_y + title_h + (24 if banner_type == "social" else 16)
    draw.text((sub_x, sub_y), tagline_text, fill=(156, 163, 175, 255), font=tagline_font)

    # Draw Badges at bottom
    badges = info.get("badges", [])
    if badges:
        badge_y = sub_y + sub_h + (48 if banner_type == "social" else 28)
        # Calculate total badges width
        badge_boxes = []
        total_badges_w = 0
        pad_x = 16
        pad_y = 6
        spacing = 14

        for badge in badges:
            b_box = draw.textbbox((0, 0), badge, font=badge_font)
            bw = (b_box[2] - b_box[0]) + pad_x * 2
            bh = (b_box[3] - b_box[1]) + pad_y * 2
            badge_boxes.append((badge, bw, bh))
            total_badges_w += bw

        total_badges_w += spacing * (len(badges) - 1)
        cur_x = (width - total_badges_w) // 2

        for badge, bw, bh in badge_boxes:
            # Draw rounded pill box
            rect = [cur_x, badge_y, cur_x + bw, badge_y + bh]
            draw.rounded_rectangle(rect, radius=6, fill=(30, 41, 59, 200), outline=(59, 130, 246, 120), width=1)
            b_box = draw.textbbox((0, 0), badge, font=badge_font)
            text_x = cur_x + pad_x
            text_y = badge_y + pad_y
            draw.text((text_x, text_y), badge, fill=(226, 232, 240, 255), font=badge_font)
            cur_x += bw + spacing

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path), "PNG", optimize=True)
    print(f"Rendered banner saved to: {output_path}")
    return True


def inject_banner_to_readme(repo_root, banner_rel_path, alt_text="Project Banner", dry_run=False):
    """Insert banner markdown at top of README.md if not already present."""
    readme_path = repo_root / "README.md"
    if not readme_path.exists():
        print("Warning: README.md not found for banner injection.", file=sys.stderr)
        return False

    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    banner_md = f"![{alt_text}]({banner_rel_path})\n\n"

    # Check if already present
    if banner_rel_path in content:
        print(f"Banner already embedded in {readme_path.name}.")
        return True

    if dry_run:
        print(f"[DRY RUN] Would inject banner into {readme_path.name}:\n{banner_md}")
        return True

    # Insert right before the first # title or right after it
    if content.startswith("# "):
        # Insert right before or right after title
        lines = content.splitlines(keepends=True)
        # We can place it at the very top of README
        new_content = banner_md + content
    else:
        new_content = banner_md + content

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"Successfully injected banner into {readme_path.name}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Automated repository banner and social preview generator for RepoCraft."
    )
    parser.add_argument(
        "--repo-path",
        default=".",
        help="Path to repository root (default: current directory).",
    )
    parser.add_argument(
        "--title",
        help="Custom title override for the banner.",
    )
    parser.add_argument(
        "--tagline",
        help="Custom tagline override for the banner.",
    )
    parser.add_argument(
        "--type",
        choices=["social", "header"],
        default="social",
        help="Banner type: 'social' (1280x640 preview) or 'header' (1280x360 header).",
    )
    parser.add_argument(
        "--output",
        help="Custom destination path for the rendered banner (default: docs/assets/banner.png).",
    )
    parser.add_argument(
        "--brief",
        action="store_true",
        help="Display the host AI agent delegation brief and exit.",
    )
    parser.add_argument(
        "--render",
        action="store_true",
        help="Render a high-resolution PNG banner programmatically using Pillow.",
    )
    parser.add_argument(
        "--inject-readme",
        action="store_true",
        help="Automatically embed the banner markdown link into README.md.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview banner details without writing files.",
    )

    args = parser.parse_args()
    repo_root = Path(args.repo_path).resolve()

    info = extract_repo_info(repo_root)
    if args.title:
        info["name"] = args.title
    if args.tagline:
        info["tagline"] = args.tagline

    if args.output:
        output_path = Path(args.output).resolve()
    else:
        output_path = repo_root / "docs" / "assets" / "banner.png"

    rel_output = os.path.relpath(output_path, repo_root)

    print(f"RepoCraft Banner & Social Preview Generator")
    print(f"Target Repository: {repo_root}")
    print(f"Project Name:      {info['name']}")
    print(f"Tagline:           {info['tagline']}")
    print(f"Badges:            {', '.join(info['badges'])}")
    print(f"Banner Type:       {args.type}")
    print(f"Destination:       {rel_output}")

    if args.brief or not args.render:
        print("\n--- Host AI Agent Delegation Brief ---")
        brief = build_agent_brief(info, args.type)
        print(brief)
        print("Whichever AI coding agent is currently active can execute or delegate this design brief.")
        print("---------------------------------------")

    if args.render:
        if args.dry_run:
            print(f"[DRY RUN] Would render {args.type} banner to {output_path}")
        else:
            success = render_banner(info, output_path, banner_type=args.type)
            if not success:
                sys.exit(1)

        if args.inject_readme:
            inject_banner_to_readme(
                repo_root,
                rel_output,
                alt_text=f"{info['name']} Banner",
                dry_run=args.dry_run,
            )


if __name__ == "__main__":
    main()
