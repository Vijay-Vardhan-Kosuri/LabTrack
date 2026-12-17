"""Developer 1 PR Automation Entrypoint (Odd-numbered PRs: PR-001..PR-105)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import run_developer_cli  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(run_developer_cli(developer_id=1))
