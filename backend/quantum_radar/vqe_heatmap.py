"""
VQE-based heatmap generator for Battleship.
- Each grid cell is mapped to a qubit.
- Build a simple Hamiltonian H = sum_i c_i * Z_i that encodes cell likelihoods.
- Run VQE to approximate the ground state and extract per-qubit |1> probabilities.
- Convert to a 2D heatmap and overlay markers for hits (✔) and misses (✖).

Note: VQE scales exponentially. For practical use, keep N*N <= ~16 for quick demos.
"""
from __future__ import annotations

from typing import Iterable, List, Sequence, Set, Tuple, Optional

import numpy as np

from qiskit.circuit import QuantumCircuit
from qiskit.circuit.library import RealAmplitudes, TwoLocal
from qiskit.quantum_info import SparsePauliOp, Statevector
from qiskit_algorithms import VQE
from qiskit_algorithms.optimizers import COBYLA, SPSA, NFT, SLSQP
try:
    from qiskit.primitives import Estimator
except Exception:
    from qiskit_aer.primitives import Estimator

import matplotlib
matplotlib.use("Agg")  # non-interactive backend for servers
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm


Coord = Tuple[int, int]


def _cell_to_qubit(r: int, c: int, n: int) -> int:
    return r * n + c


def _neighbors(r: int, c: int, n: int) -> List[Coord]:
    nbrs: List[Coord] = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        rr, cc = r + dr, c + dc
        if 0 <= rr < n and 0 <= cc < n:
            nbrs.append((rr, cc))
    return nbrs


def _build_linear_z_hamiltonian(n: int, hits: Set[Coord], misses: Set[Coord]) -> SparsePauliOp:
    """
    Build H = sum_i c_i * Z_i where coefficients c_i encode heuristics:
    - Encourage line continuation from hits (more negative c_i makes |1> favorable).
    - Discourage cells near misses (more positive c_i).
    - Neutral small bias otherwise.
    """
    num_qubits = n * n
    terms: List[SparsePauliOp] = []

    # Precompute heuristic scores per cell
    coeffs = np.zeros((n, n), dtype=float)
    for r in range(n):
        for c in range(n):
            score = 0.1  # base bias
            # Penalize already shot cells strongly (we won't choose them anyway)
            if (r, c) in hits:
                score += 1.0
            if (r, c) in misses:
                score += 0.8

            # Favor continuation along lines of hits
            # Horizontal/vertical sequences from neighbors
            h_line = 0
            if (r, c - 1) in hits or (r, c + 1) in hits:
                h_line += 1
            v_line = 0
            if (r - 1, c) in hits or (r + 1, c) in hits:
                v_line += 1
            score -= 0.4 * (h_line + v_line)

            # De-emphasize proximity to misses
            for rr, cc in _neighbors(r, c, n):
                if (rr, cc) in misses:
                    score += 0.15

            coeffs[r, c] = score

    # Convert to SparsePauliOp sum of Z on each qubit with coefficient c_i
    for r in range(n):
        for c in range(n):
            qi = _cell_to_qubit(r, c, n)
            z_str = ['I'] * (num_qubits)
            z_str[num_qubits - qi - 1] = 'Z'  # little endian mapping for SparsePauliOp strings
            pauli = ''.join(z_str)
            terms.append(SparsePauliOp.from_list([(pauli, float(coeffs[r, c]))]))

    # Sum all terms
    H = terms[0]
    for t in terms[1:]:
        H = H + t
    return H


def _build_pairwise_zz_hamiltonian(n: int, weight: float = 0.0) -> SparsePauliOp:
    """Optional adjacency coupling term: H_zz = weight * sum_{adjacent (i,j)} Z_i Z_j.
    Encourages/penalizes aligned configurations across neighbors.
    """
    if weight == 0.0:
        # Return a zero operator with the correct dimension
        num_qubits = n * n
        return SparsePauliOp.from_list([("I" * num_qubits, 0.0)])

    num_qubits = n * n
    terms: List[SparsePauliOp] = []
    for r in range(n):
        for c in range(n):
            qi = _cell_to_qubit(r, c, n)
            for rr, cc in _neighbors(r, c, n):
                qj = _cell_to_qubit(rr, cc, n)
                # Only one direction to avoid double-counting
                if qj <= qi:
                    continue
                pauli = ['I'] * num_qubits
                pauli[num_qubits - qi - 1] = 'Z'
                pauli[num_qubits - qj - 1] = 'Z'
                terms.append(SparsePauliOp.from_list([( ''.join(pauli), float(weight) )]))

    if not terms:
        return SparsePauliOp.from_list([("I" * num_qubits, 0.0)])
    H = terms[0]
    for t in terms[1:]:
        H = H + t
    return H


