"""
Job 3 — Site Builder & Deployer
Runs nightly at 04:00. Commits new content to git, triggers Cloudflare build.
"""
import subprocess
import sys
from pathlib import Path
from config import ROOT
from utils import log, telegram


def run_cmd(cmd: list[str], cwd: Path = None) -> tuple[int, str]:
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd or ROOT)
    return result.returncode, result.stdout + result.stderr


def run():
    log("job3", "Starting site build & deploy")
    site_dir = ROOT / "site"

    # Build check
    code, out = run_cmd(["npm", "run", "build"], cwd=site_dir)
    if code != 0:
        log("job3", f"Build FAILED:\n{out}", "ERROR")
        telegram("[Site Builder] BUILD FAILED — check logs immediately")
        return False

    log("job3", "Build passed")

    # Git add + commit
    code, out = run_cmd(["git", "add", "-A"], cwd=ROOT)
    if code != 0:
        log("job3", f"git add failed: {out}", "ERROR")
        return False

    # Check if there's anything to commit
    code, out = run_cmd(["git", "diff", "--cached", "--quiet"], cwd=ROOT)
    if code == 0:
        log("job3", "No new content to commit — skipping")
        return True

    code, out = run_cmd(
        ["git", "commit", "-m", f"chore: nightly content batch"],
        cwd=ROOT
    )
    if code != 0:
        log("job3", f"git commit failed: {out}", "ERROR")
        return False

    # Push (triggers Cloudflare Pages CI)
    code, out = run_cmd(["git", "push", "origin", "main"], cwd=ROOT)
    if code != 0:
        log("job3", f"git push failed: {out}", "WARN")
        telegram("[Site Builder] Push failed — check remote config")
        return False

    log("job3", "Deploy pushed successfully")
    telegram("[Site Builder] Nightly build + push complete.")
    return True


if __name__ == "__main__":
    ok = run()
    sys.exit(0 if ok else 1)
