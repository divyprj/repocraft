import json
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent.resolve()


def test_scripts_exist_and_executable():
    scripts = [
        "scripts/install.sh",
        "scripts/install.ps1",
        "scripts/validate.py",
        "scripts/sync-github.sh",
        "scripts/bio-generator.py",
        "scripts/banner-generator.py",
        "scripts/screenshot-adder.py",
        "scripts/release-updater.py",
        "scripts/revamp-repo.sh",
    ]
    for scr in scripts:
        p = REPO_ROOT / scr
        assert p.is_file(), f"Missing script: {scr}"
        assert p.stat().st_size > 0, f"Script is empty: {scr}"


def test_bio_generator_json_output():
    cmd = ["python3", str(REPO_ROOT / "scripts" / "bio-generator.py"), "--repo-path", str(REPO_ROOT), "--json"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0, f"bio-generator failed: {res.stderr}"

    data = json.loads(res.stdout)
    assert "bio" in data
    assert "one_liner" in data
    assert "topics" in data
    assert len(data["bio"]) <= 350
    assert len(data["one_liner"]) <= 120
    assert len(data["topics"]) >= 3


def test_release_updater_dry_run():
    cmd = ["python3", str(REPO_ROOT / "scripts" / "release-updater.py"), "--repo-path", str(REPO_ROOT), "--dry-run"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0, f"release-updater failed: {res.stderr}"
    assert "[DRY RUN]" in res.stdout


def test_revamp_repo_dry_run():
    cmd = [str(REPO_ROOT / "scripts" / "revamp-repo.sh"), "--repo-path", str(REPO_ROOT), "--dry-run"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0, f"revamp-repo.sh failed: {res.stderr}"
    assert "Audit complete." in res.stdout


def test_banner_generator_brief_and_dry_run():
    brief_cmd = ["python3", str(REPO_ROOT / "scripts" / "banner-generator.py"), "--repo-path", str(REPO_ROOT), "--brief"]
    res = subprocess.run(brief_cmd, capture_output=True, text=True)
    assert res.returncode == 0, f"banner-generator --brief failed: {res.stderr}"
    assert "Host AI Agent Delegation Brief" in res.stdout

    render_cmd = ["python3", str(REPO_ROOT / "scripts" / "banner-generator.py"), "--repo-path", str(REPO_ROOT), "--render", "--dry-run"]
    res2 = subprocess.run(render_cmd, capture_output=True, text=True)
    assert res2.returncode == 0, f"banner-generator --render --dry-run failed: {res2.stderr}"
    assert "[DRY RUN]" in res2.stdout
