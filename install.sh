#!/bin/sh
set -eu

repo_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
if ! command -v python3 >/dev/null 2>&1; then
    printf '%s\n' 'asd-ste100: install Python 3.10 or later, then run ./install.sh again.' >&2
    exit 2
fi

exec python3 - "$repo_dir" "$@" <<'PY'
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

root = Path(sys.argv[1])
parser = argparse.ArgumentParser(
    prog="./install.sh",
    description="Fetch the ASD-STE100 reference and install the skill.",
)
parser.add_argument(
    "--skills-dir",
    type=Path,
    default=Path.home() / ".agents" / "skills",
    help="skill directory for your agent (default: ~/.agents/skills)",
)
args = parser.parse_args(sys.argv[2:])

if sys.version_info < (3, 10):
    parser.exit(2, "asd-ste100: Python 3.10 or later is required.\n")

skill = root / "skills" / "asd-ste100"
try:
    target = args.skills_dir.expanduser() / skill.name
    if target.is_symlink() and target.resolve() == skill:
        linked = True
    elif target.is_symlink() or target.exists():
        parser.exit(2, f"asd-ste100: another installation occupies {target}. Choose a different --skills-dir.\n")
    else:
        linked = False

    if not shutil.which("pdftotext"):
        parser.exit(2, "asd-ste100: install Poppler's pdftotext, then run ./install.sh again.\n")

    result = subprocess.run([sys.executable, str(skill / "scripts" / "standard.py"), "install"])
    if result.returncode:
        sys.exit(result.returncode)

    if not linked:
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.symlink_to(skill, target_is_directory=True)
        except FileExistsError:
            if not (target.is_symlink() and target.resolve() == skill):
                raise
except (OSError, RuntimeError) as error:
    parser.exit(2, f"asd-ste100: {error}\n")

print(f"Skill ready at {target}")
PY
