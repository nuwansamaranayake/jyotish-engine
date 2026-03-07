import { Container, Paper, CircularProgress, Alert, Box } from '@mui/material';
import { CalendarMonth } from '@mui/icons-material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { varshaphalAPI } from '../api/varshaphal';
import { VarshaphalDisplay } from '../components/VarshaphalDisplay';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';

export default function VarshaphalPage() {
  const { birthData } = useBirthData();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['varshaphal', birthData],
    queryFn: () => varshaphalAPI.calculate(birthData),
    staleTime: Infinity,
  });
  
  return (
    <Box>
      <CosmicPageHeader 
        title="Varshaphal (Annual Chart)"
        subtitle={`Solar Return Analysis for ${birthData.name} • Year ${new Date().getFullYear()}`}
        icon={<CalendarMonth />}
      />
      
      <Container maxWidth="lg" sx={{ py: 4 }}>
        {isLoading && (
          <Paper elevation={2} sx={{ p: 3, textAlign: 'center' }}>
            <CircularProgress sx={{ color: '#D4A574' }} />
            <Box sx={{ mt: 2, color: '#D4A574', fontWeight: 500 }}>Calculating Varshaphal...</Box>
          </Paper>
        )}
        
        {error && (
          <Alert severity="error">
            Error loading Varshaphal: {error instanceof Error ? error.message : 'Unknown error'}
          </Alert>
        )}
        
        {data && <VarshaphalDisplay data={data} birthData={birthData} />}
      </Container>
    </Box>
  );
}
