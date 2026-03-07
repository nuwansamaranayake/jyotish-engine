import { Container, Paper, CircularProgress, Alert, Box, Typography } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { Navigate } from 'react-router-dom';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { bhavaAPI } from '@/services/api';
import { BhavaChartCard } from '@/modules/d1-chart/components/BhavaChartCard';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';
import { Home } from '@mui/icons-material';

export default function BhavaChartPage() {
  const { birthData } = useBirthData();

  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }

  const { data, isLoading, error } = useQuery({
    queryKey: ['bhava-chart-page', birthData],
    queryFn: () => bhavaAPI.calculateFromBirthData(birthData),
    staleTime: Infinity,
  });

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      <CosmicPageHeader
        title="Bhava (House) Chart"
        subtitle="House Cusps, Madhya, and Planetary Strengths"
        icon={<Home />}
        userName={birthData.name}
      />

      {isLoading && (
        <Paper sx={{ p: 3, textAlign: 'center' }}>
          <CircularProgress />
          <Typography sx={{ mt: 2 }}>Calculating Bhava chart...</Typography>
        </Paper>
      )}

      {error && (
        <Alert severity="error">
          {(error as Error).message}
        </Alert>
      )}

      {data && (
        <Box sx={{ mt: 2 }}>
          <BhavaChartCard data={data.bhava_chart} />
        </Box>
      )}
    </Container>
  );
}
