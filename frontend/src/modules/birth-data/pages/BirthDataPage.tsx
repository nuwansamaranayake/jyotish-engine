import { Container, Typography } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { BirthDataForm } from '../components/BirthDataForm';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import type { BirthData } from '@/shared/types';

export default function BirthDataPage() {
  const navigate = useNavigate();
  const { setBirthData } = useBirthData();

  const handleSubmit = (data: BirthData) => {
    setBirthData(data);
    navigate('/dashboard');
  };

  return (
    <Container maxWidth="md">
      <Typography variant="h4" gutterBottom>
        Birth Data
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Enter birth details to generate your Vedic astrology chart.
      </Typography>

      <BirthDataForm onSubmit={handleSubmit} />
    </Container>
  );
}
