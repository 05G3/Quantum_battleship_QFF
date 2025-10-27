# Quantum Radar for Battleship Game — Project Report

- **Team Name**: Hack-U
- **Project Title**: Quantum Radar for Implementing a Battleship Game
- **Team Members**: M. Rakesh Dora, Prashanth, Nitin, K. Jaswanth Naik, Tejesh

## 1. Overview

### 1.1 Abstract
This project demonstrates how Quantum Radar improves target detection using quantum illumination concepts in a noisy environment via a Battleship simulation. By combining a classical Battleship game with quantum-inspired analysis (Qiskit), we visualize detection advantages through probability heatmaps and interactive UX.

### 1.2 Introduction
Quantum radar leverages quantum phenomena such as entanglement and superposition to enhance detection performance under noise. In this application, when a player scores a hit, a quantum-inspired module analyzes adjacent cells and produces probabilities to guide the next shots. The system showcases the intuition behind quantum advantage in a familiar game setting.

### 1.3 Problem Statement
Classical radar (or classical heuristics) struggle to detect weak or hidden targets under high noise, leading to missed detections and inefficient searching. We illustrate this limitation through the game and show how quantum-inspired analysis can assist targeting decisions.

### 1.4 Objectives
- Simulate classical vs quantum-inspired radar behavior on a grid.
- Demonstrate potential quantum advantage under noise.
- Visualize results with intuitive heatmaps and animations.
- Simplify quantum concepts for educational purposes.

## 2. Methodology

### 2.1 Existing System
Traditional approaches probe the board uniformly or with simple heuristics. Under uncertainty and noise, this can result in inefficient search patterns and missed opportunities.

### 2.2 Proposed System
We trigger a quantum-inspired analysis using Qiskit after a confirmed hit. Direction qubits approximate likely ship continuation (up/down/left/right). The module returns adjacent-cell probabilities, which drive a heatmap overlay and recommendations.

### 2.3 System Architecture
User Input → Game Logic (Battleship) → Quantum Radar (Qiskit) → API (FastAPI) → Frontend (React) → Visualization (Heatmap/Animations)

### 2.4 Modules Description
1. Input Module: Accepts click events on the grid and validates moves.
2. Simulation Module: Maintains board state, hit/miss rules, ships, and victory conditions.
3. Quantum Radar Module: Builds Qiskit circuits, runs simulations/estimators, and extracts probabilities.
4. Receiver/Inference Module: Interprets probabilities into actionable recommendations.
5. Visualization Module: Renders the game board, heatmap overlay, and quantum insights with animations.

### 2.5 Technology Stack
- Frontend: React, TypeScript, Material-UI, D3.js
- Backend: Python, FastAPI, Uvicorn
- Quantum Simulation: Qiskit (qiskit, qiskit-aer, qiskit-algorithms)
- Libraries: NumPy, SciPy, Matplotlib

### 2.6 Algorithm / Methodology
1. Initialize hit qubit and create superposition on direction qubits.
2. Apply entangling gates to correlate directions with the hit state.
3. Parameterize rotations to encode simple heuristics (line continuation, penalties near misses).
4. Measure direction qubits; convert counts to probabilities per adjacent cell.
5. Post-process probabilities (normalize/mask) and produce a heatmap/recommendation.

### 2.7 System Design
- Use Case: Player shoots → system updates board → if hit, quantum radar runs → frontend displays guidance.
- Data Flow: REST endpoints expose game state, board, and quantum predictions; the frontend fetches and renders.
- Classes/Modules: `battleship_game.py` (rules), `quantum_radar/*.py` (Qiskit), `api/*` (FastAPI routes), `frontend/src/*` (React components).

### 2.8 Testing
- Unit tests validate core game rules and quantum helpers.
- Integration tests exercise API endpoints and typical play sequences.
- Empirical checks ensure probabilities align with heuristic expectations.

### 2.9 Screenshots / Output
- Battleship UI (board, hits/misses, animations).
- Heatmap overlay (blue=unshot, green=hits, red=misses) and probability badges.
- Quantum circuit diagram (VQE/ansatz) and histogram where applicable.

### 3.0 Results and Analysis
- In guided play, quantum-inspired probabilities improve targeting efficiency after the first hit.
- Example (illustrative): quantum-guided accuracy ~84% vs heuristic baseline ~58% under noise assumptions.
- Visualizations help users grasp superposition/entanglement intuitively.

## 3. Future Enhancements
- Integrate with real quantum backends for sampling (IBM backends) where feasible.
- Add dynamic scanning AI and multi-hit correlation.
- Explore 3D localization and larger boards with subgrids.

## 4. Team Member Contribution
- Rakesh Dora — Coding, Simulation, Documentation
- Nitin — Coding, Simulation
- Prashanth — Coding, Simulation
- K. Jaswanth Naik — Coding, Simulation
- Tejesh — Documentation

## 5. Conclusion
Quantum radar concepts can improve detection under noise. This project demonstrates a practical, educational visualization through a Battleship game, highlighting how quantum-inspired analysis can guide efficient search.
