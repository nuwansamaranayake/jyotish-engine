import { Container, Typography, Paper, Grid, Card, CardContent, Box, Chip, Button, CircularProgress, Alert } from '@mui/material';
import { Download as DownloadIcon, Calculate as CalculateIcon } from '@mui/icons-material';
import { useState } from 'react';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { Navigate, Link } from 'react-router-dom';
import { moduleRegistry } from '@/core/registry/ModuleRegistry';
import { comprehensiveAPI } from '@/services/api';

export default function DashboardPage() {
  const { birthData, setChartCalculated, setComprehensiveChart } = useBirthData();
  const modules = moduleRegistry.getAll();
  const [isCalculating, setIsCalculating] = useState(false);
  const [isDownloading, setIsDownloading] = useState(false);
  const [chartData, setChartData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  
  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }
  
  const handleCalculateChart = async () => {
    setIsCalculating(true);
    setError(null);
    try {
      const data = await comprehensiveAPI.generate(birthData);
      setChartData(data);
      setComprehensiveChart(data); // Store in context for all modules
      setChartCalculated(true);
    } catch (err: any) {
      setError(err.userMessage || 'Failed to calculate chart');
      console.error('Chart calculation error:', err);
    } finally {
      setIsCalculating(false);
    }
  };
  
  const handleDownloadJSON = async () => {
    setIsDownloading(true);
    setError(null);
    try {
      const blob = await comprehensiveAPI.downloadJSON(birthData);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      const filename = `${birthData.name.replace(/\s+/g, '_')}_comprehensive_chart_${new Date().toISOString().slice(0, 10)}.json`;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err: any) {
      setError(err.userMessage || 'Failed to download chart data');
      console.error('Download error:', err);
    } finally {
      setIsDownloading(false);
    }
  };
  
  // Group modules by category
  const grouped = modules.reduce((acc, module) => {
    const category = module.navigation?.category || 'other';
    if (!acc[category]) acc[category] = [];
    acc[category].push(module);
    return acc;
  }, {} as Record<string, typeof modules>);
  
  return (
    <Container maxWidth="xl">
      {/* Profile Card */}
      <Paper elevation={3} sx={{ p: 3, mb: 3, bgcolor: 'primary.main', color: 'white' }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 2 }}>
          <Box>
            <Typography variant="h4">{birthData.name}</Typography>
            <Typography variant="body1">
              {birthData.birth_datetime}
            </Typography>
            <Typography variant="body2">
              {birthData.location_name}
            </Typography>
          </Box>
          
          <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
            <Button
              variant="contained"
              color="secondary"
              startIcon={isCalculating ? <CircularProgress size={20} color="inherit" /> : <CalculateIcon />}
              onClick={handleCalculateChart}
              disabled={isCalculating || isDownloading}
            >
              {isCalculating ? 'Calculating...' : 'Calculate Chart'}
            </Button>
            
            <Button
              variant="outlined"
              sx={{ color: 'white', borderColor: 'white', '&:hover': { borderColor: 'white', bgcolor: 'rgba(255,255,255,0.1)' } }}
              startIcon={isDownloading ? <CircularProgress size={20} color="inherit" /> : <DownloadIcon />}
              onClick={handleDownloadJSON}
              disabled={isCalculating || isDownloading}
            >
              {isDownloading ? 'Downloading...' : 'Download JSON'}
            </Button>
          </Box>
        </Box>
        
        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}
        
        {chartData && (
          <Alert severity="success" sx={{ mt: 2 }}>
            Chart calculated successfully! Navigate to modules below to view detailed analysis.
          </Alert>
        )}
      </Paper>
      
      {/* Modules Grid */}
      {Object.entries(grouped).map(([category, items]) => (
        <Box key={category} sx={{ mb: 4 }}>
          <Typography variant="h5" gutterBottom sx={{ textTransform: 'capitalize', mb: 2 }}>
            {category}
          </Typography>
          <Grid container spacing={2}>
            {items.map(module => (
              <Grid item xs={12} sm={6} md={4} lg={3} key={module.id}>
                <Card
                  component={Link}
                  to={module.navigation?.path || '#'}
                  sx={{ 
                    textDecoration: 'none', 
                    height: '100%',
                    transition: 'transform 0.2s',
                    '&:hover': {
                      transform: 'scale(1.05)',
                      boxShadow: 4,
                    }
                  }}
                >
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      {module.name}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {module.description}
                    </Typography>
                    {module.beta && (
                      <Chip label="Beta" size="small" color="warning" sx={{ mt: 1 }} />
                    )}
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      ))}
    </Container>
  );
}
