# Changelog

All notable changes to RepoCraft will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-11-29

### Added
- **Swiss Editorial Visual Identity System**: Integrated high-contrast Brandkit architectural assets including hero spec banner (`assets/hero-banner-editorial.jpg`), comparison breakdown (`assets/before-after.svg`), and execution mode pipeline (`assets/workflow-modes.svg`).
- **Mode E Sub-Second Auditing Engine (`scripts/audit.py`)**: Standalone zero-dependency Python CLI to audit any repository for missing governance, broken links, secret exposure, and AI slop, returning a 0-100 readiness score.
- **Automated Bio and GitHub Metadata Generator (`scripts/bio-generator.py`)**: Extracts factual repository descriptions (<350 characters), concise one-liners (<120 characters), and curated GitHub topics, synchronizing directly via `gh repo edit --apply`.
- **Automated Banner and Social Preview Delegation (`scripts/banner-generator.py`)**: Prepares structured design briefs for any host AI coding agent (Claude Code, Cursor, Codex, Antigravity, OpenCode) or programmatically renders 1280x640 GitHub Social Cards and headers.
- **Automated Screenshot Ingestion Utility (`scripts/screenshot-adder.py`)**: Sanitizes filenames, strips EXIF metadata for privacy, resizes images to <=1920px width, places them in `docs/assets/screenshots/`, and injects responsive Markdown into `README.md`.
- **Automated Package and Release Updater (`scripts/release-updater.py`)**: Supports manifest detection, Conventional Commits changelog generation, semantic version bumping, git tagging, and automated GitHub release publishing.
- **Complete Repository Revamp Engine (`scripts/revamp-repo.sh` / Mode F)**: Executes a comprehensive 7-phase automated overhaul for legacy, undocumented, or outdated codebases.
- **Cross-Agent Installer Upgrades**: Added `--symlink` mode, OpenCode ecosystem support, and shared-path deduplication to `scripts/install.sh` and `scripts/install.ps1`.
- **Expanded Verification & Testing**: Added `tests/test_audit.py` and `tests/test_utilities.py`, bringing automated coverage to 20 unit tests and 56 validation checks.
- **Attribution & Governance**: Added Jayant (`@de2pressed`) as co-author and maintainer across `AUTHORS.md`, `COPYRIGHT`, `NOTICE`, and `.github/CODEOWNERS`.

## [1.0.0] - 2026-11-24

### Added
- Canonical `SKILL.md` frontmatter compliant with the Agent Skills open standard (agentskills.io).
- Cross-platform installer scripts `scripts/install.sh` (Linux/macOS) and `scripts/install.ps1` (Windows).
- Cross-agent compatibility documentation and discovery paths for Claude Code, Cursor, OpenAI Codex, and Google Antigravity.
- Standalone Python repository and frontmatter validation script (`scripts/validate.py`).
- Automated pytest test suite in `tests/` covering metadata, installer simulations, and link integrity.
- Production-grade engineering templates for documentation, architecture, system design, database ER models, ADRs, and GitHub governance.
- Realistic reference examples for minimal CLI, full-stack web, and AI/ML project architectures.
- GitHub Actions CI workflow for continuous skill validation across platforms.
- Project governance documentation: README, CONTRIBUTING, SECURITY, AUTHORS, NOTICE, COPYRIGHT, and AGENTS rules.
