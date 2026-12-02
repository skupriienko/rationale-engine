"""Mutation testing readiness checks for rationale-engine."""

from __future__ import annotations

import pathlib

import tomllib


def test_mutmut_configuration_and_paths_exist() -> None:
    repo_root = pathlib.Path(__file__).resolve().parents[2]
    pyproj = tomllib.loads((repo_root / "pyproject.toml").read_text(encoding="utf-8"))
    mut = pyproj["tool"]["mutmut"]

    assert isinstance(mut["paths_to_mutate"], list)
    assert len(mut["paths_to_mutate"]) >= 1
    for rel_path in mut["paths_to_mutate"]:
        target = repo_root / rel_path
        assert target.exists(), f"Missing mutation target: {rel_path}"
        assert "rust_core/worker.py" not in rel_path

    for extra in mut.get("also_copy", []):
        assert (repo_root / extra).exists(), f"Missing also_copy path: {extra}"
