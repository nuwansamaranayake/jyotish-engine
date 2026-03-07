import { useState } from 'react';
import { 
  Box, Typography, Grid, Card, CardContent, Tabs, Tab, 
  Chip, Alert, Table, TableBody, TableCell, TableRow 
} from '@mui/material';
import Navigation from '@mui/icons-material/Navigation';
import Timeline from '@mui/icons-material/Timeline';
import TrendingUp from '@mui/icons-material/TrendingUp';
import TrendingDown from '@mui/icons-material/TrendingDown';

interface NandiNadiDisplayProps {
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

const DIRECTION_COLORS: Record<string, string> = {
  'East': '#f44336',    // Fire - Red
  'South': '#8bc34a',   // Earth - Green
  'West': '#2196f3',    // Air - Blue
  'North': '#9c27b0'    // Water - Purple
};

const ELEMENT_ICONS: Record<string, string> = {
  'Fire': '🔥',
  'Earth': '🌍',
  'Air': '💨',
  'Water': '💧'
};

export function NandiNadiDisplay({ data }: NandiNadiDisplayProps) {
  const [tabValue, setTabValue] = useState(0);
  const { cardinal_cross, progressions, current_age } = data;

  if (!cardinal_cross && !progressions) {
    return (
      <Alert severity="info" sx={{ mt: 3 }}>
        No Nandi Nadi data available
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
        <Tab label="Cardinal Cross" icon={<Navigation />} iconPosition="start" />
        <Tab label="Planetary Progressions" icon={<Timeline />} iconPosition="start" />
      </Tabs>

      {/* Cardinal Cross Tab */}
      <TabPanel value={tabValue} index={0}>
        {cardinal_cross && (
          <Grid container spacing={3}>
            {/* Direction Groups */}
            <Grid item xs={12}>
              <Typography variant="h6" gutterBottom>
                Directional Grouping
              </Typography>
              <Grid container spacing={2}>
                {Object.entries(cardinal_cross.direction_groups).map(([direction, planets]: [string, any]) => (
                  <Grid item xs={12} sm={6} md={3} key={direction}>
                    <Card sx={{ 
                      borderTop: `4px solid ${DIRECTION_COLORS[direction]}`,
                      height: '100%'
                    }}>
                      <CardContent>
                        <Typography 
                          variant="h6" 
                          gutterBottom 
                          sx={{ color: DIRECTION_COLORS[direction] }}
                        >
                          {direction}
                        </Typography>
                        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                          {planets.map((planet: string) => (
                            <Chip 
                              key={planet}
                              label={planet} 
                              size="small"
                              sx={{ 
                                backgroundColor: `${DIRECTION_COLORS[direction]}20`,
                                borderLeft: `3px solid ${DIRECTION_COLORS[direction]}`
                              }}
                            />
                          ))}
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Grid>

            {/* Trinal Conjunctions */}
            {cardinal_cross.trinal_conjunctions && cardinal_cross.trinal_conjunctions.length > 0 && (
              <Grid item xs={12}>
                <Typography variant="h6" gutterBottom>
                  Trinal Conjunctions
                </Typography>
                <Grid container spacing={2}>
                  {cardinal_cross.trinal_conjunctions.map((conjunction: any, idx: number) => (
                    <Grid item xs={12} key={idx}>
                      <Card sx={{ 
                        borderLeft: `4px solid ${DIRECTION_COLORS[conjunction.direction]}`,
                        backgroundColor: `${DIRECTION_COLORS[conjunction.direction]}10`
                      }}>
                        <CardContent>
                          <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                            <Typography variant="h6" sx={{ mr: 2 }}>
                              {conjunction.direction} - {ELEMENT_ICONS[conjunction.element]} {conjunction.element}
                            </Typography>
                            <Chip 
                              label={`${conjunction.planets.length} planets`}
                              size="small"
                              sx={{ backgroundColor: DIRECTION_COLORS[conjunction.direction], color: 'white' }}
                            />
                          </Box>
                          
                          <Typography variant="body2" color="text.secondary" paragraph>
                            {conjunction.interpretation}
                          </Typography>

                          {/* Conjunction Order */}
                          <Grid container spacing={1}>
                            {conjunction.conjunction_order.map((planetData: any, pidx: number) => (
                              <Grid item xs={12} sm={6} md={4} key={pidx}>
                                <Card variant="outlined">
                                  <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
                                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                                      <Chip 
                                        label={planetData.position_in_conjunction}
                                        size="small"
                                        sx={{ 
                                          width: 28, 
                                          height: 28, 
                                          borderRadius: '50%',
                                          mr: 1,
                                          backgroundColor: DIRECTION_COLORS[conjunction.direction]
                                        }}
                                      />
                                      <Typography variant="subtitle2" fontWeight="bold">
                                        {planetData.planet}
                                      </Typography>
                                    </Box>
                                    <Typography variant="caption" color="text.secondary" display="block">
                                      {planetData.degree.toFixed(2)}°
                                    </Typography>
                                    
                                    {planetData.approaches.length > 0 && (
                                      <Box sx={{ mt: 1, display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                        <TrendingUp fontSize="small" sx={{ color: '#ff9800' }} />
                                        <Typography variant="caption">
                                          → {planetData.approaches.join(', ')}
                                        </Typography>
                                      </Box>
                                    )}
                                    
                                    {planetData.absorbed_from.length > 0 && (
                                      <Box sx={{ mt: 0.5, display: 'flex', alignItems: 'center', gap: 0.5 }}>
                                        <TrendingDown fontSize="small" sx={{ color: '#4caf50' }} />
                                        <Typography variant="caption">
                                          ← {planetData.absorbed_from.join(', ')}
                                        </Typography>
                                      </Box>
                                    )}
                                  </CardContent>
                                </Card>
                              </Grid>
                            ))}
                          </Grid>
                        </CardContent>
                      </Card>
                    </Grid>
                  ))}
                </Grid>
              </Grid>
            )}

            {/* Opposite Aspects */}
            {cardinal_cross.opposite_aspects && cardinal_cross.opposite_aspects.length > 0 && (
              <Grid item xs={12}>
                <Card sx={{ borderLeft: '4px solid #ff5722' }}>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      Opposite Aspects (180°)
                    </Typography>
                    <Grid container spacing={2}>
                      {cardinal_cross.opposite_aspects.map((aspect: any, idx: number) => (
                        <Grid item xs={12} sm={6} key={idx}>
                          <Alert severity="warning" sx={{ display: 'flex', alignItems: 'center' }}>
                            <Typography variant="body2">
                              <strong>{aspect.planet1}</strong> opposite <strong>{aspect.planet2}</strong>
                            </Typography>
                          </Alert>
                        </Grid>
                      ))}
                    </Grid>
                  </CardContent>
                </Card>
              </Grid>
            )}
          </Grid>
        )}
      </TabPanel>

      {/* Progressions Tab */}
      <TabPanel value={tabValue} index={1}>
        {progressions && (
          <Grid container spacing={3}>
            {current_age !== undefined && (
              <Grid item xs={12}>
                <Alert severity="info">
                  Current Age: <strong>{current_age} years</strong>
                </Alert>
              </Grid>
            )}

            {Object.entries(progressions).map(([planet, prog]: [string, any]) => (
              <Grid item xs={12} md={6} key={planet}>
                <Card sx={{ 
                  borderTop: `4px solid ${planet === 'Jupiter' ? '#ffb300' : planet === 'Saturn' ? '#1565c0' : planet === 'Rahu' ? '#d32f2f' : '#9c27b0'}`,
                  height: '100%'
                }}>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      {planet}
                    </Typography>
                    
                    <Table size="small">
                      <TableBody>
                        <TableRow>
                          <TableCell>Natal Position</TableCell>
                          <TableCell>
                            House {prog.natal_house} ({prog.natal_sign})
                          </TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell>Progressed To</TableCell>
                          <TableCell>
                            <Chip 
                              label={`House ${prog.progressed_house} (${prog.progressed_sign})`}
                              size="small"
                              color="primary"
                            />
                          </TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell>Current Cycle</TableCell>
                          <TableCell>
                            <strong>{prog.current_cycle}</strong>
                          </TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell>Years in Cycle</TableCell>
                          <TableCell>
                            {prog.years_into_cycle.toFixed(1)} years
                          </TableCell>
                        </TableRow>
                        <TableRow>
                          <TableCell>Direction</TableCell>
                          <TableCell>
                            <Chip 
                              label={prog.direction}
                              size="small"
                              icon={prog.direction === 'Forward' ? <TrendingUp /> : <TrendingDown />}
                              color={prog.direction === 'Forward' ? 'success' : 'warning'}
                            />
                          </TableCell>
                        </TableRow>
                      </TableBody>
                    </Table>

                    <Alert severity="info" sx={{ mt: 2 }}>
                      {prog.interpretation}
                    </Alert>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        )}
      </TabPanel>
    </Box>
  );
}
