import { useState } from 'react';
import { 
  Box, Typography, Grid, Card, CardContent, Tabs, Tab, 
  Chip, LinearProgress, Alert 
} from '@mui/material';
import TrendingUp from '@mui/icons-material/TrendingUp';
import Visibility from '@mui/icons-material/Visibility';
import Star from '@mui/icons-material/Star';

interface JaiminiDisplayProps {
  data: any;
}

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div role="tabpanel" hidden={value !== index} {...other}>
      {value === index && <Box sx={{ py: 3 }}>{children}</Box>}
    </div>
  );
}

function getStrengthColor(score: number): string {
  if (score >= 75) return '#4caf50';
  if (score >= 50) return '#ff9800';
  return '#f44336';
}

export function JaiminiDisplay({ data }: JaiminiDisplayProps) {
  const [tabValue, setTabValue] = useState(0);
  const { upapada_lagna, a7_arudha } = data;

  if (!upapada_lagna && !a7_arudha) {
    return (
      <Alert severity="info" sx={{ mt: 3 }}>
        No Jaimini data available
      </Alert>
    );
  }

  return (
    <Box sx={{ mt: 3 }}>
      <Tabs 
        value={tabValue} 
        onChange={(_, newValue) => setTabValue(newValue)}
        sx={{
          '& .MuiTab-root': {
            color: '#b8860b',
            '&.Mui-selected': { color: '#ffd700' }
          },
          '& .MuiTabs-indicator': { backgroundColor: '#ffd700' }
        }}
      >
        <Tab label="Upapada Lagna (UL)" icon={<TrendingUp />} iconPosition="start" />
        <Tab label="A7 Arudha" icon={<Visibility />} iconPosition="start" />
      </Tabs>

      {/* Upapada Lagna Tab */}
      <TabPanel value={tabValue} index={0}>
        {upapada_lagna && (
          <Grid container spacing={3}>
            {/* Main UL Card */}
            <Grid item xs={12} md={6}>
              <Card sx={{ 
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                color: 'white',
                border: '2px solid #ffd700'
              }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <Star sx={{ mr: 1, color: '#ffd700' }} />
                    <Typography variant="h6">Upapada Lagna</Typography>
                  </Box>
                  
                  <Typography variant="h4" sx={{ mb: 1, fontWeight: 'bold' }}>
                    {upapada_lagna.sign}
                  </Typography>
                  <Typography variant="body2" sx={{ mb: 2, opacity: 0.9 }}>
                    House {upapada_lagna.house} from Lagna
                  </Typography>
                  
                  <Box sx={{ mb: 2 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2">Strength Score</Typography>
                      <Typography variant="body2" fontWeight="bold">
                        {upapada_lagna.strength_score}/100
                      </Typography>
                    </Box>
                    <LinearProgress 
                      variant="determinate" 
                      value={upapada_lagna.strength_score} 
                      sx={{
                        height: 8,
                        borderRadius: 4,
                        backgroundColor: 'rgba(255,255,255,0.3)',
                        '& .MuiLinearProgress-bar': {
                          backgroundColor: getStrengthColor(upapada_lagna.strength_score)
                        }
                      }}
                    />
                  </Box>
                  
                  <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                    <Chip 
                      label={`Lord: ${upapada_lagna.lord}`}
                      size="small"
                      sx={{ backgroundColor: 'rgba(255,255,255,0.2)', color: 'white' }}
                    />
                    <Chip 
                      label={`in ${upapada_lagna.lord_placement.sign}`}
                      size="small"
                      sx={{ backgroundColor: 'rgba(255,255,255,0.2)', color: 'white' }}
                    />
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            {/* Interpretation */}
            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', borderLeft: '4px solid #667eea' }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom color="primary">
                    Interpretation
                  </Typography>
                  <Typography variant="body2" paragraph>
                    {upapada_lagna.interpretation}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            {/* 2nd from UL */}
            <Grid item xs={12} md={6}>
              <Card sx={{ borderLeft: '4px solid #4caf50' }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom sx={{ color: '#4caf50' }}>
                    2nd from UL - Spouse Family & Wealth
                  </Typography>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="body2" color="text.secondary">
                      Sign: <strong>{upapada_lagna.second_from_ul.sign}</strong>
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Lord: <strong>{upapada_lagna.second_from_ul.lord}</strong>
                    </Typography>
                  </Box>
                  {upapada_lagna.second_from_ul.planets.length > 0 && (
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="caption" color="text.secondary">Planets:</Typography>
                      <Box sx={{ display: 'flex', gap: 1, mt: 1, flexWrap: 'wrap' }}>
                        {upapada_lagna.second_from_ul.planets.map((planet: string) => (
                          <Chip key={planet} label={planet} size="small" color="success" />
                        ))}
                      </Box>
                    </Box>
                  )}
                  <Alert severity="success" sx={{ mt: 2 }}>
                    {upapada_lagna.second_from_ul.interpretation}
                  </Alert>
                </CardContent>
              </Card>
            </Grid>

            {/* 8th from UL */}
            <Grid item xs={12} md={6}>
              <Card sx={{ borderLeft: '4px solid #2196f3' }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom sx={{ color: '#2196f3' }}>
                    8th from UL - Marriage Stability
                  </Typography>
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="body2" color="text.secondary">
                      Sign: <strong>{upapada_lagna.eighth_from_ul.sign}</strong>
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Lord: <strong>{upapada_lagna.eighth_from_ul.lord}</strong>
                    </Typography>
                  </Box>
                  {upapada_lagna.eighth_from_ul.planets.length > 0 && (
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="caption" color="text.secondary">Planets:</Typography>
                      <Box sx={{ display: 'flex', gap: 1, mt: 1, flexWrap: 'wrap' }}>
                        {upapada_lagna.eighth_from_ul.planets.map((planet: string) => (
                          <Chip key={planet} label={planet} size="small" color="info" />
                        ))}
                      </Box>
                    </Box>
                  )}
                  <Alert severity="info" sx={{ mt: 2 }}>
                    {upapada_lagna.eighth_from_ul.interpretation}
                  </Alert>
                </CardContent>
              </Card>
            </Grid>

            {/* Aspects */}
            <Grid item xs={12}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Planetary Aspects to UL
                  </Typography>
                  <Grid container spacing={2}>
                    <Grid item xs={12} md={6}>
                      <Typography variant="subtitle2" sx={{ color: '#4caf50', mb: 1 }}>
                        Benefic Aspects
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                        {upapada_lagna.benefic_aspects.length > 0 ? (
                          upapada_lagna.benefic_aspects.map((aspect: string) => (
                            <Chip key={aspect} label={aspect} size="small" sx={{ backgroundColor: '#e8f5e9' }} />
                          ))
                        ) : (
                          <Typography variant="body2" color="text.secondary">None</Typography>
                        )}
                      </Box>
                    </Grid>
                    <Grid item xs={12} md={6}>
                      <Typography variant="subtitle2" sx={{ color: '#f44336', mb: 1 }}>
                        Malefic Aspects
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                        {upapada_lagna.malefic_aspects.length > 0 ? (
                          upapada_lagna.malefic_aspects.map((aspect: string) => (
                            <Chip key={aspect} label={aspect} size="small" sx={{ backgroundColor: '#ffebee' }} />
                          ))
                        ) : (
                          <Typography variant="body2" color="text.secondary">None</Typography>
                        )}
                      </Box>
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        )}
      </TabPanel>

      {/* A7 Arudha Tab */}
      <TabPanel value={tabValue} index={1}>
        {a7_arudha && (
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card sx={{ 
                background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
                color: 'white',
                border: '2px solid #ff6b9d'
              }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                    <Visibility sx={{ mr: 1, color: '#fff' }} />
                    <Typography variant="h6">A7 Arudha</Typography>
                  </Box>
                  
                  <Typography variant="h4" sx={{ mb: 1, fontWeight: 'bold' }}>
                    {a7_arudha.sign}
                  </Typography>
                  <Typography variant="body2" sx={{ mb: 2, opacity: 0.9 }}>
                    House {a7_arudha.house} from Lagna
                  </Typography>
                  
                  <Box sx={{ mb: 2 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="body2">Strength Score</Typography>
                      <Typography variant="body2" fontWeight="bold">
                        {a7_arudha.strength_score}/100
                      </Typography>
                    </Box>
                    <LinearProgress 
                      variant="determinate" 
                      value={a7_arudha.strength_score} 
                      sx={{
                        height: 8,
                        borderRadius: 4,
                        backgroundColor: 'rgba(255,255,255,0.3)',
                        '& .MuiLinearProgress-bar': {
                          backgroundColor: getStrengthColor(a7_arudha.strength_score)
                        }
                      }}
                    />
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', borderLeft: '4px solid #f5576c' }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom sx={{ color: '#f5576c' }}>
                    Public Perception
                  </Typography>
                  <Typography variant="body2" paragraph>
                    {a7_arudha.public_perception}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {a7_arudha.connection_to_7th}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12}>
              <Card sx={{ borderLeft: '4px solid #9c27b0' }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom color="primary">
                    Interpretation
                  </Typography>
                  <Typography variant="body2">
                    {a7_arudha.interpretation}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        )}
      </TabPanel>
    </Box>
  );
}
