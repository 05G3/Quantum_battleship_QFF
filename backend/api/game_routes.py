"""
Game API Routes
Handles HTTP endpoints for battleship game operations
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, List, Optional, Tuple
from pydantic import BaseModel

from game_logic.battleship_game import BattleshipGame, GameState
from quantum_radar.quantum_radar import QuantumRadar, Direction
from quantum_radar.classical_ai import classical_probability_grid, next_best_shot_from_grid
from quantum_radar.vqe_heatmap import generate_probability_heatmap


# Pydantic models for request/response
class ShotRequest(BaseModel):
    row: int
    col: int


class ShipPlacementRequest(BaseModel):
    ship_id: int
    size: int
    start_row: int
    start_col: int
    direction: str


class GameResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict] = None


# Global game instance (in production, use proper state management)
game_instance: Optional[BattleshipGame] = None
quantum_radar: Optional[QuantumRadar] = None


def get_game_instance() -> BattleshipGame:
    """Dependency to get game instance"""
    global game_instance
    if game_instance is None:
        game_instance = BattleshipGame()
    return game_instance


def get_quantum_radar() -> QuantumRadar:
    """Dependency to get quantum radar instance"""
    global quantum_radar
    if quantum_radar is None:
        quantum_radar = QuantumRadar()
    return quantum_radar


router = APIRouter()


@router.post("/start", response_model=GameResponse)
async def start_game(game: BattleshipGame = Depends(get_game_instance)):
    """Start a new battleship game"""
    try:
        # If already playing, return current status (idempotent behavior)
        if game.game_state == GameState.PLAYING:
            status = game.get_game_status()
            return GameResponse(
                success=True,
                message="Game already started",
                data={
                    "game_state": game.game_state.value,
                    "board_size": game.board_size,
                    "ship_sizes": game.ship_sizes,
                    "status": status
                }
            )

        success = game.start_game()
        if success:
            return GameResponse(
                success=True,
                message="Game started successfully!",
                data={
                    "game_state": game.game_state.value,
                    "board_size": game.board_size,
                    "ship_sizes": game.ship_sizes
                }
            )
        else:
            raise HTTPException(status_code=400, detail="Failed to start game")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/probabilities", response_model=GameResponse)
async def get_probabilities(
    ai: str = Query(default="quantum", pattern="^(quantum|classical)$"),
    game: BattleshipGame = Depends(get_game_instance),
    radar: QuantumRadar = Depends(get_quantum_radar),
):
    """
    Return a 10x10 probability matrix for next best shots using Quantum (VQE subgrid) or Classical AI.
    - For Quantum on 10x10, we compute a 4x4 window around last hit (or center if none) due to qubit limits.
    - Response includes recommended next shot.
    """
    try:
        board_state: List[List[int]] = game.get_board_state(hide_ships=False)
        n = len(board_state)

        # Derive hits/misses
        hits: List[Tuple[int, int]] = []
        misses: List[Tuple[int, int]] = []
        for r in range(n):
            for c in range(n):
                if board_state[r][c] == 2:
                    hits.append((r, c))
                elif board_state[r][c] == 3:
                    misses.append((r, c))

        if ai == "classical":
            prob_grid_np = classical_probability_grid(board_state)
            r_best, c_best, p_best = next_best_shot_from_grid(prob_grid_np, board_state)
            prob_list = [[(None if (isinstance(float(prob_grid_np[r, c]), float) and str(prob_grid_np[r, c]) == 'nan') else float(prob_grid_np[r, c])) for c in range(n)] for r in range(n)]
            return GameResponse(
                success=True,
                message="Classical probabilities computed",
                data={
                    "ai": "classical",
                    "probabilities": prob_list,
                    "recommended_next_shot": {"row": r_best, "col": c_best, "probability": p_best}
                }
            )

        # Quantum (VQE) with windowing
        # Choose 4x4 window
        win = 4
        if game.last_hit_position:
            hr, hc = game.last_hit_position
        else:
            hr, hc = n // 2, n // 2
        r0 = max(0, min(n - win, hr - win // 2))
        c0 = max(0, min(n - win, hc - win // 2))

        subgrid = [row[c0:c0 + win] for row in board_state[r0:r0 + win]]
        sub_hits = [(r - r0, c - c0) for (r, c) in hits if r0 <= r < r0 + win and c0 <= c < c0 + win]
        sub_misses = [(r - r0, c - c0) for (r, c) in misses if r0 <= r < r0 + win and c0 <= c < c0 + win]

        # Generate heatmap without display
        _, _, prob_sub = generate_probability_heatmap(
            grid=subgrid,
            hits=sub_hits,
            misses=sub_misses,
            show=False,
            title=None,
            use_twolocal=False,
            maxiter=50,
        )

        # Stitch into 10x10, None for NaNs
        prob_full: List[List[Optional[float]]] = [[0.0 for _ in range(n)] for __ in range(n)]
        candidates: List[Tuple[float, Tuple[int, int]]] = []
        for r in range(n):
            for c in range(n):
                prob_val: Optional[float]
                if r0 <= r < r0 + win and c0 <= c < c0 + win:
                    val = float(prob_sub[r - r0, c - c0])
                    # Mask already shot
                    if (r, c) in hits or (r, c) in misses:
                        prob_val = None
                    else:
                        prob_val = None if str(val) == 'nan' else val
                        if prob_val is not None:
                            candidates.append((prob_val, (r, c)))
                else:
                    # Outside window: set to 0 unless already shot
                    prob_val = None if ((r, c) in hits or (r, c) in misses) else 0.0
                prob_full[r][c] = prob_val

        candidates.sort(key=lambda x: x[0], reverse=True)
        best = candidates[0] if candidates else (0.0, (0, 0))

        return GameResponse(
            success=True,
            message="Quantum probabilities (VQE windowed) computed",
            data={
                "ai": "quantum",
                "window": {"r0": r0, "c0": c0, "size": win},
                "probabilities": prob_full,
                "recommended_next_shot": {"row": best[1][0], "col": best[1][1], "probability": best[0]}
            }
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", response_model=GameResponse)
async def get_game_status(game: BattleshipGame = Depends(get_game_instance)):
    """Get current game status"""
    try:
        status = game.get_game_status()
        return GameResponse(
            success=True,
            message="Game status retrieved",
            data=status
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/shot", response_model=GameResponse)
async def make_shot(
    shot_request: ShotRequest,
    game: BattleshipGame = Depends(get_game_instance)
):
    """Make a shot at the specified position (single-player mode)"""
    try:
        if game.game_state != GameState.PLAYING:
            raise HTTPException(status_code=400, detail="Game is not in playing state")
        
        # Make shot on target board
        result = game.make_shot((shot_request.row, shot_request.col))
        
        if result["success"]:
            # Ensure sunk_ship is JSON-serializable
            sunk_ship = result.get("sunk_ship")
            if sunk_ship is not None:
                sunk_ship = {
                    "id": sunk_ship.id,
                    "size": sunk_ship.size,
                    "positions": sunk_ship.positions,
                    "hits": sunk_ship.hits,
                    "is_sunk": sunk_ship.is_sunk,
                }

            return GameResponse(
                success=True,
                message=result["message"],
                data={
                    "hit": result["hit"],
                    "position": result["position"],
                    "sunk_ship": sunk_ship,
                    "game_over": result["game_over"],
                    "hit_count": result["hit_count"],
                    "total_shots": result["total_shots"],
                    "accuracy": result["hit_count"] / result["total_shots"] if result["total_shots"] > 0 else 0
                }
            )
        else:
            raise HTTPException(status_code=400, detail=result["message"])
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/board", response_model=GameResponse)
async def get_board(game: BattleshipGame = Depends(get_game_instance)):
    """Get game board state (single-player mode)"""
    try:
        board_state = game.get_board_state(hide_ships=True)
        ships_info = game.get_ship_positions()
        
        return GameResponse(
            success=True,
            message="Board state retrieved",
            data={
                "board_state": board_state,
                "ships": ships_info,
                "game_status": game.get_game_status()
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/place-ship", response_model=GameResponse)
async def place_ship(
    placement_request: ShipPlacementRequest,
    game: BattleshipGame = Depends(get_game_instance)
):
    """Place a ship on the board (for manual ship placement if needed)"""
    try:
        if game.game_state != GameState.SETUP:
            raise HTTPException(status_code=400, detail="Game is not in setup state")
        
        success = game.place_ship(
            game.target_board,
            placement_request.ship_id,
            placement_request.size,
            (placement_request.start_row, placement_request.start_col),
            placement_request.direction
        )
        
        if success:
            return GameResponse(
                success=True,
                message="Ship placed successfully",
                data={
                    "ship_id": placement_request.ship_id,
                    "size": placement_request.size,
                    "position": (placement_request.start_row, placement_request.start_col),
                    "direction": placement_request.direction
                }
            )
        else:
            raise HTTPException(status_code=400, detail="Failed to place ship")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reset", response_model=GameResponse)
async def reset_game(game: BattleshipGame = Depends(get_game_instance)):
    """Reset the game to initial state"""
    try:
        global game_instance
        game_instance = BattleshipGame()
        
        return GameResponse(
            success=True,
            message="Game reset successfully",
            data={"game_state": "setup"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quantum-prediction", response_model=GameResponse)
async def get_quantum_prediction(
    game: BattleshipGame = Depends(get_game_instance),
    radar: QuantumRadar = Depends(get_quantum_radar)
):
    """
    Get quantum prediction for adjacent cells after a hit
    
    Returns probabilities for adjacent cells to the last successful hit.
    Only returns predictions if there's a recent hit that hasn't been fully processed.
    """
    try:
        if not game.last_hit_position:
            # No hit yet - return empty prediction
            return GameResponse(
                success=True,
                message="No hit position available for prediction",
                data=None
            )
        
        # Get quantum prediction for adjacent cells
        prediction = radar.predict_adjacent_cells(
            game.last_hit_position,
            game.get_board_state(hide_ships=False)  # Don't hide ships for quantum radar
        )
        
        return GameResponse(
            success=True,
            message="Quantum prediction generated",
            data=prediction
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
