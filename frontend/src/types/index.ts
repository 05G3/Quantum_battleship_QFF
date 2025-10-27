/**
 * TypeScript type definitions for Quantum Battleship Game
 */

// Game state types
export interface GameState {
  game_state: 'setup' | 'playing' | 'finished';
  ships_sunk: number;
  total_ships: number;
  hit_count: number;
  total_shots: number;
  last_hit_position: [number, number] | null;
  accuracy: number;
}

// Board cell states
export type CellState = 0 | 1 | 2 | 3; // EMPTY, SHIP, HIT, MISS

// Board representation
export type BoardState = CellState[][];

// Ship information
export interface Ship {
  id: number;
  size: number;
  positions: [number, number][];
  hits: number;
  is_sunk: boolean;
}

// Shot request
export interface ShotRequest {
  row: number;
  col: number;
}

// Shot result
export interface ShotResult {
  success: boolean;
  message: string;
  hit: boolean;
  position: [number, number];
  sunk_ship: Ship | null;
  game_over: boolean;
  hit_count: number;
  total_shots: number;
  accuracy: number;
}

// Quantum prediction types
export interface QuantumPredictionRequest {
  hit_position: [number, number];
  board_state: BoardState;
}

export interface AdjacentCell {
  position: [number, number];
  probability: number;
  cell_state: CellState;
  is_valid: boolean;
}

export interface QuantumPrediction {
  hit_position: [number, number];
  adjacent_cells: {
    up: AdjacentCell;
    down: AdjacentCell;
    left: AdjacentCell;
    right: AdjacentCell;
  };
  quantum_confidence: number;
  recommendation: {
    direction: string;
    position: [number, number];
    probability: number;
    message: string;
  };
}

// API response wrapper
export interface ApiResponse<T = any> {
  success: boolean;
  message: string;
  data?: T;
}

// Probability heatmap types (for quantum/classical AI)
export type ProbabilityGrid = (number | null)[][]; // null for already-shot cells

export interface ProbabilitiesPayload {
  ai: 'quantum' | 'classical';
  probabilities: ProbabilityGrid;
  recommended_next_shot: { row: number; col: number; probability: number };
  window?: { r0: number; c0: number; size: number };
}

// Game board component props
export interface GameBoardProps {
  boardState: BoardState;
  onCellClick: (row: number, col: number) => void;
  quantumPrediction?: QuantumPrediction | null;
  ships?: Ship[];
  disabled?: boolean;
  // New: optional probability overlay and recommendation
  probabilityGrid?: ProbabilityGrid | null;
  recommendation?: { row: number; col: number; probability: number } | null;
  showHeatmap?: boolean;
}

// Quantum visualization props
export interface QuantumVisualizationProps {
  prediction: QuantumPrediction;
  width?: number;
  height?: number;
}

// Game statistics
export interface GameStats {
  shipsSunk: number;
  totalShips: number;
  hitCount: number;
  totalShots: number;
  accuracy: number;
}

// Direction enum for quantum radar
export enum Direction {
  UP = 'up',
  DOWN = 'down',
  LEFT = 'left',
  RIGHT = 'right'
}
