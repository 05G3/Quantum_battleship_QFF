# Jupyter/Colab interactive demo for dynamic VQE heatmap + histogram
# Usage:
#   - Open this file in Jupyter or Colab
#   - Run all cells (or copy content into a single cell)
#   - Use the widgets to add/remove hits and misses

import sys
import numpy as np
import matplotlib.pyplot as plt

# Ensure backend package is importable (adjust path if needed)
backend_path = "/Users/madakamrakeshdora/Documents/BattleShip_Game/backend"
if backend_path not in sys.path:
    sys.path.append(backend_path)

from quantum_radar.vqe_heatmap import vqe_cell_probabilities

try:
    import ipywidgets as widgets
    from IPython.display import display
except Exception as e:
    raise RuntimeError("ipywidgets is required for this demo. Install with: pip install ipywidgets")

# %matplotlib inline  # uncomment in notebooks if needed

# Grid size
n = 4
fig, axes = plt.subplots(1, 2, figsize=(10, 5))
ax0, ax1 = axes
colorbar = None


def _cell_to_qubit(r: int, c: int, n: int) -> int:
    return r * n + c


def update_heatmap_histogram(hits, misses, use_twolocal=False, maxiter=60, reps=2, zz_weight=0.0, optimizer_name="COBYLA"):
    global colorbar

    probs, _ = vqe_cell_probabilities(
        n=n,
        hits=set(hits),
        misses=set(misses),
        reps=reps,
        maxiter=maxiter,
        ansatz_type="twolocal" if use_twolocal else "real",
        zz_weight=zz_weight,
        optimizer_name=optimizer_name,
    )

    heatmap = np.zeros((n, n), dtype=float)
    for r in range(n):
        for c in range(n):
            heatmap[r, c] = probs[_cell_to_qubit(r, c, n)]

    for r, c in list(hits) + list(misses):
        if 0 <= r < n and 0 <= c < n:
            heatmap[r, c] = np.nan

    ax0.clear()
    im = ax0.imshow(heatmap, cmap="viridis", vmin=0.0, vmax=1.0)
    ax0.set_title("VQE Probability Heatmap")
    ax0.set_xticks(np.arange(n)); ax0.set_yticks(np.arange(n))
    ax0.tick_params(bottom=False, left=False, labelbottom=False, labelleft=False)

    if colorbar is not None:
        colorbar.remove()
    colorbar = fig.colorbar(im, ax=ax0, fraction=0.046, pad=0.04, label="Probability")

    ax1.clear()
    ax1.hist(probs, bins=10, range=(0.0, 1.0), color="#4e79a7", edgecolor="white", alpha=0.9)
    ax1.set_xlim(0.0, 1.0)
    ax1.set_title("P(|1>) Histogram")
    ax1.set_xlabel("Probability"); ax1.set_ylabel("Count")

    fig.canvas.draw_idle()


# Widgets
row = widgets.IntSlider(value=0, min=0, max=n-1, description='Row')
col = widgets.IntSlider(value=0, min=0, max=n-1, description='Col')
use_tl = widgets.Checkbox(value=False, description='TwoLocal')
reps = widgets.IntSlider(value=2, min=1, max=6, step=1, description='Reps')
maxiter = widgets.IntSlider(value=60, min=10, max=200, step=10, description='MaxIter')
zz_weight = widgets.FloatSlider(value=0.0, min=-0.5, max=0.5, step=0.05, description='ZZ weight')
optimizer = widgets.Dropdown(options=['COBYLA','SPSA','SLSQP','NFT'], value='COBYLA', description='Optimizer')

add_hit = widgets.Button(description='Add Hit')
add_miss = widgets.Button(description='Add Miss')
clear = widgets.Button(description='Clear')

hits_dynamic, misses_dynamic = [], []


def on_add_hit(_):
    hits_dynamic.append((row.value, col.value))
    update_heatmap_histogram(hits_dynamic, misses_dynamic, use_tl.value, maxiter.value, reps.value, zz_weight.value, optimizer.value)

def on_add_miss(_):
    misses_dynamic.append((row.value, col.value))
    update_heatmap_histogram(hits_dynamic, misses_dynamic, use_tl.value, maxiter.value, reps.value, zz_weight.value, optimizer.value)

def on_clear(_):
    hits_dynamic.clear(); misses_dynamic.clear()
    update_heatmap_histogram(hits_dynamic, misses_dynamic, use_tl.value, maxiter.value, reps.value, zz_weight.value, optimizer.value)

add_hit.on_click(on_add_hit)
add_miss.on_click(on_add_miss)
clear.on_click(on_clear)

# Initial draw
update_heatmap_histogram(hits_dynamic, misses_dynamic, use_tl.value, maxiter.value, reps.value, zz_weight.value, optimizer.value)

controls_top = widgets.HBox([row, col, add_hit, add_miss, clear])
controls_bottom = widgets.HBox([use_tl, reps, maxiter, zz_weight, optimizer])

try:
    display(controls_top)
    display(controls_bottom)
except Exception:
    # When run as plain script, just print usage
    print("Run this file inside Jupyter and ensure ipywidgets is installed.")
