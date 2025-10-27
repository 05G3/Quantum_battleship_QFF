# Quantum Battleship Game - Frontend

A React TypeScript frontend for the Quantum Battleship Game with Material-UI and D3.js quantum visualization.

## 🚀 Features

- **React + TypeScript**: Modern React development with type safety
- **Material-UI**: Beautiful, responsive UI components
- **D3.js Visualization**: Interactive quantum radar visualizations
- **Real-time Updates**: Live game state and quantum predictions
- **Responsive Design**: Works on desktop and mobile devices
- **Quantum Visualization**: Interactive charts showing quantum probabilities

## 🎨 UI Components

### Game Board
- Interactive 10x10 battleship grid
- Visual indicators for hits, misses, and empty cells
- Quantum probability indicators on adjacent cells
- Tooltips showing cell information and probabilities

### Quantum Visualization
- D3.js powered quantum state visualization
- Probability bars for each direction (UP, DOWN, LEFT, RIGHT)
- Quantum entanglement visualization
- Confidence indicators and recommendations

### Game Statistics
- Real-time game progress tracking
- Accuracy calculations
- Ship status indicators
- Performance metrics

## 📁 Project Structure

```
frontend/
├── public/
│   └── index.html          # HTML template
├── src/
│   ├── App.tsx             # Main application component
│   └── index.tsx           # React entry point
├── components/
│   ├── GameBoard.tsx       # Interactive game board
│   ├── QuantumVisualization.tsx  # D3.js quantum visualization
│   ├── GameStats.tsx       # Game statistics display
│   └── GameControls.tsx    # Game control buttons
├── services/
│   └── api.ts              # API service for backend communication
├── types/
│   └── index.ts            # TypeScript type definitions
├── utils/                  # Utility functions
├── assets/                 # Static assets
├── package.json            # Dependencies and scripts
└── tsconfig.json           # TypeScript configuration
```

## 🛠️ Installation

1. **Install Dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Start Development Server**:
   ```bash
   npm start
   ```

3. **Build for Production**:
   ```bash
   npm run build
   ```

4. **Run Tests**:
   ```bash
   npm test
   ```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the frontend directory:
```
REACT_APP_API_URL=http://localhost:8000
```

### API Configuration
The frontend connects to the backend API at `http://localhost:8000` by default.
Update the `REACT_APP_API_URL` environment variable to change the API endpoint.

## 🎮 How to Use

1. **Start the Game**: Click "Reset Game" to initialize a new game
2. **Make Shots**: Click on any cell in the game board to make a shot
3. **Quantum Analysis**: After hitting a ship, quantum radar activates
4. **View Probabilities**: Adjacent cells show probability percentages
5. **Use Visualization**: Check the quantum visualization panel for detailed analysis
6. **Follow Recommendations**: Use the quantum recommendations for optimal shots

## 🎨 Visual Features

### Game Board Indicators
- **Empty Cells**: Dark gray background
- **Hit Cells**: Red background with explosion emoji
- **Miss Cells**: Gray background with X emoji
- **Probability Indicators**: Colored badges showing percentages
- **Hit Position**: Highlighted with glowing border

### Quantum Visualization
- **Probability Bars**: Horizontal bars showing direction probabilities
- **Color Coding**: Green (70%+), Yellow (40-70%), Red (<40%)
- **Quantum Entanglement**: Circular visualization of quantum states
- **Confidence Meter**: Overall quantum confidence indicator

### Responsive Design
- **Desktop**: Full layout with side-by-side game board and visualization
- **Tablet**: Stacked layout with responsive components
- **Mobile**: Optimized for touch interaction

## 🔬 Quantum Features

### Real-time Quantum Analysis
- Live probability calculations for adjacent cells
- Quantum confidence scoring
- Smart recommendations based on quantum predictions

### Interactive Visualization
- D3.js powered quantum state charts
- Animated probability indicators
- Entanglement visualization
- Confidence meters

### Visual Probability Indicators
- Percentage badges on adjacent cells
- Color-coded probability levels
- Tooltip information
- Recommendation highlighting

## 🚀 Development

### Available Scripts
- `npm start`: Start development server
- `npm build`: Build for production
- `npm test`: Run tests
- `npm eject`: Eject from Create React App

### Key Dependencies
- **React 18**: Modern React with hooks
- **TypeScript**: Type safety and better development experience
- **Material-UI**: Component library and theming
- **D3.js**: Data visualization and quantum charts
- **Axios**: HTTP client for API communication

### Component Architecture
- **Functional Components**: All components use React hooks
- **TypeScript Interfaces**: Strong typing for all props and state
- **Material-UI Theming**: Dark theme optimized for quantum visualization
- **Responsive Design**: Mobile-first approach with breakpoints

## 🎯 Integration

The frontend integrates with the backend through:
- **RESTful API**: HTTP requests to backend endpoints
- **Real-time Updates**: Live game state synchronization
- **Error Handling**: Comprehensive error management
- **Loading States**: User feedback during API calls

## 🔮 Quantum Visualization

### D3.js Features
- **Probability Bars**: Visual representation of quantum predictions
- **Entanglement Circles**: Quantum state visualization
- **Confidence Indicators**: Overall quantum confidence meters
- **Interactive Elements**: Hover effects and animations

### Color Scheme
- **Primary**: Cyan (#00bcd4) for quantum theme
- **Secondary**: Pink (#ff4081) for highlights
- **Success**: Green for high probabilities
- **Warning**: Yellow for medium probabilities
- **Error**: Red for low probabilities

## 📱 Responsive Features

- **Mobile Optimization**: Touch-friendly interface
- **Tablet Support**: Responsive grid layouts
- **Desktop Enhancement**: Full feature set with side panels
- **Cross-browser**: Compatible with modern browsers

The frontend provides a complete, interactive experience for the Quantum Battleship Game with beautiful visualizations and intuitive controls.