def _state_probabilities_from_params(ansatz: QuantumCircuit, params: Sequence[float]) -> np.ndarray:
    """Simulate statevector for the parameterized circuit and return per-qubit P(|1>)."""
    bound = ansatz.bind_parameters(params)
    sv = Statevector.from_instruction(bound)
    num_qubits = ansatz.num_qubits
    probs = np.zeros(num_qubits, dtype=float)

    # Compute per-qubit |1> probability by marginalizing statevector
    # For performance, use bitstring amplitudes
    dim = 2 ** num_qubits
    amps = sv.data
    # Probability of bit j being 1 is sum of |amp|^2 over states where bit j is 1
    for j in range(num_qubits):
        p = 0.0
        for basis in range(dim):
            if ((basis >> j) & 1) == 1:
                p += (amps[basis].real ** 2 + amps[basis].imag ** 2)
        probs[j] = p
    return probs


def vqe_cell_probabilities(n: int,
                           hits: Set[Coord],
                           misses: Set[Coord],
                           reps: int = 2,
                           maxiter: int = 100,
                           ansatz_type: str = "real",
                           zz_weight: float = 0.0,
                           optimizer_name: str = "COBYLA") -> np.ndarray:
    """
    Run a small VQE on H = sum c_i * Z_i and return per-qubit |1> probabilities.
    - n: board size (n x n)
    - hits/misses: sets of (r, c)
    - ansatz_type: "real" for RealAmplitudes, "twolocal" for TwoLocal
    """
    num_qubits = n * n

    # Build Hamiltonian: linear Z terms + optional pairwise ZZ couplings
    H_z = _build_linear_z_hamiltonian(n, hits, misses)
    H_zz = _build_pairwise_zz_hamiltonian(n, weight=zz_weight)
    H = H_z + H_zz

    # Choose ansatz
    if ansatz_type == "twolocal":
        ansatz = TwoLocal(num_qubits, rotation_blocks=["ry"], entanglement_blocks=["cz"], reps=reps)
    else:
        ansatz = RealAmplitudes(num_qubits, reps=reps, entanglement="linear")

    # Estimator-based VQE
    estimator = Estimator()
    opt_map = {
        "COBYLA": COBYLA(maxiter=maxiter),
        "SPSA": SPSA(maxiter=maxiter),
        "SLSQP": SLSQP(maxiter=maxiter),
        # NFT is gradient-free, robust, but may require tuning; include for sweep experiments
        "NFT": NFT(maxiter=maxiter),
    }
    optimizer = opt_map.get(optimizer_name.upper(), COBYLA(maxiter=maxiter))
    vqe = VQE(estimator=estimator, ansatz=ansatz, optimizer=optimizer)

    # Initial point is zeros by default; run VQE
    result = vqe.compute_minimum_eigenvalue(operator=H)

    # Extract optimal parameters robustly
    param_values = None
    try:
        param_values = result.optimal_point  # preferred
    except Exception:
        pass

    if param_values is None:
        # fallback zeros
        param_values = np.zeros(ansatz.num_parameters)
    else:
        # If dict, order according to ansatz.parameters
        if isinstance(param_values, dict):
            ordered = []
            for p in ansatz.parameters:
                ordered.append(float(param_values.get(p, 0.0)))
            param_values = np.array(ordered, dtype=float)
        else:
            param_values = np.array(param_values, dtype=float)

    probs = _state_probabilities_from_params(ansatz, param_values)
    bound_circuit = ansatz.bind_parameters(param_values)
    return probs, bound_circuit


def optimizer_sweep(n: int,
                    hits: Set[Coord],
                    misses: Set[Coord],
                    configs: List[dict]) -> List[dict]:
    """Run a small sweep over optimizer/ansatz/maxiter/reps/zz_weight settings.
    Each config may contain keys: ansatz_type, optimizer_name, maxiter, reps, zz_weight.
    Returns a list of metrics with objective value and simple stats of the probs distribution.
    """
    results: List[dict] = []
    for cfg in configs:
        ansatz_type = cfg.get("ansatz_type", "real")
        optimizer_name = cfg.get("optimizer_name", "COBYLA")
        maxiter = int(cfg.get("maxiter", 100))
        reps = int(cfg.get("reps", 2))
        zz_weight = float(cfg.get("zz_weight", 0.0))

        probs, circ = vqe_cell_probabilities(
            n=n,
            hits=hits,
            misses=misses,
            reps=reps,
            maxiter=maxiter,
            ansatz_type=ansatz_type,
            zz_weight=zz_weight,
            optimizer_name=optimizer_name,
        )

        # Simple metrics for comparison
        p_mean = float(np.mean(probs))
        p_std = float(np.std(probs))
        p_max = float(np.max(probs))
        p_min = float(np.min(probs))

        results.append({
            "ansatz_type": ansatz_type,
            "optimizer_name": optimizer_name,
            "maxiter": maxiter,
            "reps": reps,
            "zz_weight": zz_weight,
            "prob_mean": p_mean,
            "prob_std": p_std,
            "prob_max": p_max,
            "prob_min": p_min,
        })
    return results

