# Changelog

All notable changes to RepoCraft will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-11-29

### Added
- Automated Bio and GitHub Metadata Generator (`scripts/bio-generator.py`) to extract factual repository descriptions (<350 characters), concise one-liners (<120 characters), and curated GitHub topics, synchronizing directly via `gh repo edit`.
- Automated Banner and Social Preview Delegation (`scripts/banner-generator.py`) to prepare structured design briefs for any host AI coding agent (Claude Code, Cursor, Codex, Antigravity) or programmatically render 1280x640 GitHub Social Cards and headers.
- Automated Screenshot Ingestion utility (`scripts/screenshot-adder.py`) that sanitizes filenames, strips EXIF metadata for privacy, resizes images to <=1920px width, places them in `docs/assets/screenshots/`, and injects responsive Markdown into `README.md`.
- Automated Package and Release Updater (`scripts/release-updater.py`) supporting manifest detection, Conventional Commits changelog generation, semantic version bumping, git tagging, and GitHub Release publication.
- Complete Repository Revamp Engine (`scripts/revamp-repo.sh` / Mode F) executing a 7-phase automated overhaul for legacy, undocumented, or outdated codebases.
- Expanded `SKILL.md` to v1.1.0 with detailed specifications for automated bio generation, screenshot management, release workflows, and Mode F revamping.
- Automated utility verification test suite in `tests/test_utilities.py`.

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
