import { useState } from 'react';
import { Container, CircularProgress, Alert, Box } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { transitsAPI } from '../api/transits';
import { TransitsDisplayEnhanced } from '../components/TransitsDisplayEnhanced';
import { TransitLocationPicker } from '../components/TransitLocationPicker';
import type { TransitRequestParams } from '../types/transit';

export default function TransitsPage() {
  const { birthData } = useBirthData();
  const [transitParams, setTransitParams] = useState<TransitRequestParams>({});
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['transits', birthData, transitParams],
    queryFn: () => transitsAPI.calculate(birthData, transitParams),
    staleTime: Infinity,
  });

  const handleParamsChange = (newParams: TransitRequestParams) => {
    setTransitParams(newParams);
  };
  
  return (
    <Container maxWidth="xl" sx={{ py: 3 }}>
      <TransitLocationPicker 
        birthData={birthData}
        value={transitParams}
        onChange={handleParamsChange}
      />

      {isLoading && (
        <Box sx={{ textAlign: 'center', py: 6 }}>
          <CircularProgress size={48} />
        </Box>
      )}
      
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          Error loading transits: {error instanceof Error ? error.message : 'Unknown error'}
        </Alert>
      )}
      
      {data && (
        <TransitsDisplayEnhanced data={data} />
      )}
    </Container>
  );
}
