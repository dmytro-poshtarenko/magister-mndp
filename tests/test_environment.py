"""Smoke test: methodological dependencies import under the project's Python."""

from __future__ import annotations

import hypothesis  # noqa: F401
import icontract  # noqa: F401 — side effect: availability check
import matplotlib
import numpy  # noqa: F401
import pandas  # noqa: F401

import scipy.stats  # noqa: F401
import seaborn  # noqa: F401

from github import Github  # noqa: F401 — PyGithub exposes the ``github`` namespace

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402 — after Agg

import sklearn  # noqa: E402, F401

plt.close("all")


def test_scientific_stack_imports() -> None:
    """If this fails, recreate the virtualenv or fix pyproject.toml dependencies."""
    assert matplotlib.get_backend().lower() == "agg"


def test_sklearn_presence() -> None:
    assert sklearn.__version__
