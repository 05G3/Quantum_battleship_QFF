/**
 * GameStats Component
 * Displays current game statistics and progress
 */
import React from 'react';
import {
  Box,
  Paper,
  Typography,
  LinearProgress,
  Grid,
  Chip,
  useTheme
} from '@mui/material';
import { GameState, Ship } from '../types';

interface RecentEvent {
  row: number;
  col: number;
  hit: boolean;
  ts?: number;
}

interface GameStatsProps {
  gameState: GameState;
  ships: Ship[];
  recentEvents?: RecentEvent[];
}

const GameStats: React.FC<GameStatsProps> = ({ gameState, ships, recentEvents }) => {
  const theme = useTheme();

  // Calculate progress
  const progressTarget = (gameState.ships_sunk / gameState.total_ships) * 100;
  const accuracyTarget = gameState.total_shots > 0 ? (gameState.hit_count / gameState.total_shots) * 100 : 0;

  // Count-up animated values
  const [animShipsSunk, setAnimShipsSunk] = React.useState<number>(gameState.ships_sunk);
  const [animProgress, setAnimProgress] = React.useState<number>(progressTarget);
  const [animAccuracy, setAnimAccuracy] = React.useState<number>(accuracyTarget);

  React.useEffect(() => {
    // simple tween over 500ms
    const duration = 500;
    const start = performance.now();
    const shipsFrom = animShipsSunk;
    const progressFrom = animProgress;
    const accFrom = animAccuracy;
    const shipsTo = gameState.ships_sunk;
    const progTo = progressTarget;
    const accTo = accuracyTarget;

    let raf: number;
    const tick = (t: number) => {
      const e = Math.min(1, (t - start) / duration);
      const ease = e < 0.5 ? 2 * e * e : -1 + (4 - 2 * e) * e; // easeInOutQuad
      setAnimShipsSunk(shipsFrom + (shipsTo - shipsFrom) * ease);
      setAnimProgress(progressFrom + (progTo - progressFrom) * ease);
      setAnimAccuracy(accFrom + (accTo - accFrom) * ease);
      if (e < 1) raf = requestAnimationFrame(tick); else cancelAnimationFrame(raf);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [gameState.ships_sunk, progressTarget, accuracyTarget]);

  // Get game status color
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'playing': return theme.palette.success.main;
      case 'finished': return theme.palette.error.main;
      default: return theme.palette.warning.main;
    }
  };

  // Get accuracy color
  const getAccuracyColor = (acc: number) => {
    if (acc >= 70) return theme.palette.success.main;
    if (acc >= 40) return theme.palette.warning.main;
    return theme.palette.error.main;
  };

  return (
    <Paper sx={{
      p: 3,
      backgroundColor: 'background.paper',
      mb: 3,
      background: 'linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01))',
      border: '1px solid rgba(255,255,255,0.08)',
      boxShadow: '0 10px 30px rgba(0,0,0,0.35)',
      borderRadius: 2,
    }}>
      <Typography variant="h5" gutterBottom align="center">
        Game Statistics
      </Typography>

      <Grid container spacing={3}
        sx={{
          '@keyframes pop': { from: { transform: 'scale(0.98)', opacity: 0.9 }, to: { transform: 'scale(1)', opacity: 1 } },
          '& > .stat-card': { animation: 'pop 220ms ease-out' }
        }}
      >
        {/* Game Status */}
        <Grid item xs={12} sm={6} md={3} className="stat-card">
          <Box sx={{
            textAlign: 'center',
            p: 2,
            borderRadius: 2,
            border: '1px solid rgba(255,255,255,0.08)',
            background: 'linear-gradient(180deg, rgba(0,188,212,0.06), rgba(255,64,129,0.04))',
          }}>
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              Game Status
            </Typography>
            <Chip
              label={gameState.game_state.toUpperCase()}
              sx={{
                backgroundColor: getStatusColor(gameState.game_state),
                color: 'white',
                fontWeight: 'bold'
              }}
            />
          </Box>
        </Grid>

      {/* Recent Events */}
      {recentEvents && recentEvents.length > 0 && (
        <Box sx={{ mt: 3 }}>
          <Typography variant="h6" gutterBottom>
            Recent Events
          </Typography>
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
            {recentEvents.slice(-6).reverse().map((ev, idx) => (
              <Chip
                key={`${idx}-${ev.row}-${ev.col}`}
                label={`${ev.hit ? 'Hit' : 'Miss'} (${ev.row},${ev.col})`}
                color={ev.hit ? 'success' : 'default'}
                variant={ev.hit ? 'filled' : 'outlined'}
                size="small"
              />
            ))}
          </Box>
        </Box>
      )}

        {/* Ships Progress */}
        <Grid item xs={12} sm={6} md={3} className="stat-card">
          <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, border: '1px solid rgba(255,255,255,0.08)', background: 'rgba(255,255,255,0.02)' }}>
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              Ships Sunk
            </Typography>
            <Typography variant="h4" color="primary.main" gutterBottom>
              {Math.round(animShipsSunk)}/{gameState.total_ships}
            </Typography>
            <LinearProgress
              variant="determinate"
              value={animProgress}
              sx={{
                height: 8,
                borderRadius: 4,
                backgroundColor: theme.palette.grey[800],
                overflow: 'hidden',
                position: 'relative',
                '& .MuiLinearProgress-bar': {
                  background: 'linear-gradient(90deg, #00bcd4, #ff4081)',
                  borderRadius: 4,
                  transition: 'transform 320ms ease',
                },
                '@keyframes shimmer': {
                  '0%': { backgroundPosition: '-200px 0' },
                  '100%': { backgroundPosition: '200px 0' }
                },
              }}
            />
            <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
              {animProgress.toFixed(1)}% Complete
            </Typography>
          </Box>
        </Grid>

        {/* Accuracy */}
        <Grid item xs={12} sm={6} md={3} className="stat-card">
          <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, border: '1px solid rgba(255,255,255,0.08)', background: 'rgba(255,255,255,0.02)' }}>
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              Accuracy
            </Typography>
            <Typography 
              variant="h4" 
              sx={{ color: getAccuracyColor(animAccuracy) }}
              gutterBottom
            >
              {animAccuracy.toFixed(1)}%
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {gameState.hit_count} hits / {gameState.total_shots} shots
            </Typography>
          </Box>
        </Grid>

        {/* Quantum Status */}
        <Grid item xs={12} sm={6} md={3} className="stat-card">
          <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, border: '1px solid rgba(255,255,255,0.08)', background: 'rgba(255,255,255,0.02)' }}>
            <Typography variant="subtitle2" color="text.secondary" gutterBottom>
              Quantum Radar
            </Typography>
            <Chip
              label={gameState.last_hit_position ? "ACTIVE" : "STANDBY"}
              sx={{
                backgroundColor: gameState.last_hit_position 
                  ? theme.palette.success.main 
                  : theme.palette.grey[600],
                color: 'white',
                fontWeight: 'bold'
              }}
            />
            {gameState.last_hit_position && (
              <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                Last Hit: ({gameState.last_hit_position[0]}, {gameState.last_hit_position[1]})
              </Typography>
            )}
          </Box>
        </Grid>
      </Grid>

      {/* Ship Details */}
      {ships.length > 0 && (
        <Box sx={{ mt: 3 }}>
          <Typography variant="h6" gutterBottom>
            Ship Status
          </Typography>
          <Grid container spacing={1}>
            {ships.map((ship) => (
              <Grid item key={ship.id}>
                <Chip
                  label={`Ship ${ship.id + 1} (${ship.size})`}
                  variant={ship.is_sunk ? "filled" : "outlined"}
                  color={ship.is_sunk ? "success" : "primary"}
                  size="small"
                  sx={{ mr: 1, mb: 1 }}
                />
              </Grid>
            ))}
          </Grid>
        </Box>
      )}

      {/* Performance Indicators */}
      <Box sx={{ mt: 3, p: 2, backgroundColor: 'background.default', borderRadius: 1 }}>
        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
          Performance Indicators
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={6}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Box
                sx={{
                  width: 12,
                  height: 12,
                  borderRadius: '50%',
                  backgroundColor: animAccuracy >= 70 ? theme.palette.success.main : 
                                 animAccuracy >= 40 ? theme.palette.warning.main : 
                                 theme.palette.error.main
                }}
              />
              <Typography variant="body2" color="text.secondary">
                {animAccuracy >= 70 ? 'Excellent' : animAccuracy >= 40 ? 'Good' : 'Needs Improvement'}
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Box
                sx={{
                  width: 12,
                  height: 12,
                  borderRadius: '50%',
                  backgroundColor: gameState.last_hit_position ? theme.palette.success.main : theme.palette.grey[600]
                }}
              />
              <Typography variant="body2" color="text.secondary">
                {gameState.last_hit_position ? 'Quantum Active' : 'Quantum Standby'}
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </Box>
    </Paper>
  );
};

export default GameStats;
