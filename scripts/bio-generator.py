#!/usr/bin/env python3
"""
RepoCraft Bio and Social Preview Generator
Inspects repository code and documentation to generate factual, search-optimized
GitHub bios (<350 chars), one-liners (<120 chars), and curated topic tags.
Can automatically synchronize remote metadata via the GitHub CLI (gh).
"""

import os
import sys
import re
import json
import argparse
import subprocess
from pathlib import Path


def detect_repo_root() -> Path:
    script_dir = Path(__file__).resolve().parent
    return script_dir.parent


def get_git_remote_repo(repo_root: Path) -> str:
    try:
        res = subprocess.run(
            ["git", "-C", str(repo_root), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=True,
        )
        url = res.stdout.strip()
        # Parse github.com[:/]owner/repo(.git)?
        match = re.search(r"github\.com[:/]([^/]+)/([^/\.]+)(?:\.git)?", url)
        if match:
            return f"{match.group(1)}/{match.group(2)}"
    except Exception:
        pass
    return ""


def extract_readme_summary(repo_root: Path) -> tuple:
    readme_path = repo_root / "README.md"
    title = repo_root.name
    tagline = ""
    description = ""

    if readme_path.is_file():
        text = readme_path.read_text(encoding="utf-8")
        lines = [line.strip() for line in text.splitlines()]

        # Extract title from # Title
        for line in lines:
            if line.startswith("# "):
                title = line[2:].strip()
                break

        # Extract tagline from **Tagline** or blockquote
        for line in lines:
            if line.startswith("**") and line.endswith("**") and len(line) > 4:
                tagline = line[2:-2].strip()
                break
            elif line.startswith("> "):
                tagline = line[2:].strip()
                break

        # Extract description paragraph
        capture = False
        desc_lines = []
        for line in lines:
            if not line:
                if capture and desc_lines:
                    break
                continue
            if line.startswith("#"):
                if capture:
                    break
                continue
            if line.startswith("[![") or line.startswith("---"):
                continue
            if not capture and not line.startswith("**") and not line.startswith(">"):
                capture = True
            if capture:
                desc_lines.append(line)

        description = " ".join(desc_lines).strip()

    return title, tagline, description


def detect_tech_stack(repo_root: Path) -> list:
    topics = set()

    # Manifest checks
    if (repo_root / "package.json").is_file():
        topics.update(["javascript", "typescript", "nodejs"])
    if (repo_root / "pyproject.toml").is_file() or (repo_root / "setup.py").is_file() or (repo_root / "requirements.txt").is_file():
        topics.update(["python"])
    if (repo_root / "Cargo.toml").is_file():
        topics.update(["rust"])
    if (repo_root / "go.mod").is_file():
        topics.update(["golang"])
    if (repo_root / "SKILL.md").is_file():
        topics.update(["agent-skills", "ai-agents"])
    if (repo_root / "Dockerfile").is_file() or (repo_root / "docker-compose.yml").is_file():
        topics.update(["docker", "devops"])

    # Additional standard topics
    if (repo_root / "docs").is_dir():
        topics.update(["documentation", "software-architecture"])

    return sorted(list(topics))


def generate_metadata(repo_root: Path) -> dict:
    title, tagline, description = extract_readme_summary(repo_root)
    stack_topics = detect_tech_stack(repo_root)

    # Generate primary bio (strictly <= 350 chars)
    if description:
        bio = description
    elif tagline:
        bio = f"{title}: {tagline}"
    else:
        bio = f"{title} repository."

    # Clean whitespace and strip formatting
    bio = re.sub(r"\s+", " ", bio).strip()
    if len(bio) > 340:
        bio = bio[:337].rsplit(" ", 1)[0] + "..."

    # Generate condensed one-liner (strictly <= 120 chars)
    if tagline:
        one_liner = f"{title} - {tagline}"
    elif description:
        one_liner = description
    else:
        one_liner = title

    one_liner = re.sub(r"\s+", " ", one_liner).strip()
    if len(one_liner) > 115:
        one_liner = one_liner[:112].rsplit(" ", 1)[0] + "..."

    # Curate 5 to 10 topics conforming to GitHub rules (lowercase, alphanumeric, hyphens)
    valid_topics = []
    for t in stack_topics:
        slug = re.sub(r"[^a-z0-9-]", "", t.lower().replace(" ", "-"))
        if slug and slug not in valid_topics:
            valid_topics.append(slug)

    # Ensure between 5 and 10 topics
    fallback_topics = ["developer-tools", "open-source", "workflow", "engineering", "automation"]
    for fb in fallback_topics:
        if len(valid_topics) >= 8:
            break
        if fb not in valid_topics:
            valid_topics.append(fb)

    return {
        "title": title,
        "tagline": tagline,
        "bio": bio,
        "bio_length": len(bio),
        "one_liner": one_liner,
        "one_liner_length": len(one_liner),
        "topics": valid_topics[:10],
    }


def main():
    parser = argparse.ArgumentParser(description="Generate repository bio, social previews, and topics.")
    parser.add_argument("--repo-path", default=".", help="Local path to repository root (default: current dir).")
    parser.add_argument("--repo", help="Target GitHub repository (owner/repo). Auto-detected if omitted.")
    parser.add_argument("--json", action="store_true", help="Output results as JSON.")
    parser.add_argument("--apply", action="store_true", help="Apply bio and topics to GitHub using gh CLI.")
    parser.add_argument("--dry-run", action="store_true", help="Show gh command without applying.")

    args = parser.parse_args()
    root = Path(args.repo_path).resolve()
    if not (root / ".git").exists():
        root = detect_repo_root()
    data = generate_metadata(root)

    repo = args.repo or get_git_remote_repo(root)

    if args.json:
        payload = dict(data)
        payload["repository"] = repo
        print(json.dumps(payload, indent=2))
        return 0

    print("========================================")
    print("   RepoCraft Bio & Social Generator    ")
    print("========================================")
    print(f"Project Title: {data['title']}")
    if data['tagline']:
        print(f"Tagline:       {data['tagline']}")
    print(f"\nGitHub About Bio ({data['bio_length']}/350 chars):")
    print(f"  {data['bio']}")
    print(f"\nCondensed One-Liner ({data['one_liner_length']}/120 chars):")
    print(f"  {data['one_liner']}")
    print(f"\nCurated Topics ({len(data['topics'])}):")
    print(f"  {', '.join(data['topics'])}")

    if args.apply or args.dry_run:
        if not repo:
            print("\n[ERROR] Cannot apply: Target repository not detected or specified.")
            return 1

        topics_str = ",".join(data['topics'])
        cmd = ["gh", "repo", "edit", repo, "--description", data['bio'], "--add-topic", topics_str]

        if args.dry_run:
            print("\n[DRY-RUN] Would run:")
            print(f"  {' '.join(cmd)}")
            return 0

        print(f"\nApplying metadata to {repo} via GitHub CLI...")
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            print("[SUCCESS] GitHub repository metadata updated successfully.")
        else:
            print(f"[ERROR] Failed to update GitHub repository: {res.stderr.strip()}")
            return res.returncode

    return 0


if __name__ == "__main__":
    sys.exit(main())
