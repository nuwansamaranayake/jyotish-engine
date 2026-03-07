import { Container, Typography, Paper, CircularProgress, Alert, Box } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { kpAstrologyAPI } from '../api/kp-astrology';
import { KPAstrologyDisplayEnhanced } from '../components/KPAstrologyDisplayEnhanced';

export default function KPAstrologyPage() {
  const { birthData } = useBirthData();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['kp-astrology', birthData],
    queryFn: () => kpAstrologyAPI.calculate(birthData),
    staleTime: Infinity,
  });
  
  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      {isLoading && (
        <Paper elevation={2} sx={{ p: 3, textAlign: 'center' }}>
          <CircularProgress />
          <Typography sx={{ mt: 2 }}>Calculating KP analysis...</Typography>
        </Paper>
      )}
      
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          Error loading KP analysis: {error instanceof Error ? error.message : 'Unknown error'}
        </Alert>
      )}
      
      {data && <KPAstrologyDisplayEnhanced data={data} />}
    </Container>
  );
}
