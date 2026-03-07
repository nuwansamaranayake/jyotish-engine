import { useState } from 'react';
import { 
  Box, Typography, Card, CardContent, Tabs, Tab, Chip, Grid, 
  Paper, Divider, Stack, Avatar
} from '@mui/material';
import { 
  CalendarMonth, Star, Person, TrendingUp, WbSunny, 
  NightsStay, Psychology, Favorite, Work, AccountBalance
} from '@mui/icons-material';

interface VarshaphalDisplayProps {
  data: any;
  birthData: any;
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

export function VarshaphalDisplay({ data, birthData }: VarshaphalDisplayProps) {
  const [activeTab, setActiveTab] = useState(0);

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getSahamColor = (sahamType: string) => {
    const colors: Record<string, string> = {
      fortune: '#4CAF50',
      prosperity: '#2196F3',
      marriage: '#E91E63',
      children: '#FF9800',
      career: '#9C27B0'
    };
    return colors[sahamType] || '#757575';
  };

  return (
    <Box>
      {/* Overview Card */}
      <Card sx={{ mb: 3, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
        <CardContent>
          <Grid container spacing={3} alignItems="center">
            <Grid item xs={12} md={8}>
              <Typography variant="h5" gutterBottom sx={{ fontWeight: 600 }}>
                Year {data.year} - Solar Return
              </Typography>
              <Typography variant="body1" sx={{ opacity: 0.9, mb: 2 }}>
                Sun returns to natal position at {formatDate(data.solar_return_time.return_datetime)}
              </Typography>
              <Stack direction="row" spacing={2} flexWrap="wrap" useFlexGap>
                <Chip 
                  icon={<Person />} 
                  label={`Varshesh: ${data.varshesh.planet}`}
                  sx={{ bgcolor: 'rgba(255,255,255,0.2)', color: 'white', fontWeight: 600 }}
                />
                <Chip 
                  icon={<Star />} 
                  label={`Muntha: ${data.muntha.sign} (House ${data.muntha.house_in_annual_chart})`}
                  sx={{ bgcolor: 'rgba(255,255,255,0.2)', color: 'white', fontWeight: 600 }}
                />
              </Stack>
            </Grid>
            <Grid item xs={12} md={4} sx={{ textAlign: 'center' }}>
              <Avatar sx={{ width: 80, height: 80, bgcolor: 'rgba(255,255,255,0.2)', margin: 'auto' }}>
                <WbSunny sx={{ fontSize: 40 }} />
              </Avatar>
              <Typography variant="caption" sx={{ display: 'block', mt: 1, opacity: 0.8 }}>
                Solar Return Chart
              </Typography>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Tabs */}
      <Paper elevation={2}>
        <Tabs 
          value={activeTab} 
          onChange={(_, newValue) => setActiveTab(newValue)}
          variant="scrollable"
          scrollButtons="auto"
          sx={{
            borderBottom: 1,
            borderColor: 'divider',
            '& .MuiTab-root': {
              textTransform: 'none',
              fontWeight: 600,
              minHeight: 64
            }
          }}
        >
          <Tab icon={<Psychology />} label="Year Lord & Muntha" />
          <Tab icon={<Star />} label="Sahams" />
          <Tab icon={<CalendarMonth />} label="Mudda Dasha" />
          <Tab icon={<TrendingUp />} label="Tajika Yogas" />
          <Tab icon={<Work />} label="Life Outlooks" />
        </Tabs>

        {/* Tab 0: Year Lord & Muntha */}
        <TabPanel value={activeTab} index={0}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', borderLeft: '4px solid #D4A574' }}>
                <CardContent>
                  <Stack direction="row" spacing={2} alignItems="center" mb={2}>
                    <Avatar sx={{ bgcolor: '#D4A574' }}>
                      <Person />
                    </Avatar>
                    <Typography variant="h6" sx={{ fontWeight: 600 }}>
                      Varshesh (Year Lord)
                    </Typography>
                  </Stack>
                  
                  <Box sx={{ mb: 2, p: 2, bgcolor: '#FFF8E1', borderRadius: 1 }}>
                    <Typography variant="h5" color="primary" gutterBottom>
                      {data.varshesh.planet}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      {data.varshesh.reason}
                    </Typography>
                  </Box>

                  <Divider sx={{ my: 2 }} />
                  
                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Yearly Theme
                  </Typography>
                  <Typography variant="body1" paragraph>
                    {data.varshesh.yearly_theme}
                  </Typography>

                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Interpretation
                  </Typography>
                  <Typography variant="body2">
                    {data.varshesh.interpretation}
                  </Typography>

                  <Box sx={{ mt: 2 }}>
                    <Chip label={`House ${data.varshesh.house_position}`} size="small" sx={{ mr: 1 }} />
                    <Chip label={data.varshesh.sign} size="small" color="primary" variant="outlined" />
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', borderLeft: '4px solid #C87941' }}>
                <CardContent>
                  <Stack direction="row" spacing={2} alignItems="center" mb={2}>
                    <Avatar sx={{ bgcolor: '#C87941' }}>
                      <NightsStay />
                    </Avatar>
                    <Typography variant="h6" sx={{ fontWeight: 600 }}>
                      Muntha (Progressed Ascendant)
                    </Typography>
                  </Stack>

                  <Box sx={{ mb: 2, p: 2, bgcolor: '#FBE9E7', borderRadius: 1 }}>
                    <Typography variant="h5" color="primary" gutterBottom>
                      {data.muntha.sign}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Age {data.muntha.age} • House {data.muntha.house_in_annual_chart} • Lord: {data.muntha.lord}
                    </Typography>
                  </Box>

                  <Divider sx={{ my: 2 }} />

                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Effect
                  </Typography>
                  <Typography variant="body1" paragraph>
                    {data.muntha.effect}
                  </Typography>

                  <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                    Interpretation
                  </Typography>
                  <Typography variant="body2">
                    {data.muntha.interpretation}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Yearly Themes */}
          <Card sx={{ mt: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                🎯 Key Themes for {data.year}
              </Typography>
              <Stack spacing={1}>
                {data.yearly_themes.map((theme: string, index: number) => (
                  <Box key={index} sx={{ p: 2, bgcolor: '#f5f5f5', borderRadius: 1, borderLeft: '3px solid #D4A574' }}>
                    <Typography variant="body1">{theme}</Typography>
                  </Box>
                ))}
              </Stack>
            </CardContent>
          </Card>
        </TabPanel>

        {/* Tab 1: Sahams */}
        <TabPanel value={activeTab} index={1}>
          <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 3 }}>
            📊 Sahams (Arabic Parts) Analysis
          </Typography>
          <Grid container spacing={2}>
            {Object.entries(data.sahams).map(([key, saham]: [string, any]) => (
              <Grid item xs={12} sm={6} md={4} key={key}>
                <Card 
                  sx={{ 
                    height: '100%',
                    borderTop: `4px solid ${getSahamColor(key)}`,
                    transition: 'transform 0.2s',
                    '&:hover': { transform: 'translateY(-4px)' }
                  }}
                >
                  <CardContent>
                    <Typography variant="h6" gutterBottom sx={{ color: getSahamColor(key), fontWeight: 600 }}>
                      {saham.name}
                    </Typography>
                    
                    <Box sx={{ mb: 2 }}>
                      <Stack direction="row" spacing={1} mb={1}>
                        <Chip label={saham.sign} size="small" />
                        <Chip label={`House ${saham.house}`} size="small" variant="outlined" />
                      </Stack>
                      <Typography variant="caption" color="text.secondary">
                        {saham.degree_in_sign.toFixed(2)}° • {saham.nakshatra.name} ({saham.nakshatra.pada})
                      </Typography>
                    </Box>

                    <Typography variant="body2" color="text.secondary" paragraph>
                      {saham.meaning}
                    </Typography>

                    <Divider sx={{ my: 1.5 }} />

                    <Typography variant="caption" display="block" color="text.secondary" gutterBottom>
                      Formula: {saham.formula}
                    </Typography>

                    <Box sx={{ mt: 2 }}>
                      <Chip 
                        label={saham.strength} 
                        size="small" 
                        color={saham.strength === 'Strong' ? 'success' : 'default'}
                        sx={{ mr: 1 }}
                      />
                      {saham.favorable && (
                        <Chip label="Favorable" size="small" color="success" variant="outlined" />
                      )}
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </TabPanel>

        {/* Tab 2: Mudda Dasha */}
        <TabPanel value={activeTab} index={2}>
          <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 3 }}>
            🌙 Mudda Dasha Periods ({data.year})
          </Typography>
          <Stack spacing={2}>
            {data.mudda_dasha.map((period: any, index: number) => (
              <Card key={index} sx={{ borderLeft: '4px solid #2196F3' }}>
                <CardContent>
                  <Grid container spacing={2} alignItems="center">
                    <Grid item xs={12} md={3}>
                      <Avatar sx={{ bgcolor: '#2196F3', width: 56, height: 56, margin: 'auto' }}>
                        <Typography variant="h6">{period.planet.charAt(0)}</Typography>
                      </Avatar>
                      <Typography variant="h6" align="center" sx={{ mt: 1, fontWeight: 600 }}>
                        {period.planet}
                      </Typography>
                      <Typography variant="caption" align="center" display="block" color="text.secondary">
                        {period.duration_days} days
                      </Typography>
                    </Grid>
                    
                    <Grid item xs={12} md={9}>
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="body2" color="text.secondary" gutterBottom>
                          {new Date(period.start_date).toLocaleDateString()} → {new Date(period.end_date).toLocaleDateString()}
                        </Typography>
                        <Stack direction="row" spacing={1} mt={1}>
                          <Chip label={period.planet_sign} size="small" color="primary" />
                          <Chip label={`House ${period.planet_house}`} size="small" variant="outlined" />
                          <Chip label={`${period.planet_degree.toFixed(1)}°`} size="small" />
                        </Stack>
                      </Box>

                      <Typography variant="subtitle2" gutterBottom>Key Themes:</Typography>
                      <Typography variant="body2" color="text.secondary" paragraph>
                        {period.key_themes.join(' • ')}
                      </Typography>

                      <Typography variant="subtitle2" gutterBottom>Life Focus:</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {period.life_focus.join(' • ')}
                      </Typography>

                      <Box sx={{ mt: 2 }}>
                        <Chip label={period.period_strength} size="small" />
                      </Box>
                    </Grid>
                  </Grid>
                </CardContent>
              </Card>
            ))}
          </Stack>
        </TabPanel>

        {/* Tab 3: Tajika Yogas */}
        <TabPanel value={activeTab} index={3}>
          <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 3 }}>
            ⚡ Tajika Yogas Detected
          </Typography>
          
          {data.tajika_yogas.length === 0 ? (
            <Paper sx={{ p: 3, textAlign: 'center' }}>
              <Typography color="text.secondary">No significant Tajika yogas detected</Typography>
            </Paper>
          ) : (
            <Grid container spacing={2}>
              {data.tajika_yogas.map((yoga: any, index: number) => (
                <Grid item xs={12} key={index}>
                  <Card sx={{ 
                    borderLeft: `4px solid ${yoga.benefic ? '#4CAF50' : '#FF5722'}`,
                    bgcolor: yoga.benefic ? '#F1F8E9' : '#FFF3E0'
                  }}>
                    <CardContent>
                      <Stack direction="row" justifyContent="space-between" alignItems="flex-start" mb={2}>
                        <Box>
                          <Typography variant="h6" sx={{ fontWeight: 600 }}>
                            {yoga.name}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            Type: {yoga.type}
                          </Typography>
                        </Box>
                        <Chip 
                          label={yoga.benefic ? 'Benefic' : 'Malefic'} 
                          color={yoga.benefic ? 'success' : 'warning'}
                          size="small"
                        />
                      </Stack>

                      <Typography variant="body2" paragraph>
                        {yoga.effect}
                      </Typography>

                      <Grid container spacing={2}>
                        <Grid item xs={12} sm={6}>
                          <Typography variant="caption" color="text.secondary">Planets Involved</Typography>
                          <Stack direction="row" spacing={1} mt={0.5}>
                            {yoga.planets_involved.map((planet: string, i: number) => (
                              <Chip key={i} label={planet} size="small" variant="outlined" />
                            ))}
                          </Stack>
                        </Grid>
                        
                        <Grid item xs={12} sm={6}>
                          <Typography variant="caption" color="text.secondary">Life Areas Affected</Typography>
                          <Typography variant="body2" mt={0.5}>
                            {yoga.life_areas_affected.join(', ')}
                          </Typography>
                        </Grid>
                      </Grid>

                      <Box sx={{ mt: 2, p: 1.5, bgcolor: 'white', borderRadius: 1 }}>
                        <Typography variant="caption" color="text.secondary" gutterBottom display="block">
                          Timing
                        </Typography>
                        <Typography variant="body2">{yoga.timing}</Typography>
                      </Box>

                      <Box sx={{ mt: 1 }}>
                        <Chip label={yoga.strength} size="small" sx={{ mr: 1 }} />
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          )}
        </TabPanel>

        {/* Tab 4: Life Outlooks */}
        <TabPanel value={activeTab} index={4}>
          <Typography variant="h6" gutterBottom sx={{ fontWeight: 600, mb: 3 }}>
            🔮 Life Area Outlooks for {data.year}
          </Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', borderLeft: '4px solid #9C27B0' }}>
                <CardContent>
                  <Stack direction="row" spacing={2} alignItems="center" mb={2}>
                    <Avatar sx={{ bgcolor: '#9C27B0' }}>
                      <Work />
                    </Avatar>
                    <Typography variant="h6" sx={{ fontWeight: 600 }}>
                      Career & Profession
                    </Typography>
                  </Stack>
                  <Typography variant="body1">
                    {data.career_outlook}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', borderLeft: '4px solid #E91E63' }}>
                <CardContent>
                  <Stack direction="row" spacing={2} alignItems="center" mb={2}>
                    <Avatar sx={{ bgcolor: '#E91E63' }}>
                      <Favorite />
                    </Avatar>
                    <Typography variant="h6" sx={{ fontWeight: 600 }}>
                      Relationships
                    </Typography>
                  </Stack>
                  <Typography variant="body1">
                    {data.relationship_outlook}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', borderLeft: '4px solid #4CAF50' }}>
                <CardContent>
                  <Stack direction="row" spacing={2} alignItems="center" mb={2}>
                    <Avatar sx={{ bgcolor: '#4CAF50' }}>
                      <Psychology />
                    </Avatar>
                    <Typography variant="h6" sx={{ fontWeight: 600 }}>
                      Health & Well-being
                    </Typography>
                  </Stack>
                  <Typography variant="body1">
                    {data.health_outlook}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card sx={{ height: '100%', borderLeft: '4px solid #FF9800' }}>
                <CardContent>
                  <Stack direction="row" spacing={2} alignItems="center" mb={2}>
                    <Avatar sx={{ bgcolor: '#FF9800' }}>
                      <AccountBalance />
                    </Avatar>
                    <Typography variant="h6" sx={{ fontWeight: 600 }}>
                      Financial Prospects
                    </Typography>
                  </Stack>
                  <Typography variant="body1">
                    {data.financial_outlook}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Quarterly Predictions */}
          {data.quarterly_predictions && Object.keys(data.quarterly_predictions).length > 0 && (
            <Card sx={{ mt: 3 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                  📅 Quarterly Predictions
                </Typography>
                <Grid container spacing={2}>
                  {Object.entries(data.quarterly_predictions).map(([quarter, predictions]: [string, any]) => (
                    <Grid item xs={12} sm={6} md={3} key={quarter}>
                      <Paper sx={{ p: 2, bgcolor: '#f5f5f5' }}>
                        <Typography variant="subtitle1" fontWeight={600} gutterBottom>
                          {quarter}
                        </Typography>
                        <Stack spacing={0.5}>
                          {predictions.map((prediction: string, i: number) => (
                            <Typography key={i} variant="body2" color="text.secondary">
                              • {prediction}
                            </Typography>
                          ))}
                        </Stack>
                      </Paper>
                    </Grid>
                  ))}
                </Grid>
              </CardContent>
            </Card>
          )}
        </TabPanel>
      </Paper>
    </Box>
  );
}
