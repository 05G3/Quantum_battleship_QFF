import React, { useEffect, useMemo, useState } from 'react';
import { Card, CardHeader, CardContent, Tabs, Tab, Box, Typography, LinearProgress, Fade, Stack, Chip } from '@mui/material';

export default function QuantumInsights({ grid, hits = [], misses = [], useTwoLocal = false, maxiter = 60 }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [tab, setTab] = useState(0);

  const [heatmapImg, setHeatmapImg] = useState(null);
  const [circuitUrl, setCircuitUrl] = useState(null);
  const [histUrl, setHistUrl] = useState(null);
  const [diffIndex, setDiffIndex] = useState(null);

  const payload = useMemo(() => ({ grid, hits, misses, use_twolocal: useTwoLocal, maxiter }), [grid, hits, misses, useTwoLocal, maxiter]);

  useEffect(() => {
    let cancelled = false;
    async function fetchAll() {
      try {
        setLoading(true);
        setError(null);
        const heatmapRes = await fetch('/api/quantum/vqe-heatmap', {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
        });
        const heatmapJson = await heatmapRes.json();
        if (!cancelled && heatmapJson?.data?.figure_png_base64) setHeatmapImg(heatmapJson.data.figure_png_base64);

        const circParams = new URLSearchParams({ n: String(grid?.length || 2), use_twolocal: String(useTwoLocal), maxiter: String(Math.min(20, maxiter)) });
        const circRes = await fetch(`/api/quantum/circuit?${circParams.toString()}`);
        const circJson = await circRes.json();
        if (!cancelled && circJson?.data?.circuit_url) setCircuitUrl(circJson.data.circuit_url);

        const compRes = await fetch('/api/quantum/comparison', {
          method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
        });
        const compJson = await compRes.json();
        if (!cancelled) {
          if (compJson?.data?.histogram_url) setHistUrl(compJson.data.histogram_url);
          if (typeof compJson?.data?.difference_index === 'number') setDiffIndex(compJson.data.difference_index);
          if (!heatmapJson?.data?.figure_png_base64 && compJson?.data?.circuit_url) setCircuitUrl(compJson.data.circuit_url);
        }
      } catch (e) {
        if (!cancelled) setError(e?.message || 'Failed to load quantum insights');
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    if (grid && Array.isArray(grid) && grid.length > 0) fetchAll();
    return () => { cancelled = true; };
  }, [payload, grid, useTwoLocal, maxiter]);

  return (
    <Card sx={{ bgcolor: 'background.paper', borderRadius: 2, boxShadow: 6, overflow: 'hidden' }}>
      <CardHeader
        title={
          <Stack direction="row" spacing={2} alignItems="center">
            <Typography variant="h6">Quantum Insights</Typography>
            {typeof diffIndex === 'number' && (
              <Chip size="small" label={`Difference Index: ${diffIndex.toFixed(4)}`} color="secondary" />
            )}
          </Stack>
        }
        subheader={
          <Typography variant="body2" color="text.secondary">
            Explore the VQE heatmap, optimized circuit, and the classical vs quantum comparison
          </Typography>
        }
      />
      {loading && <LinearProgress />} 
      {error && (
        <Box px={2} pb={1}>
          <Typography variant="body2" color="error">{error}</Typography>
        </Box>
      )}
      <CardContent>
        <Tabs value={tab} onChange={(_, v) => setTab(v)} variant="scrollable" allowScrollButtonsMobile>
          <Tab label="Heatmap" />
          <Tab label="Circuit" />
          <Tab label="Comparison" />
        </Tabs>

        <Box mt={2}>
          {tab === 0 && (
            <Fade in timeout={500}>
              <Box>
                {heatmapImg ? (
                  <img src={heatmapImg} alt="VQE Heatmap" style={{ width: '100%', borderRadius: 8 }} />
                ) : (
                  <Typography variant="body2" color="text.secondary">No heatmap available.</Typography>
                )}
              </Box>
            </Fade>
          )}

          {tab === 1 && (
            <Fade in timeout={500}>
              <Box>
                {circuitUrl ? (
                  <img src={circuitUrl} alt="Circuit" style={{ width: '100%', borderRadius: 8 }} />
                ) : (
                  <Typography variant="body2" color="text.secondary">No circuit image yet.</Typography>
                )}
              </Box>
            </Fade>
          )}

          {tab === 2 && (
            <Fade in timeout={500}>
              <Box>
                {histUrl ? (
                  <img src={histUrl} alt="Histogram Comparison" style={{ width: '100%', borderRadius: 8 }} />
                ) : (
                  <Typography variant="body2" color="text.secondary">No histogram yet.</Typography>
                )}
                <Typography variant="caption" display="block" mt={1} color="text.secondary">
                  Legend: Classical (red), Quantum (blue). Higher Difference Index indicates stronger divergence.
                </Typography>
              </Box>
            </Fade>
          )}
        </Box>
      </CardContent>
    </Card>
  );
}
