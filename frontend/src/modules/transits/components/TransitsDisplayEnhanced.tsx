import React from 'react';
import {
  Box,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tabs,
  Tab,
  Stack,
  Chip,
  Card,
  CardContent,
  Grid,
  Divider,
  useTheme,
  alpha,
  Paper,
} from '@mui/material';
import {
  TrendingUp,
  Home,
  Star,
  Brightness7,
  Circle,
  CalendarToday,
} from '@mui/icons-material';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';

interface TransitsDisplayEnhancedProps {
  data: any;
}

const PLANET_COLORS: { [key: string]: string } = {
  Sun: '#FF6B35',
  Moon: '#4A90E2',
  Mars: '#DC143C',
  Mercury: '#2ECC71',
  Jupiter: '#F39C12',
  Venus: '#E91E63',
  Saturn: '#34495E',
  Rahu: '#8B4513',
  Ketu: '#95A5A6',
};

const RASHI_NAMES = [
  'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
  'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
];

export function TransitsDisplayEnhanced({ data }: TransitsDisplayEnhancedProps) {
  const [selectedTab, setSelectedTab] = React.useState(0);
  const theme = useTheme();

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setSelectedTab(newValue);
  };

  const planetaryPositions = data.planetary_positions || [];
  const aspects = data.aspects_to_natal || [];
  
  // Convert UTC time to local timezone
  const getLocalDateTime = React.useMemo(() => {
    const apiDate = data.analysis_date || new Date().toISOString().split('T')[0];
    const apiTime = data.analysis_time || new Date().toTimeString().split(' ')[0].slice(0, 5);
    
    // Create UTC datetime from API response
    const utcDateTime = new Date(`${apiDate}T${apiTime}:00Z`);
    
    // Get local date and time
    const localDate = utcDateTime.toLocaleDateString('en-CA'); // YYYY-MM-DD format
    const localTime = utcDateTime.toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit',
      hour12: false 
    });
    const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    
    return { localDate, localTime, timezone };
  }, [data.analysis_date, data.analysis_time]);
  
  const { localDate, localTime, timezone } = getLocalDateTime;

  // Transform house_transits from planet-centric to house-centric format
  const houseTransits = React.useMemo(() => {
    const rawTransits = data.house_transits || [];
    
    // House meanings
    const houseMeanings: { [key: number]: string } = {
      1: 'Self, personality, physical body',
      2: 'Finances, possessions, values',
      3: 'Communication, siblings, courage',
      4: 'Home, mother, emotional foundation',
      5: 'Creativity, children, romance',
      6: 'Health, service, daily routines',
      7: 'Partnerships, marriage, relationships',
      8: 'Transformation, occult, longevity',
      9: 'Higher learning, spirituality, dharma',
      10: 'Career, reputation, public status',
      11: 'Gains, friendships, aspirations',
      12: 'Spirituality, losses, foreign lands'
    };

    // Group planets by house
    const houseMap: { [key: number]: string[] } = {};
    rawTransits.forEach((transit: any) => {
      const houseNum = transit.house;
      if (!houseMap[houseNum]) {
        houseMap[houseNum] = [];
      }
      houseMap[houseNum].push(transit.planet);
    });

    // Create house-centric array
    return Array.from({ length: 12 }, (_, i) => {
      const houseNum = i + 1;
      return {
        house_number: houseNum,
        significance: houseMeanings[houseNum],
        planets: houseMap[houseNum] || []
      };
    });
  }, [data.house_transits]);

  const getSignName = (longitude: number) => {
    const signIndex = Math.floor(longitude / 30);
    return RASHI_NAMES[signIndex];
  };

  const getDegreeInSign = (longitude: number) => {
    return (longitude % 30).toFixed(2);
  };

  return (
    <Box sx={{ width: '100%' }}>
      <CosmicPageHeader
        title="Current Transits"
        subtitle="Planetary Movements and Their Effects on Your Natal Chart"
        icon={<TrendingUp />}
      />

      {/* Analysis Time & Location Card */}
      <Card
        elevation={3}
        sx={{
          mb: 3,
          background: `linear-gradient(135deg, ${alpha(theme.palette.info.main, 0.1)} 0%, ${alpha(theme.palette.info.light, 0.05)} 100%)`,
          border: 2,
          borderColor: theme.palette.info.main,
        }}
      >
        <CardContent>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Stack direction="row" spacing={2} alignItems="center">
                <CalendarToday sx={{ color: theme.palette.info.main }} />
                <Box>
                  <Typography variant="overline" color="text.secondary" fontWeight="bold">
                    Analysis Time (Local)
                  </Typography>
                  <Typography variant="h6" fontWeight="bold">
                    {localDate} at {localTime}
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    {timezone}
                  </Typography>
                </Box>
              </Stack>
            </Grid>
            
            {data.transit_location && (
              <Grid item xs={12} md={6}>
                <Stack direction="row" spacing={2} alignItems="center">
                  <Home sx={{ color: theme.palette.info.main }} />
                  <Box>
                    <Typography variant="overline" color="text.secondary" fontWeight="bold">
                      Transit Location
                    </Typography>
                    <Typography variant="body1" fontWeight="600">
                      {data.transit_location.is_birth_location ? (
                        <Chip label="Birth Location" color="primary" size="small" />
                      ) : (
                        `${data.transit_location.latitude.toFixed(4)}°, ${data.transit_location.longitude.toFixed(4)}°`
                      )}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {data.transit_location.timezone}
                    </Typography>
                  </Box>
                </Stack>
              </Grid>
            )}
          </Grid>
        </CardContent>
      </Card>

      {/* Tabs */}
      <Paper elevation={2} sx={{ mb: 3 }}>
        <Tabs
          value={selectedTab}
          onChange={handleTabChange}
          variant="fullWidth"
          sx={{
            borderBottom: 1,
            borderColor: 'divider',
            '& .MuiTab-root': {
              fontWeight: 600,
              fontSize: '0.95rem',
            },
          }}
        >
          <Tab icon={<Brightness7 />} label="Planetary Positions" iconPosition="start" />
          <Tab icon={<Star />} label="Aspects to Natal" iconPosition="start" />
          <Tab icon={<Home />} label="House Transits" iconPosition="start" />
        </Tabs>

        {/* Tab Content */}
        <Box sx={{ p: 3 }}>
          {/* Planetary Positions Tab */}
          {selectedTab === 0 && (
            <>
              <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 2 }}>
                <Brightness7 sx={{ color: theme.palette.primary.main }} />
                <Typography variant="h6" fontWeight="bold">
                  Current Planetary Positions
                </Typography>
                <Chip label={`${planetaryPositions.length} planets`} size="small" />
              </Stack>

              <Divider sx={{ mb: 2 }} />

              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow sx={{ bgcolor: alpha(theme.palette.primary.main, 0.1) }}>
                      <TableCell sx={{ fontWeight: 'bold' }}>Planet</TableCell>
                      <TableCell sx={{ fontWeight: 'bold' }}>Sign</TableCell>
                      <TableCell sx={{ fontWeight: 'bold' }}>Degree</TableCell>
                      <TableCell sx={{ fontWeight: 'bold' }}>Nakshatra</TableCell>
                      <TableCell sx={{ fontWeight: 'bold' }}>House</TableCell>
                      <TableCell sx={{ fontWeight: 'bold' }}>Status</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {planetaryPositions.map((planet: any, idx: number) => {
                      const planetColor = PLANET_COLORS[planet.planet] || '#666';
                      return (
                        <TableRow
                          key={idx}
                          sx={{
                            bgcolor: alpha(planetColor, 0.05),
                            '&:hover': { bgcolor: alpha(planetColor, 0.1) },
                          }}
                        >
                          <TableCell>
                            <Stack direction="row" spacing={1} alignItems="center">
                              <Circle sx={{ fontSize: 12, color: planetColor }} />
                              <Typography fontWeight="bold" sx={{ color: planetColor }}>
                                {planet.planet}
                              </Typography>
                            </Stack>
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={planet.sign || getSignName(planet.longitude)}
                              size="small"
                              sx={{
                                bgcolor: alpha(planetColor, 0.2),
                                color: planetColor,
                                fontWeight: 600,
                              }}
                            />
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {planet.degree || getDegreeInSign(planet.longitude)}°
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2" color="text.secondary">
                              {planet.nakshatra || '-'}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={`House ${planet.house || planet.transiting_house || '-'}`}
                              size="small"
                              variant="outlined"
                            />
                          </TableCell>
                          <TableCell>
                            {planet.is_retrograde && (
                              <Chip
                                label="Retrograde"
                                size="small"
                                color="warning"
                                sx={{ mr: 0.5 }}
                              />
                            )}
                            {planet.is_combust && (
                              <Chip
                                label="Combust"
                                size="small"
                                color="error"
                              />
                            )}
                          </TableCell>
                        </TableRow>
                      );
                    })}
                  </TableBody>
                </Table>
              </TableContainer>
            </>
          )}

          {/* Aspects Tab */}
          {selectedTab === 1 && (
            <>
              <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 2 }}>
                <Star sx={{ color: theme.palette.primary.main }} />
                <Typography variant="h6" fontWeight="bold">
                  Aspects to Natal Chart
                </Typography>
                <Chip label={`${aspects.length} aspects`} size="small" />
              </Stack>

              <Divider sx={{ mb: 2 }} />

              {aspects.length === 0 ? (
                <Paper sx={{ p: 3, textAlign: 'center', bgcolor: alpha(theme.palette.info.main, 0.1) }}>
                  <Typography color="text.secondary">
                    No major aspects to natal chart at this time
                  </Typography>
                </Paper>
              ) : (
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow sx={{ bgcolor: alpha(theme.palette.primary.main, 0.1) }}>
                        <TableCell sx={{ fontWeight: 'bold' }}>Transit Planet</TableCell>
                        <TableCell sx={{ fontWeight: 'bold' }}>Aspect</TableCell>
                        <TableCell sx={{ fontWeight: 'bold' }}>Natal Planet</TableCell>
                        <TableCell sx={{ fontWeight: 'bold' }}>Orb</TableCell>
                        <TableCell sx={{ fontWeight: 'bold' }}>Strength</TableCell>
                        <TableCell sx={{ fontWeight: 'bold' }}>Nature</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {aspects.map((aspect: any, idx: number) => (
                        <TableRow key={idx} sx={{ '&:hover': { bgcolor: alpha(theme.palette.primary.main, 0.05) } }}>
                          <TableCell>
                            <Typography fontWeight="medium">{aspect.transiting_planet}</Typography>
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={aspect.aspect_type}
                              size="small"
                              color={aspect.aspect_type === 'conjunction' ? 'primary' : 'default'}
                            />
                          </TableCell>
                          <TableCell>
                            <Typography fontWeight="medium">{aspect.natal_planet}</Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2" color="text.secondary">
                              {aspect.orb?.toFixed(2)}°
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={aspect.strength || 'Medium'}
                              size="small"
                              color={aspect.strength === 'strong' ? 'success' : 'default'}
                            />
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={aspect.effect || 'Neutral'}
                              size="small"
                              color={
                                aspect.effect === 'positive' ? 'success' :
                                aspect.effect === 'challenging' ? 'error' : 'default'
                              }
                            />
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}
            </>
          )}

          {/* House Transits Tab */}
          {selectedTab === 2 && (
            <>
              <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 2 }}>
                <Home sx={{ color: theme.palette.primary.main }} />
                <Typography variant="h6" fontWeight="bold">
                  Transits by House
                </Typography>
              </Stack>

              <Divider sx={{ mb: 2 }} />

              <Grid container spacing={2}>
                {houseTransits.map((house: any, idx: number) => (
                  <Grid item xs={12} sm={6} md={4} key={idx}>
                    <Card
                      elevation={2}
                      sx={{
                        height: '100%',
                        border: 2,
                        borderColor: house.planets?.length > 0 ? theme.palette.primary.main : theme.palette.grey[300],
                        transition: 'all 0.3s',
                        '&:hover': {
                          transform: 'translateY(-4px)',
                          boxShadow: 4,
                        },
                      }}
                    >
                      <CardContent>
                        <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
                          <Home sx={{ color: theme.palette.primary.main }} />
                          <Typography variant="h6" fontWeight="bold">
                            House {house.house_number}
                          </Typography>
                        </Stack>
                        <Typography variant="caption" color="text.secondary" gutterBottom>
                          {house.significance || 'Life Area'}
                        </Typography>
                        <Divider sx={{ my: 1 }} />
                        {house.planets && house.planets.length > 0 ? (
                          <Stack spacing={0.5}>
                            {house.planets.map((planet: string, pIdx: number) => {
                              const planetColor = PLANET_COLORS[planet] || '#666';
                              return (
                                <Chip
                                  key={pIdx}
                                  label={planet}
                                  size="small"
                                  sx={{
                                    bgcolor: alpha(planetColor, 0.2),
                                    color: planetColor,
                                    fontWeight: 600,
                                  }}
                                />
                              );
                            })}
                          </Stack>
                        ) : (
                          <Typography variant="caption" color="text.secondary">
                            No transiting planets
                          </Typography>
                        )}
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </>
          )}
        </Box>
      </Paper>

      {/* Summary Cards */}
      {(data.overall_energy || data.key_themes || data.recommendations) && (
        <Grid container spacing={2}>
          {data.overall_energy && (
            <Grid item xs={12} md={4}>
              <Card elevation={2}>
                <CardContent>
                  <Typography variant="overline" color="text.secondary" fontWeight="bold">
                    Overall Energy
                  </Typography>
                  <Typography variant="h6" fontWeight="bold" color="primary.main">
                    {data.overall_energy}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          )}

          {data.key_themes && data.key_themes.length > 0 && (
            <Grid item xs={12} md={4}>
              <Card elevation={2}>
                <CardContent>
                  <Typography variant="overline" color="text.secondary" fontWeight="bold" gutterBottom>
                    Key Themes
                  </Typography>
                  <Stack spacing={0.5}>
                    {data.key_themes.slice(0, 3).map((theme: string, idx: number) => (
                      <Chip key={idx} label={theme} size="small" color="primary" variant="outlined" />
                    ))}
                  </Stack>
                </CardContent>
              </Card>
            </Grid>
          )}

          {data.recommendations && data.recommendations.length > 0 && (
            <Grid item xs={12} md={4}>
              <Card elevation={2}>
                <CardContent>
                  <Typography variant="overline" color="text.secondary" fontWeight="bold" gutterBottom>
                    Recommendations
                  </Typography>
                  <Stack spacing={0.5}>
                    {data.recommendations.slice(0, 3).map((rec: string, idx: number) => (
                      <Typography key={idx} variant="body2" color="text.secondary">
                        • {rec}
                      </Typography>
                    ))}
                  </Stack>
                </CardContent>
              </Card>
            </Grid>
          )}
        </Grid>
      )}
    </Box>
  );
}
