# Quantum Battleship Game - Single Player Edition

A single-player battleship game enhanced with quantum radar technology for ship part prediction using Qiskit.

## 🚀 Features

- **Single-Player Mode**: Player vs randomly placed ships
- **Quantum Radar System**: Uses quantum entanglement to predict next ship part locations
- **Adjacent Cell Probabilities**: Shows probability percentages for the four adjacent cells after a hit
- **Real-time Predictions**: Quantum algorithms analyze hit patterns for optimal targeting
- **RESTful API**: FastAPI-based backend with comprehensive endpoints
- **Quantum Visualization**: Detailed quantum state analysis and circuit simulation

## 🔬 Quantum Features

The quantum radar system uses:
- **Quantum Entanglement**: Creates correlations between direction qubits
- **Superposition States**: Analyzes multiple possibilities simultaneously
- **Quantum Gates**: Applies rotation gates based on board state analysis
- **Adjacent Cell Analysis**: Provides probability percentages for UP, DOWN, LEFT, RIGHT cells
- **Measurement**: Collapses quantum states to get predictions

## 🎮 How It Works

1. **Ship Placement**: Ships are placed randomly on the target board
2. **Player Shoots**: Player makes shots at coordinates
3. **Hit Detection**: When a ship is hit, the position is stored for quantum analysis
4. **Quantum Prediction**: The quantum radar analyzes the hit position and board state
5. **Adjacent Probabilities**: Shows probability percentages for the four adjacent cells
6. **Smart Recommendations**: Provides the best next shot recommendation

## 🔬 Quantum Algorithm

The quantum radar uses a 5-qubit system:
- 4 qubits for direction prediction (UP, DOWN, LEFT, RIGHT)
- 1 qubit representing successful hit state

**Quantum Circuit Steps**:
1. Initialize hit qubit based on successful hit
2. Create superposition for direction qubits
3. Apply entanglement between hit qubit and direction qubits
4. Apply rotation gates based on board state analysis
5. Measure direction qubits to get predictions
6. Calculate probabilities for adjacent cells

## 📁 Project Structure

```
backend/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── test_backend.py         # Backend testing script
├── demo.py                 # Demo script showing quantum radar
├── api/                    # API routes
│   ├── game_routes.py      # Game-related endpoints
│   └── quantum_routes.py   # Quantum radar endpoints
├── game_logic/             # Core game logic
│   └── battleship_game.py  # Single-player battleship game
├── quantum_radar/          # Quantum radar system
│   └── quantum_radar.py    # Quantum radar implementation
├── utils/                  # Utility functions
│   └── config.py           # Configuration settings
└── tests/                  # Test files
```

## 🛠️ Installation

1. **Install Python Dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Run the Backend Server**:
   ```bash
   python main.py
   ```

3. **Test the Backend**:
   ```bash
   python test_backend.py
   ```

4. **Run Demo**:
   ```bash
   python demo.py
   ```

## 🔧 API Endpoints

### Game Endpoints (`/api/game`)
- `POST /start` - Start a new game
- `GET /status` - Get game status
- `POST /shot` - Make a shot
- `GET /board` - Get game board state
- `GET /quantum-prediction` - Get quantum prediction for adjacent cells
- `POST /reset` - Reset the game

### Quantum Endpoints (`/api/quantum`)
- `POST /predict-adjacent` - Predict adjacent cell probabilities
- `POST /predict` - Predict next ship part location
- `POST /analyze` - Quantum entanglement analysis
- `GET /radar-status` - Get radar system status
- `POST /simulate-circuit` - Simulate quantum circuit
- `GET /directions` - Get available directions
- `POST /calibrate` - Calibrate quantum radar
- `GET /quantum-state` - Get quantum state info

#### New (Explainability & Baseline)
- `POST /explain-adjacent` - Return adjacent prediction with detailed reasoning steps and a classical baseline comparison
- `POST /baseline-adjacent` - Return a classical (non-quantum) adjacent prediction for A/B comparison

#### New (VQE Heatmap)
- `POST /vqe-heatmap` - Run a small VQE over the grid (≤16 cells) and return a probability heatmap and top-3 recommended targets

Request body:
```json
{
  "board_state": [[0,0,0,0],[0,2,0,3],[0,0,0,0],[0,0,0,0]],
  "hits": [[1,1]],
  "misses": [[1,3]],
  "use_twolocal": false,
  "maxiter": 60
}
```
Notes:
- You may omit `hits` and `misses` and they will be inferred from `board_state` (2=hit, 3=miss).
- Limit: `n*n <= 16` (e.g., 4x4). For 10x10, use a sub-window for VQE.

