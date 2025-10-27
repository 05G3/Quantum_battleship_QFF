/**
 * API Service for Quantum Battleship Game
 * Handles all communication with the backend
 */
import axios from 'axios';
import {
  ApiResponse,
  GameState,
  ShotRequest,
  ShotResult,
  BoardState,
  Ship,
  QuantumPrediction,
  QuantumPredictionRequest,
  ProbabilitiesPayload
} from '../types';

// Base API configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

/**
 * Game API Service
 */
export class GameApiService {
  /**
   * Start a new game
   */
  static async startGame(): Promise<ApiResponse<{ game_state: string; board_size: number; ship_sizes: number[] }>> {
    const response = await api.post('/api/game/start');
    return response.data;
  }

  /**
   * Get current game status
   */
  static async getGameStatus(): Promise<ApiResponse<GameState>> {
    const response = await api.get('/api/game/status');
    return response.data;
  }

  /**
   * Make a shot at the specified position
   */
  static async makeShot(shotRequest: ShotRequest): Promise<ApiResponse<ShotResult>> {
    const response = await api.post('/api/game/shot', shotRequest);
    return response.data;
  }

  /**
   * Get current board state
   */
  static async getBoard(): Promise<ApiResponse<{ board_state: BoardState; ships: Ship[]; game_status: GameState }>> {
    const response = await api.get('/api/game/board');
    return response.data;
  }

  /**
   * Get quantum prediction for adjacent cells
   */
  static async getQuantumPrediction(): Promise<ApiResponse<QuantumPrediction>> {
    const response = await api.get('/api/game/quantum-prediction');
    return response.data;
  }

  /**
   * Reset the game
   */
  static async resetGame(): Promise<ApiResponse<{ game_state: string }>> {
    const response = await api.post('/api/game/reset');
    return response.data;
  }

  /**
   * Get probability heatmap for AI mode (quantum/classical)
   */
  static async getProbabilities(ai: 'quantum' | 'classical'): Promise<ApiResponse<ProbabilitiesPayload>> {
    const response = await api.get(`/api/game/probabilities?ai=${ai}`);
    return response.data;
  }
}

/**
 * Quantum API Service
 */
export class QuantumApiService {
  /**
   * Predict adjacent cell probabilities
   */
  static async predictAdjacentCells(request: QuantumPredictionRequest): Promise<ApiResponse<QuantumPrediction>> {
    const response = await api.post('/api/quantum/predict-adjacent', request);
    return response.data;
  }

  /**
   * Get quantum radar status
   */
  static async getRadarStatus(): Promise<ApiResponse<{
    backend: string;
    shots: number;
    entanglement_strength: number;
    direction_qubits: number;
    hit_qubit: number;
    status: string;
  }>> {
    const response = await api.get('/api/quantum/radar-status');
    return response.data;
  }

  /**
   * Simulate quantum circuit
   */
  static async simulateCircuit(request: QuantumPredictionRequest): Promise<ApiResponse<{
    circuit_info: {
      num_qubits: number;
      num_clbits: number;
      depth: number;
      size: number;
      counts: Record<string, number>;
    };
    hit_position: [number, number];
    shots: number;
  }>> {
    const response = await api.post('/api/quantum/simulate-circuit', request);
    return response.data;
  }

  /**
   * Calibrate quantum radar
   */
  static async calibrateRadar(entanglementStrength: number): Promise<ApiResponse<{
    entanglement_strength: number;
    calibration_time: string;
    status: string;
  }>> {
    const response = await api.post('/api/quantum/calibrate', { entanglement_strength: entanglementStrength });
    return response.data;
  }

  /**
   * Get quantum state information
   */
  static async getQuantumState(): Promise<ApiResponse<{
    state_vector: number[];
    phases: number[];
    probabilities: number[];
    entanglement: boolean;
    superposition: boolean;
  }>> {
    const response = await api.get('/api/quantum/quantum-state');
    return response.data;
  }
}

/**
 * Error handling utility
 */
export class ApiError extends Error {
  constructor(
    message: string,
    public status?: number,
    public data?: any
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

/**
 * Handle API errors
 */
export const handleApiError = (error: any): ApiError => {
  if (error.response) {
    // Server responded with error status
    return new ApiError(
      error.response.data?.message || 'Server error',
      error.response.status,
      error.response.data
    );
  } else if (error.request) {
    // Request was made but no response received
    return new ApiError('Network error - no response from server');
  } else {
    // Something else happened
    return new ApiError(error.message || 'Unknown error');
  }
};

export default api;
