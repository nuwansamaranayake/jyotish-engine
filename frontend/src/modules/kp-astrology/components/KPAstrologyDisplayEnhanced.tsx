import React, { useState } from 'react';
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
  Grid,
  Card,
  CardContent,
  Chip,
  Stack,
  useTheme,
  alpha,
  Paper,
} from '@mui/material';
import {
  Stars,
  Home,
  TrendingUp,
  Psychology,
  Favorite,
  Work,
  School,
  Flight,
  LocalHospital,
  SelfImprovement,
} from '@mui/icons-material';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`kp-tabpanel-${index}`}
      aria-labelledby={`kp-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
    </div>
  );
}

interface KPAstrologyDisplayEnhancedProps {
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

const EVENT_ICONS: { [key: string]: any } = {
  marriage: Favorite,
  career: Work,
  education: School,
  wealth: TrendingUp,
  children: Psychology,
  travel: Flight,
  health: LocalHospital,
  spirituality: SelfImprovement,
};

export function KPAstrologyDisplayEnhanced({ data }: KPAstrologyDisplayEnhancedProps) {
  const [tabValue, setTabValue] = useState(0);
  const theme = useTheme();

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const formatDegree = (degree: number) => {
    const deg = Math.floor(degree);
    const min = Math.floor((degree - deg) * 60);
    const sec = Math.floor(((degree - deg) * 60 - min) * 60);
    return `${deg}° ${min}' ${sec}"`;
  };

  const analysis = data.analysis || data;
  const cusps = analysis.house_system?.cusps || {};
  const planets = analysis.planet_positions || {};
  const significators = analysis.significators || {};
  const eventHouses = analysis.event_houses || {};

  return (
    <Box sx={{ width: '100%' }}>
      <CosmicPageHeader
        title="KP Astrology Analysis"
        subtitle="Krishnamurti Paddhati - Sub-Lord System"
        icon={<Stars />}
      />

      {/* Tabs */}
      <Paper elevation={2} sx={{ mb: 3 }}>
        <Tabs
          value={tabValue}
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
          <Tab icon={<Home />} label="House Cusps" iconPosition="start" />
          <Tab icon={<Stars />} label="Planets & Sub-Lords" iconPosition="start" />
          <Tab icon={<TrendingUp />} label="Significators" iconPosition="start" />
          <Tab icon={<Psychology />} label="Event Analysis" iconPosition="start" />
        </Tabs>

        {/* Tab 1: House Cusps */}
        <TabPanel value={tabValue} index={0}>
          <Box sx={{ p: 2 }}>
            <TableContainer>
              <Table size="medium">
                <TableHead>
                  <TableRow sx={{ bgcolor: alpha(theme.palette.primary.main, 0.1) }}>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>House</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Cusp Degree</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Sign</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Sign Lord</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Star (Nakshatra)</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Star Lord</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Sub Lord</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Sub-Sub Lord</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {Object.entries(cusps).map(([house, cusp]: [string, any]) => (
                    <TableRow
                      key={house}
                      sx={{
                        '&:nth-of-type(odd)': { bgcolor: alpha(theme.palette.grey[100], 0.5) },
                        '&:hover': { bgcolor: alpha(theme.palette.primary.main, 0.05) },
                      }}
                    >
                      <TableCell>
                        <Chip
                          label={cusp.house_number}
                          size="small"
                          sx={{
                            bgcolor: theme.palette.primary.main,
                            color: 'white',
                            fontWeight: 'bold',
                            minWidth: 40,
                          }}
                        />
                      </TableCell>
                      <TableCell sx={{ fontFamily: 'monospace', fontSize: '0.9rem' }}>
                        {formatDegree(cusp.cusp_longitude)}
                      </TableCell>
                      <TableCell>
                        <Chip label={cusp.sign_name} size="small" variant="outlined" />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={cusp.sign_lord || 'N/A'}
                          size="small"
                          sx={{
                            bgcolor: alpha(PLANET_COLORS[cusp.sign_lord] || '#666', 0.1),
                            color: PLANET_COLORS[cusp.sign_lord] || '#666',
                            fontWeight: 600,
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" sx={{ fontSize: '0.85rem' }}>
                          {cusp.nakshatra?.name || 'N/A'} ({cusp.nakshatra?.pada || 0})
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={cusp.star_lord}
                          size="small"
                          sx={{
                            bgcolor: alpha(PLANET_COLORS[cusp.star_lord] || '#666', 0.2),
                            color: PLANET_COLORS[cusp.star_lord] || '#666',
                            fontWeight: 600,
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={cusp.sub_lord}
                          size="small"
                          sx={{
                            bgcolor: PLANET_COLORS[cusp.sub_lord] || '#666',
                            color: 'white',
                            fontWeight: 'bold',
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.85rem' }}>
                          {cusp.sub_sub_lord || '-'}
                        </Typography>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>
        </TabPanel>

        {/* Tab 2: Planets & Sub-Lords */}
        <TabPanel value={tabValue} index={1}>
          <Box sx={{ p: 2 }}>
            <TableContainer>
              <Table size="medium">
                <TableHead>
                  <TableRow sx={{ bgcolor: alpha(theme.palette.secondary.main, 0.1) }}>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Planet</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Longitude</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Sign</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>House</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Nakshatra</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Star Lord</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Sub Lord</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>Sub-Sub Lord</TableCell>
                    <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>KP Number</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {Object.entries(planets).map(([planetName, planet]: [string, any]) => (
                    <TableRow
                      key={planetName}
                      sx={{
                        '&:nth-of-type(odd)': { bgcolor: alpha(theme.palette.grey[100], 0.5) },
                        '&:hover': { bgcolor: alpha(theme.palette.secondary.main, 0.05) },
                      }}
                    >
                      <TableCell>
                        <Stack direction="row" spacing={1} alignItems="center">
                          <Box
                            sx={{
                              width: 12,
                              height: 12,
                              borderRadius: '50%',
                              bgcolor: PLANET_COLORS[planetName] || '#666',
                            }}
                          />
                          <Typography fontWeight="bold" sx={{ fontSize: '0.95rem' }}>
                            {planetName}
                          </Typography>
                        </Stack>
                      </TableCell>
                      <TableCell sx={{ fontFamily: 'monospace', fontSize: '0.9rem' }}>
                        {formatDegree(planet.kp_position?.longitude || 0)}
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={planet.kp_position?.sign_name || 'N/A'}
                          size="small"
                          variant="outlined"
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={planet.house}
                          size="small"
                          sx={{
                            bgcolor: alpha(theme.palette.info.main, 0.1),
                            color: theme.palette.info.main,
                            fontWeight: 600,
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" sx={{ fontSize: '0.85rem' }}>
                          {planet.kp_position?.nakshatra?.name || 'N/A'}
                          {planet.kp_position?.nakshatra?.pada
                            ? ` (${planet.kp_position.nakshatra.pada})`
                            : ''}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={planet.kp_position?.star_lord || 'N/A'}
                          size="small"
                          sx={{
                            bgcolor: alpha(
                              PLANET_COLORS[planet.kp_position?.star_lord] || '#666',
                              0.2
                            ),
                            color: PLANET_COLORS[planet.kp_position?.star_lord] || '#666',
                            fontWeight: 600,
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={planet.kp_position?.sub_lord || 'N/A'}
                          size="small"
                          sx={{
                            bgcolor: PLANET_COLORS[planet.kp_position?.sub_lord] || '#666',
                            color: 'white',
                            fontWeight: 'bold',
                          }}
                        />
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.85rem' }}>
                          {planet.kp_position?.sub_sub_lord || '-'}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={planet.kp_position?.kp_number || 'N/A'}
                          size="small"
                          sx={{
                            bgcolor: alpha(theme.palette.success.main, 0.1),
                            color: theme.palette.success.main,
                            fontWeight: 600,
                          }}
                        />
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>
        </TabPanel>

        {/* Tab 3: Significators */}
        <TabPanel value={tabValue} index={2}>
          <Box sx={{ p: 2 }}>
            <Grid container spacing={2}>
              {Object.entries(significators.houses || {}).map(
                ([houseNum, houseData]: [string, any]) => (
                  <Grid item xs={12} md={6} lg={4} key={houseNum}>
                    <Card
                      elevation={2}
                      sx={{
                        height: '100%',
                        border: 2,
                        borderColor: alpha(theme.palette.primary.main, 0.2),
                      }}
                    >
                      <CardContent>
                        <Stack direction="row" spacing={1} alignItems="center" mb={2}>
                          <Home sx={{ color: theme.palette.primary.main }} />
                          <Typography variant="h6" fontWeight="bold">
                            House {houseData.house_number}
                          </Typography>
                        </Stack>

                        <Box mb={2}>
                          <Typography variant="caption" color="text.secondary" fontWeight="bold">
                            Cusp Sub Lord:
                          </Typography>
                          <Box mt={0.5}>
                            <Chip
                              label={houseData.cusp_sub_lord}
                              sx={{
                                bgcolor: PLANET_COLORS[houseData.cusp_sub_lord] || '#666',
                                color: 'white',
                                fontWeight: 'bold',
                              }}
                            />
                          </Box>
                        </Box>

                        <Box mb={2}>
                          <Typography variant="caption" color="text.secondary" fontWeight="bold">
                            Strong Significators:
                          </Typography>
                          <Stack direction="row" spacing={0.5} flexWrap="wrap" mt={0.5}>
                            {(houseData.strong_significators || []).map((planet: string) => (
                              <Chip
                                key={planet}
                                label={planet}
                                size="small"
                                sx={{
                                  bgcolor: alpha(PLANET_COLORS[planet] || '#666', 0.2),
                                  color: PLANET_COLORS[planet] || '#666',
                                  fontWeight: 600,
                                  mb: 0.5,
                                }}
                              />
                            ))}
                          </Stack>
                        </Box>

                        <Box>
                          <Typography variant="caption" color="text.secondary" fontWeight="bold">
                            All Significators:
                          </Typography>
                          <Stack direction="row" spacing={0.5} flexWrap="wrap" mt={0.5}>
                            {(houseData.all_significators || []).map((planet: string) => (
                              <Chip
                                key={planet}
                                label={planet}
                                size="small"
                                variant="outlined"
                                sx={{ mb: 0.5, fontSize: '0.75rem' }}
                              />
                            ))}
                          </Stack>
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                )
              )}
            </Grid>
          </Box>
        </TabPanel>

        {/* Tab 4: Event Analysis */}
        <TabPanel value={tabValue} index={3}>
          <Box sx={{ p: 2 }}>
            <Grid container spacing={3}>
              {Object.entries(eventHouses).map(([eventType, houses]: [string, any]) => {
                const IconComponent = EVENT_ICONS[eventType] || Psychology;
                return (
                  <Grid item xs={12} sm={6} md={4} lg={3} key={eventType}>
                    <Card
                      elevation={3}
                      sx={{
                        height: '100%',
                        background: `linear-gradient(135deg, ${alpha(
                          theme.palette.primary.main,
                          0.05
                        )} 0%, ${alpha(theme.palette.secondary.main, 0.05)} 100%)`,
                        border: 1,
                        borderColor: alpha(theme.palette.primary.main, 0.3),
                      }}
                    >
                      <CardContent>
                        <Stack spacing={2}>
                          <Stack direction="row" spacing={1} alignItems="center">
                            <IconComponent
                              sx={{
                                color: theme.palette.primary.main,
                                fontSize: 28,
                              }}
                            />
                            <Typography
                              variant="h6"
                              fontWeight="bold"
                              sx={{ textTransform: 'capitalize' }}
                            >
                              {eventType}
                            </Typography>
                          </Stack>

                          <Box>
                            <Typography variant="caption" color="text.secondary" fontWeight="bold">
                              Relevant Houses:
                            </Typography>
                            <Stack direction="row" spacing={0.5} mt={1} flexWrap="wrap">
                              {(Array.isArray(houses) ? houses : []).map((house: number) => (
                                <Chip
                                  key={house}
                                  label={house}
                                  size="medium"
                                  sx={{
                                    bgcolor: theme.palette.primary.main,
                                    color: 'white',
                                    fontWeight: 'bold',
                                    fontSize: '0.9rem',
                                    mb: 0.5,
                                  }}
                                />
                              ))}
                            </Stack>
                          </Box>
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>
                );
              })}
            </Grid>
          </Box>
        </TabPanel>
      </Paper>

      {/* Metadata Footer */}
      {analysis.metadata && (
        <Paper
          elevation={0}
          sx={{
            p: 2,
            bgcolor: alpha(theme.palette.grey[100], 0.5),
            borderRadius: 2,
          }}
        >
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} md={3}>
              <Typography variant="caption" color="text.secondary">
                System:
              </Typography>
              <Typography variant="body2" fontWeight="600">
                {analysis.metadata.system}
              </Typography>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Typography variant="caption" color="text.secondary">
                House System:
              </Typography>
              <Typography variant="body2" fontWeight="600">
                {analysis.metadata.house_system}
              </Typography>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Typography variant="caption" color="text.secondary">
                Ayanamsa:
              </Typography>
              <Typography variant="body2" fontWeight="600">
                {analysis.metadata.ayanamsa}
              </Typography>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Typography variant="caption" color="text.secondary">
                Sub Divisions:
              </Typography>
              <Typography variant="body2" fontWeight="600">
                {analysis.metadata.sub_divisions}
              </Typography>
            </Grid>
          </Grid>
        </Paper>
      )}
    </Box>
  );
}
