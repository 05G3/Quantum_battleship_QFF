/**
 * Main App Component for Quantum Battleship Game
 */
import React, { useState, useEffect } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Box, Container, Typography, AppBar, Toolbar, IconButton } from '@mui/material';
import { Refresh as RefreshIcon } from '@mui/icons-material';

import GameBoard from './components/GameBoard';
import QuantumVisualization from './components/QuantumVisualization';
import GameStats from './components/GameStats';
import GameControls from './components/GameControls';
import { GameApiService, handleApiError } from './services/api';
import { GameState, ShotResult, QuantumPrediction, BoardState, Ship, ProbabilityGrid } from './types';

// Create Material-UI theme (premium dark + neon accents)
const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: { main: '#00bcd4' },
    secondary: { main: '#ff4081' },
    background: { default: '#0a0a0f', paper: '#121826' },
    text: { primary: '#e6f1ff' },
  },
  shape: { borderRadius: 12 },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h6: { fontWeight: 800, letterSpacing: 0.5 },
  },
  components: {
    MuiPaper: { styleOverrides: { root: { backgroundImage: 'none' } } },
    MuiAppBar: { styleOverrides: { root: { boxShadow: '0 8px 24px rgba(0,0,0,0.35)' } } },
  },
});

const App: React.FC = () => {
  // Game state
  const [gameState, setGameState] = useState<GameState | null>(null);
  const [boardState, setBoardState] = useState<BoardState>([]);
  const [ships, setShips] = useState<Ship[]>([]);
  const [quantumPrediction, setQuantumPrediction] = useState<QuantumPrediction | null>(null);
  const [aiMode, setAiMode] = useState<'quantum' | 'classical'>('quantum');
  const [showHeatmap, setShowHeatmap] = useState<boolean>(false);
  const [probabilityGrid, setProbabilityGrid] = useState<ProbabilityGrid | null>(null);
  const [recommendation, setRecommendation] = useState<{ row: number; col: number; probability: number } | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [recentEvents, setRecentEvents] = useState<Array<{row:number; col:number; hit:boolean; ts:number}>>([]);

  // (Removed hitsArr/missesArr placeholders to avoid ESLint warnings)

  // Initialize game
  useEffect(() => {
    initializeGame();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const fetchProbabilities = async (mode: 'quantum' | 'classical') => {
    try {
      const res = await GameApiService.getProbabilities(mode);
      if (res.success && res.data) {
        setProbabilityGrid(res.data.probabilities);
        setRecommendation(res.data.recommended_next_shot);
      }
    } catch (err) {
      console.warn('Failed to fetch probabilities:', handleApiError(err).message);
      setProbabilityGrid(null);
      setRecommendation(null);
    }
  };

  const handleToggleAI = async () => {
    const next = aiMode === 'quantum' ? 'classical' : 'quantum';
    setAiMode(next);
    if (showHeatmap) await fetchProbabilities(next);
  };

  const handleToggleHeatmap = async () => {
    const next = !showHeatmap;
    setShowHeatmap(next);
    if (next) await fetchProbabilities(aiMode);
    else {
      setProbabilityGrid(null);
      setRecommendation(null);
    }
  };

  const initializeGame = async () => {
    try {
      setLoading(true);
      setError(null);

      const [gameResponse, statusResponse, boardResponse] = await Promise.all([
        GameApiService.startGame(),
        GameApiService.getGameStatus(),
        GameApiService.getBoard(),
      ]);

      if (gameResponse.success) {
        if (statusResponse.success) setGameState(statusResponse.data!);
        if (boardResponse.success) {
          setBoardState(boardResponse.data!.board_state);
          setShips(boardResponse.data!.ships);
        }
        if (showHeatmap) await fetchProbabilities(aiMode);
      } else setError(gameResponse.message || 'Failed to start game');
    } catch (err) {
      const apiError = handleApiError(err);
      console.warn('Network error or fallback:', apiError.message);

      const mockGameState: GameState = {
        game_state: 'playing',
        ships_sunk: 0,
        total_ships: 5,
        hit_count: 0,
        total_shots: 0,
        last_hit_position: null,
        accuracy: 0,
      };
      setGameState(mockGameState);
      setBoardState(Array(10).fill(null).map(() => Array(10).fill(0)));
      setShips([]);
      setError(null);
    } finally {
      setLoading(false);
    }
  };

  const handleCellClick = async (row: number, col: number) => {
    if (loading || !gameState || gameState.game_state !== 'playing') return;

    try {
      setLoading(true);
      setError(null);

      const response = await GameApiService.makeShot({ row, col });
      if (response.success) {
        const shotResult: ShotResult = response.data!;
        // Track recent events (keep last 8)
        setRecentEvents(prev => {
          const next = [{ row, col, hit: !!shotResult.hit, ts: Date.now() }, ...prev];
          return next.slice(0, 8);
        });
        const [statusResponse, boardResponse] = await Promise.all([GameApiService.getGameStatus(), GameApiService.getBoard()]);
        if (statusResponse.success) setGameState(statusResponse.data!);
        if (boardResponse.success) {
          setBoardState(boardResponse.data!.board_state);
          setShips(boardResponse.data!.ships);
        }

        if (shotResult.hit && shotResult.position) {
          try {
            const quantumResponse = await GameApiService.getQuantumPrediction();
            if (quantumResponse.success && quantumResponse.data) setQuantumPrediction(quantumResponse.data);
            else setQuantumPrediction(null);
          } catch (quantumErr) {
            console.warn('Quantum prediction failed:', handleApiError(quantumErr).message);
            setQuantumPrediction(null);
          }
        } else setQuantumPrediction(null);

        if (showHeatmap) await fetchProbabilities(aiMode);
        if (shotResult.game_over) setError('Congratulations! You sunk all ships!');
      } else setError(response.message || 'Failed to make shot');
    } catch (err) {
      setError(handleApiError(err).message);
    } finally {
      setLoading(false);
    }
  };

  const handleResetGame = async () => {
    try {
      setLoading(true);
      setError(null);
      setQuantumPrediction(null);
      setProbabilityGrid(null);
      setRecommendation(null);

      const response = await GameApiService.resetGame();
      if (response.success) await initializeGame();
      else setError(response.message || 'Failed to reset game');
    } catch (err) {
      setError(handleApiError(err).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <Box sx={{
          flexGrow: 1,
          minHeight: '100vh',
          backgroundColor: 'background.default',
          backgroundImage: 'radial-gradient(1200px 600px at 10% -10%, rgba(0,188,212,0.08), transparent), radial-gradient(1200px 600px at 110% 110%, rgba(255,64,129,0.06), transparent)'
        }}>
          {/* App Bar */}
          <AppBar position="static" color="transparent" sx={{
            background: 'linear-gradient(90deg, rgba(0,188,212,0.12), rgba(255,64,129,0.12))',
            borderBottom: '1px solid rgba(255,255,255,0.08)'
          }}>
            <Toolbar>
              {/* Inline SVG logo */}
              <Box component="span" sx={{ display: 'inline-flex', alignItems: 'center', mr: 2 }}>
                <svg width="28" height="28" viewBox="0 0 120 120" aria-hidden="true">
                  <defs>
                    <linearGradient id="g1" x1="0" x2="1" y1="0" y2="1">
                      <stop offset="0%" stopColor="#00bcd4"/>
                      <stop offset="100%" stopColor="#ff4081"/>
                    </linearGradient>
                  </defs>
                  <circle cx="60" cy="60" r="22" fill="none" stroke="url(#g1)" strokeWidth="3" opacity="0.6"/>
                  <path d="M60 60 L88 48" stroke="url(#g1)" strokeWidth="3" strokeLinecap="round"/>
                </svg>
              </Box>
              <Typography
                variant="h6"
                component="div"
                sx={{
                  flexGrow: 1,
                  background: 'linear-gradient(90deg, #00bcd4, #ff4081)',
                  WebkitBackgroundClip: 'text',
                  backgroundClip: 'text',
                  color: 'transparent',
                  fontWeight: 800,
                  letterSpacing: 0.6,
                }}
              >
                Quantum Battleship Game
              </Typography>
              <IconButton color="inherit" onClick={handleResetGame} disabled={loading} title="Reset Game">
                <RefreshIcon />
              </IconButton>
            </Toolbar>
          </AppBar>

          {/* Main Content */}
          <Container maxWidth="xl" sx={{
            py: 4,
            '@keyframes fadeIn': { from: { opacity: 0, transform: 'translateY(8px)' }, to: { opacity: 1, transform: 'translateY(0)' } },
            animation: 'fadeIn 420ms ease-out',
          }}>
            {error && (
              <Box sx={{ mb: 3, p: 2, backgroundColor: 'error.main', color: 'white', borderRadius: 1, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Typography variant="body1">{error}</Typography>
                <IconButton size="small" onClick={() => setError(null)} sx={{ color: 'white' }}>×</IconButton>
              </Box>
            )}

            {gameState && (
              <GameStats gameState={gameState} ships={ships} recentEvents={recentEvents} />
            )}

            <GameControls
              gameState={gameState}
              onReset={handleResetGame}
              loading={loading}
              aiMode={aiMode}
              onToggleAI={handleToggleAI}
              showHeatmap={showHeatmap}
              onToggleHeatmap={handleToggleHeatmap}
            />

            <Box sx={{ display: 'flex', gap: 4, flexWrap: 'wrap', justifyContent: 'center', mt: 4 }}>
              <Box sx={{ flex: '0 0 auto' }}>
                <GameBoard
                  boardState={boardState}
                  onCellClick={handleCellClick}
                  quantumPrediction={quantumPrediction}
                  ships={ships}
                  disabled={loading || !gameState || gameState.game_state !== 'playing'}
                  probabilityGrid={probabilityGrid}
                  recommendation={recommendation}
                  showHeatmap={showHeatmap}
                />
              </Box>

              {quantumPrediction && (
                <Box sx={{ flex: '0 0 auto', minWidth: 400 }}>
                  <QuantumVisualization prediction={quantumPrediction} />
                </Box>
              )}
            </Box>

            {loading && (
              <Box sx={{ position: 'fixed', top: '50%', left: '50%', transform: 'translate(-50%, -50%)', backgroundColor: 'background.paper', p: 3, borderRadius: 2, boxShadow: 3 }}>
                <Typography variant="h6" align="center">Processing Quantum Analysis...</Typography>
              </Box>
            )}
          </Container>

          {/* Heatmap is rendered inside GameBoard when showHeatmap is true */}
        </Box>
      </ThemeProvider>
    </>
  );
};

export default App;
