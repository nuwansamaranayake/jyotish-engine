import { Container, CircularProgress, Alert, Box } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { panchangAPI } from '../api/panchang';
import { PanchangDisplayEnhanced } from '../components/PanchangDisplayEnhanced';

export default function PanchangPage() {
  const { birthData } = useBirthData();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['panchang', birthData],
    queryFn: () => panchangAPI.calculate(birthData),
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
          Error loading panchang: {(error as Error).message}
        </Alert>
      )}
      
      {data && (
        <PanchangDisplayEnhanced data={data} />
      )}
    </Container>
  );
}
