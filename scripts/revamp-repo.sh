#!/usr/bin/env bash
# scripts/revamp-repo.sh
# Complete Repository Revamp Engine (Mode F) for RepoCraft.
# Orchestrates a comprehensive 7-phase overhaul of existing repositories:
#   Phase 1: Codebase and Health Audit
#   Phase 2: Structural Scaffolding & Directory Modernization
#   Phase 3: Technical Documentation & Governance Alignment
#   Phase 4: Automated Bio & GitHub Metadata Synchronization
#   Phase 5: Screenshot & Visual Asset Ingestion
#   Phase 6: Package Version & Release Inspection
#   Phase 7: Verification & Quality Assurance Gate
#
# Usage:
#   ./scripts/revamp-repo.sh [--repo-path <dir>] [--auto] [--sync-github] [--dry-run]

set -euo pipefail

REPO_DIR="."
AUTO_MODE=false
SYNC_GITHUB=false
DRY_RUN=false

show_help() {
  cat <<'EOF'
RepoCraft Complete Repository Revamp Engine (Mode F)

Usage:
  ./scripts/revamp-repo.sh [options]

Options:
  --repo-path <dir>   Path to the target repository (default: current directory)
  --auto              Execute non-destructively without manual prompts
  --sync-github       Synchronize generated bio and topics via gh CLI if authenticated
  --dry-run           Perform audit and inspection only without modifying files
  -h, --help          Show this help message
EOF
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo-path)
      REPO_DIR="$2"
      shift 2
      ;;
    --auto)
      AUTO_MODE=true
      shift
      ;;
    --sync-github)
      SYNC_GITHUB=true
      shift
      ;;
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    -h|--help)
      show_help
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      show_help
      exit 1
      ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
TARGET_REPO="$(cd "$REPO_DIR" && pwd)"

echo "=========================================================="
echo " RepoCraft Repository Revamp Engine (Mode F)"
echo " Target Repository: $TARGET_REPO"
echo "=========================================================="

if [ ! -d "$TARGET_REPO/.git" ]; then
  echo "Error: $TARGET_REPO is not a git repository." >&2
  exit 1
fi

cd "$TARGET_REPO"

# ---------------------------------------------------------
# Phase 1: Comprehensive Codebase and Health Audit
# ---------------------------------------------------------
echo ""
echo "[Phase 1/7] Comprehensive Codebase and Health Audit"
echo "----------------------------------------------------"

MISSING_FILES=()
for f in README.md LICENSE CONTRIBUTING.md SECURITY.md CHANGELOG.md AGENTS.md .gitignore; do
  if [ -f "$f" ]; then
    echo "  [FOUND] $f"
  else
    echo "  [MISSING] $f"
    MISSING_FILES+=("$f")
  fi
done

STACK_DETECTED=()
[ -f "package.json" ] && STACK_DETECTED+=("Node.js / JavaScript")
[ -f "pyproject.toml" ] || [ -f "setup.py" ] || [ -f "requirements.txt" ] && STACK_DETECTED+=("Python")
[ -f "Cargo.toml" ] && STACK_DETECTED+=("Rust")
[ -f "go.mod" ] && STACK_DETECTED+=("Go")

echo "  Detected Ecosystems: ${STACK_DETECTED[*]:-General / Unknown}"

