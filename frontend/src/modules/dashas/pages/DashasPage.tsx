import { useEffect } from 'react';
import { Container, CircularProgress, Alert, Box } from '@mui/material';
import { useQueries } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { dashasAPI } from '../api/dashas';
import { DashasDisplayEnhanced } from '../components/DashasDisplayEnhanced';

export default function DashasPage() {
  const { birthData } = useBirthData();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  // Fetch all four dasha systems in parallel
  // staleTime keeps successful data cached; gcTime ensures failed queries retry on remount
  const queries = useQueries({
    queries: [
      {
        queryKey: ['dashas', 'vimshottari', birthData],
        queryFn: () => dashasAPI.calculate(birthData, 'vimshottari'),
        staleTime: Infinity,
        retry: 2,
      },
      {
        queryKey: ['dashas', 'yogini', birthData],
        queryFn: () => dashasAPI.calculate(birthData, 'yogini'),
        staleTime: Infinity,
        retry: 2,
      },
      {
        queryKey: ['dashas', 'chara', birthData],
        queryFn: () => dashasAPI.calculate(birthData, 'chara'),
        staleTime: Infinity,
        retry: 2,
      },
      {
        queryKey: ['dashas', 'kaal_chakra', birthData],
        queryFn: () => dashasAPI.calculate(birthData, 'kaal_chakra'),
        staleTime: Infinity,
        retry: 2,
      },
    ],
  });

  // Auto-retry failed queries when they settle with errors (e.g. backend was temporarily unavailable)
  const hasSettledErrors = queries.some(q => q.error && !q.isFetching);
  useEffect(() => {
    if (hasSettledErrors) {
      const timer = setTimeout(() => {
        queries.forEach((q) => {
          if (q.error && !q.isFetching) {
            q.refetch();
          }
        });
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [hasSettledErrors]);

  const [vimshottariQuery, yoginiQuery, charaQuery, kaalChakraQuery] = queries;

  const isLoading = queries.some(q => q.isLoading);
  const allErrors = queries.every(q => q.error);
  const failedSystems = ['Vimshottari', 'Yogini', 'Chara', 'Kaal Chakra']
    .filter((_, i) => queries[i].error);

  // Combine all dasha data
  const combinedData = {
    vimshottari: vimshottariQuery.data || [],
    yogini: yoginiQuery.data || [],
    chara: charaQuery.data || [],
    kaal_chakra: kaalChakraQuery.data || null,
  };

  return (
    <Container maxWidth="xl" sx={{ py: 3 }}>
      {isLoading && (
        <Box sx={{ textAlign: 'center', py: 6 }}>
          <CircularProgress size={48} />
        </Box>
      )}

      {allErrors && (
        <Alert severity="error" sx={{ mb: 3 }}>
          Error loading dashas. Please try again.
        </Alert>
      )}

      {!allErrors && failedSystems.length > 0 && (
        <Alert severity="warning" sx={{ mb: 3 }}>
          Could not load: {failedSystems.join(', ')}. Other systems are available.
        </Alert>
      )}

      {!isLoading && !allErrors && (
        <DashasDisplayEnhanced data={combinedData} />
      )}
    </Container>
  );
}