def generate_probability_heatmap(grid: List[List[int]],
                                 hits: Iterable[Coord],
                                 misses: Iterable[Coord],
                                 *,
                                 show: bool = True,
                                 title: Optional[str] = None,
                                 use_twolocal: bool = False,
                                 maxiter: int = 100,
                                 zz_weight: float = 0.0,
                                 optimizer_name: str = "COBYLA"):
    """
    Generate a probability heatmap for unshot cells using a small VQE model.

    Returns (fig, ax, prob_grid):
    - fig, ax: matplotlib Figure/Axes
    - prob_grid: float ndarray (n x n) with NaN for already shot cells
    """
    n = len(grid)
    assert all(len(row) == n for row in grid), "Grid must be square NxN"

    hits_set = set(hits)
    misses_set = set(misses)

    # Guard for large grids
    if n * n > 16:
        raise ValueError("VQE heatmap limited to 16 qubits for performance. Use a subgrid or reduce size.")

    # Get per-qubit probabilities and the optimal bound circuit
    probs, circ = vqe_cell_probabilities(
        n=n,
        hits=hits_set,
        misses=misses_set,
        reps=2,
        maxiter=maxiter,
        ansatz_type="twolocal" if use_twolocal else "real",
        zz_weight=zz_weight,
        optimizer_name=optimizer_name,
    )

    # Map back to grid, mask shot cells
    prob_grid = np.zeros((n, n), dtype=float)
    for r in range(n):
        for c in range(n):
            qi = _cell_to_qubit(r, c, n)
            prob_grid[r, c] = probs[qi]

    # Normalize to [0, 1] for unshot cells only, unless all ships are already hit
    mask_unshot = np.ones((n, n), dtype=bool)
    for r, c in hits_set.union(misses_set):
        mask_unshot[r, c] = False

    # Determine if all ships are sunk based on the provided grid (cells with value 1 are ships)
    ship_cells = {(r, c) for r in range(n) for c in range(n) if grid[r][c] == 1}
    all_ships_sunk = len(ship_cells) > 0 and ship_cells.issubset(hits_set)

    if all_ships_sunk:
        # Force probabilities to 0 for any remaining unshot cells
        prob_grid[mask_unshot] = 0.0
    else:
        unshot_vals = prob_grid[mask_unshot]
        if unshot_vals.size > 0:
            mn, mx = float(unshot_vals.min()), float(unshot_vals.max())
            if mx > mn:
                prob_grid[mask_unshot] = (unshot_vals - mn) / (mx - mn)
            else:
                prob_grid[mask_unshot] = 0.0

    # Mask already shot cells with NaN for visualization
    for r, c in hits_set.union(misses_set):
        prob_grid[r, c] = np.nan

    # Plot heatmap with discrete colors: 0=unshot(blue), 1=hit(green), 2=miss(red)
    fig, ax = plt.subplots(figsize=(max(4, n * 0.5) + 3.5, max(4, n * 0.5) + 3), constrained_layout=True)
    status_grid = np.zeros((n, n), dtype=int)
    for r, c in hits_set:
        status_grid[r, c] = 1
    for r, c in misses_set:
        status_grid[r, c] = 2
    cmap = ListedColormap(["#1f77b4", "#2ca02c", "#d62728"])  # blue, green, red
    norm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5], cmap.N)
    ax.imshow(status_grid, cmap=cmap, norm=norm)

    # Grid lines
    ax.set_xticks(np.arange(n) - 0.5, minor=True)
    ax.set_yticks(np.arange(n) - 0.5, minor=True)
    ax.grid(which='minor', color='w', linestyle='-', linewidth=1)
    ax.tick_params(which='both', bottom=False, left=False, labelbottom=False, labelleft=False)

    # Annotate cells (hits/misses markers only)
    for r in range(n):
        for c in range(n):
            if (r, c) in hits_set:
                ax.text(c, r, '✔', ha='center', va='center', color='white', fontsize=14, fontweight='bold')
            elif (r, c) in misses_set:
                ax.text(c, r, '✖', ha='center', va='center', color='white', fontsize=14, fontweight='bold')

    # Draw the ansatz circuit on the right as an inset
    try:
        ax_circ = fig.add_axes([0.68, 0.1, 0.28, 0.8])
        ax_circ.set_title('Ansatz Circuit', fontsize=10)
        circ.draw(output='mpl', ax=ax_circ)
    except Exception:
        pass

    # Skip probability histogram since the map is now discrete status-based

    ax.set_title(title or 'VQE Probability Heatmap')

    if show:
        plt.show(block=False)

    return fig, ax, prob_grid

    
