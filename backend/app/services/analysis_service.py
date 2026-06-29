import json
import shutil
import uuid
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.analysis import AnalysisFile
from app.services.model_router import TaskType
from app.services.openai_service import OpenAIService
from app.services.python_sandbox import run_sandboxed_python


class AnalysisService:
    """Coordinates CSV upload and Python-based data analysis."""

    def __init__(self, session: AsyncSession, openai_service: OpenAIService | None = None) -> None:
        self.session = session
        self.openai_service = openai_service or OpenAIService()

    async def save_csv(self, upload: UploadFile) -> AnalysisFile:
        """Persist the uploaded CSV and store lightweight dataset metadata."""

        safe_name = Path(upload.filename or "dataset.csv").name
        storage_path = settings.upload_dir / f"{uuid.uuid4()}-{safe_name}"
        with storage_path.open("wb") as output:
            shutil.copyfileobj(upload.file, output)

        frame = pd.read_csv(storage_path)
        analysis_file = AnalysisFile(
            filename=safe_name,
            storage_path=str(storage_path),
            row_count=len(frame),
            column_count=len(frame.columns),
        )
        self.session.add(analysis_file)
        await self.session.flush()
        return analysis_file

    async def analyze(self, file_id: uuid.UUID, question: str) -> dict[str, Any]:
        """Generate analysis code, run it in the sandbox, and return artifacts."""

        analysis_file = await self.session.get(AnalysisFile, file_id)
        if not analysis_file:
            raise ValueError("Analysis file not found.")

        csv_path = Path(analysis_file.storage_path)
        frame = pd.read_csv(csv_path)
        code = await self._generate_code(question, frame)
        output_dir = settings.analysis_output_dir / str(file_id)
        stdout = run_sandboxed_python(code, csv_path=csv_path, output_dir=output_dir)

        parsed = _parse_json_stdout(stdout)
        charts = sorted(str(path) for path in output_dir.glob("*.png"))
        return {
            "answer": parsed.get("answer", "Analysis completed."),
            "statistics": parsed.get("statistics", {}),
            "charts": charts,
            "code": code,
        }

    async def _generate_code(self, question: str, frame: pd.DataFrame) -> str:
        """Ask the model for Python code using only the dataset schema."""

        columns = ", ".join(f"{column} ({dtype})" for column, dtype in frame.dtypes.items())
        if not self.openai_service.client:
            return default_analysis_code(question)

        response = await self.openai_service.response(
            instructions=(
                "Generate Python analysis code only, no markdown. The runtime provides CSV_PATH and "
                "OUTPUT_DIR. Use pandas, numpy, and matplotlib only. Print one JSON object with keys "
                "answer and statistics. Save charts as PNG files in OUTPUT_DIR when useful."
            ),
            input_messages=[
                {
                    "role": "user",
                    "content": f"Question: {question}\nDataset columns: {columns}",
                }
            ],
            task_type=TaskType.REASONING,
        )
        return getattr(response, "output_text", "").strip()


def default_analysis_code(question: str) -> str:
    """Fallback analysis code for local development without an OpenAI key."""

    return f'''
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

df = pd.read_csv(CSV_PATH)
numeric = df.select_dtypes(include=[np.number])
stats = numeric.describe().round(3).to_dict() if not numeric.empty else {{}}

if not numeric.empty:
    ax = numeric.mean(numeric_only=True).sort_values(ascending=False).head(8).plot(kind="bar")
    ax.set_title("Top numeric column averages")
    ax.figure.tight_layout()
    ax.figure.savefig(Path(OUTPUT_DIR) / "numeric_summary.png")
    plt.close(ax.figure)

print(json.dumps({{
    "answer": "Completed analysis for: {question[:200]}",
    "statistics": {{
        "rows": int(len(df)),
        "columns": list(df.columns),
        "numeric_summary": stats
    }}
}}, default=str))
'''


def _parse_json_stdout(stdout: str) -> dict[str, Any]:
    """Read the last JSON object printed by the generated analysis script."""

    for line in reversed(stdout.splitlines()):
        try:
            return json.loads(line)
        except json.JSONDecodeError:
            continue
    return {"answer": stdout.strip() or "Analysis completed.", "statistics": {}}
