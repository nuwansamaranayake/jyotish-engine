import { Container, Paper, CircularProgress, Alert, Box, Typography, Grid, Card, CardContent, Chip, Table, TableBody, TableCell, TableContainer, TableHead, TableRow } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { Navigate } from 'react-router-dom';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { mrityuBhagaAPI } from '@/services/api';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';
import { Warning } from '@mui/icons-material';

export default function MrityuBhagaPage() {
  const { birthData } = useBirthData();

  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }

  const { data, isLoading, error } = useQuery({
    queryKey: ['mrityu-bhaga', birthData],
    queryFn: () => mrityuBhagaAPI.analyze(birthData, 1.0),
    staleTime: Infinity,
  });

  const getSeverityColor = (severity: string) => {
    switch (severity?.toLowerCase()) {
      case 'exact': return 'error';
      case 'close': return 'warning';
      case 'near': return 'info';
      default: return 'default';
    }
  };

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      <CosmicPageHeader
        title="Mrityu Bhaga Analysis"
        subtitle="Degree of Death - Critical Planetary Positions"
        icon={<Warning />}
        userName={birthData.name}
      />

      {isLoading && (
        <Paper sx={{ p: 3, textAlign: 'center' }}>
          <CircularProgress />
          <Typography sx={{ mt: 2 }}>Analyzing Mrityu Bhaga...</Typography>
        </Paper>
      )}

      {error && (
        <Alert severity="error">
          {(error as Error).message}
        </Alert>
      )}

      {data && (
        <Box sx={{ mt: 2 }}>
          {/* Overview */}
          <Paper sx={{ p: 3, mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Analysis Summary
            </Typography>
            <Alert severity={data.affected_planets?.length > 0 ? "warning" : "success"} sx={{ mb: 2 }}>
              {data.affected_planets?.length > 0 
                ? `${data.affected_planets.length} planet(s) on or near Mrityu Bhaga`
                : 'No planets on Mrityu Bhaga - Chart is clear'}
            </Alert>
            <Typography variant="body2" color="text.secondary" paragraph>
              Mrityu Bhaga refers to specific degrees in each sign considered vulnerable or challenging. 
              Not literal death, but areas requiring caution and awareness.
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={4}>
                <Card variant="outlined">
                  <CardContent>
                    <Typography color="text.secondary" gutterBottom>
                      Planets Checked
                    </Typography>
                    <Typography variant="h6">
                      {data.metadata?.planets_checked || 9}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={4}>
                <Card variant="outlined">
                  <CardContent>
                    <Typography color="text.secondary" gutterBottom>
                      Affected Planets
                    </Typography>
                    <Typography variant="h6" color={data.affected_planets?.length > 0 ? 'warning.main' : 'success.main'}>
                      {data.affected_planets?.length || 0}
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={4}>
                <Card variant="outlined">
                  <CardContent>
                    <Typography color="text.secondary" gutterBottom>
                      Orb Used
                    </Typography>
                    <Typography variant="h6">
                      ±1.0°
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </Paper>

          {/* Affected Planets */}
          {data.affected_planets && data.affected_planets.length > 0 && (
            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" gutterBottom>
                Planets on Mrityu Bhaga
              </Typography>
              <Grid container spacing={2}>
                {data.affected_planets.map((planet: any) => (
                  <Grid item xs={12} md={6} key={planet.planet}>
                    <Card>
                      <CardContent>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                          <Typography variant="h6">
                            {planet.planet}
                          </Typography>
                          <Chip 
                            label={planet.severity}
                            color={getSeverityColor(planet.severity)}
                            size="small"
                          />
                        </Box>
                        <Typography variant="body2" color="text.secondary">
                          Position: {planet.longitude?.toFixed(2)}° ({planet.sign})
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Mrityu Bhaga: {planet.mrityu_bhaga_degree}° in {planet.sign}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Distance: {Math.abs(planet.distance || 0).toFixed(2)}°
                        </Typography>
                        <Typography variant="body2" sx={{ mt: 1, fontStyle: 'italic' }}>
                          {planet.interpretation || 'Requires caution in areas ruled by this planet'}
                        </Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Box>
          )}

          {/* All Planets Table */}
          <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
            All Planetary Positions
          </Typography>
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Planet</TableCell>
                  <TableCell>Sign</TableCell>
                  <TableCell align="right">Longitude</TableCell>
                  <TableCell align="right">Mrityu Bhaga</TableCell>
                  <TableCell align="right">Distance</TableCell>
                  <TableCell>Status</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
{Object.values(data.all_planets || {}).map((planet: any) => (
                  <TableRow 
                    key={planet.planet}
                    sx={{ bgcolor: planet.is_on_mrityu_bhaga ? 'warning.50' : 'inherit' }}
                  >
                    <TableCell>{planet.planet}</TableCell>
                    <TableCell>{planet.sign}</TableCell>
                    <TableCell align="right">{planet.longitude?.toFixed(2)}°</TableCell>
                    <TableCell align="right">{planet.mrityu_bhaga_degree}°</TableCell>
                    <TableCell align="right">{Math.abs(planet.distance || 0).toFixed(2)}°</TableCell>
                    <TableCell>
                      {planet.is_on_mrityu_bhaga ? (
                        <Chip label={planet.severity} color={getSeverityColor(planet.severity)} size="small" />
                      ) : (
                        <Chip label="Clear" color="success" size="small" />
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>

          {/* Metadata */}
          <Paper sx={{ p: 2, mt: 3, bgcolor: 'grey.50' }}>
            <Typography variant="caption" color="text.secondary">
              API Version: {data.metadata?.api_version} | 
              Calculated: {new Date(data.metadata?.calculated_at).toLocaleString()}
            </Typography>
          </Paper>
        </Box>
      )}
    </Container>
  );
}
