import React, { useState } from 'react';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  Stack,
  Chip,
  useTheme,
  alpha,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemText,
} from '@mui/material';
import {
  GridOn,
  Star,
  TrendingUp,
  Warning,
  CheckCircle,
  Circle,
} from '@mui/icons-material';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';

interface AshtakavargaDisplayEnhancedProps {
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
};

const HOUSES = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12'];

function TabPanel(props: { children?: React.ReactNode; value: number; index: number }) {
  const { children, value, index, ...other } = props;
  return (
    <div role="tabpanel" hidden={value !== index} {...other}>
      {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
    </div>
  );
}

function getScoreColor(score: number, theme: any): string {
  if (score >= 30) return theme.palette.success.main;
  if (score >= 25) return theme.palette.info.main;
  if (score >= 20) return theme.palette.warning.main;
  return theme.palette.error.main;
}

function getStrengthLabel(score: number): { label: string; color: string } {
  if (score >= 30) return { label: 'Excellent', color: '#4CAF50' };
  if (score >= 25) return { label: 'Good', color: '#2196F3' };
  if (score >= 20) return { label: 'Moderate', color: '#FF9800' };
  return { label: 'Weak', color: '#F44336' };
}

export function AshtakavargaDisplayEnhanced({ data }: AshtakavargaDisplayEnhancedProps) {
  const [tabValue, setTabValue] = useState(0);
  const theme = useTheme();

  const ashtakavarga = data.ashtakavarga || {};
  const bhinnaAshtakavarga = ashtakavarga.bhinna_ashtakavarga || {};
  const sarvashtakavarga = ashtakavarga.sarvashtakavarga || {};
  const interpretations = ashtakavarga.interpretations || {};
  const transitScores = ashtakavarga.transit_scores || {};

  const houseScores = sarvashtakavarga.house_scores || {};
  const totalBindus = sarvashtakavarga.total_bindus || 0;

  return (
    <Box sx={{ width: '100%' }}>
      <CosmicPageHeader
        title="Ashtakavarga"
        subtitle="Strength Analysis - 8-Fold Point System for House & Planet Power"
        icon={<GridOn />}
      />

      {/* Overall Summary */}
      <Card
        elevation={3}
        sx={{
          mb: 3,
          background: `linear-gradient(135deg, ${alpha(theme.palette.primary.main, 0.1)} 0%, ${alpha(theme.palette.secondary.main, 0.05)} 100%)`,
          border: 2,
          borderColor: theme.palette.primary.main,
        }}
      >
        <CardContent>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={6}>
              <Typography variant="overline" color="text.secondary" fontWeight="bold">
                Overall Assessment
              </Typography>
              <Typography variant="h5" fontWeight="bold" color="primary.main">
                {interpretations.overall || 'N/A'}
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                Total Bindus: {totalBindus}
              </Typography>
            </Grid>
            <Grid item xs={12} md={6}>
              <Stack direction="row" spacing={1} flexWrap="wrap">
                {interpretations.strongest_houses?.slice(0, 3).map((house: any, idx: number) => (
                  <Chip
                    key={idx}
                    icon={<CheckCircle />}
                    label={`House ${house.house}: ${house.score}`}
                    color="success"
                    sx={{ mb: 0.5 }}
                  />
                ))}
              </Stack>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* Tabs */}
      <Paper elevation={2} sx={{ mb: 3 }}>
        <Tabs
          value={tabValue}
          onChange={(e, newValue) => setTabValue(newValue)}
          variant="fullWidth"
          sx={{
            borderBottom: 1,
            borderColor: 'divider',
            '& .MuiTab-root': {
              fontWeight: 600,
            },
          }}
        >
          <Tab label="Sarvashtakavarga (Combined)" />
          <Tab label="Bhinna Ashtakavarga (By Planet)" />
          <Tab label="Analysis & Timing" />
        </Tabs>

        {/* Tab 1: Sarvashtakavarga */}
        <TabPanel value={tabValue} index={0}>
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              Combined House Strength
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Total of all planetary contributions per house
            </Typography>

            <TableContainer component={Paper} variant="outlined" sx={{ mt: 2 }}>
              <Table>
                <TableHead>
                  <TableRow sx={{ bgcolor: alpha(theme.palette.primary.main, 0.1) }}>
                    <TableCell sx={{ fontWeight: 'bold' }}>House</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Score (Bindus)</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Strength</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>House Signification</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {HOUSES.map((house) => {
                    const score = houseScores[house] || 0;
                    const strength = getStrengthLabel(score);
                    const scoreColor = getScoreColor(score, theme);
                    const houseInterpretation = sarvashtakavarga.house_interpretations?.[house];

                    return (
                      <TableRow
                        key={house}
                        sx={{
                          bgcolor: alpha(scoreColor, 0.05),
                          '&:hover': { bgcolor: alpha(scoreColor, 0.1) },
                        }}
                      >
                        <TableCell>
                          <Chip
                            label={house}
                            size="small"
                            sx={{
                              bgcolor: theme.palette.primary.main,
                              color: 'white',
                              fontWeight: 'bold',
                              minWidth: 40,
                            }}
                          />
                        </TableCell>
                        <TableCell>
                          <Typography
                            variant="h6"
                            fontWeight="bold"
                            sx={{
                              color: scoreColor,
                            }}
                          >
                            {score}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          <Chip
                            label={strength.label}
                            size="small"
                            sx={{
                              bgcolor: alpha(strength.color, 0.2),
                              color: strength.color,
                              fontWeight: 600,
                            }}
                          />
                        </TableCell>
                        <TableCell>
                          <Typography variant="body2">
                            {houseInterpretation?.interpretation || 'N/A'}
                          </Typography>
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>
        </TabPanel>

        {/* Tab 2: Bhinna Ashtakavarga */}
        <TabPanel value={tabValue} index={1}>
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              Individual Planetary Contributions
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Each planet's point contribution to each house
            </Typography>

            <TableContainer component={Paper} variant="outlined" sx={{ mt: 2 }}>
              <Table size="small">
                <TableHead>
                  <TableRow sx={{ bgcolor: alpha(theme.palette.secondary.main, 0.1) }}>
                    <TableCell sx={{ fontWeight: 'bold' }}>Planet</TableCell>
                    {HOUSES.map((house) => (
                      <TableCell key={house} align="center" sx={{ fontWeight: 'bold', minWidth: 50 }}>
                        H{house}
                      </TableCell>
                    ))}
                    <TableCell sx={{ fontWeight: 'bold' }}>Total</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {Object.entries(bhinnaAshtakavarga).map(([planet, planetData]: [string, any]) => {
                    const planetColor = PLANET_COLORS[planet] || '#666';
                    const houseScores = planetData.house_scores || {};
                    const totalBindus = planetData.total_bindus || 0;

                    return (
                      <TableRow
                        key={planet}
                        sx={{
                          bgcolor: alpha(planetColor, 0.05),
                          '&:hover': { bgcolor: alpha(planetColor, 0.1) },
                        }}
                      >
                        <TableCell>
                          <Stack direction="row" spacing={1} alignItems="center">
                            <Circle sx={{ fontSize: 12, color: planetColor }} />
                            <Typography fontWeight="bold" sx={{ color: planetColor }}>
                              {planet}
                            </Typography>
                          </Stack>
                        </TableCell>
                        {HOUSES.map((house) => {
                          const score = houseScores[house] || 0;
                          return (
                            <TableCell
                              key={house}
                              align="center"
                              sx={{
                                bgcolor: score >= 5 ? alpha(theme.palette.success.main, 0.2) :
                                        score >= 3 ? alpha(theme.palette.info.main, 0.1) :
                                        alpha(theme.palette.grey[500], 0.05),
                                fontWeight: score >= 5 ? 'bold' : 'normal',
                                color: score >= 5 ? theme.palette.success.dark : 'inherit',
                              }}
                            >
                              {score}
                            </TableCell>
                          );
                        })}
                        <TableCell>
                          <Chip
                            label={totalBindus}
                            size="small"
                            sx={{
                              bgcolor: alpha(planetColor, 0.3),
                              color: planetColor,
                              fontWeight: 'bold',
                            }}
                          />
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>
        </TabPanel>

        {/* Tab 3: Analysis & Timing */}
        <TabPanel value={tabValue} index={2}>
          <Box sx={{ p: 2 }}>
            <Grid container spacing={3}>
              {/* Strongest Houses */}
              <Grid item xs={12} md={6}>
                <Card elevation={2} sx={{ height: '100%' }}>
                  <CardContent>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                      <TrendingUp sx={{ color: theme.palette.success.main }} />
                      <Typography variant="h6" fontWeight="bold" color="success.main">
                        Strongest Areas
                      </Typography>
                    </Stack>
                    <List>
                      {interpretations.strongest_houses?.map((house: any, idx: number) => (
                        <ListItem key={idx}>
                          <ListItemText
                            primary={
                              <Stack direction="row" spacing={1} alignItems="center">
                                <Chip
                                  label={`House ${house.house}`}
                                  size="small"
                                  color="success"
                                />
                                <Typography variant="body2" fontWeight="bold">
                                  {house.score} bindus
                                </Typography>
                              </Stack>
                            }
                            secondary={house.meaning}
                          />
                        </ListItem>
                      ))}
                    </List>
                  </CardContent>
                </Card>
              </Grid>

              {/* Weakest Houses */}
              <Grid item xs={12} md={6}>
                <Card elevation={2} sx={{ height: '100%' }}>
                  <CardContent>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                      <Warning sx={{ color: theme.palette.warning.main }} />
                      <Typography variant="h6" fontWeight="bold" color="warning.main">
                        Challenging Areas
                      </Typography>
                    </Stack>
                    <List>
                      {interpretations.weakest_houses?.map((house: any, idx: number) => (
                        <ListItem key={idx}>
                          <ListItemText
                            primary={
                              <Stack direction="row" spacing={1} alignItems="center">
                                <Chip
                                  label={`House ${house.house}`}
                                  size="small"
                                  color="warning"
                                />
                                <Typography variant="body2" fontWeight="bold">
                                  {house.score} bindus
                                </Typography>
                              </Stack>
                            }
                            secondary={
                              <>
                                <Typography variant="caption" display="block">
                                  {house.meaning}
                                </Typography>
                                <Typography variant="caption" color="warning.main">
                                  {house.recommendation}
                                </Typography>
                              </>
                            }
                          />
                        </ListItem>
                      ))}
                    </List>
                  </CardContent>
                </Card>
              </Grid>

              {/* Planetary Strength Summary */}
              <Grid item xs={12}>
                <Card elevation={2}>
                  <CardContent>
                    <Typography variant="h6" fontWeight="bold" gutterBottom>
                      Planetary Strength Analysis
                    </Typography>
                    <Grid container spacing={2} sx={{ mt: 1 }}>
                      {Object.entries(interpretations.planetary_strength || {}).map(
                        ([planet, strength]: [string, any]) => {
                          const planetColor = PLANET_COLORS[planet] || '#666';
                          const percentage = strength.percentage || 0;

                          return (
                            <Grid item xs={12} sm={6} md={3} key={planet}>
                              <Card
                                variant="outlined"
                                sx={{
                                  bgcolor: alpha(planetColor, 0.05),
                                  border: 1,
                                  borderColor: alpha(planetColor, 0.3),
                                }}
                              >
                                <CardContent>
                                  <Typography
                                    variant="subtitle2"
                                    fontWeight="bold"
                                    sx={{ color: planetColor }}
                                  >
                                    {planet}
                                  </Typography>
                                  <Typography variant="h6" fontWeight="bold">
                                    {strength.total_bindus}
                                  </Typography>
                                  <Typography variant="caption" color="text.secondary">
                                    {percentage.toFixed(1)}% of standard
                                  </Typography>
                                  <Chip
                                    label={strength.strength}
                                    size="small"
                                    sx={{
                                      mt: 1,
                                      bgcolor: alpha(planetColor, 0.2),
                                      color: planetColor,
                                    }}
                                  />
                                </CardContent>
                              </Card>
                            </Grid>
                          );
                        }
                      )}
                    </Grid>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </Box>
        </TabPanel>
      </Paper>
    </Box>
  );
}
