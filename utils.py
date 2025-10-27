from __future__ import annotations

"""Shared utilities for the multi-agent maintenance workflow."""

from pathlib import Path
import json

from agents.tracing.processor_interface import TracingExporter

# ---------------------------------------------------------------------------
# Global disclaimer for all agents
# ---------------------------------------------------------------------------

DISCLAIMER = (
    "DISCLAIMER: I am an AI language model providing maintenance analysis based on sensor data. "
    "This analysis is for informational purposes only. Always consult qualified maintenance "
    "engineers and follow proper safety protocols before taking any action on equipment.\n\n"
)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT_DIR: Path = Path(__file__).resolve().parent  # repository root


def repo_path(rel: str | Path) -> Path:
    """Return an absolute Path inside the repository given a relative string."""
    return (ROOT_DIR / rel).resolve()


def outputs_dir() -> Path:
    """Return the global `outputs/` folder, creating it if needed."""
    out = repo_path("outputs")
    out.mkdir(parents=True, exist_ok=True)
    return out


def output_file(filename: str) -> Path:
    """Return a path to a file in the outputs directory."""
    return outputs_dir() / filename

# ---------------------------------------------------------------------------
# Prompt loader
# ---------------------------------------------------------------------------

PROMPTS_DIR: Path = repo_path("prompts")


def load_prompt(name: str, **subs) -> str:
    """Load a Markdown prompt template and substitute <PLACEHOLDERS>."""
    content = (PROMPTS_DIR / name).read_text(encoding='utf-8')
    for key, val in subs.items():
        content = content.replace(f"<{key}>", str(val))
    return content

# ---------------------------------------------------------------------------
# File Span Exporter for tracing
# ---------------------------------------------------------------------------

class FileSpanExporter(TracingExporter):
    """Write spans/traces to a JSONL file under `logs/`."""

    def __init__(self, logfile: str | Path = "logs/agent_traces.jsonl") -> None:
        path = repo_path(logfile)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.logfile = path

    def export(self, items):  # noqa: D401 – simple signature required by SDK
        with self.logfile.open("a", encoding="utf-8") as f:
            for item in items:
                try:
                    f.write(json.dumps(item.export(), default=str) + "\n")
                except Exception:
                    f.write(str(item) + "\n")