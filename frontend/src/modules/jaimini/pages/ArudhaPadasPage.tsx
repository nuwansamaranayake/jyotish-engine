import { useState } from 'react';
import {
  Container,
  Paper,
  CircularProgress,
  Alert,
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  CardHeader,
  Chip,
  Tabs,
  Tab
} from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { Navigate } from 'react-router-dom';
import InfoIcon from '@mui/icons-material/Info';
import AccountTreeIcon from '@mui/icons-material/AccountTree';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { jaiminiAPI } from '../api/jaimini';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';
import { ArudhaWheel } from '../components/ArudhaWheel';
import { ArudhaPadaCard } from '../components/ArudhaPadaCard';
import type { ArudhaPada } from '../types/arudha';

export default function ArudhaPadasPage() {
  const { birthData } = useBirthData();
  const [selectedArudha, setSelectedArudha] = useState<string>('AL');
  const [viewMode, setViewMode] = useState<'chart' | 'list'>('chart');

  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }

  const { data, isLoading, error } = useQuery({
    queryKey: ['arudha-padas', birthData],
    queryFn: () => jaiminiAPI.calculateArudhaPadas(birthData),
    staleTime: 1000 * 60 * 30, // 30 minutes
  });

  if (isLoading) {
    return (
      <Container maxWidth="lg" sx={{ py: 3 }}>
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
          <CircularProgress />
        </Box>
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="lg" sx={{ py: 3 }}>
        <Alert severity="error">
          {error instanceof Error ? error.message : 'Failed to load Arudha Padas'}
        </Alert>
      </Container>
    );
  }

  if (!data?.arudha_system) {
    return (
      <Container maxWidth="lg" sx={{ py: 3 }}>
        <Alert severity="info">No Arudha Pada data available</Alert>
      </Container>
    );
  }

  const arudhaSystem = data.arudha_system;

  // Convert to array for easy iteration
  const arudhas: Array<{ key: string; data: ArudhaPada }> = [
    { key: 'AL', data: arudhaSystem.AL },
    { key: 'A2', data: arudhaSystem.A2 },
    { key: 'A3', data: arudhaSystem.A3 },
    { key: 'A4', data: arudhaSystem.A4 },
    { key: 'A5', data: arudhaSystem.A5 },
    { key: 'A6', data: arudhaSystem.A6 },
    { key: 'A7', data: arudhaSystem.A7 },
    { key: 'A8', data: arudhaSystem.A8 },
    { key: 'A9', data: arudhaSystem.A9 },
    { key: 'A10', data: arudhaSystem.A10 },
    { key: 'A11', data: arudhaSystem.A11 },
    { key: 'A12', data: arudhaSystem.A12 },
  ];

  const selectedArudhaData = arudhas.find(a => a.key === selectedArudha)?.data;

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      <CosmicPageHeader
        title="Arudha Padas"
        subtitle="Jaimini System - Material Manifestation"
        icon={<AccountTreeIcon />}
        userName={birthData.name}
      />

      {/* Introduction */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="body1" color="text.secondary" paragraph>
          Arudha Padas show the <strong>perceived reality</strong> or <strong>material manifestation</strong> of each house area.
          While the houses show actual reality, Arudhas reveal how things appear to the world.
        </Typography>
        <Typography variant="body2" color="text.secondary">
          <strong>Key Concept:</strong> House = Inner Reality | Arudha = External Perception & Manifestation
        </Typography>
      </Paper>

      {/* Key Insights */}
      {arudhaSystem.key_insights && arudhaSystem.key_insights.length > 0 && (
        <Card sx={{ mb: 3, borderLeft: '4px solid', borderColor: 'info.main' }}>
          <CardHeader 
            title="Key Insights"
            avatar={<InfoIcon color="info" />}
            sx={{ bgcolor: 'info.lighter' }}
          />
          <CardContent>
            {arudhaSystem.key_insights.map((insight, idx) => (
              <Typography key={idx} variant="body2" paragraph sx={{ mb: 1 }}>
                • {insight}
              </Typography>
            ))}
          </CardContent>
        </Card>
      )}

      {/* View Mode Tabs */}
      <Tabs 
        value={viewMode} 
        onChange={(_, newValue) => setViewMode(newValue)}
        sx={{ mb: 2 }}
      >
        <Tab label="Chart View" value="chart" />
        <Tab label="List View" value="list" />
      </Tabs>

      {viewMode === 'chart' ? (
        /* Chart View */
        <Grid container spacing={3}>
          {/* Left: Visual Chart */}
          <Grid item xs={12} md={7}>
            <Card>
              <CardHeader 
                title="Arudha Pada Chart" 
                subheader="North Indian style - Click on Arudhas to view details"
              />
              <CardContent>
                <ArudhaWheel
                  arudhas={arudhas}
                  selectedArudha={selectedArudha}
                  onSelectArudha={setSelectedArudha}
                />
              </CardContent>
            </Card>
          </Grid>

          {/* Right: Selected Arudha Details */}
          <Grid item xs={12} md={5}>
            {selectedArudhaData && (
              <ArudhaPadaCard
                arudhaKey={selectedArudha}
                arudhaData={selectedArudhaData}
              />
            )}
          </Grid>
        </Grid>
      ) : (
        /* List View */
        <Grid container spacing={2}>
          {arudhas.map(({ key, data }) => (
            <Grid item xs={12} sm={6} md={4} key={key}>
              <Card
                sx={{
                  cursor: 'pointer',
                  border: selectedArudha === key ? 2 : 1,
                  borderColor: selectedArudha === key ? 'primary.main' : 'divider',
                  '&:hover': {
                    boxShadow: 3
                  }
                }}
                onClick={() => setSelectedArudha(key)}
              >
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    {key}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    {data.name}
                  </Typography>
                  <Box sx={{ my: 1 }}>
                    <Typography variant="caption" display="block">
                      House {data.house_number} → Arudha in House {data.arudha_pada_house}
                    </Typography>
                    <Chip
                      label={data.arudha_pada_sign}
                      size="small"
                      sx={{ mt: 1 }}
                      color={key === 'AL' ? 'primary' : key === 'A10' ? 'secondary' : 'default'}
                    />
                  </Box>
                  {data.planets_in_arudha.length > 0 && (
                    <Typography variant="caption" display="block" sx={{ mt: 1 }}>
                      Planets: {data.planets_in_arudha.join(', ')}
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {/* Important Arudhas Reference */}
      <Paper sx={{ p: 3, mt: 3 }}>
        <Typography variant="h6" gutterBottom>
          Most Important Arudhas
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={4}>
            <Card variant="outlined" sx={{ borderLeft: '4px solid', borderColor: 'primary.main' }}>
              <CardContent>
                <Typography variant="subtitle2" color="primary.main" gutterBottom>
                  AL (Arudha Lagna)
                </Typography>
                <Typography variant="body2">
                  Your public image and how the world perceives you. Most important Arudha.
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card variant="outlined" sx={{ borderLeft: '4px solid', borderColor: 'secondary.main' }}>
              <CardContent>
                <Typography variant="subtitle2" color="secondary.main" gutterBottom>
                  A10 (Career/Status)
                </Typography>
                <Typography variant="body2">
                  Professional reputation and how your career appears to society.
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={4}>
            <Card variant="outlined" sx={{ borderLeft: '4px solid', borderColor: 'success.main' }}>
              <CardContent>
                <Typography variant="subtitle2" color="success.main" gutterBottom>
                  A12 (Upapada)
                </Typography>
                <Typography variant="body2">
                  Spouse's family background and nature. Marriage manifestation.
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Paper>

      {/* Metadata */}
      <Paper sx={{ p: 2, mt: 3, bgcolor: 'grey.50' }}>
        <Typography variant="caption" color="text.secondary">
          Jaimini System - Classical Arudha Pada Calculation | 
          Location: {birthData.location_name} | 
          {arudhaSystem.metadata.system} - {arudhaSystem.metadata.method}
        </Typography>
      </Paper>
    </Container>
  );
}
