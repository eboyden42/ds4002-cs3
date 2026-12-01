"""Verify repository layout, file paths, imports, and README links.

Run from anywhere: python scripts/check_paths.py
Exits non-zero if any required item is missing. Local-only files (the HDF5
dataset and model weights) are reported as warnings.
"""

import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_ROOT_DIRS = {"data", "output", "scripts"}

REQUIRED = [
    "data/exclusions.csv",
    "data/processed/manifest.csv",
    "output/artifacts/handoff_manifest.json",
    "output/artifacts/trial_results.csv",
    "output/artifacts/setup_environment.json",
    "output/artifacts/embeddings/baseline_iresnet100.npz",
    "output/artifacts/embeddings/triplet_margin_selected.npz",
    "output/artifacts/embeddings/arcface_selected.npz",
    "output/artifacts/embeddings/supcon_selected.npz",
    "output/models/pretrained/.gitkeep",
    "output/models/metric_learning/.gitkeep",
    "scripts/preprocess/preprocess.py",
    "scripts/eval/DS_4002_Project_3_Evaluation.ipynb",
    "scripts/training/notebooks/setup.ipynb",
    "scripts/training/notebooks/00_setup_and_smoke_test.ipynb",
    "scripts/training/notebooks/01_export_baseline_embeddings.ipynb",
    "scripts/training/notebooks/02_train_metric_models.ipynb",
    "scripts/training/notebooks/03_export_selected_embeddings.ipynb",
]
LOCAL_ONLY = [
    "data/raw/Names100Dataset.tar.gz",
    "data/processed/faces.h5",
    "output/models/pretrained/iresnet100.pth",
]
STALE_NOTEBOOK_PATTERNS = [
    r"GLOSSARY\.md",
    r"(?<!output/)artifacts/face_name_metric_learning",
    r"(?<!output/)models/pretrained",
    r"scripts\.face_name_metrics",
]

failures = []
warnings = []


def check_layout():
    extra = sorted(
        p.name for p in ROOT.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name not in ALLOWED_ROOT_DIRS
    )
    if extra:
        failures.append(f"unexpected root directories: {extra}")


def check_files():
    failures.extend(f"missing {p}" for p in REQUIRED if not (ROOT / p).exists())
    warnings.extend(f"not present (local-only): {p}" for p in LOCAL_ONLY if not (ROOT / p).exists())


def check_imports():
    sys.path.insert(0, str(ROOT / "scripts" / "training"))
    for name in ("face_name_metrics", "face_name_metric_learning"):
        try:
            importlib.import_module(name)
        except Exception as error:
            failures.append(f"import {name} failed: {error!r}")


def check_notebooks():
    for path in sorted((ROOT / "scripts").rglob("*.ipynb")):
        cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
        source = "\n".join("".join(c["source"]) for c in cells)
        # Normalize the split-path style REPO / "output" / "artifacts" to slashes.
        source = re.sub(r'"\s*/\s*"', "/", source)
        for pattern in STALE_NOTEBOOK_PATTERNS:
            if re.search(pattern, source):
                failures.append(f"{path.relative_to(ROOT).as_posix()}: stale reference matching {pattern!r}")


def check_readme_links():
    link = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
    for readme in sorted(ROOT.rglob("*.md")):
        if any(part.startswith(".") or part in {"venv", "Names100Dataset"} for part in readme.relative_to(ROOT).parts):
            continue
        for target in link.findall(readme.read_text(encoding="utf-8")):
            if re.match(r"[a-z]+:|#", target):
                continue
            relative = target.split("#")[0]
            resolved = ROOT / relative.lstrip("/") if relative.startswith("/") else readme.parent / relative
            if not resolved.exists():
                failures.append(f"{readme.relative_to(ROOT).as_posix()}: broken link {target}")


def main():
    check_layout()
    check_files()
    check_imports()
    check_notebooks()
    check_readme_links()
    for message in warnings:
        print(f"WARN  {message}")
    for message in failures:
        print(f"FAIL  {message}")
    print(f"{len(failures)} failure(s), {len(warnings)} warning(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
