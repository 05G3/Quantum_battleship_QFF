"""
Classical AI probability model for Battleship.
Produces a 10x10 probability grid using simple heuristics:
- Prefer extending lines from existing hits
- Avoid already shot cells (hits/misses)
- Slightly prefer cells adjacent to ship parts if visible
"""
from __future__ import annotations

from typing import List, Tuple
import numpy as np

Coord = Tuple[int, int]


def classical_probability_grid(board_state: List[List[int]]) -> np.ndarray:
    n = len(board_state)
    grid = np.zeros((n, n), dtype=float)

    def is_valid(r: int, c: int) -> bool:
        return 0 <= r < n and 0 <= c < n

    # Scan board
    for r in range(n):
        for c in range(n):
            cell = board_state[r][c]
            if cell in (2, 3):
                # already shot cells have no probability to target next
                grid[r, c] = np.nan
                continue

            score = 0.1
            # Adjacent to hits increases probability (line continuation)
            hits_adj = 0
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                rr, cc = r + dr, c + dc
                if is_valid(rr, cc) and board_state[rr][cc] == 2:
                    hits_adj += 1
            score += 0.25 * hits_adj

            # Penalize proximity to misses
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                rr, cc = r + dr, c + dc
                if is_valid(rr, cc) and board_state[rr][cc] == 3:
                    score -= 0.1

            # Visible ship part (if not hidden) is highly attractive
            if cell == 1:
                score += 0.6

            grid[r, c] = max(0.0, score)

    # Normalize unshot cells only
    mask = ~np.isnan(grid)
    vals = grid[mask]
    if vals.size > 0:
        mn, mx = float(vals.min()), float(vals.max())
        if mx > mn:
            grid[mask] = (vals - mn) / (mx - mn)
        else:
            grid[mask] = 0.0

    return grid


def next_best_shot_from_grid(prob_grid: np.ndarray, board_state: List[List[int]]) -> Tuple[int, int, float]:
    n = prob_grid.shape[0]
    best = (-1, -1, -1.0)
    for r in range(n):
        for c in range(n):
            if board_state[r][c] in (2, 3):
                continue
            val = prob_grid[r, c]
            if isinstance(val, float) and np.isnan(val):
                continue
            if val > best[2]:
                best = (r, c, float(val))
    if best[0] == -1:
        return (0, 0, 0.0)
    return best
