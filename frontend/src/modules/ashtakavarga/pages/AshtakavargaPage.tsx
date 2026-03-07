import { Container, CircularProgress, Alert, Box } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { ashtakavargaAPI } from '../api/ashtakavarga';
import { AshtakavargaDisplayEnhanced } from '../components/AshtakavargaDisplayEnhanced';

export default function AshtakavargaPage() {
  const { birthData } = useBirthData();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['ashtakavarga', birthData],
    queryFn: () => ashtakavargaAPI.calculate(birthData),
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
          Error loading Ashtakavarga: {error instanceof Error ? error.message : 'Unknown error'}
        </Alert>
      )}
      
      {data && <AshtakavargaDisplayEnhanced data={data} />}
    </Container>
  );
}
