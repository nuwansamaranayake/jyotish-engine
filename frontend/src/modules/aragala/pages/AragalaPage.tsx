import { Container, Paper, CircularProgress, Alert, Box, Typography, Grid, Card, CardContent, Chip } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { Navigate } from 'react-router-dom';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { aragalaAPI } from '@/services/api';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';
import { Security } from '@mui/icons-material';

export default function AragalaPage() {
  const { birthData } = useBirthData();

  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }

  const { data, isLoading, error } = useQuery({
    queryKey: ['aragala', birthData],
    queryFn: () => aragalaAPI.analyze(birthData),
    staleTime: Infinity,
  });

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      <CosmicPageHeader
        title="Aragala Analysis"
        subtitle="Jaimini System - Interventions & Obstructions"
icon={<Security />}
        userName={birthData.name}
      />

      {isLoading && (
        <Paper sx={{ p: 3, textAlign: 'center' }}>
          <CircularProgress />
          <Typography sx={{ mt: 2 }}>Analyzing Aragala...</Typography>
        </Paper>
      )}

      {error && (
        <Alert severity="error">
          {(error as Error).message}
        </Alert>
      )}

{data && (
        <Box sx={{ mt: 2 }}>
          {(() => {
            const strongestSupport = data.strongest_support;
            const strongestObstruction = data.strongest_obstruction;
            const houses = Object.values(data.house_wise_aragala || {}) as any[];
            return (
              <>
                {/* Overview */}
                <Paper sx={{ p: 3, mb: 3 }}>
                  <Typography variant="h6" gutterBottom>
                    Overall Analysis
                  </Typography>
                  <Typography variant="body2" color="text.secondary" paragraph>
                    Aragala shows which houses have benefic support (Subha) or malefic obstruction (Papa).
                  </Typography>
                  <Grid container spacing={2}>
                    <Grid item xs={4}>
                      <Card variant="outlined">
                        <CardContent>
                          <Typography color="text.secondary" gutterBottom>
                            Strongest Support
                          </Typography>
                          <Typography variant="h6">
                            House {strongestSupport?.house ?? 'N/A'}
                          </Typography>
                          <Chip 
                            label={`+${strongestSupport?.strength || 0}`} 
                            color="success" 
                            size="small" 
                            sx={{ mt: 1 }}
                          />
                        </CardContent>
                      </Card>
                    </Grid>
                    <Grid item xs={4}>
                      <Card variant="outlined">
                        <CardContent>
                          <Typography color="text.secondary" gutterBottom>
                            Strongest Obstruction
                          </Typography>
                          <Typography variant="h6">
                            House {strongestObstruction?.house ?? 'N/A'}
                          </Typography>
                          <Chip 
                            label={`${strongestObstruction?.strength || 0}`} 
                            color="error" 
                            size="small" 
                            sx={{ mt: 1 }}
                          />
                        </CardContent>
                      </Card>
                    </Grid>
                    <Grid item xs={4}>
                      <Card variant="outlined">
                        <CardContent>
                          <Typography color="text.secondary" gutterBottom>
                            Houses Analyzed
                          </Typography>
                          <Typography variant="h6">
                            {houses.length || 12}
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                  </Grid>
                </Paper>

                {/* House-wise Aragala */}
                <Typography variant="h6" gutterBottom sx={{ mt: 3 }}>
                  House-wise Aragala Details
                </Typography>
                <Grid container spacing={2}>
                  {houses.map((house: any) => (
                    <Grid item xs={12} md={6} key={house.reference_house}>
                      <Card>
                        <CardContent>
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                            <Typography variant="h6">
                              House {house.reference_house}
                            </Typography>
                            <Chip 
                              label={`Net: ${house.net_strength > 0 ? '+' : ''}${house.net_strength}`}
                              color={house.net_strength > 0 ? 'success' : house.net_strength < 0 ? 'error' : 'default'}
                              size="small"
                            />
                          </Box>

                          {/* Subha Aragala */}
                          {house.total_subha_strength > 0 && (
                            <Box sx={{ mb: 1 }}>
                              <Typography variant="body2" color="success.main" fontWeight="bold">
                                Subha Aragala (Support): {house.total_subha_strength}
                              </Typography>
                            </Box>
                          )}

                          {/* Papa Aragala */}
                          {house.total_papa_strength > 0 && (
                            <Box sx={{ mb: 1 }}>
                              <Typography variant="body2" color="error.main" fontWeight="bold">
                                Papa Aragala (Obstruction): {house.total_papa_strength}
                              </Typography>
                            </Box>
                          )}

                          {/* Interpretation */}
                          <Typography variant="body2" sx={{ mt: 2, fontStyle: 'italic' }}>
                            {house.overall_assessment || 'Balanced house with minimal intervention'}
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                  ))}
                </Grid>

                {/* Metadata */}
                <Paper sx={{ p: 2, mt: 3, bgcolor: 'grey.50' }}>
                  <Typography variant="caption" color="text.secondary">
                    API Version: {data.metadata?.api_version} | 
                    Calculated: {new Date(data.metadata?.calculated_at).toLocaleString()}
                  </Typography>
                </Paper>
              </>
            );
          })()}
        </Box>
      )}
    </Container>
  );
}
