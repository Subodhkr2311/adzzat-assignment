"""Sample page backend. The tasks/ folder is the single source of truth:
the API reads instruction.md and task.toml straight from each Harbor task."""
import json
import tomllib
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

ROOT = Path(__file__).resolve().parent.parent
TASKS_DIR = ROOT / "tasks"
RESULTS_FILE = ROOT / "results" / "results.json"

app = FastAPI(title="Adzzat sample tasks")


def load_results():
    return json.loads(RESULTS_FILE.read_text()) if RESULTS_FILE.exists() else {}


def load_task(task_dir: Path, results: dict):
    meta = tomllib.loads((task_dir / "task.toml").read_text()).get("metadata", {})
    return {
        "id": task_dir.name,
        "kind": meta.get("task_kind", "unknown"),
        "difficulty": meta.get("difficulty", "unknown"),
        "difficulty_note": meta.get("difficulty_note", ""),
        "tags": meta.get("tags", []),
        "statement": (task_dir / "instruction.md").read_text(),
        "results": results.get(task_dir.name, []),
    }


def all_tasks():
    results = load_results()
    return [load_task(d, results) for d in sorted(TASKS_DIR.iterdir())
            if (d / "task.toml").exists()]


@app.get("/api/tasks")
def list_tasks():
    return [{k: t[k] for k in ("id", "kind", "difficulty", "tags")} for t in all_tasks()]


@app.get("/api/tasks/{task_id}")
def get_task(task_id: str):
    for t in all_tasks():
        if t["id"] == task_id:
            return t
    raise HTTPException(status_code=404, detail="task not found")


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")
