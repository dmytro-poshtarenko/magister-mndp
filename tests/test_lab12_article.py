from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, relative_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


article_metadata = load_module("lab12_article_metadata", "lab-12/article_metadata.py")
bibliography = load_module("lab12_bibliography", "lab-12/bibliography.py")
performance_data = load_module("lab12_performance_data", "lab-12/performance_data.py")


def test_structured_abstract_has_required_blocks() -> None:
    metadata = article_metadata.article_metadata()
    labels = [block.label for block in metadata.abstract_blocks]

    assert labels == ["Background/Objective", "Methods", "Results", "Conclusion"]
    assert all(len(block.text.split()) >= 10 for block in metadata.abstract_blocks)
    assert "Validation" in metadata.title


def test_bibliography_contains_required_entry_types_and_keys() -> None:
    entries = bibliography.bibliography_entries()
    entry_types = {entry.entry_type for entry in entries}
    keys = bibliography.citation_keys()
    bibtex = bibliography.render_bibtex()

    assert entry_types == {"book", "article", "inproceedings"}
    assert keys == ("sommerville2011", "knuth1974", "basili1996")
    assert "@book{sommerville2011" in bibtex
    assert "@article{knuth1974" in bibtex
    assert "@inproceedings{basili1996" in bibtex


def test_performance_data_is_increasing_under_load() -> None:
    measurements = performance_data.generate_performance_data()
    summary = performance_data.summarize_performance(measurements)

    assert len(measurements) == 10
    assert measurements[0].workload_units == 100
    assert measurements[-1].workload_units == 1000
    assert summary.last_time_ms > summary.first_time_ms
    assert summary.relative_growth > 1.0
    assert summary.mean_advantage_percent > 0


def test_generated_lab12_required_assets_exist() -> None:
    output_dir = ROOT / "lab-12" / "outputs"
    required_files = [
        ROOT / "lab-12" / "references.bib",
        output_dir / "lab12_abstract_blocks.csv",
        output_dir / "lab12_bibliography_entries.csv",
        output_dir / "lab12_performance_data.csv",
        output_dir / "lab12_time_vs_load.svg",
        output_dir / "lab12_time_vs_load.pdf",
        output_dir / "lab12_time_vs_load.png",
    ]

    for file_path in required_files:
        assert file_path.exists()
        assert file_path.stat().st_size > 0
