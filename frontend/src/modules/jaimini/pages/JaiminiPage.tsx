import { Container, Paper, CircularProgress, Alert, Box, Button } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate, useNavigate } from 'react-router-dom';
import Rings from '@mui/icons-material/Brightness7';
import AccountTreeIcon from '@mui/icons-material/AccountTree';
import { jaiminiAPI } from '../api/jaimini';
import { JaiminiDisplay } from '../components/JaiminiDisplay';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';

export default function JaiminiPage() {
  const { birthData } = useBirthData();
  const navigate = useNavigate();
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['jaimini', birthData],
    queryFn: () => jaiminiAPI.calculate(birthData),
    staleTime: Infinity,
  });
  
  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <CosmicPageHeader 
        title="Jaimini Astrology" 
        subtitle="Marriage indicators: Upapada Lagna & A7 Arudha"
        icon={<Rings />}
      />
      
      {/* Quick Navigation */}
      <Box sx={{ mt: 3, mb: 2 }}>
        <Button
          variant="contained"
          startIcon={<AccountTreeIcon />}
          onClick={() => navigate('/jaimini/arudha-padas')}
          sx={{ mr: 2 }}
        >
          View All Arudha Padas (12 Houses)
        </Button>
      </Box>
      
      {isLoading && (
        <Paper elevation={2} sx={{ p: 3, textAlign: 'center', mt: 3 }}>
          <CircularProgress />
        </Paper>
      )}
      
      {error && (
        <Alert severity="error" sx={{ mt: 3 }}>
          Error loading Jaimini analysis: {error instanceof Error ? error.message : 'Unknown error'}
        </Alert>
      )}
      
      {data && <JaiminiDisplay data={data} />}
    </Container>
  );
}
