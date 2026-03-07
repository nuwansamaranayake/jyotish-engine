import { Container, Paper, CircularProgress, Alert, Box, Typography } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { d1ChartAPI } from '../api/d1-chart';
import { D1ChartDisplay } from '../components/D1ChartDisplay';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';
import { Brightness7 } from '@mui/icons-material';

export default function D1ChartPage() {
  const { birthData } = useBirthData();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['d1-chart', birthData],
    queryFn: () => d1ChartAPI.calculate(birthData),
    staleTime: Infinity,
  });
  
  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      <CosmicPageHeader
        title="D1 Chart (Rashi)"
        subtitle="Primary Birth Chart - Foundation of Vedic Analysis"
        icon={<Brightness7 />}
        userName={birthData.name}
      />
      
      {isLoading && (
        <Paper sx={{ p: 3, textAlign: 'center' }}>
          <CircularProgress />
          <Typography sx={{ mt: 2 }}>Loading chart...</Typography>
        </Paper>
      )}
      
      {error && (
        <Alert severity="error">
          Error loading chart: {(error as Error).message}
        </Alert>
      )}
      
      {data && (
        <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
          <D1ChartDisplay data={data} />
        </Paper>
      )}
    </Container>
  );
}
