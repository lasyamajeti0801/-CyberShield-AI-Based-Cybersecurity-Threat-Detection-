"""Run all local CyberShield verification checks (Django, pytest, ML, frontend)."""
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str], cwd: Path) -> None:
    executable = shutil.which(cmd[0]) or cmd[0]
    resolved_cmd = [executable, *cmd[1:]]
    print(f"\n>>> Running {' '.join(resolved_cmd)} (cwd={cwd})")
    proc = subprocess.run(resolved_cmd, cwd=str(cwd), check=False)
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)


def main() -> int:
    run([sys.executable, "scripts/verify_env.py"], REPO_ROOT)
    run([sys.executable, "manage.py", "check"], REPO_ROOT / "backend")
    run([sys.executable, "manage.py", "makemigrations", "--check", "--dry-run"], REPO_ROOT / "backend")
    run([sys.executable, "-m", "pytest"], REPO_ROOT / "backend")
    run([sys.executable, "-m", "pytest", "machine_learning/tests"], REPO_ROOT)
    run(["npm", "run", "typecheck"], REPO_ROOT / "frontend")
    run(["npm", "run", "lint"], REPO_ROOT / "frontend")
    run(["npm", "run", "build"], REPO_ROOT / "frontend")
    print("\nAll CyberShield checks passed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