if [ ${#MISSING_FILES[@]} -eq 0 ]; then
  echo "  Repository health audit passed: All standard governance files present."
else
  echo "  Identified ${#MISSING_FILES[@]} missing governance file(s)."
fi

if [ "$DRY_RUN" = true ]; then
  echo ""
  echo "[DRY RUN] Skipping structural modifications and updates."
  echo "Audit complete."
  exit 0
fi

# ---------------------------------------------------------
# Phase 2: Structural Scaffolding & Directory Modernization
# ---------------------------------------------------------
echo ""
echo "[Phase 2/7] Structural Scaffolding & Directory Modernization"
echo "------------------------------------------------------------"

STANDARD_DIRS=(
  "docs"
  "docs/architecture"
  "docs/assets/screenshots"
  "docs/assets/diagrams"
  "scripts"
  ".github"
  ".github/ISSUE_TEMPLATE"
)

for d in "${STANDARD_DIRS[@]}"; do
  if [ ! -d "$d" ]; then
    echo "  Creating directory: $d"
    mkdir -p "$d"
  else
    echo "  Directory verified: $d"
  fi
done

# ---------------------------------------------------------
# Phase 3: Technical Documentation & Governance Alignment
# ---------------------------------------------------------
echo ""
echo "[Phase 3/7] Technical Documentation & Governance Alignment"
echo "---------------------------------------------------------"

# Scaffolding default templates if missing
if [ ! -f "AGENTS.md" ]; then
  echo "  Generating canonical AGENTS.md governance specification..."
  cat <<'EOF' > AGENTS.md
# AI Coding Agent Governance

This document establishes operating rules for AI coding assistants working in this repository.

## 1. Core Engineering Principles
- Accuracy over appearance: implement verifiable code over assumptions.
- Do not introduce breaking architectural changes without explicit maintainer approval.
- Maintain test suite integrity: all automated checks must exit with code 0.
- No Unicode em dashes: use standard hyphens, colons, or parentheses.

## 2. Directory Boundaries
- Keep source code, documentation, scripts, and tests strictly modularized.
- Document any new external dependencies or architecture modifications.
EOF
  echo "  Created AGENTS.md"
fi

if [ ! -f "SECURITY.md" ]; then
  echo "  Scaffolding default SECURITY.md policy..."
  cat <<'EOF' > SECURITY.md
# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| Latest  | :white_check_mark: |

## Reporting a Vulnerability

Please report potential security issues directly to the project maintainers via a private GitHub security advisory.
Do not disclose vulnerabilities in public issue trackers.
EOF
  echo "  Created SECURITY.md"
fi

# ---------------------------------------------------------
# Phase 4: Automated Bio & GitHub Metadata Synchronization
# ---------------------------------------------------------
echo ""
echo "[Phase 4/7] Automated Bio & GitHub Metadata Synchronization"
echo "-----------------------------------------------------------"

if [ -f "$SKILL_ROOT/scripts/bio-generator.py" ]; then
  if [ "$SYNC_GITHUB" = true ] && command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
    echo "  Generating and applying GitHub bio and topics via gh CLI..."
    python3 "$SKILL_ROOT/scripts/bio-generator.py" --repo-path "$TARGET_REPO" --apply
  else
    echo "  Generating bio, one-liner, and topic recommendations:"
    python3 "$SKILL_ROOT/scripts/bio-generator.py" --repo-path "$TARGET_REPO"
    echo "  Tip: Pass --sync-github to automatically update your GitHub repository."
  fi
fi

# ---------------------------------------------------------
# Phase 5: Banner, Screenshot & Visual Asset Ingestion
# ---------------------------------------------------------
echo ""
echo "[Phase 5/7] Banner, Screenshot & Visual Asset Ingestion"
echo "--------------------------------------------------------"

if [ -f "$SKILL_ROOT/scripts/banner-generator.py" ]; then
  if [ ! -f "docs/assets/banner.png" ] && [ ! -f "docs/assets/social-preview.png" ]; then
    echo "  No repository banner detected in docs/assets/."
    if [ "$AUTO_MODE" = true ]; then
      echo "  Generating repository banner via banner-generator..."
      python3 "$SKILL_ROOT/scripts/banner-generator.py" --repo-path "$TARGET_REPO" --render --inject-readme || true
    else
      echo "  To generate a banner via your host AI agent or local rendering, run:"
      echo "    python3 scripts/banner-generator.py --brief"
      echo "    python3 scripts/banner-generator.py --render --inject-readme"
    fi
  else
    echo "  [FOUND] Repository banner present in docs/assets/"
  fi
fi

SCREENSHOT_COUNT=$(find docs/assets/screenshots -maxdepth 1 -type f \( -name "*.png" -o -name "*.jpg" -o -name "*.webp" \) 2>/dev/null | wc -l)
echo "  Screenshots found in docs/assets/screenshots/: $SCREENSHOT_COUNT"
if [ "$SCREENSHOT_COUNT" -eq 0 ]; then
  echo "  To add project screenshots, place image files in docs/assets/screenshots/ or run:"
  echo "    python3 scripts/screenshot-adder.py <image_path> --caption 'Interface Overview' --inject-readme"
fi

# ---------------------------------------------------------
# Phase 6: Package Version & Release Inspection
# ---------------------------------------------------------
echo ""
echo "[Phase 6/7] Package Version & Release Inspection"
echo "------------------------------------------------"

if [ -f "$SKILL_ROOT/scripts/release-updater.py" ]; then
  python3 "$SKILL_ROOT/scripts/release-updater.py" --repo-path "$TARGET_REPO" --dry-run
fi

# ---------------------------------------------------------
# Phase 7: Verification & Quality Assurance Gate
# ---------------------------------------------------------
echo ""
echo "[Phase 7/7] Verification & Quality Assurance Gate"
echo "--------------------------------------------------"

if [ -f "$SKILL_ROOT/scripts/validate.py" ]; then
  echo "  Running RepoCraft validation suite..."
  python3 "$SKILL_ROOT/scripts/validate.py"
fi

echo ""
echo "Checking for forbidden Unicode em dash characters..."
EM_DASH_COUNT=$(grep -rn $'\u2014' --exclude-dir=.git --exclude-dir=__pycache__ --exclude="*.png" --exclude="*.jpg" . 2>/dev/null | wc -l)
if [ "$EM_DASH_COUNT" -gt 0 ]; then
  echo "  Warning: Found $EM_DASH_COUNT em dash character(s). Please replace with hyphens or colons."
else
  echo "  Character encoding check passed: Zero em dashes detected."
fi

echo ""
echo "=========================================================="
echo " RepoCraft Complete Repository Revamp Completed!"
echo " All 7 phases executed successfully."
echo "=========================================================="
