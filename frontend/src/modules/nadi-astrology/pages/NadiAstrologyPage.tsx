import { Container, Paper, CircularProgress, Alert, Box } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { nadiAstrologyAPI } from '../api/nadi-astrology';
import { NadiAstrologyDisplayEnhanced } from '../components/NadiAstrologyDisplayEnhanced';

export default function NadiAstrologyPage() {
  const { birthData } = useBirthData();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['nadi-astrology', birthData],
    queryFn: () => nadiAstrologyAPI.calculate(birthData),
    staleTime: Infinity,
  });
  
  return (
    <Container maxWidth="xl" sx={{ py: 3 }}>
      {isLoading && (
        <Box sx={{ textAlign: 'center', py: 6 }}>
          <CircularProgress size={48} />
        </Box>
      )}
      
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          Error loading Nadi analysis: {error instanceof Error ? error.message : 'Unknown error'}
        </Alert>
      )}
      
      {data && <NadiAstrologyDisplayEnhanced data={data} />}
    </Container>
  );
}
