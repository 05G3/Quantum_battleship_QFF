# Quantum Battleship Game

A revolutionary battleship game enhanced with quantum radar technology for ship part prediction using Qiskit, React, and D3.js.

## 🌟 Overview

This project combines classic battleship gameplay with cutting-edge quantum computing to create an educational and entertaining experience. When you hit a ship, the quantum radar analyzes the position and provides probability predictions for the four adjacent cells, helping you find the rest of the ship more efficiently.

## 🚀 Features

### 🎮 Game Features
- **Single-Player Mode**: Player vs randomly placed ships
- **Interactive Game Board**: Click-to-shoot interface with visual feedback
- **Real-time Statistics**: Live tracking of hits, misses, and accuracy
- **Ship Management**: Visual indicators for sunk ships and progress

### 🔬 Quantum Features
- **Quantum Radar System**: Uses quantum entanglement to predict ship locations
- **Adjacent Cell Probabilities**: Shows probability percentages for UP, DOWN, LEFT, RIGHT
- **Quantum Visualization**: Interactive D3.js charts showing quantum states
- **Smart Recommendations**: AI-powered suggestions for optimal shots
- **Real-time Analysis**: Live quantum state calculations

### 🎨 UI/UX Features
- **Material-UI Design**: Beautiful, responsive interface
- **Dark Theme**: Optimized for quantum visualization
- **Interactive Visualizations**: D3.js powered quantum charts
- **Mobile Responsive**: Works on all device sizes
- **Real-time Updates**: Live game state synchronization

## ⚡ Quickstart

1) Backend (FastAPI)

   ```bash
   cd backend
   # Recommended: use conda base (Python ≥3.10) or Python 3.11 virtualenv
   # If needed: pip install -r requirements.txt
   # Ensure quantum deps are present (qiskit, qiskit-aer, qiskit-algorithms)
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

   Test: http://localhost:8000/health should return a healthy status.

2) Frontend (React)

   ```bash
   cd frontend
   npm install
   npm start
   ```

   Open http://localhost:3000. The dev server proxies API calls to http://localhost:8000.

## 🏗️ Architecture

### Backend (Python + FastAPI + Qiskit)
```
backend/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── api/                    # REST API endpoints
│   ├── game_routes.py      # Game operations
│   └── quantum_routes.py   # Quantum radar endpoints
├── game_logic/             # Core game mechanics
│   └── battleship_game.py  # Single-player battleship
├── quantum_radar/          # Quantum computing
│   └── quantum_radar.py    # Qiskit quantum radar
└── utils/                  # Configuration
    └── config.py           # App settings
```

### Frontend (React + TypeScript + Material-UI + D3.js)
```
frontend/
├── src/
│   ├── App.tsx             # Main application
│   └── index.tsx           # React entry point
├── components/             # React components
│   ├── GameBoard.tsx       # Interactive game board
│   ├── QuantumVisualization.tsx  # D3.js quantum charts
│   ├── GameStats.tsx       # Statistics display
│   └── GameControls.tsx    # Control buttons
├── services/
│   └── api.ts              # Backend API client
├── types/
│   └── index.ts            # TypeScript definitions
└── package.json            # Dependencies
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.10+ (Python 3.11 recommended for best prebuilt wheel support)
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Install Python dependencies** (optional if using Anaconda with qiskit installed):
   ```bash
   pip install -r requirements.txt
   # If needed:
   pip install qiskit qiskit-aer qiskit-algorithms
   ```

3. **Start the backend server** (recommended):
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. **Test the backend**:
   ```bash
   python test_backend.py
   ```

