import { Container, Typography, CircularProgress, Paper, Alert } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { Navigate } from 'react-router-dom';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { karakamshaAPI } from '../api/karakamsha';
import KarakamshaDisplay from '@/components/KarakamshaDisplay';

export default function KarakamshaPage() {
  const { birthData } = useBirthData();

  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }

  const { data, isLoading, error } = useQuery({
    queryKey: ['karakamsha', birthData],
    queryFn: () => karakamshaAPI.calculate(birthData),
    staleTime: Infinity,
  });

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" gutterBottom>
        Karakamsha Analysis
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Soul's Purpose through Atmakaraka in Navamsha
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        For: {birthData.name} • {new Date(birthData.birth_datetime).toLocaleDateString()}
      </Typography>

      {isLoading && (
        <Paper sx={{ p: 3, textAlign: 'center' }}>
          <CircularProgress />
          <Typography sx={{ mt: 2 }}>Calculating Karakamsha...</Typography>
        </Paper>
      )}

      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          Error loading Karakamsha analysis: {(error as Error).message}
        </Alert>
      )}

      {data && <KarakamshaDisplay karakamshaData={data} />}
    </Container>
  );
}
