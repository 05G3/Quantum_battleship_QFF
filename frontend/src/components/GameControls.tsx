/**
 * GameControls Component
 * Game control buttons and actions
 */
import React from 'react';
import {
  Box,
  Button,
  Paper,
  Typography,
  Alert,
  useTheme,
  Switch,
  FormControlLabel
} from '@mui/material';
import { Refresh as RefreshIcon, PlayArrow as PlayIcon, Stop as StopIcon } from '@mui/icons-material';

interface GameControlsProps {
  gameState: any;
  onReset: () => void;
  loading: boolean;
  aiMode: 'quantum' | 'classical';
  onToggleAI: () => void;
  showHeatmap: boolean;
  onToggleHeatmap: () => void;
}

const GameControls: React.FC<GameControlsProps> = ({
  gameState,
  onReset,
  loading,
  aiMode,
  onToggleAI,
  showHeatmap,
  onToggleHeatmap
}) => {
  const theme = useTheme();

  const getGameStatusMessage = () => {
    if (!gameState) return 'Initializing game...';
    
    switch (gameState.game_state) {
      case 'setup':
        return 'Game is being set up. Ships are being placed randomly.';
      case 'playing':
        return 'Game is in progress. Click on cells to make shots!';
      case 'finished':
        return 'Congratulations! You have sunk all ships!';
      default:
        return 'Unknown game state.';
    }
  };

  const getGameStatusColor = () => {
    if (!gameState) return 'info';
    
    switch (gameState.game_state) {
      case 'setup':
        return 'info';
      case 'playing':
        return 'success';
      case 'finished':
        return 'success';
      default:
        return 'warning';
    }
  };

  return (
    <Paper sx={{ p: 3, backgroundColor: 'background.paper', mb: 3 }}>
      <Typography variant="h6" gutterBottom>
        Game Controls
      </Typography>

      {/* Game Status Alert */}
      <Alert 
        severity={getGameStatusColor() as any} 
        sx={{ mb: 2 }}
        icon={gameState?.game_state === 'playing' ? <PlayIcon /> : <StopIcon />}
      >
        {getGameStatusMessage()}
      </Alert>

      {/* Control Buttons */}
      <Box sx={{
        display: 'flex',
        gap: 2,
        flexWrap: 'wrap',
        '@keyframes floatIn': { from: { opacity: 0, transform: 'translateY(6px)' }, to: { opacity: 1, transform: 'translateY(0)' } },
        '& > *': { animation: 'floatIn 360ms ease-out' }
      }}>
        <Button
          variant="contained"
          color="primary"
          startIcon={<RefreshIcon />}
          onClick={onReset}
          disabled={loading}
          sx={{
            minWidth: 150,
            backgroundColor: theme.palette.primary.main,
            transition: 'all 200ms ease',
            '&:hover': {
              background: 'linear-gradient(90deg, rgba(0,188,212,0.2), rgba(255,64,129,0.2))',
              boxShadow: '0 6px 20px rgba(0,0,0,0.25)'
            }
          }}
        >
          {loading ? 'Resetting...' : 'Reset Game'}
        </Button>

        <Button
          variant="contained"
          color="secondary"
          onClick={onToggleAI}
          disabled={loading}
          sx={{
            minWidth: 200,
            transition: 'all 200ms ease',
            '&:hover': {
              background: 'linear-gradient(90deg, rgba(255,64,129,0.2), rgba(0,188,212,0.2))',
              boxShadow: '0 6px 20px rgba(0,0,0,0.25)'
            }
          }}
        >
          Toggle AI: {aiMode === 'quantum' ? 'Quantum' : 'Classical'}
        </Button>

        {/* Animated heatmap switch */}
        <FormControlLabel
          control={
            <Switch
              checked={showHeatmap}
              onChange={() => onToggleHeatmap()}
              disabled={loading}
              sx={{
                '& .MuiSwitch-switchBase.Mui-checked': {
                  color: theme.palette.secondary.main,
                },
                '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': {
                  background: 'linear-gradient(90deg, rgba(0,188,212,0.45), rgba(255,64,129,0.45))'
                },
              }}
            />
          }
          label={showHeatmap ? 'Hide Heatmap' : 'Show Heatmap'}
          sx={{ ml: 1, userSelect: 'none' }}
        />

        {/* Game Instructions */}
        <Box sx={{ flex: 1, minWidth: 300 }}>
          <Typography variant="body2" color="text.secondary">
            <strong>How to Play:</strong>
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            1. Click on any cell to make a shot
          </Typography>
          <Typography variant="body2" color="text.secondary">
            2. When you hit a ship, quantum radar activates
          </Typography>
          <Typography variant="body2" color="text.secondary">
            3. Quantum radar shows probabilities for adjacent cells
          </Typography>
          <Typography variant="body2" color="text.secondary">
            4. Use quantum predictions to find the rest of the ship
          </Typography>
          <Typography variant="body2" color="text.secondary">
            5. Sink all ships to win!
          </Typography>
        </Box>
      </Box>

      {/* Quantum Radar Info */}
      {gameState?.last_hit_position && (
        <Box sx={{ 
          mt: 2, 
          p: 2, 
          backgroundColor: 'primary.dark', 
          borderRadius: 1,
          border: `1px solid ${theme.palette.primary.main}`
        }}>
          <Typography variant="subtitle2" color="white" gutterBottom>
            Quantum Radar Active
          </Typography>
          <Typography variant="body2" color="white">
            The quantum radar is analyzing the hit at position ({gameState.last_hit_position[0]}, {gameState.last_hit_position[1]}). 
            Check the adjacent cells for probability indicators and use the quantum visualization for detailed analysis.
          </Typography>
        </Box>
      )}

      {/* Tips */}
      <Box sx={{ 
        mt: 2, 
        p: 2, 
        backgroundColor: 'background.default', 
        borderRadius: 1 
      }}>
        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
          Quantum Tips
        </Typography>
        <Typography variant="body2" color="text.secondary">
          • Higher probability percentages indicate stronger quantum correlations
        </Typography>
        <Typography variant="body2" color="text.secondary">
          • Green indicators (70%+) are highly recommended shots
        </Typography>
        <Typography variant="body2" color="text.secondary">
          • Yellow indicators (40-70%) are moderately recommended
        </Typography>
        <Typography variant="body2" color="text.secondary">
          • Red indicators (&lt;40%) have lower probability but may still contain ships
        </Typography>
      </Box>
    </Paper>
  );
};

export default GameControls;
