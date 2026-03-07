import React, { useState } from 'react';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  Stack,
  Chip,
  Divider,
  useTheme,
  alpha,
  LinearProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Paper,
  Tabs,
  Tab,
} from '@mui/material';
import {
  AutoStories,
  ExpandMore,
  Circle,
  Star,
  TrendingUp,
  Favorite,
  Psychology,
  CheckCircle,
  Warning,
  Brightness7,
  Lightbulb,
  WbTwilight,
} from '@mui/icons-material';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';

interface NadiAstrologyDisplayEnhancedProps {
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

const CATEGORY_COLORS: { [key: string]: string } = {
  'Spiritual Evolution': '#9C27B0',
  'Material Foundations': '#FF9800',
  'Relationships & Connections': '#E91E63',
  'Knowledge & Wisdom': '#3F51B5',
  'Action & Karma': '#F44336',
  'Transformation & Growth': '#00BCD4',
  'Service & Dharma': '#4CAF50',
  'Completion & Liberation': '#673AB7',
};

const SPECIAL_AMSHA_ICONS: { [key: string]: any } = {
  Kalpavriksha: Star,
  'Raja Yoga': TrendingUp,
  Moksha: Psychology,
  Pushkara: Brightness7,
  Amrita: Favorite,
};

function TabPanel(props: { children?: React.ReactNode; value: number; index: number }) {
  const { children, value, index, ...other } = props;
  return (
    <div role="tabpanel" hidden={value !== index} {...other}>
      {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
    </div>
  );
}

export function NadiAstrologyDisplayEnhanced({ data }: NadiAstrologyDisplayEnhancedProps) {
  const [tabValue, setTabValue] = useState(0);
  const theme = useTheme();

  const analysis = data.analysis || data;
  const planetAmshas = analysis.planet_amshas || {};
  const dominantThemes = analysis.dominant_themes || [];
  const specialAmshas = analysis.special_amshas_present || [];
  const karmicFocus = analysis.karmic_focus || '';
  const spiritualIndicators = analysis.spiritual_indicators || [];
  const materialIndicators = analysis.material_indicators || [];
  const relationshipPatterns = analysis.relationship_patterns || [];
  const divisionSystem = analysis.division_system || 150;

  return (
    <Box sx={{ width: '100%' }}>
      <CosmicPageHeader
        title="Nadi Astrology Analysis"
        subtitle={`${divisionSystem}-Fold Amsha Division - Karmic Theme Interpretation`}
        icon={<AutoStories />}
      />

      {/* Karmic Focus Card */}
      {karmicFocus && (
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
            <Stack direction="row" spacing={2} alignItems="center">
              <WbTwilight sx={{ color: theme.palette.primary.main, fontSize: 40 }} />
              <Box>
                <Typography variant="overline" color="text.secondary" fontWeight="bold">
                  Primary Karmic Focus
                </Typography>
                <Typography variant="h5" fontWeight="bold" color="primary.main">
                  {karmicFocus}
                </Typography>
              </Box>
            </Stack>
          </CardContent>
        </Card>
      )}

      {/* Special Amshas Present */}
      {specialAmshas.length > 0 && (
        <Card
          elevation={2}
          sx={{
            mb: 3,
            background: `linear-gradient(135deg, ${alpha(theme.palette.secondary.main, 0.1)} 0%, ${alpha(theme.palette.secondary.light, 0.05)} 100%)`,
            border: 1,
            borderColor: theme.palette.secondary.main,
          }}
        >
          <CardContent>
            <Typography variant="h6" fontWeight="bold" gutterBottom sx={{ color: theme.palette.secondary.main }}>
              ✨ Special Blessings Present
            </Typography>
            <Stack direction="row" spacing={1} flexWrap="wrap" sx={{ mt: 2 }}>
              {specialAmshas.map((amsha: string, idx: number) => {
                const Icon = SPECIAL_AMSHA_ICONS[amsha] || Star;
                return (
                  <Chip
                    key={idx}
                    icon={<Icon />}
                    label={amsha}
                    color="secondary"
                    sx={{ mb: 1, fontWeight: 600 }}
                  />
                );
              })}
            </Stack>
          </CardContent>
        </Card>
      )}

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
          <Tab label="Planetary Amshas" />
          <Tab label="Dominant Themes" />
          <Tab label="Life Indicators" />
        </Tabs>

        {/* Tab 1: Planetary Amshas */}
        <TabPanel value={tabValue} index={0}>
          <Box sx={{ p: 2 }}>
            <Grid container spacing={3}>
              {Object.entries(planetAmshas).map(([planetName, planetData]: [string, any]) => {
                const amshaInfo = planetData.amsha_info || {};
                const planetColor = PLANET_COLORS[planetName] || '#666';
                const categoryColor = CATEGORY_COLORS[amshaInfo.theme_category] || theme.palette.primary.main;

                return (
                  <Grid item xs={12} md={6} key={planetName}>
                    <Card
                      elevation={2}
                      sx={{
                        height: '100%',
                        background: alpha(planetColor, 0.03),
                        border: 1,
                        borderColor: alpha(planetColor, 0.3),
                      }}
                    >
                      <CardContent>
                        {/* Planet Header */}
                        <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 2 }}>
                          <Box
                            sx={{
                              width: 48,
                              height: 48,
                              borderRadius: '50%',
                              background: alpha(planetColor, 0.2),
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'center',
                              border: 2,
                              borderColor: planetColor,
                            }}
                          >
                            <Circle sx={{ color: planetColor, fontSize: 24 }} />
                          </Box>
                          <Box>
                            <Typography variant="h6" fontWeight="bold" sx={{ color: planetColor }}>
                              {planetName}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              Amsha {amshaInfo.amsha_150 || 'N/A'} of {divisionSystem}
                            </Typography>
                          </Box>
                        </Stack>

                        {/* Theme Information */}
                        <Box sx={{ mb: 2 }}>
                          <Chip
                            label={amshaInfo.theme_category || 'Unknown'}
                            size="small"
                            sx={{
                              bgcolor: alpha(categoryColor, 0.2),
                              color: categoryColor,
                              fontWeight: 600,
                              mb: 1,
                            }}
                          />
                          <Typography variant="subtitle1" fontWeight="bold" gutterBottom>
                            {amshaInfo.theme_name || 'Theme not available'}
                          </Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                            {amshaInfo.theme_description || ''}
                          </Typography>
                        </Box>

                        {/* Strength Bar */}
                        {amshaInfo.strength !== undefined && (
                          <Box sx={{ mb: 2 }}>
                            <Stack direction="row" justifyContent="space-between" sx={{ mb: 0.5 }}>
                              <Typography variant="caption" fontWeight="bold">
                                Manifestation Strength
                              </Typography>
                              <Typography variant="caption" fontWeight="bold">
                                {amshaInfo.strength}%
                              </Typography>
                            </Stack>
                            <LinearProgress
                              variant="determinate"
                              value={amshaInfo.strength}
                              sx={{
                                height: 8,
                                borderRadius: 4,
                                bgcolor: alpha(planetColor, 0.2),
                                '& .MuiLinearProgress-bar': {
                                  bgcolor: planetColor,
                                },
                              }}
                            />
                          </Box>
                        )}

                        {/* Special Flags */}
                        {amshaInfo.special_flags && amshaInfo.special_flags.length > 0 && (
                          <Stack direction="row" spacing={0.5} sx={{ mb: 2 }}>
                            {amshaInfo.special_flags.map((flag: string, idx: number) => {
                              const Icon = SPECIAL_AMSHA_ICONS[flag] || Star;
                              return (
                                <Chip
                                  key={idx}
                                  icon={<Icon />}
                                  label={flag}
                                  size="small"
                                  color="secondary"
                                  variant="outlined"
                                />
                              );
                            })}
                          </Stack>
                        )}

                        <Divider sx={{ my: 2 }} />

                        {/* Positive & Challenging Aspects */}
                        <Accordion disableGutters elevation={0}>
                          <AccordionSummary expandIcon={<ExpandMore />}>
                            <Typography variant="body2" fontWeight="bold">
                              View Details
                            </Typography>
                          </AccordionSummary>
                          <AccordionDetails>
                            {amshaInfo.positive_significations && amshaInfo.positive_significations.length > 0 && (
                              <Box sx={{ mb: 2 }}>
                                <Typography variant="caption" color="success.main" fontWeight="bold" gutterBottom>
                                  ✓ POSITIVE PATTERNS
                                </Typography>
                                <List dense>
                                  {amshaInfo.positive_significations.map((sig: string, idx: number) => (
                                    <ListItem key={idx} sx={{ py: 0 }}>
                                      <ListItemIcon sx={{ minWidth: 24 }}>
                                        <CheckCircle sx={{ fontSize: 14, color: 'success.main' }} />
                                      </ListItemIcon>
                                      <ListItemText
                                        primary={sig}
                                        primaryTypographyProps={{ variant: 'caption' }}
                                      />
                                    </ListItem>
                                  ))}
                                </List>
                              </Box>
                            )}

                            {amshaInfo.challenging_significations && amshaInfo.challenging_significations.length > 0 && (
                              <Box sx={{ mb: 2 }}>
                                <Typography variant="caption" color="warning.main" fontWeight="bold" gutterBottom>
                                  ⚠ CHALLENGES
                                </Typography>
                                <List dense>
                                  {amshaInfo.challenging_significations.map((sig: string, idx: number) => (
                                    <ListItem key={idx} sx={{ py: 0 }}>
                                      <ListItemIcon sx={{ minWidth: 24 }}>
                                        <Warning sx={{ fontSize: 14, color: 'warning.main' }} />
                                      </ListItemIcon>
                                      <ListItemText
                                        primary={sig}
                                        primaryTypographyProps={{ variant: 'caption' }}
                                      />
                                    </ListItem>
                                  ))}
                                </List>
                              </Box>
                            )}

                            {amshaInfo.remedial_measures && amshaInfo.remedial_measures.length > 0 && (
                              <Box>
                                <Typography variant="caption" color="info.main" fontWeight="bold" gutterBottom>
                                  💡 REMEDIES
                                </Typography>
                                <List dense>
                                  {amshaInfo.remedial_measures.map((remedy: string, idx: number) => (
                                    <ListItem key={idx} sx={{ py: 0 }}>
                                      <ListItemIcon sx={{ minWidth: 24 }}>
                                        <Lightbulb sx={{ fontSize: 14, color: 'info.main' }} />
                                      </ListItemIcon>
                                      <ListItemText
                                        primary={remedy}
                                        primaryTypographyProps={{ variant: 'caption' }}
                                      />
                                    </ListItem>
                                  ))}
                                </List>
                              </Box>
                            )}
                          </AccordionDetails>
                        </Accordion>
                      </CardContent>
                    </Card>
                  </Grid>
                );
              })}
            </Grid>
          </Box>
        </TabPanel>

        {/* Tab 2: Dominant Themes */}
        <TabPanel value={tabValue} index={1}>
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" fontWeight="bold" gutterBottom>
              Most Prominent Karmic Patterns
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              Themes with multiple planets indicate strong karmic focus areas
            </Typography>

            <Grid container spacing={2}>
              {dominantThemes.map((theme: any, idx: number) => {
                const categoryColor = CATEGORY_COLORS[theme.category] || '#9C27B0';
                return (
                  <Grid item xs={12} md={6} key={idx}>
                    <Card
                      elevation={2}
                      sx={{
                        background: alpha(categoryColor, 0.05),
                        border: 2,
                        borderColor: alpha(categoryColor, 0.3),
                      }}
                    >
                      <CardContent>
                        <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
                          <Chip
                            label={`${theme.planet_count} Planet${theme.planet_count > 1 ? 's' : ''}`}
                            size="small"
                            sx={{
                              bgcolor: alpha(categoryColor, 0.3),
                              color: categoryColor,
                              fontWeight: 'bold',
                            }}
                          />
                          <Chip
                            label={theme.category}
                            size="small"
                            variant="outlined"
                            sx={{ borderColor: categoryColor, color: categoryColor }}
                          />
                        </Stack>

                        <Typography variant="h6" fontWeight="bold" gutterBottom sx={{ color: categoryColor }}>
                          {theme.theme_name}
                        </Typography>

                        <Stack direction="row" spacing={0.5} flexWrap="wrap">
                          {theme.planets?.map((planet: string, pIdx: number) => (
                            <Chip
                              key={pIdx}
                              label={planet}
                              size="small"
                              sx={{
                                bgcolor: alpha(PLANET_COLORS[planet] || '#666', 0.2),
                                color: PLANET_COLORS[planet] || '#666',
                                mb: 0.5,
                              }}
                            />
                          ))}
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>
                );
              })}
            </Grid>
          </Box>
        </TabPanel>

        {/* Tab 3: Life Indicators */}
        <TabPanel value={tabValue} index={2}>
          <Box sx={{ p: 2 }}>
            <Grid container spacing={3}>
              {/* Spiritual Indicators */}
              <Grid item xs={12} md={4}>
                <Card
                  elevation={2}
                  sx={{
                    height: '100%',
                    background: alpha(theme.palette.secondary.main, 0.05),
                    border: 1,
                    borderColor: theme.palette.secondary.main,
                  }}
                >
                  <CardContent>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                      <Psychology sx={{ color: theme.palette.secondary.main }} />
                      <Typography variant="h6" fontWeight="bold" color="secondary.main">
                        Spiritual
                      </Typography>
                    </Stack>
                    <List dense>
                      {spiritualIndicators.map((indicator: string, idx: number) => (
                        <ListItem key={idx}>
                          <ListItemIcon sx={{ minWidth: 28 }}>
                            <Circle sx={{ fontSize: 8, color: theme.palette.secondary.main }} />
                          </ListItemIcon>
                          <ListItemText
                            primary={indicator}
                            primaryTypographyProps={{ variant: 'body2' }}
                          />
                        </ListItem>
                      ))}
                      {spiritualIndicators.length === 0 && (
                        <Typography variant="body2" color="text.secondary" sx={{ fontStyle: 'italic' }}>
                          No specific indicators
                        </Typography>
                      )}
                    </List>
                  </CardContent>
                </Card>
              </Grid>

              {/* Material Indicators */}
              <Grid item xs={12} md={4}>
                <Card
                  elevation={2}
                  sx={{
                    height: '100%',
                    background: alpha(theme.palette.warning.main, 0.05),
                    border: 1,
                    borderColor: theme.palette.warning.main,
                  }}
                >
                  <CardContent>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                      <TrendingUp sx={{ color: theme.palette.warning.main }} />
                      <Typography variant="h6" fontWeight="bold" color="warning.main">
                        Material
                      </Typography>
                    </Stack>
                    <List dense>
                      {materialIndicators.map((indicator: string, idx: number) => (
                        <ListItem key={idx}>
                          <ListItemIcon sx={{ minWidth: 28 }}>
                            <Circle sx={{ fontSize: 8, color: theme.palette.warning.main }} />
                          </ListItemIcon>
                          <ListItemText
                            primary={indicator}
                            primaryTypographyProps={{ variant: 'body2' }}
                          />
                        </ListItem>
                      ))}
                      {materialIndicators.length === 0 && (
                        <Typography variant="body2" color="text.secondary" sx={{ fontStyle: 'italic' }}>
                          No specific indicators
                        </Typography>
                      )}
                    </List>
                  </CardContent>
                </Card>
              </Grid>

              {/* Relationship Patterns */}
              <Grid item xs={12} md={4}>
                <Card
                  elevation={2}
                  sx={{
                    height: '100%',
                    background: alpha(theme.palette.error.main, 0.05),
                    border: 1,
                    borderColor: theme.palette.error.main,
                  }}
                >
                  <CardContent>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                      <Favorite sx={{ color: theme.palette.error.main }} />
                      <Typography variant="h6" fontWeight="bold" color="error.main">
                        Relationships
                      </Typography>
                    </Stack>
                    <List dense>
                      {relationshipPatterns.map((pattern: string, idx: number) => (
                        <ListItem key={idx}>
                          <ListItemIcon sx={{ minWidth: 28 }}>
                            <Circle sx={{ fontSize: 8, color: theme.palette.error.main }} />
                          </ListItemIcon>
                          <ListItemText
                            primary={pattern}
                            primaryTypographyProps={{ variant: 'body2' }}
                          />
                        </ListItem>
                      ))}
                      {relationshipPatterns.length === 0 && (
                        <Typography variant="body2" color="text.secondary" sx={{ fontStyle: 'italic' }}>
                          No specific patterns
                        </Typography>
                      )}
                    </List>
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
