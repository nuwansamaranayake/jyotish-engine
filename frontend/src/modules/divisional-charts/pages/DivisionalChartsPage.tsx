import { Container, Paper, CircularProgress, Alert, FormControl, InputLabel, Select, MenuItem, Box, Typography } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate } from 'react-router-dom';
import { divisionalChartsAPI } from '../api/divisional-charts';
import { D1ChartDisplay } from '../../d1-chart/components/D1ChartDisplay';
import { useState } from 'react';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';
import { GridOn } from '@mui/icons-material';

const divisions = [
  { value: 1, label: 'D1 - Rashi (Main Birth Chart)' },
  { value: 3, label: 'D3 - Drekkana (Siblings)' },
  { value: 6, label: 'D6 - Shashtamsa (Health)' },
  { value: 7, label: 'D7 - Saptamsa (Children)' },
  { value: 9, label: 'D9 - Navamsa (Marriage)' },
  { value: 10, label: 'D10 - Dasamsa (Career)' },
  { value: 12, label: 'D12 - Dwadasamsa (Parents)' },
  { value: 16, label: 'D16 - Shodasamsa (Vehicles)' },
  { value: 20, label: 'D20 - Vimsamsa (Spiritual)' },
  { value: 24, label: 'D24 - Chaturvimsamsa (Education)' },
  { value: 27, label: 'D27 - Nakshatramsa (Strengths)' },
  { value: 30, label: 'D30 - Trimsamsa (Suffering/Misfortune)' },
  { value: 60, label: 'D60 - Shashtiamsa (Past Life)' },
];

export default function DivisionalChartsPage() {
  const { birthData } = useBirthData();
  const [division, setDivision] = useState(9);
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const { data, isLoading, error } = useQuery({
    queryKey: ['divisional-charts', birthData, division],
    queryFn: () => divisionalChartsAPI.calculate(birthData, division),
    staleTime: Infinity,
  });
  
  const selectedChart = divisions.find(d => d.value === division);

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      <CosmicPageHeader
        title="Divisional Charts (Vargas)"
        subtitle={`${selectedChart?.label || 'Select Division'} - Specialized Life Area Analysis`}
        icon={<GridOn />}
        userName={birthData.name}
      />
      
      <Box sx={{ mb: 3 }}>
        <FormControl sx={{ minWidth: 200 }}>
          <InputLabel>Division</InputLabel>
          <Select
            value={division}
            label="Division"
            onChange={(e) => setDivision(e.target.value as number)}
          >
            {divisions.map(d => (
              <MenuItem key={d.value} value={d.value}>{d.label}</MenuItem>
            ))}
          </Select>
        </FormControl>
      </Box>
      
      {isLoading && (
        <Paper sx={{ p: 3, textAlign: 'center' }}>
          <CircularProgress />
          <Typography sx={{ mt: 2 }}>Loading chart...</Typography>
        </Paper>
      )}
      
      {error && (
        <Alert severity="error">
          Error loading chart: {(error as Error).message}
        </Alert>
      )}
      
      {data && (
        <Paper elevation={2} sx={{ p: 3 }}>
          <D1ChartDisplay data={data} />
        </Paper>
      )}
    </Container>
  );
}
