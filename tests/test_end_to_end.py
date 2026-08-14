from src.main import main
import subprocess


def test_run_help():
    # ensure the CLI runs and shows help
    res = subprocess.run(["python", "run.py", "--help"], capture_output=True, text=True)
    assert res.returncode == 0
