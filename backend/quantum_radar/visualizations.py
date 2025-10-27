"""
Visualization helpers for quantum circuit and probability comparisons.
"""
from __future__ import annotations

import os
import io
import time
from typing import Iterable, List, Optional, Sequence, Tuple

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from qiskit.visualization import circuit_drawer
from qiskit.circuit import QuantumCircuit


Coord = Tuple[int, int]


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def compute_classical_probs(grid: List[List[int]],
                            hits: Iterable[Coord],
                            misses: Iterable[Coord]) -> np.ndarray:
    """Simple rule-based baseline probability per cell (flattened):
    - Penalize already shot cells to zero
    - Favor cells adjacent to hits
    - Slight penalty near misses
    Returns vector of length n*n in [0,1].
    """
    n = len(grid)
    hits_set = set(hits)
    misses_set = set(misses)
    scores = np.zeros(n * n, dtype=float)

    def neighbors(r: int, c: int):
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            rr, cc = r+dr, c+dc
            if 0 <= rr < n and 0 <= cc < n:
                yield rr, cc

    for r in range(n):
        for c in range(n):
            idx = r * n + c
            if (r, c) in hits_set or (r, c) in misses_set:
                scores[idx] = 0.0
                continue
            s = 0.1
            # bonus for adjacency to hits
            for rr, cc in neighbors(r, c):
                if (rr, cc) in hits_set:
                    s += 0.4
                if (rr, cc) in misses_set:
                    s -= 0.15
            scores[idx] = max(0.0, s)

    # normalize to [0,1]
    if scores.max() > 0:
        scores = scores / scores.max()
    return scores


def save_circuit_diagram(circuit: QuantumCircuit,
                         out_path: str,
                         fmt: str = "png") -> str:
    """Render and save a circuit diagram using qiskit.visualization.circuit_drawer.
    Returns the saved file path.
    """
    ensure_dir(os.path.dirname(out_path))
    # circuit_drawer can write directly to file via filename argument
    circuit_drawer(circuit, output="mpl", filename=out_path)
    # When filename provided, qiskit will append extension based on given path
    # Ensure extension matches fmt
    if not out_path.lower().endswith(f".{fmt}"):
        out_path = f"{out_path}.{fmt}"
    return out_path


def save_histogram_comparison(quantum_probs: Sequence[float],
                              classical_probs: Sequence[float],
                              out_path: str,
                              title: str = "Classical vs Quantum Probabilities") -> str:
    """Render and save a side-by-side/overlay histogram comparison.
    Returns saved path.
    """
    ensure_dir(os.path.dirname(out_path))
    q = np.array(quantum_probs, dtype=float)
    c = np.array(classical_probs, dtype=float)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bins = np.linspace(0.0, 1.0, 11)
    ax.hist(c, bins=bins, alpha=0.6, label="Classical", color="#e15759", edgecolor="white")
    ax.hist(q, bins=bins, alpha=0.6, label="Quantum", color="#4e79a7", edgecolor="white")
    ax.set_xlim(0.0, 1.0)
    ax.set_xlabel("Probability P(|1>) or Target Likelihood")
    ax.set_ylabel("Count")
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def difference_index(quantum_probs: Sequence[float], classical_probs: Sequence[float]) -> float:
    """Compute a simple difference index between quantum and classical distributions.
    Here: mean absolute difference.
    """
    q = np.array(quantum_probs, dtype=float)
    c = np.array(classical_probs, dtype=float)
    if q.shape != c.shape:
        # pad/truncate to min length
        m = min(len(q), len(c))
        q, c = q[:m], c[:m]
    return float(np.mean(np.abs(q - c)))
