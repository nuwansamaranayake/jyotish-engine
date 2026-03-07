import { Container, Paper, CircularProgress, Alert } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import Explore from '@mui/icons-material/Explore';
import { nandiNadiAPI } from '../api/nandi-nadi';
import { NandiNadiDisplay } from '../components/NandiNadiDisplay';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';

export default function NandiNadiPage() {
  const { birthData } = useBirthData();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['nandi-nadi', birthData],
    queryFn: () => nandiNadiAPI.calculate(birthData),
    staleTime: Infinity,
  });
  
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <CosmicPageHeader 
        title="Nandi Nadi" 
        subtitle="Cardinal Cross & Planetary Progressions"
        icon={<Explore />}
      />
      
      {isLoading && (
        <Paper elevation={2} sx={{ p: 3, textAlign: 'center', mt: 3 }}>
          <CircularProgress />
        </Paper>
      )}
      
      {error && (
        <Alert severity="error" sx={{ mt: 3 }}>
          Error loading Nandi Nadi analysis: {error instanceof Error ? error.message : 'Unknown error'}
        </Alert>
      )}
      
      {data && <NandiNadiDisplay data={data} />}
    </Container>
  );
}
