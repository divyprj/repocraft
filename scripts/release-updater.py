#!/usr/bin/env python3
"""
scripts/release-updater.py

Automated package and release updater for RepoCraft-managed repositories.
Detects package manifests, inspects git commits since the last release tag,
categorizes changes using Conventional Commits, updates CHANGELOG.md,
bumps manifest versions, creates git tags, and publishes GitHub releases via gh CLI.

Usage:
    python3 scripts/release-updater.py [--bump patch|minor|major] [--publish] [--dry-run]
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def run_cmd(cmd, cwd=None, check=True):
    """Run a shell command and return stdout string."""
    res = subprocess.run(
        cmd,
        cwd=cwd,
        shell=True,
        capture_output=True,
        text=True,
    )
    if check and res.returncode != 0:
        raise RuntimeError(
            f"Command failed (exit {res.returncode}): {cmd}\nStderr: {res.stderr.strip()}"
        )
    return res.stdout.strip(), res.returncode


def get_latest_git_tag(repo_root):
    """Get the latest reachable git tag or None if no tags exist."""
    out, code = run_cmd("git describe --tags --abbrev=0", cwd=repo_root, check=False)
    if code == 0 and out:
        return out
    return None


def get_commits_since(repo_root, tag=None):
    """Get commit lines since tag (or all commits if tag is None)."""
    if tag:
        cmd = f"git log {tag}..HEAD --oneline --no-merges"
    else:
        cmd = "git log --oneline --no-merges"
    out, code = run_cmd(cmd, cwd=repo_root, check=False)
    if code != 0 or not out:
        return []
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    return lines


def parse_conventional_commits(commits):
    """Categorize commit log lines into Conventional Commit groups."""
    categories = {
        "Added": [],
        "Fixed": [],
        "Documentation": [],
        "Changed": [],
        "Maintenance": [],
        "Other": [],
    }

    pattern = re.compile(
        r"^[0-9a-fA-F]+\s+(feat|fix|docs|refactor|perf|test|chore|ci|build|style)(\([^\)]+\))?:\s*(.+)$",
        re.IGNORECASE,
    )

    for line in commits:
        match = pattern.match(line)
        if match:
            ctype = match.group(1).lower()
            scope = match.group(2) or ""
            desc = match.group(3).strip()
            item = f"{scope}: {desc}" if scope else desc

            if ctype == "feat":
                categories["Added"].append(item)
            elif ctype == "fix":
                categories["Fixed"].append(item)
            elif ctype == "docs":
                categories["Documentation"].append(item)
            elif ctype in ("refactor", "perf"):
                categories["Changed"].append(item)
            else:
                categories["Maintenance"].append(item)
        else:
            parts = line.split(maxsplit=1)
            msg = parts[1] if len(parts) > 1 else line
            categories["Other"].append(msg)

    return categories


def detect_current_version(repo_root):
    """Detect the current version from package manifests or git tags."""
    # 1. package.json
    pkg_json = repo_root / "package.json"
    if pkg_json.exists():
        try:
            with open(pkg_json, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "version" in data:
                    return data["version"], "package.json"
        except Exception:
            pass

    # 2. pyproject.toml
    pyproject = repo_root / "pyproject.toml"
    if pyproject.exists():
        try:
            with open(pyproject, "r", encoding="utf-8") as f:
                m = re.search(r'version\s*=\s*["\']([^"\']+)["\']', f.read())
                if m:
                    return m.group(1), "pyproject.toml"
        except Exception:
            pass

    # 3. Cargo.toml
    cargo = repo_root / "Cargo.toml"
    if cargo.exists():
        try:
            with open(cargo, "r", encoding="utf-8") as f:
                m = re.search(r'version\s*=\s*["\']([^"\']+)["\']', f.read())
                if m:
                    return m.group(1), "Cargo.toml"
        except Exception:
            pass

    # 4. Git tag
    tag = get_latest_git_tag(repo_root)
    if tag:
        clean_tag = tag.lstrip("v")
        return clean_tag, "git-tag"

    # Default fallback
    return "1.0.0", "default"


def bump_semver(version_str, bump_type):
    """Bump semantic version string."""
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)(.*)$", version_str)
    if not m:
        return "1.0.1"

    major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))
    extra = m.group(4) or ""

    if bump_type == "major":
        return f"{major + 1}.0.0"
    elif bump_type == "minor":
        return f"{major}.{minor + 1}.0"
    else:  # patch
        return f"{major}.{minor}.{patch + 1}"


def update_manifest_files(repo_root, new_version, dry_run=False):
    """Update version in all detected manifest files."""
    modified_files = []

    # package.json
    pkg_json = repo_root / "package.json"
    if pkg_json.exists():
        try:
            with open(pkg_json, "r", encoding="utf-8") as f:
                content = f.read()
            new_content = re.sub(
                r'("version"\s*:\s*)"[^"]+"',
                rf'\g<1>"{new_version}"',
                content,
                count=1,
            )
            if new_content != content:
                if not dry_run:
                    with open(pkg_json, "w", encoding="utf-8") as f:
                        f.write(new_content)
                modified_files.append("package.json")
        except Exception as e:
            print(f"Warning: Could not update package.json: {e}", file=sys.stderr)

    # pyproject.toml
    pyproject = repo_root / "pyproject.toml"
    if pyproject.exists():
        try:
            with open(pyproject, "r", encoding="utf-8") as f:
                content = f.read()
            new_content = re.sub(
                r'(version\s*=\s*["\'])[^"\']+(["\'])',
                rf"\g<1>{new_version}\g<2>",
                content,
                count=1,
            )
            if new_content != content:
                if not dry_run:
                    with open(pyproject, "w", encoding="utf-8") as f:
                        f.write(new_content)
                modified_files.append("pyproject.toml")
        except Exception as e:
            print(f"Warning: Could not update pyproject.toml: {e}", file=sys.stderr)

    # Cargo.toml
    cargo = repo_root / "Cargo.toml"
    if cargo.exists():
        try:
            with open(cargo, "r", encoding="utf-8") as f:
                content = f.read()
            new_content = re.sub(
                r'(version\s*=\s*["\'])[^"\']+(["\'])',
                rf"\g<1>{new_version}\g<2>",
                content,
                count=1,
            )
            if new_content != content:
                if not dry_run:
                    with open(cargo, "w", encoding="utf-8") as f:
                        f.write(new_content)
                modified_files.append("Cargo.toml")
        except Exception as e:
            print(f"Warning: Could not update Cargo.toml: {e}", file=sys.stderr)

    # SKILL.md metadata / comments if present
    skill_md = repo_root / "SKILL.md"
    if skill_md.exists():
        try:
            with open(skill_md, "r", encoding="utf-8") as f:
                content = f.read()
            new_content = re.sub(
                r'(version:\s*["\'])[^"\']+(["\'])',
                rf"\g<1>{new_version}\g<2>",
                content,
                count=1,
            )
            if new_content != content:
                if not dry_run:
                    with open(skill_md, "w", encoding="utf-8") as f:
                        f.write(new_content)
                modified_files.append("SKILL.md")
        except Exception:
            pass

    return modified_files


def generate_release_notes(version, categories):
    """Generate markdown release notes for the given version and categorized changes."""
    today = datetime.date.today().isoformat()
    lines = [f"## [{version}] - {today}", ""]

    sections = [
        ("Added", "### Added"),
        ("Fixed", "### Fixed"),
        ("Documentation", "### Documentation"),
        ("Changed", "### Changed"),
        ("Maintenance", "### Maintenance"),
        ("Other", "### Other Changes"),
    ]

    has_content = False
    for key, header in sections:
        items = categories.get(key, [])
        if items:
            has_content = True
            lines.append(header)
            for item in items:
                lines.append(f"- {item}")
            lines.append("")

    if not has_content:
        lines.append("### Maintenance")
        lines.append(f"- Maintenance and dependency synchronization for release v{version}.")
        lines.append("")

    return "\n".join(lines).strip()


def update_changelog(repo_root, notes_content, dry_run=False):
    """Prepend or insert release notes into CHANGELOG.md."""
    changelog_path = repo_root / "CHANGELOG.md"
    if changelog_path.exists():
        with open(changelog_path, "r", encoding="utf-8") as f:
            old_content = f.read()
    else:
        old_content = (
            "# Changelog\n\n"
            "All notable changes to this project will be documented in this file.\n\n"
            "The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),\n"
            "and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).\n\n"
        )

    # Insert release notes after header
    pattern = r"(# Changelog\s*\n+.*?(?=\n## |\Z))"
    match = re.search(pattern, old_content, re.DOTALL)

    if match:
        header = match.group(1).rstrip()
        rest = old_content[match.end():].lstrip()
        new_content = f"{header}\n\n{notes_content}\n\n{rest}".rstrip() + "\n"
    else:
        new_content = f"# Changelog\n\n{notes_content}\n\n{old_content}".rstrip() + "\n"

    if not dry_run:
        with open(changelog_path, "w", encoding="utf-8") as f:
            f.write(new_content)

    return changelog_path


def check_gh_authenticated():
    """Check if GitHub CLI is installed and authenticated."""
    out, code = run_cmd("gh auth status", check=False)
    return code == 0


def publish_github_release(repo_root, version, notes_content, dry_run=False):
    """Publish a GitHub Release using gh CLI."""
    tag_name = f"v{version}"
    title = f"Release {tag_name}"

    if dry_run:
        print(f"[DRY RUN] Would execute: gh release create {tag_name} --title '{title}'")
        return True

    # Write release notes to temporary file
    temp_notes = repo_root / ".release_notes_tmp.md"
    try:
        with open(temp_notes, "w", encoding="utf-8") as f:
            f.write(notes_content)

        cmd = f'gh release create "{tag_name}" --title "{title}" --notes-file "{temp_notes}"'
        out, code = run_cmd(cmd, cwd=repo_root, check=False)
        if code != 0:
            print(f"Error publishing GitHub Release: {out}", file=sys.stderr)
            return False
        print(f"Successfully published GitHub Release: {tag_name}")
        return True
    finally:
        if temp_notes.exists():
            temp_notes.unlink()


def main():
    parser = argparse.ArgumentParser(
        description="Automated package and release updater for RepoCraft."
    )
    parser.add_argument(
        "--repo-path",
        default=".",
        help="Path to repository root (default: current directory).",
    )
    parser.add_argument(
        "--bump",
        choices=["patch", "minor", "major"],
        default="patch",
        help="Semantic version bump type (default: patch).",
    )
    parser.add_argument(
        "--version",
        help="Explicit version to release (overrides --bump).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate release process without writing files or creating tags.",
    )
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Publish GitHub Release using gh CLI.",
    )
    parser.add_argument(
        "--notes-only",
        action="store_true",
        help="Print generated release notes to stdout and exit.",
    )

    args = parser.parse_args()
    repo_root = Path(args.repo_path).resolve()

    if not (repo_root / ".git").exists():
        print(f"Error: {repo_root} is not a git repository.", file=sys.stderr)
        sys.exit(1)

    latest_tag = get_latest_git_tag(repo_root)
    current_ver, source = detect_current_version(repo_root)

    if args.version:
        new_version = args.version.lstrip("v")
    else:
        new_version = bump_semver(current_ver, args.bump)

    commits = get_commits_since(repo_root, latest_tag)
    categories = parse_conventional_commits(commits)
    notes = generate_release_notes(new_version, categories)

    if args.notes_only:
        print(notes)
        sys.exit(0)

    print(f"RepoCraft Release Updater")
    print(f"Repository Root: {repo_root}")
    print(f"Previous Tag:   {latest_tag or 'None (initial release)'}")
    print(f"Current Version: {current_ver} (detected from {source})")
    print(f"Target Version:  {new_version}")
    print(f"Unreleased Commits: {len(commits)}")

    if args.dry_run:
        print("\n--- DRY RUN: Proposed Release Notes ---")
        print(notes)
        print("---------------------------------------")
        print("[DRY RUN] No files modified, no git tags created.")
        sys.exit(0)

    # 1. Update manifests
    modified_manifests = update_manifest_files(repo_root, new_version, dry_run=False)
    if modified_manifests:
        print(f"Updated manifests: {', '.join(modified_manifests)}")

    # 2. Update CHANGELOG.md
    changelog = update_changelog(repo_root, notes, dry_run=False)
    print(f"Updated changelog: {changelog.name}")

    # 3. Git commit & tag
    tag_name = f"v{new_version}"
    stage_files = " ".join(modified_manifests + ["CHANGELOG.md"])
    run_cmd(f"git add {stage_files}", cwd=repo_root)
    commit_msg = f"chore(release): {tag_name}"
    run_cmd(f'git commit -m "{commit_msg}"', cwd=repo_root, check=False)
    run_cmd(f'git tag -a "{tag_name}" -m "Release {tag_name}"', cwd=repo_root)
    print(f"Created git commit and tag: {tag_name}")

    # 4. GitHub Release
    if args.publish:
        if check_gh_authenticated():
            # Push commit and tag first
            print("Pushing commit and tags to origin...")
            run_cmd("git push origin HEAD", cwd=repo_root, check=False)
            run_cmd(f"git push origin {tag_name}", cwd=repo_root, check=False)
            publish_github_release(repo_root, new_version, notes, dry_run=False)
        else:
            print(
                "Notice: --publish requested but gh CLI is not authenticated or installed.",
                file=sys.stderr,
            )
            print(
                f"You can manually push and publish with: gh release create {tag_name}",
                file=sys.stderr,
            )

    print(f"\nRelease v{new_version} preparation completed successfully.")


if __name__ == "__main__":
    main()