Example curl:
```bash
curl -X POST "http://localhost:8000/api/quantum/vqe-heatmap" \
     -H "Content-Type: application/json" \
     -d '{
           "board_state": [[0,0,0,0],[0,2,0,3],[0,0,0,0],[0,0,0,0]],
           "use_twolocal": false,
           "maxiter": 60
         }'
```

Response (shape):
```json
{
  "success": true,
  "message": "VQE heatmap generated",
  "data": {
    "n": 4,
    "probabilities": [[0.12,  null, 0.55,  null], ...],
    "top_recommendations": [
      {"position": [0,2], "probability": 0.55},
      {"position": [2,1], "probability": 0.48},
      {"position": [3,0], "probability": 0.42}
    ],
    "hits": [[1,1]],
    "misses": [[1,3]],
    "ansatz": "RealAmplitudes",
    "maxiter": 60
  }
}
```

## 🎯 Example Usage

### Making a Shot and Getting Quantum Predictions

1. **Start Game**:
   ```bash
   curl -X POST "http://localhost:8000/api/game/start"
   ```

2. **Make a Shot**:
   ```bash
   curl -X POST "http://localhost:8000/api/game/shot" \
        -H "Content-Type: application/json" \
        -d '{"row": 3, "col": 3}'
   ```

3. **Get Quantum Prediction** (after a hit):
   ```bash
   curl -X GET "http://localhost:8000/api/game/quantum-prediction"
   ```

### Example Response for Quantum Prediction

```json
{
  "success": true,
  "message": "Quantum prediction generated",
  "data": {
    "hit_position": [3, 3],
    "adjacent_cells": {
      "up": {
        "position": [2, 3],
        "probability": 0.75,
        "cell_state": 0,
        "is_valid": true
      },
      "down": {
        "position": [4, 3],
        "probability": 0.73,
        "cell_state": 0,
        "is_valid": true
      },
      "left": {
        "position": [3, 2],
        "probability": 0.76,
        "cell_state": 0,
        "is_valid": true
      },
      "right": {
        "position": [3, 4],
        "probability": 0.74,
        "cell_state": 0,
        "is_valid": true
      }
    },
    "quantum_confidence": 0.95,
    "recommendation": {
      "direction": "left",
      "position": [3, 2],
      "probability": 0.76,
      "message": "Best shot: left with 76.02% probability"
    }
  }
}
```

### Example: Explainable Adjacent Prediction

```bash
curl -X POST "http://localhost:8000/api/quantum/explain-adjacent" \
     -H "Content-Type: application/json" \
     -d '{
           "hit_position": [3,3],
           "board_state": [[0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,2,0,1,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0]]
        }'
```

Response contains:
- `steps`: reasoning stages (sunk check, adjacent analysis, line pattern, base/boosted probabilities, noise)
- `final`: the standard quantum adjacent prediction payload
- `baseline`: classical baseline adjacent prediction for comparison

### Example: Classical Baseline Adjacent

```bash
curl -X POST "http://localhost:8000/api/quantum/baseline-adjacent" \
     -H "Content-Type: application/json" \
     -d '{
           "hit_position": [3,3],
           "board_state": [[0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,2,0,1,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0],
                           [0,0,0,0,0,0,0,0,0,0]]
        }'
```

## 🧪 Testing

Run the test script to verify all components:
```bash
python test_backend.py
```

Run the demo to see quantum radar in action:
```bash
python demo.py
```

## 🎨 Visual Representation

When a hit occurs, the quantum radar shows probabilities for adjacent cells:

```
    [UP: 75%]
[LEFT: 76%] [HIT] [RIGHT: 74%]
    [DOWN: 73%]
```

The system recommends the cell with the highest probability for the next shot.

## 📊 Game Statistics

The game tracks:
- Total shots made
- Hit count
- Accuracy percentage
- Ships sunk
- Last hit position for quantum analysis

## 🚀 Next Steps

The backend is fully functional! The next steps are:
1. Set up React frontend with Material-UI
2. Add D3.js quantum visualization
3. Connect frontend to backend APIs
4. Add real-time quantum state visualization
5. Create interactive probability indicators on the game board

## 📚 Dependencies

- **FastAPI**: Web framework
- **Qiskit**: Quantum computing framework
- **NumPy/SciPy**: Scientific computing
- **Pydantic**: Data validation
- **Redis**: Caching (optional)

## 🔮 Quantum Backend

The quantum backend uses Qiskit Aer simulator for:
- Quantum circuit execution
- State vector simulation
- Measurement and probability calculation
- Entanglement analysis
- Adjacent cell probability calculation