5. **Run the demo**:
   ```bash
   python demo.py
   ```

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install Node.js dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm start
   ```
   The frontend dev server proxies to http://localhost:8000 by default. Ensure the backend is running.

4. **Build for production**:
   ```bash
   npm run build
   ```

## 🎮 How to Play

1. **Start the Game**: Click "Reset Game" to initialize
2. **Make Shots**: Click on any cell in the 10x10 grid
3. **Hit Detection**: When you hit a ship, quantum radar activates
4. **Quantum Analysis**: Adjacent cells show probability percentages
5. **Use Predictions**: Follow quantum recommendations for optimal shots
6. **Win the Game**: Sink all ships to win!

## 🔬 Quantum Technology

### Quantum Algorithm
The quantum radar uses a 5-qubit system:
- **4 Direction Qubits**: UP, DOWN, LEFT, RIGHT
- **1 Hit Qubit**: Represents successful hit state

### Quantum Circuit Steps
1. Initialize hit qubit based on successful hit
2. Create superposition for direction qubits
3. Apply entanglement between hit qubit and direction qubits
4. Apply rotation gates based on board state analysis
5. Measure direction qubits to get predictions
6. Calculate probabilities for adjacent cells

### Quantum Features
- **Entanglement**: Creates correlations between direction qubits
- **Superposition**: Analyzes multiple possibilities simultaneously
- **Measurement**: Collapses quantum states to get predictions
- **Visualization**: Real-time quantum state charts

## 📊 API Endpoints

### Game Endpoints (`/api/game`)
- `POST /start` - Start new game
- `GET /status` - Get game status
- `POST /shot` - Make a shot
- `GET /board` - Get board state
- `GET /quantum-prediction` - Get quantum predictions
- `POST /reset` - Reset game

### Quantum Endpoints (`/api/quantum`)
- `POST /predict-adjacent` - Predict adjacent cell probabilities
- `POST /analyze` - Quantum entanglement analysis
- `GET /radar-status` - Get radar system status
- `POST /simulate-circuit` - Simulate quantum circuit

## 🎨 Visual Features

### Game Board
- **Interactive Grid**: 10x10 clickable cells
- **Visual Indicators**: Hits (💥), Misses (❌), Empty cells
- **Probability Badges**: Colored indicators on adjacent cells
- **Hit Highlighting**: Glowing borders for hit positions

### Quantum Visualization
- **Probability Bars**: Horizontal bars for each direction
- **Color Coding**: Green (70%+), Yellow (40-70%), Red (<40%)
- **Entanglement Circles**: Quantum state visualization
- **Confidence Meters**: Overall quantum confidence

### Statistics Panel
- **Progress Tracking**: Ships sunk vs total ships
- **Accuracy Metrics**: Hit percentage and shot count
- **Quantum Status**: Active/Standby radar indicator
- **Performance Indicators**: Visual performance metrics

## 🧪 Testing

### Backend Testing
```bash
cd backend
python test_backend.py    # Run all tests
python demo.py           # Interactive demo
```

### Frontend Testing
```bash
cd frontend
npm test                 # Run React tests
npm start               # Development server
```

## 🚀 Deployment

### Backend Deployment
1. Install dependencies: `pip install -r requirements.txt`
2. Start server: `uvicorn main:app --host 0.0.0.0 --port 8000`
3. Server runs on: `http://localhost:8000`

### Frontend Deployment
1. Install dependencies: `npm install`
2. Build project: `npm run build`
3. Serve static files from `build/` directory

## 📚 Dependencies

### Backend
- **FastAPI**: Web framework
- **Qiskit**: Quantum computing framework
- **NumPy/SciPy**: Scientific computing
- **Pydantic**: Data validation

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type safety
- **Material-UI**: Component library
- **D3.js**: Data visualization
- **Axios**: HTTP client

## 🔮 Future Enhancements

- **Multiplayer Mode**: Two-player quantum battleship
- **Advanced Quantum Algorithms**: More sophisticated quantum circuits
- **Machine Learning Integration**: AI-powered ship placement
- **3D Visualization**: Three-dimensional quantum state visualization
- **Mobile App**: React Native mobile version

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Qiskit Community**: For quantum computing framework
- **Material-UI Team**: For beautiful React components
- **D3.js Community**: For powerful data visualization
- **FastAPI Team**: For excellent Python web framework

---

**Experience the future of gaming with quantum technology!** 🚀🔬🎮

---

## 🧰 Troubleshooting

- Proxy error from frontend (ETIMEDOUT to http://localhost:8000)
  - Ensure the backend is running on port 8000 and healthy: `curl http://localhost:8000/health`
  - If port is stuck: `lsof -i :8000 -n -P` then kill stale PIDs, restart `uvicorn`.

- ImportError: `qiskit_algorithms` or `Estimator` missing
  - Install: `pip install qiskit-algorithms qiskit qiskit-aer`
  - The backend falls back to `qiskit_aer.primitives.Estimator` when needed.

- NumPy build errors on Python 3.13
  - Prefer Python 3.11 or a Conda environment with prebuilt wheels.

- Port conflicts
  - Change backend port: `uvicorn main:app --port 8001` and update the frontend proxy target accordingly.

## 📑 Documentation

See the full project report: `docs/Project_Report.md`.
