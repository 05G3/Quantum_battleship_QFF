"""
Quantum API Routes
Handles HTTP endpoints for quantum radar operations
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, List, Optional, Tuple
import logging
import json
import math
import numpy as np
from pydantic import BaseModel
import io
import base64
import os
import time

from quantum_radar.quantum_radar import QuantumRadar, Direction
from game_logic.battleship_game import BattleshipGame
from quantum_radar.vqe_heatmap import generate_probability_heatmap, vqe_cell_probabilities, optimizer_sweep
from quantum_radar.visualizations import (
    ensure_dir,
    save_circuit_diagram,
    save_histogram_comparison,
    compute_classical_probs,
    difference_index,
)


# Pydantic models for request/response
class QuantumPredictionRequest(BaseModel):
    hit_position: Tuple[int, int]
    board_state: List[List[int]]


class QuantumAnalysisResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict] = None


class VQEHeatmapRequest(BaseModel):
    board_state: Optional[List[List[int]]] = None  # 0 empty, 1 ship (optional), 2 hit, 3 miss
    grid: Optional[List[List[int]]] = None         # alias for board_state
    hits: Optional[List[Tuple[int, int]]] = None
    misses: Optional[List[Tuple[int, int]]] = None
    use_twolocal: bool = False
    maxiter: int = 60
    ansatz: Optional[str] = None  # "real" or "twolocal"
    optimizer: Optional[str] = None  # COBYLA, SPSA, SLSQP, NFT
    reps: Optional[int] = None
    zz_weight: Optional[float] = 0.0


class VQEHeatmapResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict] = None


# Global instances
quantum_radar: Optional[QuantumRadar] = None


def get_quantum_radar() -> QuantumRadar:
    """Dependency to get quantum radar instance"""
    global quantum_radar
    if quantum_radar is None:
        quantum_radar = QuantumRadar()
    return quantum_radar


router = APIRouter()

# Logger and simple cache
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# naive in-memory cache with TTL
_CACHE: Dict[str, Tuple[float, Dict]] = {}
_CACHE_TTL_SECONDS = 60.0

def _cache_key(obj: Dict) -> str:
    try:
        return json.dumps(obj, sort_keys=True)
    except Exception:
        return str(obj)

def _cache_get(key: str) -> Optional[Dict]:
    entry = _CACHE.get(key)
    if not entry:
        return None
    ts, data = entry
    if time.time() - ts > _CACHE_TTL_SECONDS:
        _CACHE.pop(key, None)
        return None
    return data

def _cache_set(key: str, data: Dict):
    _CACHE[key] = (time.time(), data)


@router.post("/predict-adjacent", response_model=QuantumAnalysisResponse)
async def predict_adjacent_cells(
    request: QuantumPredictionRequest,
    radar: QuantumRadar = Depends(get_quantum_radar)
):
    """
    Predict probabilities for adjacent cells to a hit position
    
    Args:
        request: Contains hit position and board state
        
    Returns:
        QuantumAnalysisResponse: Adjacent cell predictions with probabilities
    """
    try:
        # Get quantum prediction for adjacent cells
        prediction = radar.predict_adjacent_cells(
            request.hit_position,
            request.board_state
        )
        
        return QuantumAnalysisResponse(
            success=True,
            message="Adjacent cell prediction completed",
            data=prediction
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Adjacent prediction failed: {str(e)}")


@router.post("/explain-adjacent", response_model=QuantumAnalysisResponse)
async def explain_adjacent(
    request: QuantumPredictionRequest,
    radar: QuantumRadar = Depends(get_quantum_radar)
):
    """
    Return the adjacent-cells prediction along with a rich explanation detailing
    sunk detection, pattern analysis, probability boosts, noise and a classical baseline.
    """
    try:
        explanation = radar.explain_adjacent_prediction(
            request.hit_position,
            request.board_state
        )
        return QuantumAnalysisResponse(
            success=True,
            message="Explainable adjacent prediction completed",
            data=explanation
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Explainable prediction failed: {str(e)}")


@router.post("/predict", response_model=QuantumAnalysisResponse)
async def predict_next_ship_part(
    request: QuantumPredictionRequest,
    radar: QuantumRadar = Depends(get_quantum_radar)
):
    """
    Predict the next ship part location using quantum radar
    
    Args:
        request: Contains hit position and board state
        
    Returns:
        QuantumAnalysisResponse: Prediction results with probabilities
    """
    try:
        # Get quantum prediction
        probabilities = radar.predict_next_ship_part(
            request.hit_position,
            request.board_state
        )
        
        # Get best prediction
        best_direction, confidence = radar.get_best_prediction(
            request.hit_position,
            request.board_state
        )
        
        return QuantumAnalysisResponse(
            success=True,
            message="Quantum prediction completed",
            data={
                "probabilities": probabilities,
                "best_direction": best_direction.value,
                "confidence": confidence,
                "hit_position": request.hit_position
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quantum prediction failed: {str(e)}")


@router.post("/baseline-adjacent", response_model=QuantumAnalysisResponse)
async def baseline_adjacent(
    request: QuantumPredictionRequest,
    radar: QuantumRadar = Depends(get_quantum_radar)
):
    """
    Provide a classical baseline adjacent prediction for comparison with quantum radar.
    """
    try:
        baseline = radar.classical_baseline_adjacent(
            request.hit_position,
            request.board_state
        )
        return QuantumAnalysisResponse(
            success=True,
            message="Classical baseline adjacent prediction completed",
            data=baseline
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Baseline prediction failed: {str(e)}")


@router.post("/vqe-heatmap", response_model=VQEHeatmapResponse)
async def vqe_heatmap(request: VQEHeatmapRequest):
    """
    Run a small VQE over the provided grid to produce a probability heatmap.
    Returns an (n x n) probability matrix (0..1, None for already-shot cells) and top recommendations.
    Note: limited to n*n <= 16 for demo performance.
    """
    try:
        grid = request.grid or request.board_state
        if grid is None:
            raise HTTPException(status_code=400, detail="Provide 'grid' or 'board_state'.")

        n = len(grid)
        if any(len(row) != n for row in grid):
            raise HTTPException(status_code=400, detail="Grid must be square NxN.")

        # Build hits/misses sets
        hits = set(request.hits or [])
        misses = set(request.misses or [])

        # If not provided, derive from board_state semantics
        if not request.hits and not request.misses:
            for r in range(n):
                for c in range(n):
                    if grid[r][c] == 2:
                        hits.add((r, c))
                    elif grid[r][c] == 3:
                        misses.add((r, c))

        # Params
        ansatz_flag = (request.ansatz or ("twolocal" if request.use_twolocal else "real")).lower()
        use_twolocal = ansatz_flag == "twolocal"
        optimizer_name = (request.optimizer or "COBYLA").upper()
        reps = int(request.reps or 2)
        zz_weight = float(request.zz_weight or 0.0)

        # Cache key
        ck = _cache_key({
            "route": "vqe_heatmap",
            "grid": grid,
            "hits": sorted(list(hits)),
            "misses": sorted(list(misses)),
            "ansatz": ansatz_flag,
            "optimizer": optimizer_name,
            "reps": reps,
            "maxiter": request.maxiter,
            "zz_weight": zz_weight,
        })
        cached = _cache_get(ck)
        if cached:
            return VQEHeatmapResponse(success=True, message="VQE heatmap (cached)", data=cached)

        t0 = time.time()

        # Generate heatmap (no GUI display)
        fig, _, prob_grid = generate_probability_heatmap(
            grid=grid,
            hits=hits,
            misses=misses,
            show=False,
            title=None,
            use_twolocal=use_twolocal,
            maxiter=request.maxiter,
            zz_weight=zz_weight,
            optimizer_name=optimizer_name,
        )

        # Encode figure (includes heatmap + circuit + histogram) as base64 PNG
        img_b64 = None
        try:
            buf = io.BytesIO()
            fig.savefig(buf, format='png', bbox_inches='tight', dpi=150)
            buf.seek(0)
            img_b64 = base64.b64encode(buf.read()).decode('ascii')
        except Exception:
            img_b64 = None

        # Convert to JSON-friendly and compute top-3 recommendations
        prob_list: List[List[Optional[float]]] = []
        candidates: List[Tuple[float, Tuple[int, int]]] = []
        for r in range(n):
            row_list: List[Optional[float]] = []
            for c in range(n):
                val = prob_grid[r, c]
                if isinstance(val, float) and math.isnan(val):
                    row_list.append(None)
                else:
                    row_list.append(float(val))
                    if (r, c) not in hits and (r, c) not in misses:
                        candidates.append((float(val), (r, c)))
            prob_list.append(row_list)

        candidates.sort(key=lambda x: x[0], reverse=True)
        top3 = [
            {"position": pos, "probability": prob}
            for (prob, pos) in candidates[:3]
        ]

        payload = {
            "n": n,
            "probabilities": prob_list,
            "top_recommendations": top3,
            "hits": sorted(list(hits)),
            "misses": sorted(list(misses)),
            "ansatz": "TwoLocal" if use_twolocal else "RealAmplitudes",
            "reps": reps,
            "optimizer": optimizer_name,
            "zz_weight": zz_weight,
            "maxiter": request.maxiter,
            "figure_png_base64": (f"data:image/png;base64,{img_b64}" if img_b64 else None),
            "includes": {"circuit": True, "histogram": True, "heatmap": True},
            "timing_sec": round(time.time() - t0, 3),
        }
        _cache_set(ck, payload)
        logger.info("/vqe-heatmap params ansatz=%s optimizer=%s reps=%s maxiter=%s zz=%s n=%s", ansatz_flag, optimizer_name, reps, request.maxiter, zz_weight, n)
        return VQEHeatmapResponse(success=True, message="VQE heatmap generated", data=payload)

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"VQE heatmap failed: {str(e)}")


@router.post("/analyze", response_model=QuantumAnalysisResponse)
async def quantum_entanglement_analysis(
    request: QuantumPredictionRequest,
    radar: QuantumRadar = Depends(get_quantum_radar)
):
    """
    Perform advanced quantum entanglement analysis
    
    Args:
        request: Contains hit position and board state
        
    Returns:
        QuantumAnalysisResponse: Detailed quantum analysis
    """
    try:
        # Perform quantum entanglement analysis
        analysis = radar.quantum_entanglement_analysis(
            request.hit_position,
            request.board_state
        )
        
        return QuantumAnalysisResponse(
            success=True,
            message="Quantum entanglement analysis completed",
            data=analysis
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quantum analysis failed: {str(e)}")


@router.get("/radar-status", response_model=QuantumAnalysisResponse)
async def get_radar_status(radar: QuantumRadar = Depends(get_quantum_radar)):
    """Get quantum radar system status"""
    try:
        return QuantumAnalysisResponse(
            success=True,
            message="Quantum radar status retrieved",
            data={
                "backend": radar.backend.name,
                "shots": radar.shots,
                "entanglement_strength": radar.entanglement_strength,
                "direction_qubits": radar.direction_qubits,
                "hit_qubit": radar.hit_qubit,
                "status": "operational"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get radar status: {str(e)}")


@router.post("/simulate-circuit", response_model=QuantumAnalysisResponse)
async def simulate_quantum_circuit(
    request: QuantumPredictionRequest,
    radar: QuantumRadar = Depends(get_quantum_radar)
):
    """
    Simulate quantum circuit for visualization purposes
    
    Args:
        request: Contains hit position and board state
        
    Returns:
        QuantumAnalysisResponse: Circuit simulation results
    """
    try:
        # Create quantum circuit
        qc = radar.create_quantum_circuit(
            request.hit_position,
            request.board_state
        )
        
        # Execute circuit
        job = radar.backend.run(qc, shots=radar.shots)
        result = job.result()
        counts = result.get_counts(qc)
        
        # Get circuit information
        circuit_info = {
            "num_qubits": qc.num_qubits,
            "num_clbits": qc.num_clbits,
            "depth": qc.depth(),
            "size": qc.size(),
            "counts": counts
        }
        
        return QuantumAnalysisResponse(
            success=True,
            message="Quantum circuit simulation completed",
            data={
                "circuit_info": circuit_info,
                "hit_position": request.hit_position,
                "shots": radar.shots
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Circuit simulation failed: {str(e)}")


@router.get("/directions", response_model=QuantumAnalysisResponse)
async def get_available_directions():
    """Get available direction options"""
    try:
        directions = [direction.value for direction in Direction]
        
        return QuantumAnalysisResponse(
            success=True,
            message="Available directions retrieved",
            data={
                "directions": directions,
                "count": len(directions)
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get directions: {str(e)}")


@router.post("/calibrate", response_model=QuantumAnalysisResponse)
async def calibrate_quantum_radar(
    entanglement_strength: float = 0.8,
    radar: QuantumRadar = Depends(get_quantum_radar)
):
    """
    Calibrate quantum radar parameters
    
    Args:
        entanglement_strength: Strength of quantum entanglement (0.0 to 1.0)
        
    Returns:
        QuantumAnalysisResponse: Calibration results
    """
    try:
        # Validate entanglement strength
        if not 0.0 <= entanglement_strength <= 1.0:
            raise HTTPException(
                status_code=400, 
                detail="Entanglement strength must be between 0.0 and 1.0"
            )
        
        # Update radar parameters
        radar.entanglement_strength = entanglement_strength
        
        return QuantumAnalysisResponse(
            success=True,
            message="Quantum radar calibrated successfully",
            data={
                "entanglement_strength": radar.entanglement_strength,
                "calibration_time": "now",
                "status": "calibrated"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calibration failed: {str(e)}")


@router.get("/quantum-state", response_model=QuantumAnalysisResponse)
async def get_quantum_state_info():
    """Get quantum state information for visualization"""
    try:
        # This would typically come from a real quantum state
        # For simulation purposes, we'll return example data
        quantum_state_info = {
            "state_vector": [0.5, 0.5, 0.5, 0.5],  # Example amplitudes
            "phases": [0, 1.57, 3.14, 4.71],  # Example phases in radians
            "probabilities": [0.25, 0.25, 0.25, 0.25],  # Example probabilities
            "entanglement": True,
            "superposition": True
        }
        
        return QuantumAnalysisResponse(
            success=True,
            message="Quantum state information retrieved",
            data=quantum_state_info
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get quantum state: {str(e)}")


# New endpoints for visualizations

@router.get("/circuit", response_model=VQEHeatmapResponse)
async def get_circuit(n: int = 2, use_twolocal: bool = False, maxiter: int = 20):
    try:
        # Minimal empty grid and no shots
        grid = [[0 for _ in range(n)] for _ in range(n)]
        hits, misses = set(), set()

        # Run VQE to obtain the optimized circuit
        probs, circuit = vqe_cell_probabilities(
            n=n,
            hits=hits,
            misses=misses,
            reps=2,
            maxiter=maxiter,
            ansatz_type="twolocal" if use_twolocal else "real",
        )

        # Save circuit diagram
        base_dir = os.path.dirname(os.path.dirname(__file__))  # backend/
        out_dir = os.path.join(base_dir, "static", "circuits")
        ensure_dir(out_dir)
        ts = int(time.time())
        out_path = os.path.join(out_dir, f"circuit_n{n}_{'twolocal' if use_twolocal else 'real'}_{ts}.png")
        saved_path = save_circuit_diagram(circuit, out_path, fmt="png")
        # Build URL
        rel = saved_path.split("static/", 1)[-1]
        url = f"/static/{rel}"

        return VQEHeatmapResponse(
            success=True,
            message="Circuit diagram generated",
            data={
                "n": n,
                "ansatz": "TwoLocal" if use_twolocal else "RealAmplitudes",
                "maxiter": maxiter,
                "circuit_url": url,
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Circuit generation failed: {str(e)}")


class ComparisonRequest(BaseModel):
    grid: List[List[int]]
    hits: Optional[List[Tuple[int, int]]] = None
    misses: Optional[List[Tuple[int, int]]] = None
    use_twolocal: bool = False
    maxiter: int = 60
    ansatz: Optional[str] = None
    optimizer: Optional[str] = None
    reps: Optional[int] = None
    zz_weight: Optional[float] = 0.0


@router.post("/comparison", response_model=VQEHeatmapResponse)
async def comparison(req: ComparisonRequest):
    try:
        grid = req.grid
        n = len(grid)
        if any(len(row) != n for row in grid):
            raise HTTPException(status_code=400, detail="Grid must be square NxN.")

        hits = set(req.hits or [])
        misses = set(req.misses or [])

        # Params
        ansatz_flag = (req.ansatz or ("twolocal" if req.use_twolocal else "real")).lower()
        use_twolocal = ansatz_flag == "twolocal"
        optimizer_name = (req.optimizer or "COBYLA").upper()
        reps = int(req.reps or 2)
        zz_weight = float(req.zz_weight or 0.0)

        # Cache
        ck = _cache_key({
            "route": "comparison",
            "grid": grid,
            "hits": sorted(list(hits)),
            "misses": sorted(list(misses)),
            "ansatz": ansatz_flag,
            "optimizer": optimizer_name,
            "reps": reps,
            "maxiter": req.maxiter,
            "zz_weight": zz_weight,
        })
        cached = _cache_get(ck)
        if cached:
            return VQEHeatmapResponse(success=True, message="Comparison (cached)", data=cached)

        t0 = time.time()

        # Quantum probabilities via VQE
        q_probs, circuit = vqe_cell_probabilities(
            n=n,
            hits=hits,
            misses=misses,
            reps=reps,
            maxiter=req.maxiter,
            ansatz_type="twolocal" if use_twolocal else "real",
            zz_weight=zz_weight,
            optimizer_name=optimizer_name,
        )

        # Classical baseline probabilities
        c_probs = compute_classical_probs(grid, hits, misses)

        # Save comparison histogram
        base_dir = os.path.dirname(os.path.dirname(__file__))
        out_dir = os.path.join(base_dir, "static", "histograms")
        ensure_dir(out_dir)
        ts = int(time.time())
        hist_path = os.path.join(out_dir, f"comparison_n{n}_{'twolocal' if req.use_twolocal else 'real'}_{ts}.png")
        saved_hist = save_histogram_comparison(q_probs, c_probs, hist_path)
        rel_hist = saved_hist.split("static/", 1)[-1]
        hist_url = f"/static/{rel_hist}"

        # Optionally also save circuit
        circ_dir = os.path.join(base_dir, "static", "circuits")
        ensure_dir(circ_dir)
        circ_path = os.path.join(circ_dir, f"circuit_n{n}_{'twolocal' if req.use_twolocal else 'real'}_{ts}.png")
        saved_circ = save_circuit_diagram(circuit, circ_path)
        rel_circ = saved_circ.split("static/", 1)[-1]
        circ_url = f"/static/{rel_circ}"

        diff = difference_index(q_probs, c_probs)

        payload = {
            "n": n,
            "ansatz": "TwoLocal" if use_twolocal else "RealAmplitudes",
            "reps": reps,
            "optimizer": optimizer_name,
            "zz_weight": zz_weight,
            "maxiter": req.maxiter,
            "histogram_url": hist_url,
            "circuit_url": circ_url,
            "difference_index": diff,
            "timing_sec": round(time.time() - t0, 3),
        }
        _cache_set(ck, payload)
        logger.info("/comparison params ansatz=%s optimizer=%s reps=%s maxiter=%s zz=%s n=%s", ansatz_flag, optimizer_name, reps, req.maxiter, zz_weight, n)
        return VQEHeatmapResponse(success=True, message="Comparison generated", data=payload)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison generation failed: {str(e)}")


class SweepConfig(BaseModel):
    ansatz: Optional[str] = None
    optimizer: Optional[str] = None
    reps: Optional[int] = None
    maxiter: Optional[int] = None
    zz_weight: Optional[float] = None


class SweepRequest(BaseModel):
    grid: List[List[int]]
    hits: Optional[List[Tuple[int, int]]] = None
    misses: Optional[List[Tuple[int, int]]] = None
    configs: List[Dict]


@router.post("/sweep", response_model=VQEHeatmapResponse)
async def sweep(req: SweepRequest):
    try:
        grid = req.grid
        n = len(grid)
        if any(len(row) != n for row in grid):
            raise HTTPException(status_code=400, detail="Grid must be square NxN.")

        hits = set(req.hits or [])
        misses = set(req.misses or [])

        t0 = time.time()
        metrics = optimizer_sweep(n=n, hits=hits, misses=misses, configs=req.configs)
        payload = {
            "n": n,
            "metrics": metrics,
            "count": len(metrics),
            "timing_sec": round(time.time() - t0, 3)
        }
        return VQEHeatmapResponse(success=True, message="Sweep completed", data=payload)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sweep failed: {str(e)}")
