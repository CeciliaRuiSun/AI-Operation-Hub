import ast
import subprocess
import sys
import tempfile
from pathlib import Path

ALLOWED_IMPORTS = {"pandas", "numpy", "matplotlib", "json", "pathlib", "math", "statistics"}


def validate_python(code: str) -> None:
    """Reject generated Python that uses imports or calls outside our allowlist."""

    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [alias.name.split(".")[0] for alias in node.names]
            if isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module.split(".")[0])
            forbidden = sorted(set(names) - ALLOWED_IMPORTS)
            if forbidden:
                raise ValueError(f"Forbidden imports: {', '.join(forbidden)}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in {"eval", "exec", "compile", "open", "__import__"}:
                raise ValueError(f"Forbidden function call: {node.func.id}")


def run_sandboxed_python(code: str, csv_path: Path, output_dir: Path, timeout_seconds: int = 15) -> str:
    """Run generated analysis code in a temporary script with a timeout."""

    validate_python(code)
    output_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        # The generated code receives only two runtime variables: where to read
        # the uploaded CSV and where to save chart artifacts.
        script_path = Path(tmp) / "analysis.py"
        script_path.write_text(
            "import json\n"
            f"CSV_PATH = {str(csv_path)!r}\n"
            f"OUTPUT_DIR = {str(output_dir)!r}\n"
            + code,
            encoding="utf-8",
        )
        completed = subprocess.run(
            [sys.executable, str(script_path)],
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr[-3000:])
    return completed.stdout[-10_000:]
