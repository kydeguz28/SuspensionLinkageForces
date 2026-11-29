"""Run all engineering/editor checks and detect a stale generated main viewer."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(*command: str) -> None:
    print("+ " + " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    node = shutil.which("node")
    if node is None:
        print("Node.js is required for editor checks; install Node.js 22.", file=sys.stderr)
        return 1

    run(sys.executable, "-m", "unittest", "discover", "-s", "tests")
    run(sys.executable, "-m", "unittest", "discover", "-s", "front-shock-motion-ratio", "-p", "test_*.py")
    run(node, "tests/check_jmx_editor.cjs")
    run(node, "tests/check_plug_editor.cjs")

    # Import from the repository even when this entry point is run elsewhere.
    sys.path.insert(0, str(ROOT))
    from linkage_viewer import write_viewer_html
    from auto_spec import write_reports
    from suspension_linkage_forces import solve_config

    config = json.loads((ROOT / "examples/mk12_front.json").read_text(encoding="utf-8"))
    source = json.loads((ROOT / "examples/sources/allowed_4130_tubes.json").read_text(encoding="utf-8"))
    if config["sizing"]["tube_catalog"] != source["tube_catalog"]:
        raise ValueError("Active stock catalog differs from its source snapshot.")
    with tempfile.TemporaryDirectory() as directory:
        generated = Path(directory) / "index.html"
        result = solve_config(config)
        write_viewer_html(config, result, generated)
        if generated.read_text(encoding="utf-8") != (ROOT / "index.html").read_text(encoding="utf-8"):
            raise ValueError("index.html is stale. Regenerate it; see docs/HANDOFF.md.")
        reports = Path(directory) / "reports"
        write_reports(config, result, reports)
        for report in reports.iterdir():
            if report.read_text(encoding="utf-8") != (ROOT / "reports" / report.name).read_text(encoding="utf-8"):
                raise ValueError(f"reports/{report.name} is stale. Run python auto_spec.py.")
    print("All checks passed; main viewer, reports, and stock source are current.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (subprocess.CalledProcessError, ValueError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
