/**
 * GameBoard Component
 * Interactive battleship game board with quantum prediction indicators
 */
import React from 'react';
import {
  Box,
  Paper,
  Typography,
  Tooltip,
  Chip,
  useTheme
} from '@mui/material';
import { GameBoardProps, CellState, ProbabilityGrid } from '../types';

const GameBoard: React.FC<GameBoardProps> = ({
  boardState,
  onCellClick,
  quantumPrediction,
  ships = [],
  disabled = false,
  probabilityGrid = null,
  recommendation = null,
  showHeatmap = false
}) => {
  const theme = useTheme();

  // Check if a position is part of a sunk ship
  const isSunkShipPart = (row: number, col: number): boolean => {
    for (const ship of ships) {
      if (ship.is_sunk) {
        // Check if this position is part of this ship
        for (const [shipRow, shipCol] of ship.positions) {
          if (shipRow === row && shipCol === col) {
            return true;
          }
        }
      }
    }
    return false;
  };

  // Cell state colors
  const getCellColor = (cellState: CellState, row: number, col: number): string => {
    // If part of a sunk ship, show it
    if (isSunkShipPart(row, col)) {
      return theme.palette.success.dark; // Dark green for sunk ship
    }
    
    switch (cellState) {
      case 0: return theme.palette.grey[800]; // Empty
      case 1: return theme.palette.grey[800]; // Ship (hidden)
      case 2: return theme.palette.error.main; // Hit
      case 3: return theme.palette.grey[600]; // Miss
      default: return theme.palette.grey[800];
    }
  };

  // Cell content
  const getCellContent = (cellState: CellState, row: number, col: number): string => {
    // If part of a sunk ship, show the ship emoji
    if (isSunkShipPart(row, col)) {
      return '🚢'; // Ship
    }
    
    switch (cellState) {
      case 2: return '💥'; // Hit
      case 3: return '❌'; // Miss
      default: return '';
    }
  };

  // Blue->Red gradient helper (0..1)
  const probToColor = (p: number): string => {
    const clamped = Math.max(0, Math.min(1, p));
    // Hue: 220 (blue) to 0 (red)
    const hue = 220 - 220 * clamped;
    const sat = 90; //%
    const light = 45; //%
    return `hsl(${hue}, ${sat}%, ${light}%)`;
  };

  // Get probability for a cell from overlay or adjacent quantum fallback
  const getCellProbability = (row: number, col: number): number | null => {
    if (showHeatmap && probabilityGrid) {
      const val = probabilityGrid[row]?.[col];
      if (val === null || val === undefined) return null; // already shot or no data
      return val as number;
    }

    // Fallback: adjacent quantum prediction
    return getAdjacentProbability(row, col);
  };

  const getAdjacentProbability = (row: number, col: number): number | null => {
    if (!quantumPrediction) return null;

    const hitPos = quantumPrediction.hit_position;
    const adjacentCells = quantumPrediction.adjacent_cells;

    // Check if this cell is adjacent to the hit
    if (row === hitPos[0] - 1 && col === hitPos[1]) {
      // Show probability for valid cells (empty or ship parts)
      return adjacentCells.up.is_valid && (adjacentCells.up.cell_state === 0 || adjacentCells.up.cell_state === 1)
        ? adjacentCells.up.probability 
        : null;
    }
    if (row === hitPos[0] + 1 && col === hitPos[1]) {
      return adjacentCells.down.is_valid && (adjacentCells.down.cell_state === 0 || adjacentCells.down.cell_state === 1)
        ? adjacentCells.down.probability 
        : null;
    }
    if (row === hitPos[0] && col === hitPos[1] - 1) {
      return adjacentCells.left.is_valid && (adjacentCells.left.cell_state === 0 || adjacentCells.left.cell_state === 1)
        ? adjacentCells.left.probability 
        : null;
    }
    if (row === hitPos[0] && col === hitPos[1] + 1) {
      return adjacentCells.right.is_valid && (adjacentCells.right.cell_state === 0 || adjacentCells.right.cell_state === 1)
        ? adjacentCells.right.probability 
        : null;
    }

    return null;
  };

  // Get probability color based on value
  const getProbabilityColor = (probability: number): string => {
    if (probability >= 0.7) return theme.palette.success.main;
    if (probability >= 0.5) return theme.palette.warning.main;
    return theme.palette.error.main;
  };

  // Render individual cell
  const renderCell = (row: number, col: number) => {
    const cellState = boardState[row][col];
    const probability = getCellProbability(row, col);
    const isHit = quantumPrediction && 
                  row === quantumPrediction.hit_position[0] && 
                  col === quantumPrediction.hit_position[1];
    const isRecommended = !!recommendation && recommendation.row === row && recommendation.col === col;
    const alreadyShot = cellState === 2 || cellState === 3;

    return (
      <Tooltip
        key={`${row}-${col}`}
        title={
          probability !== null 
            ? `Probability: ${(probability * 100).toFixed(1)}%`
            : isHit
            ? 'Hit Position'
            : `Row ${row}, Col ${col}`
        }
        arrow
      >
        <Box
          sx={{
            width: 40,
            height: 40,
            backgroundColor: getCellColor(cellState, row, col),
            border: '1px solid',
            borderColor: theme.palette.divider,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: (disabled || alreadyShot) ? 'not-allowed' : 'pointer',
            opacity: disabled ? 0.6 : 1,
            position: 'relative',
            transition: 'background 220ms ease, transform 160ms ease, box-shadow 220ms ease, border-color 160ms ease',
            animation: 'fadeInCell 260ms ease-out',
            '&:hover': {
              backgroundColor: (disabled || alreadyShot)
                ? getCellColor(cellState, row, col)
                : theme.palette.action.hover,
              transform: (disabled || alreadyShot) ? 'none' : 'scale(1.03)',
            },
            // Heatmap overlay background color blend
            ...(showHeatmap && probability !== null && {
              background: `linear-gradient(0deg, ${probToColor(probability)}66, ${probToColor(probability)}66), ${getCellColor(cellState, row, col)}`,
              boxShadow: `inset 0 0 6px ${probToColor(probability)}`,
              ...(probability >= 0.7 && {
                animation: 'heatGlow 1.6s ease-in-out infinite',
              }),
            }),
            // Highlight hit position
            ...(isHit && {
              border: '2px solid',
              borderColor: theme.palette.error.main,
              boxShadow: `0 0 10px ${theme.palette.error.main}`,
            }),
            // Pop animation for confirmed hits on this cell
            ...(cellState === 2 && {
              animation: 'hitPop 320ms ease-out',
            }),
            // Shake animation for misses
            ...(cellState === 3 && {
              animation: 'missShake 260ms ease-in-out',
            }),
            // Pulsating ring for recommended next shot
            ...(isRecommended && showHeatmap && {
              outline: `2px solid ${theme.palette.secondary.main}`,
              boxShadow: `0 0 12px ${theme.palette.secondary.main}`,
              animation: 'pulse 1.4s infinite'
            }),
            // Probability indicator
            ...(probability !== null && {
              '&::after': {
                content: `"${(probability * 100).toFixed(0)}%"`,
                position: 'absolute',
                top: -8,
                right: -8,
                backgroundColor: getProbabilityColor(probability),
                color: 'white',
                fontSize: '10px',
                padding: '2px 4px',
                borderRadius: '4px',
                fontWeight: 'bold',
                minWidth: '20px',
                textAlign: 'center',
              }
            })
          }}
          onClick={() => !disabled && !alreadyShot && onCellClick(row, col)}
        >
          <Typography
            variant="h6"
            sx={{
              fontSize: '1.2rem',
              color: cellState === 2 ? 'white' : 'text.primary'
            }}
          >
            {getCellContent(cellState, row, col)}
          </Typography>
          {cellState === 2 && (
            <Box
              sx={{
                position: 'absolute',
                bottom: 2,
                right: 2,
                color: 'white',
                fontSize: '14px',
                lineHeight: 1,
              }}
            >
              ✅
            </Box>
          )}
        </Box>
      </Tooltip>
    );
  };

  // Render column headers
  const renderColumnHeaders = () => (
    <Box sx={{ display: 'flex', mb: 1 }}>
      <Box sx={{ width: 40 }} /> {/* Empty space for row headers */}
      {Array.from({ length: boardState[0]?.length || 0 }, (_, col) => (
        <Box
          key={col}
          sx={{
            width: 40,
            height: 30,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 'bold',
            color: 'text.secondary'
          }}
        >
          {col}
        </Box>
      ))}
    </Box>
  );

  // Render row with header
  const renderRow = (row: number) => (
    <Box key={row} sx={{ display: 'flex', alignItems: 'center' }}>
      {/* Row header */}
      <Box
        sx={{
          width: 40,
          height: 40,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontWeight: 'bold',
          color: 'text.secondary',
          mr: 1
        }}
      >
        {row}
      </Box>
      {/* Cells */}
      {boardState[row].map((_, col) => renderCell(row, col))}
    </Box>
  );

  if (!boardState.length) {
    return (
      <Paper sx={{ p: 4, textAlign: 'center' }}>
        <Typography variant="h6" color="text.secondary">
          Loading game board...
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper sx={{
      p: 3,
      backgroundColor: 'background.paper',
      // Keyframes for cell animations
      '@keyframes hitPop': {
        '0%': { transform: 'scale(0.85)', boxShadow: '0 0 0 rgba(0,0,0,0)' },
        '60%': { transform: 'scale(1.08)', boxShadow: '0 8px 20px rgba(76,175,80,0.35)' },
        '100%': { transform: 'scale(1.0)', boxShadow: '0 0 0 rgba(0,0,0,0.2)' },
      },
      '@keyframes missShake': {
        '0%': { transform: 'translateX(0)' },
        '20%': { transform: 'translateX(-3px)' },
        '40%': { transform: 'translateX(3px)' },
        '60%': { transform: 'translateX(-2px)' },
        '80%': { transform: 'translateX(2px)' },
        '100%': { transform: 'translateX(0)' },
      },
      '@keyframes heatGlow': {
        '0%': { boxShadow: 'inset 0 0 4px rgba(255,255,255,0.0)' },
        '50%': { boxShadow: 'inset 0 0 12px rgba(255,255,255,0.25)' },
        '100%': { boxShadow: 'inset 0 0 4px rgba(255,255,255,0.0)' },
      },
      '@keyframes fadeInCell': {
        from: { opacity: 0, transform: 'translateY(4px)' },
        to: { opacity: 1, transform: 'translateY(0)' },
      },
      '@keyframes scan': {
        '0%': { transform: 'translateX(-100%)' },
        '100%': { transform: 'translateX(100%)' },
      },
      '@keyframes pulse': {
        '0%': { boxShadow: '0 0 0 0 rgba(0,188,212,0.45)' },
        '70%': { boxShadow: '0 0 0 12px rgba(0,188,212,0)' },
        '100%': { boxShadow: '0 0 0 0 rgba(0,188,212,0)' },
      },
    }}>
      <Typography variant="h5" gutterBottom align="center">
        Quantum Battleship Board
      </Typography>
      
      {/* Legend */}
      <Box sx={{ mb: 2, display: 'flex', gap: 1, flexWrap: 'wrap', justifyContent: 'center' }}>
        <Chip label="Empty" size="small" sx={{ backgroundColor: theme.palette.grey[800], color: 'white' }} />
        <Chip label="Hit" size="small" sx={{ backgroundColor: theme.palette.error.main, color: 'white' }} />
        <Chip label="Miss" size="small" sx={{ backgroundColor: theme.palette.grey[600], color: 'white' }} />
        <Chip label="Sunk Ship" size="small" sx={{ backgroundColor: theme.palette.success.dark, color: 'white' }} />
        {quantumPrediction && (
          <Chip 
            label="Quantum Prediction" 
            size="small" 
            sx={{ backgroundColor: theme.palette.primary.main, color: 'white' }} 
          />
        )}
      </Box>

      {/* Board + Heatmap layout */}
      <Box
        sx={{
          display: 'flex',
          gap: 3,
          alignItems: 'flex-start',
          justifyContent: 'center',
          flexWrap: 'wrap',
          // Responsive: stack on small screens
          '@media (max-width: 900px)': {
            flexDirection: 'column',
            alignItems: 'center',
            gap: 2,
          },
          '@keyframes slideFadeIn': {
            from: { opacity: 0, transform: 'translateX(12px)' },
            to: { opacity: 1, transform: 'translateX(0)' },
          },
          '@keyframes ping': {
            '0%': { boxShadow: '0 0 0 0 rgba(255,64,129,0.4)' },
            '70%': { boxShadow: '0 0 0 12px rgba(255,64,129,0)' },
            '100%': { boxShadow: '0 0 0 0 rgba(255,64,129,0)' },
          },
        }}
      >
        {/* Game Board */}
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          {renderColumnHeaders()}
          {boardState.map((_, row) => renderRow(row))}
        </Box>

        {/* Heatmap Panel (animated) */}
        {showHeatmap && probabilityGrid && (
          <Box
            sx={{
              minWidth: 280,
              px: 2,
              py: 2,
              borderRadius: 2,
              border: '1px solid',
              borderColor: 'rgba(255,255,255,0.08)',
              background: 'linear-gradient(180deg, rgba(0,188,212,0.06), rgba(255,64,129,0.04))',
              boxShadow: '0 10px 30px rgba(0,0,0,0.35)',
              animation: 'slideFadeIn 360ms ease-out',
              position: 'relative',
              overflow: 'hidden',
              '&::before': {
                content: '""',
                position: 'absolute',
                top: 0,
                left: 0,
                height: '100%',
                width: '40%',
                background: 'linear-gradient(90deg, rgba(255,255,255,0.0), rgba(255,255,255,0.07), rgba(255,255,255,0.0))',
                transform: 'translateX(-100%)',
                animation: 'scan 2.4s linear infinite',
                pointerEvents: 'none'
              },
              '@media (max-width: 900px)': {
                width: '100%',
                maxWidth: 420,
              },
            }}
          >
            <Typography variant="h6" sx={{
              fontWeight: 800,
              background: 'linear-gradient(90deg, #00bcd4, #ff4081)',
              WebkitBackgroundClip: 'text',
              backgroundClip: 'text',
              color: 'transparent',
              mb: 1,
              textAlign: 'center'
            }}>
              Heatmap
            </Typography>

            {/* Legend bar */}
            <Box sx={{ mb: 2 }}>
              <Box sx={{
                height: 10,
                borderRadius: 999,
                background: 'linear-gradient(90deg, hsl(220,90%,45%), hsl(110,90%,45%), hsl(0,90%,45%))',
              }} />
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 0.5 }}>
                <Typography variant="caption" color="text.secondary">Low</Typography>
                <Typography variant="caption" color="text.secondary">High</Typography>
              </Box>
            </Box>

            {/* Probability grid preview */}
            <Box sx={{ display: 'grid', gap: 0.5, justifyContent: 'center' }}>
              {probabilityGrid.map((row, r) => (
                <Box key={r} sx={{ display: 'flex' }}>
                  {row.map((val, c) => {
                    const isRec = recommendation && recommendation.row === r && recommendation.col === c;
                    if (val === null || val === undefined) {
                      return (
                        <Box key={`${r}-${c}`} sx={{ width: 18, height: 18, backgroundColor: 'transparent', border: '1px dashed', borderColor: 'divider', opacity: 0.3 }} />
                      );
                    }
                    return (
                      <Box
                        key={`${r}-${c}`}
                        title={`${Math.round((val as number) * 100)}% — click to target`}
                        sx={{
                          width: 18,
                          height: 18,
                          borderRadius: 0.5,
                          backgroundColor: probToColor(val as number),
                          position: 'relative',
                          mr: 0.5,
                          cursor: 'pointer',
                          outlineOffset: 1,
                          transition: 'transform 140ms ease, background-color 200ms ease, outline 140ms ease',
                          animation: 'fadeInCell 220ms ease-out',
                          '&:hover': { outline: '2px solid rgba(255,255,255,0.25)', transform: 'scale(1.12)' },
                          ...(isRec && {
                            outline: '2px solid',
                            outlineColor: 'secondary.main',
                            animation: 'ping 1.6s infinite',
                          })
                        }}
                        onClick={() => onCellClick(r, c)}
                      />
                    );
                  })}
                </Box>
              ))}
            </Box>

            {/* Recommendation */}
            {recommendation && (
              <Box sx={{ mt: 2, textAlign: 'center' }}>
                <Typography variant="body2" color="text.secondary">
                  Recommended: ({recommendation.row}, {recommendation.col}) · {(recommendation.probability * 100).toFixed(1)}%
                </Typography>
              </Box>
            )}
          </Box>
        )}
      </Box>

      {/* Quantum Prediction Info */}
      {quantumPrediction && (
        <Box sx={{ mt: 3, p: 2, backgroundColor: 'primary.dark', borderRadius: 1 }}>
          <Typography variant="h6" color="white" gutterBottom>
            Quantum Radar Analysis
          </Typography>
          <Typography variant="body2" color="white" gutterBottom>
            Hit Position: ({quantumPrediction.hit_position[0]}, {quantumPrediction.hit_position[1]})
          </Typography>
          <Typography variant="body2" color="white" gutterBottom>
            Confidence: {(quantumPrediction.quantum_confidence * 100).toFixed(1)}%
          </Typography>
          <Typography variant="body2" color="white">
            Recommendation: {quantumPrediction.recommendation.message}
          </Typography>
        </Box>
      )}

      {/* Instructions */}
      <Box sx={{ mt: 2, p: 2, backgroundColor: 'background.default', borderRadius: 1 }}>
        <Typography variant="body2" color="text.secondary" align="center">
          Click on cells to make shots. After hitting a ship, quantum radar will show probabilities for adjacent cells.
        </Typography>
      </Box>
    </Paper>
  );
};

export default GameBoard;
