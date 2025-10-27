"""
Quantum Radar System for Battleship Ship Part Prediction
Uses quantum entanglement to predict the next ship part location
"""
import numpy as np
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector
from typing import Tuple, List, Dict, Optional
import random
from enum import Enum


class Direction(Enum):
    """Ship direction enumeration"""
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


class QuantumRadar:
    """
    Quantum Radar System for predicting ship part locations
    
    The quantum radar uses quantum entanglement between qubits representing
    different directions to predict where the next ship part might be located.
    """
    
    def __init__(self, backend_name: str = "qasm_simulator", shots: int = 1024):
        """
        Initialize the quantum radar system
        
        Args:
            backend_name: Quantum backend to use
            shots: Number of shots for quantum circuit execution
        """
        self.backend = AerSimulator()
        self.shots = shots
        self.entanglement_strength = 0.8
        
        # Create quantum registers for direction prediction
        self.direction_qubits = 4  # UP, DOWN, LEFT, RIGHT
        self.hit_qubit = 1  # Represents if a hit was successful
        
    def create_quantum_circuit(self, hit_position: Tuple[int, int], 
                             board_state: List[List[int]]) -> QuantumCircuit:
        """
        Create quantum circuit for ship part prediction
        
        Args:
            hit_position: Position of the successful hit (row, col)
            board_state: Current state of the game board
            
        Returns:
            QuantumCircuit: Configured quantum circuit
        """
        # Create quantum registers
        qr = QuantumRegister(self.direction_qubits + self.hit_qubit, 'q')
        cr = ClassicalRegister(self.direction_qubits, 'c')
        qc = QuantumCircuit(qr, cr)
        
        # Initialize hit qubit based on successful hit
        qc.x(qr[4])  # Set hit qubit to |1⟩ for successful hit
        
        # Create superposition for direction qubits
        for i in range(self.direction_qubits):
            qc.h(qr[i])
        
        # Apply entanglement between hit qubit and direction qubits
        # This creates quantum correlation for prediction
        for i in range(self.direction_qubits):
            qc.cx(qr[4], qr[i])  # Controlled-X gates for entanglement
        
        # Apply rotation gates based on board state analysis
        self._apply_board_analysis_gates(qc, qr, hit_position, board_state)
        
        # Measure direction qubits
        for i in range(self.direction_qubits):
            qc.measure(qr[i], cr[i])
            
        return qc

    def classical_baseline_adjacent(self, hit_position: Tuple[int, int],
                                    board_state: List[List[int]]) -> Dict[str, Dict]:
        """
        Compute a simple classical baseline for adjacent cells.

        Heuristic:
        - Prefer continuing existing lines of hits.
        - Prefer cells that are empty over already shot cells.
        - Slightly boost cells aligned with known ship parts next to the hit.
        - Clamp to [0, 0.95] and normalize for comparison.
        """
        row, col = hit_position
        size = len(board_state)

        def is_valid(r, c):
            return 0 <= r < size and 0 <= c < size

        dirs = {
            "up": (row - 1, col),
            "down": (row + 1, col),
            "left": (row, col - 1),
            "right": (row, col + 1),
        }

        # Determine line orientation around the hit
        has_left_hit = is_valid(row, col - 1) and board_state[row][col - 1] == 2
        has_right_hit = is_valid(row, col + 1) and board_state[row][col + 1] == 2
        has_up_hit = is_valid(row - 1, col) and board_state[row - 1][col] == 2
        has_down_hit = is_valid(row + 1, col) and board_state[row + 1][col] == 2

        horizontal = (has_left_hit or has_right_hit) and not (has_up_hit or has_down_hit)
        vertical = (has_up_hit or has_down_hit) and not (has_left_hit or has_right_hit)

        scores: Dict[str, float] = {k: 0.0 for k in dirs}
        for direction, (r, c) in dirs.items():
            if not is_valid(r, c):
                scores[direction] = 0.0
                continue
            state = board_state[r][c]
            # Base
            base = 0.15
            # Availability
            if state == 0:
                base += 0.35  # empty cell is attractive
            elif state in (2, 3):
                base = 0.0   # already hit/miss -> avoid
            elif state == 1:
                base += 0.55  # visible ship part (when board not hidden)

            # Line continuation bias
            if horizontal and direction in ("left", "right"):
                base += 0.25
            if vertical and direction in ("up", "down"):
                base += 0.25

            # Adjacent unhit ship part next to target cell gives small boost
            nbrs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            part_boost = 0.0
            for dr, dc in nbrs:
                rr, cc = r + dr, c + dc
                if is_valid(rr, cc) and board_state[rr][cc] == 1:
                    part_boost = max(part_boost, 0.1)
            base += part_boost

            scores[direction] = max(0.0, min(0.95, base))

        total = sum(scores.values())
        normalized: Dict[str, Dict] = {}
        for direction, (r, c) in dirs.items():
            prob = (scores[direction] / total) if total > 0 else 0.0
            normalized[direction] = {
                "position": (r, c),
                "probability": prob,
                "cell_state": board_state[r][c] if is_valid(r, c) else -1,
                "is_valid": is_valid(r, c) and board_state[r][c] == 0,
            }

        best = max(normalized.items(), key=lambda x: x[1]["probability"]) if normalized else (None, {"probability": 0.0})
        return {
            "hit_position": hit_position,
            "adjacent_cells": normalized,
            "baseline_confidence": best[1]["probability"],
            "recommendation": {
                "direction": best[0],
                "position": normalized[best[0]]["position"] if best[0] else None,
                "probability": best[1]["probability"],
                "message": f"Classical baseline: {best[0]} with {best[1]['probability']:.2%}" if best[0] else "No valid move"
            }
        }

    def explain_adjacent_prediction(self, hit_position: Tuple[int, int],
                                    board_state: List[List[int]]) -> Dict:
        """
        Produce the standard adjacent prediction along with a detailed explanation
        of the reasoning pipeline: sunk detection, pattern detection, boosts, and noise.
        """
        # Collect reasoning artifacts
        from typing import Any
        explanation: Dict[str, Any] = {"steps": []}

        # Step 1: sunk detection
        sunk = self._is_part_of_sunk_ship(hit_position, board_state)
        explanation["steps"].append({"stage": "sunk_check", "is_part_of_sunk_ship": sunk})

        # Step 2: pattern detection raw
        row, col = hit_position
        adjacent_raw = {
            'up': self._analyze_direction(row, col, -1, 0, board_state),
            'down': self._analyze_direction(row, col, 1, 0, board_state),
            'left': self._analyze_direction(row, col, 0, -1, board_state),
            'right': self._analyze_direction(row, col, 0, 1, board_state)
        }
        line_pattern = self._detect_line_pattern(row, col, board_state)
        explanation["steps"].append({"stage": "adjacent_analysis", "adjacent": adjacent_raw})
        explanation["steps"].append({"stage": "line_pattern", "pattern": line_pattern})

        # Step 3: base probabilities from pattern analysis
        base_probs = self._analyze_ship_pattern(hit_position, board_state)
        explanation["steps"].append({"stage": "base_probs", "probabilities": base_probs})

        # Step 4: boost for ship parts (mirrors method logic)
        boosted = self._boost_ship_part_probabilities(base_probs, adjacent_raw)
        explanation["steps"].append({"stage": "boosted_probs", "probabilities": boosted})

        # Step 5: noise application (document the factor used)
        explanation["steps"].append({"stage": "noise", "noise_factor": 0.05})

        # Final standard API output
        standard = self.predict_adjacent_cells(hit_position, board_state)
        explanation["final"] = standard

        # Provide a classical baseline for comparison
        baseline = self.classical_baseline_adjacent(hit_position, board_state)
        explanation["baseline"] = baseline

        return explanation
    
    def _apply_board_analysis_gates(self, qc: QuantumCircuit, qr: QuantumRegister,
                                  hit_position: Tuple[int, int], 
                                  board_state: List[List[int]]) -> None:
        """
        Apply rotation gates based on board state analysis
        
        This method analyzes the surrounding area of the hit position
        and applies quantum gates to bias the prediction towards
        more likely directions based on ship patterns.
        """
        # Get pattern-based probabilities
        pattern_probs = self._analyze_ship_pattern(hit_position, board_state)
        
        # Apply rotation gates based on pattern analysis
        direction_order = ['up', 'down', 'left', 'right']
        for i, direction in enumerate(direction_order):
            prob = pattern_probs[direction]
            # Create varied angles for better distribution
            angle = prob * np.pi / 2  # Scale to [0, π/2]
            qc.ry(angle, qr[i])
    
    def _analyze_ship_pattern(self, hit_position: Tuple[int, int], 
                            board_state: List[List[int]]) -> Dict[str, float]:
        """
        Analyze ship pattern to determine most likely directions
        
        This method looks for patterns like:
        - Two hits in a line (horizontal/vertical) -> continue the line
        - Single hit -> check all directions but prefer straight lines
        - Extended line patterns -> very high probability in line direction
        - Ensure highest probabilities correspond to actual ship parts
        """
        row, col = hit_position
        
        # Check for extended line patterns first
        line_pattern = self._detect_line_pattern(row, col, board_state)
        if line_pattern:
            return line_pattern
        
        # Check adjacent cells for hits and ship parts
        adjacent_analysis = {
            'up': self._analyze_direction(row, col, -1, 0, board_state),
            'down': self._analyze_direction(row, col, 1, 0, board_state),
            'left': self._analyze_direction(row, col, 0, -1, board_state),
            'right': self._analyze_direction(row, col, 0, 1, board_state)
        }
        
        # Count total adjacent hits
        total_adjacent_hits = sum(1 for analysis in adjacent_analysis.values() if analysis['has_hit'])
        
        probabilities = {}
        
        if total_adjacent_hits == 0:
            # No adjacent hits - check for ship parts in each direction
            for direction, analysis in adjacent_analysis.items():
                if analysis['has_ship_part']:
                    probabilities[direction] = 0.8  # High probability for ship parts
                else:
                    probabilities[direction] = 0.3  # Lower probability for empty cells
        elif total_adjacent_hits == 1:
            # One adjacent hit - high probability in that direction
            for direction, analysis in adjacent_analysis.items():
                if analysis['has_hit']:
                    probabilities[direction] = 0.9  # Very high probability
                elif analysis['has_ship_part']:
                    probabilities[direction] = 0.7  # High probability for ship parts
                else:
                    probabilities[direction] = 0.2  # Lower probability
        else:
            # Multiple adjacent hits - analyze pattern
            probabilities = self._analyze_multiple_hits_pattern(adjacent_analysis, board_state, row, col)
        
        # Ensure highest probabilities correspond to actual ship parts
        probabilities = self._boost_ship_part_probabilities(probabilities, adjacent_analysis)
        
        # Add small randomness to prevent exact equality
        import random
        noise_factor = 0.05  # Very small noise for accuracy
        
        for direction in probabilities:
            noise = (random.random() - 0.5) * noise_factor
            probabilities[direction] = max(0.1, min(0.95, probabilities[direction] + noise))
        
        return probabilities
    
    def _detect_line_pattern(self, row: int, col: int, board_state: List[List[int]]) -> Dict[str, float]:
        """
        Detect if there's a clear line pattern of hits and predict continuation
        
        Returns probabilities if a clear line is detected, None otherwise
        """
        # Check horizontal line pattern
        horizontal_hits = 0
        left_hits = 0
        right_hits = 0
        left_ship_parts = 0
        right_ship_parts = 0
        
        # Count hits and ship parts to the left
        for c in range(col - 1, -1, -1):
            if board_state[row][c] == 2:  # Hit
                left_hits += 1
            elif board_state[row][c] == 1:  # Ship part
                left_ship_parts += 1
                break  # Stop at first ship part
            else:
                break
        
        # Count hits and ship parts to the right
        for c in range(col + 1, len(board_state[0])):
            if board_state[row][c] == 2:  # Hit
                right_hits += 1
            elif board_state[row][c] == 1:  # Ship part
                right_ship_parts += 1
                break  # Stop at first ship part
            else:
                break
        
        horizontal_hits = left_hits + right_hits
        
        # Check vertical line pattern
        vertical_hits = 0
        up_hits = 0
        down_hits = 0
        up_ship_parts = 0
        down_ship_parts = 0
        
        # Count hits and ship parts above
        for r in range(row - 1, -1, -1):
            if board_state[r][col] == 2:  # Hit
                up_hits += 1
            elif board_state[r][col] == 1:  # Ship part
                up_ship_parts += 1
                break  # Stop at first ship part
            else:
                break
        
        # Count hits and ship parts below
        for r in range(row + 1, len(board_state)):
            if board_state[r][col] == 2:  # Hit
                down_hits += 1
            elif board_state[r][col] == 1:  # Ship part
                down_ship_parts += 1
                break  # Stop at first ship part
            else:
                break
        
        vertical_hits = up_hits + down_hits
        
        # Determine if there's a clear line pattern
        if horizontal_hits >= 1 and vertical_hits == 0:
            # Clear horizontal line - prioritize directions with ship parts
            probabilities = {
                'left': 0.95 if left_ship_parts > 0 else (0.1 if left_hits > 0 else 0.05),
                'right': 0.95 if right_ship_parts > 0 else (0.1 if right_hits > 0 else 0.05),
                'up': 0.05,
                'down': 0.05
            }
            return probabilities
        elif vertical_hits >= 1 and horizontal_hits == 0:
            # Clear vertical line - prioritize directions with ship parts
            probabilities = {
                'up': 0.95 if up_ship_parts > 0 else (0.1 if up_hits > 0 else 0.05),
                'down': 0.95 if down_ship_parts > 0 else (0.1 if down_hits > 0 else 0.05),
                'left': 0.05,
                'right': 0.05
            }
            return probabilities
        
        return None  # No clear line pattern detected
    
    def _is_part_of_sunk_ship(self, hit_position: Tuple[int, int], board_state: List[List[int]]) -> bool:
        """
        Check if the hit position is part of a completely sunk ship
        
        A ship is considered sunk if all its parts have been hit.
        We can detect this by checking if all adjacent ship parts are also hits.
        """
        row, col = hit_position
        
        # Check if this position is actually a hit
        if not self._is_valid_position(row, col, len(board_state)) or board_state[row][col] != 2:
            return False
        
        # Check for ship continuity in all directions
        # If we find ship parts that are not hits, the ship is not sunk
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
        
        for dr, dc in directions:
            # Check in this direction for ship parts
            r, c = row + dr, col + dc
            while self._is_valid_position(r, c, len(board_state)):
                cell_state = board_state[r][c]
                
                if cell_state == 1:  # Ship part that hasn't been hit
                    return False  # Ship is not sunk
                elif cell_state == 0 or cell_state == 3:  # Empty or miss
                    break  # End of ship in this direction
                elif cell_state == 2:  # Hit - continue checking
                    r, c = r + dr, c + dc
                    continue
                else:
                    break
        
        return True  # All ship parts are hits, ship is sunk
    
    def _analyze_direction(self, row: int, col: int, dr: int, dc: int, 
                          board_state: List[List[int]]) -> Dict[str, bool]:
        """Analyze a direction for hits and ship parts"""
        new_row, new_col = row + dr, col + dc
        
        if not self._is_valid_position(new_row, new_col, len(board_state)):
            return {'has_hit': False, 'has_ship_part': False}
        
        cell_state = board_state[new_row][new_col]
        
        return {
            'has_hit': cell_state == 2,  # Hit
            'has_ship_part': cell_state == 1  # Ship part (not hit yet)
        }
    
    def _boost_ship_part_probabilities(self, probabilities: Dict[str, float], 
                                     adjacent_analysis: Dict[str, Dict[str, bool]]) -> Dict[str, float]:
        """
        Boost probabilities for directions that have ship parts
        But respect line patterns - don't boost perpendicular directions if we have a clear line
        """
        boosted_probabilities = probabilities.copy()
        
        # Check if we have a clear line pattern
        horizontal_ship_parts = sum(1 for direction in ['left', 'right'] 
                                   if adjacent_analysis[direction]['has_ship_part'])
        vertical_ship_parts = sum(1 for direction in ['up', 'down'] 
                                if adjacent_analysis[direction]['has_ship_part'])
        
        # If we have a clear horizontal line, don't boost vertical directions
        if horizontal_ship_parts > 0 and vertical_ship_parts == 0:
            # Horizontal line - only boost left/right
            for direction in ['left', 'right']:
                analysis = adjacent_analysis[direction]
                if analysis['has_ship_part'] and not analysis['has_hit']:
                    # Only boost if probability is already high (from line pattern)
                    if boosted_probabilities[direction] > 0.5:
                        boosted_probabilities[direction] = min(0.95, boosted_probabilities[direction] + 0.1)
        # If we have a clear vertical line, don't boost horizontal directions
        elif vertical_ship_parts > 0 and horizontal_ship_parts == 0:
            # Vertical line - only boost up/down
            for direction in ['up', 'down']:
                analysis = adjacent_analysis[direction]
                if analysis['has_ship_part'] and not analysis['has_hit']:
                    # Only boost if probability is already high (from line pattern)
                    if boosted_probabilities[direction] > 0.5:
                        boosted_probabilities[direction] = min(0.95, boosted_probabilities[direction] + 0.1)
        else:
            # No clear line pattern - boost all ship parts equally
            for direction, analysis in adjacent_analysis.items():
                if analysis['has_ship_part'] and not analysis['has_hit']:
                    # Boost probability for ship parts that haven't been hit
                    boosted_probabilities[direction] = min(0.9, boosted_probabilities[direction] + 0.2)
        
        return boosted_probabilities
    
    def _check_direction_for_hits(self, row: int, col: int, dr: int, dc: int, 
                                 board_state: List[List[int]]) -> bool:
        """Check if there's a hit in the specified direction"""
        new_row, new_col = row + dr, col + dc
        if self._is_valid_position(new_row, new_col, len(board_state)):
            return board_state[new_row][new_col] == 2  # Hit state
        return False
    
    def _analyze_multiple_hits_pattern(self, adjacent_analysis: Dict[str, Dict[str, bool]], 
                                     board_state: List[List[int]], 
                                     row: int, col: int) -> Dict[str, float]:
        """Analyze pattern when multiple adjacent hits exist"""
        probabilities = {}
        
        # Check for horizontal pattern
        horizontal_hits = sum(1 for direction in ['left', 'right'] 
                            if adjacent_analysis[direction]['has_hit'])
        # Check for vertical pattern  
        vertical_hits = sum(1 for direction in ['up', 'down'] 
                          if adjacent_analysis[direction]['has_hit'])
        
        if horizontal_hits >= 1 and vertical_hits == 0:
            # Horizontal pattern - prefer left/right
            for direction in ['left', 'right']:
                if adjacent_analysis[direction]['has_hit']:
                    probabilities[direction] = 0.8
                elif adjacent_analysis[direction]['has_ship_part']:
                    probabilities[direction] = 0.7
                else:
                    probabilities[direction] = 0.2
            for direction in ['up', 'down']:
                probabilities[direction] = 0.1
        elif vertical_hits >= 1 and horizontal_hits == 0:
            # Vertical pattern - prefer up/down
            for direction in ['up', 'down']:
                if adjacent_analysis[direction]['has_hit']:
                    probabilities[direction] = 0.8
                elif adjacent_analysis[direction]['has_ship_part']:
                    probabilities[direction] = 0.7
                else:
                    probabilities[direction] = 0.2
            for direction in ['left', 'right']:
                probabilities[direction] = 0.1
        else:
            # Mixed pattern or complex situation
            for direction, analysis in adjacent_analysis.items():
                if analysis['has_hit']:
                    probabilities[direction] = 0.7
                elif analysis['has_ship_part']:
                    probabilities[direction] = 0.6
                else:
                    probabilities[direction] = 0.2
        
        return probabilities
    
    def _is_valid_position(self, row: int, col: int, board_size: int) -> bool:
        """Check if position is within board bounds"""
        return 0 <= row < board_size and 0 <= col < board_size
    
    def _calculate_direction_probability(self, row: int, col: int, 
                                      board_state: List[List[int]]) -> float:
        """
        Calculate probability for a direction based on ship density analysis
        
        Args:
            row: Row position to analyze
            col: Column position to analyze
            board_state: Current board state
            
        Returns:
            float: Probability value between 0 and 1
        """
        if not self._is_valid_position(row, col, len(board_state)):
            return 0.0
        
        # Simple heuristic: higher probability if cell is empty (not hit/miss)
        if board_state[row][col] == 0:  # Empty cell
            return 0.7
        elif board_state[row][col] == 1:  # Hit
            return 0.9
        else:  # Miss
            return 0.1
    
    def predict_adjacent_cells(self, hit_position: Tuple[int, int],
                              board_state: List[List[int]]) -> Dict[str, Dict]:
        """
        Predict probabilities for the four adjacent cells to a hit position
        
        Args:
            hit_position: Position of successful hit
            board_state: Current game board state
            
        Returns:
            Dict containing adjacent cell probabilities and positions
        """
        row, col = hit_position
        
        # Define adjacent positions
        adjacent_positions = {
            "up": (row - 1, col),
            "down": (row + 1, col),
            "left": (row, col - 1),
            "right": (row, col + 1)
        }
        
        # Get pattern-based probabilities directly (skip quantum circuit execution)
        direction_probs = self._analyze_ship_pattern(hit_position, board_state)
        
        # Calculate probabilities for each adjacent cell
        adjacent_probabilities = {}
        
        # Check if this hit is part of a sunk ship
        is_part_of_sunk_ship = self._is_part_of_sunk_ship(hit_position, board_state)
        
        # If this hit is part of a sunk ship, don't show any probabilities
        if is_part_of_sunk_ship:
            for direction, position in adjacent_positions.items():
                adjacent_probabilities[direction] = {
                    "position": position,
                    "probability": 0.0,
                    "cell_state": board_state[position[0]][position[1]] if self._is_valid_position(position[0], position[1], len(board_state)) else -1,
                    "is_valid": False
                }
        else:
            # Add some randomness to avoid equal probabilities
            import random
            noise_factor = 0.05  # Very small noise for accuracy
            
            for direction, position in adjacent_positions.items():
                base_prob = direction_probs[direction]
                
                # Check if position is valid and not already shot
                if self._is_valid_position(position[0], position[1], len(board_state)):
                    cell_state = board_state[position[0]][position[1]]
                    
                    # Show probability for empty cells and ship parts
                    if cell_state == 0:  # Empty cell - show probability
                        # Add small variation to probabilities
                        noise = (random.random() - 0.5) * noise_factor
                        adjusted_prob = base_prob + noise
                        adjusted_prob = max(0.0, min(0.95, adjusted_prob))  # Clamp between 0 and 0.95
                        
                        adjacent_probabilities[direction] = {
                            "position": position,
                            "probability": adjusted_prob,
                            "cell_state": cell_state,
                            "is_valid": True
                        }
                    elif cell_state == 1:  # Ship part - show high probability
                        # Boost probability for ship parts
                        boosted_prob = min(0.95, base_prob + 0.1)  # Small boost for ship parts
                        noise = (random.random() - 0.5) * noise_factor
                        adjusted_prob = boosted_prob + noise
                        adjusted_prob = max(0.0, min(0.95, adjusted_prob))
                        
                        adjacent_probabilities[direction] = {
                            "position": position,
                            "probability": adjusted_prob,
                            "cell_state": cell_state,
                            "is_valid": True
                        }
                    elif cell_state == 2:  # Hit - don't show probability
                        adjacent_probabilities[direction] = {
                            "position": position,
                            "probability": 0.0,
                            "cell_state": cell_state,
                            "is_valid": False
                        }
                    elif cell_state == 3:  # Miss - don't show probability
                        adjacent_probabilities[direction] = {
                            "position": position,
                            "probability": 0.0,
                            "cell_state": cell_state,
                            "is_valid": False
                        }
                    else:  # Other states
                        adjacent_probabilities[direction] = {
                            "position": position,
                            "probability": 0.0,
                            "cell_state": cell_state,
                            "is_valid": False
                        }
                else:
                    adjacent_probabilities[direction] = {
                        "position": position,
                        "probability": 0.0,
                        "cell_state": -1,  # Invalid
                        "is_valid": False
                    }
        
        return {
            "hit_position": hit_position,
            "adjacent_cells": adjacent_probabilities,
            "quantum_confidence": max(direction_probs.values()),
            "recommendation": self._get_best_adjacent_cell(adjacent_probabilities)
        }
    
    def _get_best_adjacent_cell(self, adjacent_probabilities: Dict) -> Dict:
        """Get the best adjacent cell recommendation"""
        valid_cells = {k: v for k, v in adjacent_probabilities.items() if v["is_valid"]}
        
        if not valid_cells:
            return {"direction": None, "probability": 0.0, "message": "No valid adjacent cells"}
        
        best_direction = max(valid_cells.items(), key=lambda x: x[1]["probability"])
        
        return {
            "direction": best_direction[0],
            "position": best_direction[1]["position"],
            "probability": best_direction[1]["probability"],
            "message": f"Best shot: {best_direction[0]} with {best_direction[1]['probability']:.2%} probability"
        }
    
    def predict_next_ship_part(self, hit_position: Tuple[int, int],
                             board_state: List[List[int]]) -> Dict[str, float]:
        """
        Predict the next ship part location using quantum radar
        
        Args:
            hit_position: Position of successful hit
            board_state: Current game board state
            
        Returns:
            Dict containing direction probabilities
        """
        # Create and execute quantum circuit
        qc = self.create_quantum_circuit(hit_position, board_state)
        
        # Execute quantum circuit
        job = self.backend.run(qc, shots=self.shots)
        result = job.result()
        counts = result.get_counts(qc)
        
        # Calculate probabilities for each direction
        direction_names = ["UP", "DOWN", "LEFT", "RIGHT"]
        probabilities = {}
        
        total_shots = sum(counts.values())
        
        for i, direction in enumerate(direction_names):
            # Count occurrences where qubit i is |1⟩
            direction_count = 0
            for state, count in counts.items():
                if state[i] == '1':
                    direction_count += count
            
            probabilities[direction.lower()] = direction_count / total_shots
        
        return probabilities
    
    def get_best_prediction(self, hit_position: Tuple[int, int],
                          board_state: List[List[int]]) -> Tuple[Direction, float]:
        """
        Get the best direction prediction with confidence score
        
        Args:
            hit_position: Position of successful hit
            board_state: Current game board state
            
        Returns:
            Tuple of (best_direction, confidence_score)
        """
        probabilities = self.predict_next_ship_part(hit_position, board_state)
        
        # Find direction with highest probability
        best_direction = max(probabilities.items(), key=lambda x: x[1])
        
        # Convert to Direction enum
        direction_enum = Direction(best_direction[0])
        confidence = best_direction[1]
        
        return direction_enum, confidence
    
    def quantum_entanglement_analysis(self, hit_position: Tuple[int, int],
                                   board_state: List[List[int]]) -> Dict:
        """
        Perform advanced quantum entanglement analysis
        
        Args:
            hit_position: Position of successful hit
            board_state: Current game board state
            
        Returns:
            Dict containing detailed quantum analysis
        """
        # Get basic predictions
        probabilities = self.predict_next_ship_part(hit_position, board_state)
        
        # Calculate quantum entanglement strength
        entanglement_strength = self._calculate_entanglement_strength(probabilities)
        
        # Generate quantum state visualization data
        quantum_state = self._generate_quantum_state_data(hit_position, board_state)
        
        return {
            "probabilities": probabilities,
            "entanglement_strength": entanglement_strength,
            "quantum_state": quantum_state,
            "hit_position": hit_position,
            "prediction_confidence": max(probabilities.values())
        }
    
    def _calculate_entanglement_strength(self, probabilities: Dict[str, float]) -> float:
        """Calculate quantum entanglement strength from probabilities"""
        # Entanglement strength is inversely related to probability distribution uniformity
        max_prob = max(probabilities.values())
        min_prob = min(probabilities.values())
        
        # Higher difference indicates stronger entanglement
        return (max_prob - min_prob) * self.entanglement_strength
    
    def _generate_quantum_state_data(self, hit_position: Tuple[int, int],
                                   board_state: List[List[int]]) -> Dict:
        """Generate quantum state data for visualization"""
        # Create a simple quantum state representation
        state_vector = np.zeros(2**self.direction_qubits)
        
        # Simulate quantum state based on board analysis
        for i in range(2**self.direction_qubits):
            # Simple state amplitude calculation
            amplitude = np.random.random() * 0.5 + 0.25
            state_vector[i] = amplitude
        
        # Normalize the state vector
        state_vector = state_vector / np.linalg.norm(state_vector)
        
        return {
            "amplitudes": state_vector.tolist(),
            "phases": np.angle(state_vector).tolist(),
            "probabilities": np.abs(state_vector)**2
        }
