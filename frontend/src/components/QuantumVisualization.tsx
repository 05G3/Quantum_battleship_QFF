/**
 * QuantumVisualization Component
 * D3.js visualization of quantum radar predictions
 */
import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';
import { Paper, Typography, Box, useTheme } from '@mui/material';
import { QuantumVisualizationProps } from '../types';

const QuantumVisualization: React.FC<QuantumVisualizationProps> = ({
  prediction,
  width = 400,
  height = 300
}) => {
  const svgRef = useRef<SVGSVGElement>(null);
  const theme = useTheme();

  useEffect(() => {
    if (!svgRef.current || !prediction) return;

    // Validate prediction data structure
    if (!prediction.adjacent_cells || 
        !prediction.adjacent_cells.up || 
        !prediction.adjacent_cells.down || 
        !prediction.adjacent_cells.left || 
        !prediction.adjacent_cells.right) {
      console.warn('Invalid prediction data structure:', prediction);
      return;
    }

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove(); // Clear previous content

    const margin = { top: 20, right: 20, bottom: 40, left: 60 };
    const innerWidth = width - margin.left - margin.right;
    const innerHeight = height - margin.top - margin.bottom;

    // Create main group
    const g = svg
      .append('g')
      .attr('transform', `translate(${margin.left},${margin.top})`);

    // Color scale for probabilities
    const colorScale = d3.scaleLinear<string>()
      .domain([0, 0.5, 1])
      .range([theme.palette.error.main, theme.palette.warning.main, theme.palette.success.main]);

    // Create quantum state visualization with safe property access
    const quantumStates = [
      { 
        name: 'UP', 
        probability: prediction.adjacent_cells.up?.probability || 0, 
        color: colorScale(prediction.adjacent_cells.up?.probability || 0) 
      },
      { 
        name: 'DOWN', 
        probability: prediction.adjacent_cells.down?.probability || 0, 
        color: colorScale(prediction.adjacent_cells.down?.probability || 0) 
      },
      { 
        name: 'LEFT', 
        probability: prediction.adjacent_cells.left?.probability || 0, 
        color: colorScale(prediction.adjacent_cells.left?.probability || 0) 
      },
      { 
        name: 'RIGHT', 
        probability: prediction.adjacent_cells.right?.probability || 0, 
        color: colorScale(prediction.adjacent_cells.right?.probability || 0) 
      }
    ];

    // Create quantum state bars
    const barHeight = innerHeight / 4 - 10;
    const barWidth = innerWidth * 0.8;

    quantumStates.forEach((state, i) => {
      const y = i * (barHeight + 10);
      
      // Background bar
      g.append('rect')
        .attr('x', 0)
        .attr('y', y)
        .attr('width', barWidth)
        .attr('height', barHeight)
        .attr('fill', theme.palette.grey[800])
        .attr('rx', 4);

      // Probability bar
      g.append('rect')
        .attr('x', 0)
        .attr('y', y)
        .attr('width', barWidth * state.probability)
        .attr('height', barHeight)
        .attr('fill', state.color)
        .attr('rx', 4)
        .style('opacity', 0.8);

      // State label
      g.append('text')
        .attr('x', -10)
        .attr('y', y + barHeight / 2)
        .attr('text-anchor', 'end')
        .attr('dominant-baseline', 'middle')
        .style('fill', theme.palette.text.primary)
        .style('font-size', '14px')
        .style('font-weight', 'bold')
        .text(state.name);

      // Probability text
      g.append('text')
        .attr('x', barWidth * state.probability + 10)
        .attr('y', y + barHeight / 2)
        .attr('dominant-baseline', 'middle')
        .style('fill', theme.palette.text.primary)
        .style('font-size', '12px')
        .style('font-weight', 'bold')
        .text(`${(state.probability * 100).toFixed(1)}%`);
    });

    // Add quantum confidence indicator
    const confidenceY = innerHeight - 20;
    const quantumConfidence = prediction.quantum_confidence || 0;
    const confidenceWidth = innerWidth * quantumConfidence;

    g.append('rect')
      .attr('x', 0)
      .attr('y', confidenceY)
      .attr('width', innerWidth)
      .attr('height', 15)
      .attr('fill', theme.palette.grey[800])
      .attr('rx', 7);

    g.append('rect')
      .attr('x', 0)
      .attr('y', confidenceY)
      .attr('width', confidenceWidth)
      .attr('height', 15)
      .attr('fill', theme.palette.primary.main)
      .attr('rx', 7)
      .style('opacity', 0.8);

    g.append('text')
      .attr('x', innerWidth / 2)
      .attr('y', confidenceY + 7.5)
      .attr('text-anchor', 'middle')
      .attr('dominant-baseline', 'middle')
      .style('fill', theme.palette.text.primary)
      .style('font-size', '12px')
      .style('font-weight', 'bold')
      .text(`Quantum Confidence: ${(quantumConfidence * 100).toFixed(1)}%`);

    // Add quantum entanglement visualization
    const centerX = innerWidth / 2;
    const centerY = innerHeight / 2 - 30;
    const radius = 30;

    // Create quantum entanglement circles
    const entanglementGroup = g.append('g')
      .attr('transform', `translate(${centerX}, ${centerY})`);

    // Main quantum state circle
    entanglementGroup.append('circle')
      .attr('cx', 0)
      .attr('cy', 0)
      .attr('r', radius)
      .attr('fill', 'none')
      .attr('stroke', theme.palette.primary.main)
      .attr('stroke-width', 3)
      .style('opacity', 0.8);

    // Quantum state dots
    const angles = [0, Math.PI / 2, Math.PI, 3 * Math.PI / 2];
    const directions = ['UP', 'RIGHT', 'DOWN', 'LEFT'];

    angles.forEach((angle, i) => {
      const x = Math.cos(angle) * radius;
      const y = Math.sin(angle) * radius;
      const state = quantumStates.find(s => s.name === directions[i]);
      
      if (state) {
        entanglementGroup.append('circle')
          .attr('cx', x)
          .attr('cy', y)
          .attr('r', 8)
          .attr('fill', state.color)
          .style('opacity', 0.9);

        // Connection line to center
        entanglementGroup.append('line')
          .attr('x1', 0)
          .attr('y1', 0)
          .attr('x2', x)
          .attr('y2', y)
          .attr('stroke', state.color)
          .attr('stroke-width', 2)
          .style('opacity', 0.6);
      }
    });

    // Add title
    g.append('text')
      .attr('x', innerWidth / 2)
      .attr('y', -5)
      .attr('text-anchor', 'middle')
      .style('fill', theme.palette.text.primary)
      .style('font-size', '16px')
      .style('font-weight', 'bold')
      .text('Quantum Radar Analysis');

  }, [prediction, width, height, theme]);

  // Early return if no valid prediction data
  if (!prediction || !prediction.adjacent_cells) {
    return (
      <Paper sx={{ p: 3, backgroundColor: 'background.paper' }}>
        <Typography variant="h5" gutterBottom align="center">
          Quantum Visualization
        </Typography>
        <Box sx={{ 
          display: 'flex', 
          justifyContent: 'center', 
          alignItems: 'center', 
          height: height,
          backgroundColor: 'background.default',
          borderRadius: 1
        }}>
          <Typography variant="body1" color="text.secondary">
            No quantum data available
          </Typography>
        </Box>
      </Paper>
    );
  }

  return (
    <Paper sx={{ p: 3, backgroundColor: 'background.paper' }}>
      <Typography variant="h5" gutterBottom align="center">
        Quantum Visualization
      </Typography>
      
      <Box sx={{ display: 'flex', justifyContent: 'center', mb: 2 }}>
        <svg
          ref={svgRef}
          width={width}
          height={height}
          style={{ border: `1px solid ${theme.palette.divider}`, borderRadius: '8px' }}
        />
      </Box>

      {/* Recommendation Box */}
      <Box sx={{ 
        p: 2, 
        backgroundColor: 'primary.dark', 
        borderRadius: 1,
        border: `2px solid ${theme.palette.primary.main}`
      }}>
        <Typography variant="h6" color="white" gutterBottom>
          Quantum Recommendation
        </Typography>
        <Typography variant="body1" color="white" gutterBottom>
          {prediction.recommendation?.message || 'No recommendation available'}
        </Typography>
        <Typography variant="body2" color="white">
          Position: ({prediction.recommendation?.position?.[0] || 0}, {prediction.recommendation?.position?.[1] || 0})
        </Typography>
      </Box>

      {/* Quantum State Info */}
      <Box sx={{ mt: 2, p: 2, backgroundColor: 'background.default', borderRadius: 1 }}>
        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
          Quantum State Analysis
        </Typography>
        <Typography variant="body2" color="text.secondary">
          The quantum radar uses entanglement between direction qubits to predict 
          the most likely location of the next ship part. Higher probabilities 
          indicate stronger quantum correlations.
        </Typography>
      </Box>
    </Paper>
  );
};

export default QuantumVisualization;
