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
  Stack,
  Chip,
  IconButton,
  Collapse,
  useTheme,
  alpha,
  Card,
  CardContent,
  Grid,
  Divider,
  Paper,
} from '@mui/material';
import {
  Timeline,
  ExpandMore,
  ExpandLess,
  CalendarMonth,
  Circle,
  TripOrigin,
  FiberManualRecord,
  AutoAwesome,
} from '@mui/icons-material';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';
import { format } from 'date-fns';

interface DashasDisplayEnhancedProps {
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

const DASHA_SYSTEMS = [
  { id: 'vimshottari', label: 'Vimshottari Dasha', icon: TripOrigin },
  { id: 'yogini', label: 'Yogini Dasha', icon: Circle },
  { id: 'chara', label: 'Chara Dasha', icon: FiberManualRecord },
  { id: 'kaal_chakra', label: 'Kaal Chakra Dasha', icon: AutoAwesome },
];

const SIGN_SYMBOLS: { [key: string]: string } = {
  Aries: '\u2648', Taurus: '\u2649', Gemini: '\u264A', Cancer: '\u264B',
  Leo: '\u264C', Virgo: '\u264D', Libra: '\u264E', Scorpio: '\u264F',
  Sagittarius: '\u2650', Capricorn: '\u2651', Aquarius: '\u2652', Pisces: '\u2653',
};

interface DashaPeriod {
  planet?: string;
  lord?: string;
  sign?: string;
  yogini?: string;
  start_date: string;
  end_date: string;
  duration_years?: number;
  duration_days?: number;
  antardashas?: DashaPeriod[];
  pratyantardashas?: DashaPeriod[];
  sub_dashas?: DashaPeriod[];
  is_deha?: boolean;
  is_jeeva?: boolean;
}

function DashaRow({
  period,
  level = 1,
  planetColors,
}: {
  period: DashaPeriod;
  level: number;
  planetColors: { [key: string]: string };
}) {
  const [expanded, setExpanded] = useState(false);
  const theme = useTheme();

  const hasChildren =
    (period.antardashas && period.antardashas.length > 0) ||
    (period.pratyantardashas && period.pratyantardashas.length > 0) ||
    (period.sub_dashas && period.sub_dashas.length > 0);

  // Handle different naming conventions: planet (Vimshottari), yogini (Yogini), sign (Chara/KCD)
  const planetName = period.planet || period.yogini || period.sign || period.lord || 'Unknown';
  const signSymbol = SIGN_SYMBOLS[planetName] || '';
  const isSignBased = !!(period.sign && !period.planet && !period.yogini);
  const planetColor = isSignBased ? '#7c3aed' : (planetColors[planetName] || planetColors[period.planet] || '#666');
  const isDeha = (period as any).is_deha;
  const isJeeva = (period as any).is_jeeva;
  const isLionsLeap = (period as any).is_lions_leap;
  const cycleDirection = (period as any).cycle_direction;

  const formatDate = (dateStr: string) => {
    try {
      return format(new Date(dateStr), 'MMM dd, yyyy');
    } catch {
      return dateStr;
    }
  };

  const getLevelIcon = () => {
    if (level === 1) return <Circle sx={{ fontSize: 12, color: planetColor }} />;
    if (level === 2) return <FiberManualRecord sx={{ fontSize: 10, color: planetColor }} />;
    return <TripOrigin sx={{ fontSize: 8, color: planetColor }} />;
  };

  const getLevelIndent = () => {
    return level * 24;
  };

  const getRowBgColor = () => {
    if (level === 1) return alpha(planetColor, 0.05);
    if (level === 2) return alpha(planetColor, 0.03);
    return 'transparent';
  };

  return (
    <>
      <TableRow
        sx={{
          bgcolor: getRowBgColor(),
          '&:hover': { bgcolor: alpha(planetColor, 0.1) },
          cursor: hasChildren ? 'pointer' : 'default',
        }}
        onClick={() => hasChildren && setExpanded(!expanded)}
      >
        <TableCell sx={{ pl: `${getLevelIndent()}px` }}>
          <Stack direction="row" spacing={1} alignItems="center">
            {hasChildren && (
              <IconButton size="small" sx={{ p: 0.5 }}>
                {expanded ? <ExpandLess /> : <ExpandMore />}
              </IconButton>
            )}
            {!hasChildren && <Box sx={{ width: 32 }} />}
            {getLevelIcon()}
            <Typography
              fontWeight={level === 1 ? 'bold' : level === 2 ? 600 : 'normal'}
              sx={{
                fontSize: level === 1 ? '1rem' : level === 2 ? '0.95rem' : '0.9rem',
                color: planetColor,
              }}
            >
              {signSymbol ? `${signSymbol} ${planetName}` : planetName}
            </Typography>
            {level === 1 && (
              <Chip
                label={isSignBased ? 'Main Dasha' : 'Mahadasha'}
                size="small"
                sx={{
                  bgcolor: alpha(planetColor, 0.2),
                  color: planetColor,
                  fontWeight: 600,
                  fontSize: '0.7rem',
                }}
              />
            )}
            {level === 2 && (
              <Chip
                label={isSignBased ? 'Sub-Dasha' : 'Antardasha'}
                size="small"
                variant="outlined"
                sx={{
                  borderColor: planetColor,
                  color: planetColor,
                  fontSize: '0.7rem',
                }}
              />
            )}
            {level === 3 && (
              <Chip
                label="Pratyantardasha"
                size="small"
                sx={{
                  bgcolor: alpha(theme.palette.grey[500], 0.1),
                  fontSize: '0.65rem',
                }}
              />
            )}
            {isDeha && (
              <Chip label="Deha" size="small" sx={{ bgcolor: '#7c3aed', color: 'white', fontWeight: 600, fontSize: '0.65rem' }} />
            )}
            {isJeeva && (
              <Chip label="Jeeva" size="small" sx={{ bgcolor: '#2563eb', color: 'white', fontWeight: 600, fontSize: '0.65rem' }} />
            )}
            {isLionsLeap && (
              <Chip label="⚡ Leap" size="small" sx={{ bgcolor: '#f59e0b', color: 'white', fontWeight: 700, fontSize: '0.65rem', animation: 'pulse 2s infinite', '@keyframes pulse': { '0%, 100%': { opacity: 1 }, '50%': { opacity: 0.7 } } }} />
            )}
            {cycleDirection && level === 1 && (period as any).cycle === 2 && (period as any).sign === (period as any).sign && (
              <Chip label={`↩ ${cycleDirection}`} size="small" variant="outlined" sx={{ borderColor: '#ec4899', color: '#ec4899', fontSize: '0.6rem', fontWeight: 600 }} />
            )}
          </Stack>
        </TableCell>
        <TableCell>
          <Stack direction="row" spacing={1} alignItems="center">
            <CalendarMonth sx={{ fontSize: 16, color: theme.palette.text.secondary }} />
            <Typography variant="body2">{formatDate(period.start_date)}</Typography>
          </Stack>
        </TableCell>
        <TableCell>
          <Stack direction="row" spacing={1} alignItems="center">
            <CalendarMonth sx={{ fontSize: 16, color: theme.palette.text.secondary }} />
            <Typography variant="body2">{formatDate(period.end_date)}</Typography>
          </Stack>
        </TableCell>
        <TableCell>
          {period.duration_years ? (
            <Chip
              label={`${period.duration_years.toFixed(1)} yrs`}
              size="small"
              variant="outlined"
            />
          ) : period.duration_days ? (
            <Chip
              label={`${Math.round(period.duration_days)} days`}
              size="small"
              variant="outlined"
            />
          ) : null}
        </TableCell>
      </TableRow>

      {hasChildren && (
        <TableRow>
          <TableCell colSpan={4} sx={{ p: 0, border: 0 }}>
            <Collapse in={expanded} timeout="auto" unmountOnExit>
              {period.antardashas?.map((antardasha, idx) => (
                <DashaRow
                  key={idx}
                  period={antardasha}
                  level={2}
                  planetColors={planetColors}
                />
              ))}
              {period.sub_dashas?.map((subDasha, idx) => (
                <DashaRow
                  key={`sub-${idx}`}
                  period={subDasha}
                  level={2}
                  planetColors={planetColors}
                />
              ))}
              {period.pratyantardashas?.map((pratyantardasha, idx) => (
                <DashaRow
                  key={idx}
                  period={pratyantardasha}
                  level={3}
                  planetColors={planetColors}
                />
              ))}
            </Collapse>
          </TableCell>
        </TableRow>
      )}
    </>
  );
}

export function DashasDisplayEnhanced({ data }: DashasDisplayEnhancedProps) {
  const [selectedSystem, setSelectedSystem] = useState(0);
  const theme = useTheme();

  const handleSystemChange = (event: React.SyntheticEvent, newValue: number) => {
    setSelectedSystem(newValue);
  };

  // Extract dasha data based on selected system
  const getDashaData = () => {
    const systemId = DASHA_SYSTEMS[selectedSystem].id;

    if (systemId === 'vimshottari') {
      const vimData = data.vimshottari || data.dasha || data.mahadashas || [];
      // If API returns object with mahadasha_timeline, extract it
      return vimData.mahadasha_timeline || vimData.complete_tree || vimData;
    } else if (systemId === 'yogini') {
      const yogData = data.yogini || data.yogini_dasha || [];
      // If API returns object with timeline, extract it
      return yogData.timeline || yogData;
    } else if (systemId === 'chara') {
      const charaData = data.chara || data.chara_dasha || [];
      // If API returns object with timeline, extract it
      return charaData.timeline || charaData;
    } else if (systemId === 'kaal_chakra') {
      const kcdData = data.kaal_chakra;
      if (!kcdData) return [];
      return kcdData.timeline || [];
    }

    return [];
  };

  const dashaData = getDashaData();
  const currentSystem = DASHA_SYSTEMS[selectedSystem];
  const isKCD = currentSystem.id === 'kaal_chakra';
  const kcdData = data.kaal_chakra;

  // Find current dasha
  const findCurrentDasha = () => {
    const now = new Date();
    for (const dasha of dashaData) {
      const start = new Date(dasha.start_date);
      const end = new Date(dasha.end_date);
      if (now >= start && now <= end) {
        return dasha;
      }
    }
    return null;
  };

  const currentDasha = findCurrentDasha();

  return (
    <Box sx={{ width: '100%' }}>
      <CosmicPageHeader
        title="Vedic Dasha Systems"
        subtitle="Planetary Periods and Sub-Periods Governing Life Events"
        icon={<Timeline />}
      />

      {/* Current Dasha Card (non-KCD) */}
      {currentDasha && !isKCD && (
        <Card
          elevation={3}
          sx={{
            mb: 3,
            background: `linear-gradient(135deg, ${alpha(
              PLANET_COLORS[currentDasha.planet || currentDasha.lord] || theme.palette.primary.main,
              0.1
            )} 0%, ${alpha(theme.palette.secondary.main, 0.05)} 100%)`,
            border: 2,
            borderColor: PLANET_COLORS[currentDasha.planet || currentDasha.lord] || theme.palette.primary.main,
          }}
        >
          <CardContent>
            <Typography variant="overline" color="text.secondary" fontWeight="bold">
              Currently Running
            </Typography>
            <Grid container spacing={2} alignItems="center" sx={{ mt: 0.5 }}>
              <Grid>
                <Box
                  sx={{
                    width: 16,
                    height: 16,
                    borderRadius: '50%',
                    bgcolor: PLANET_COLORS[currentDasha.planet || currentDasha.lord] || theme.palette.primary.main,
                    animation: 'pulse 2s infinite',
                    '@keyframes pulse': {
                      '0%, 100%': { opacity: 1 },
                      '50%': { opacity: 0.5 },
                    },
                  }}
                />
              </Grid>
              <Grid>
                <Typography variant="h5" fontWeight="bold">
                  {currentDasha.planet || currentDasha.lord || currentDasha.sign} Mahadasha
                </Typography>
              </Grid>
              <Grid>
                <Chip
                  label={`${format(new Date(currentDasha.start_date), 'MMM yyyy')} - ${format(
                    new Date(currentDasha.end_date),
                    'MMM yyyy'
                  )}`}
                  sx={{
                    bgcolor: PLANET_COLORS[currentDasha.planet || currentDasha.lord],
                    color: 'white',
                    fontWeight: 'bold',
                  }}
                />
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      )}

      {/* KCD Info Cards */}
      {isKCD && kcdData && kcdData.deha_sign && (
        <Box sx={{ mb: 3 }}>
          {/* Deha & Jeeva Highlight */}
          <Grid container spacing={2} sx={{ mb: 2 }}>
            <Grid size={{ xs: 12, sm: 6 }}>
              <Card elevation={3} sx={{ border: 2, borderColor: '#7c3aed', background: `linear-gradient(135deg, ${alpha('#7c3aed', 0.08)} 0%, ${alpha('#7c3aed', 0.02)} 100%)` }}>
                <CardContent>
                  <Typography variant="overline" sx={{ color: '#7c3aed', fontWeight: 'bold' }}>Deha (Body)</Typography>
                  <Typography variant="h4" fontWeight="bold" sx={{ color: '#7c3aed' }}>
                    {SIGN_SYMBOLS[kcdData.deha_sign] || ''} {kcdData.deha_sign}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">Physical events, health, tangible matters</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid size={{ xs: 12, sm: 6 }}>
              <Card elevation={3} sx={{ border: 2, borderColor: '#2563eb', background: `linear-gradient(135deg, ${alpha('#2563eb', 0.08)} 0%, ${alpha('#2563eb', 0.02)} 100%)` }}>
                <CardContent>
                  <Typography variant="overline" sx={{ color: '#2563eb', fontWeight: 'bold' }}>Jeeva (Soul)</Typography>
                  <Typography variant="h4" fontWeight="bold" sx={{ color: '#2563eb' }}>
                    {SIGN_SYMBOLS[kcdData.jeeva_sign] || ''} {kcdData.jeeva_sign}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">Mental state, consciousness, spiritual matters</Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* KCD Metadata */}
          <Card elevation={1} sx={{ mb: 2, bgcolor: alpha('#7c3aed', 0.04) }}>
            <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
              <Stack direction="row" spacing={3} flexWrap="wrap" alignItems="center">
                <Chip label={`${kcdData.group} Group`} size="small" sx={{ bgcolor: alpha('#7c3aed', 0.15), color: '#7c3aed', fontWeight: 600 }} />
                <Chip label={`Chakra: ${kcdData.chakra_group}`} size="small" variant="outlined" sx={{ borderColor: '#7c3aed', color: '#7c3aed' }} />
                <Typography variant="body2" color="text.secondary">
                  Nakshatra: <strong>{kcdData.moon_nakshatra}</strong> &bull; Pada: <strong>{kcdData.moon_pada}</strong>
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Starting Sign: <strong>{SIGN_SYMBOLS[kcdData.starting_sign] || ''} {kcdData.starting_sign}</strong>
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Balance: <strong>{kcdData.balance_years} yrs</strong>
                </Typography>
              </Stack>
            </CardContent>
          </Card>

          {/* Phase B: Special Modes */}
          {kcdData.lions_leap && (
            <Card elevation={1} sx={{ mb: 2, bgcolor: alpha('#f59e0b', 0.06), border: 1, borderColor: alpha('#f59e0b', 0.3) }}>
              <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
                <Stack direction="row" spacing={2} flexWrap="wrap" alignItems="center">
                  <Typography variant="subtitle2" sx={{ fontWeight: 700, color: '#f59e0b' }}>⚡ Lion's Leap (Simhavalokan)</Typography>
                  <Typography variant="body2" color="text.secondary">
                    From <strong>{SIGN_SYMBOLS[kcdData.lions_leap.leap_from_sign] || ''} {kcdData.lions_leap.leap_from_sign}</strong>
                    {' → '}
                    <strong>{SIGN_SYMBOLS[kcdData.lions_leap.leap_to_sign] || ''} {kcdData.lions_leap.leap_to_sign}</strong>
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    5-sign jump at midpoint of each cycle — major life turning point
                  </Typography>
                </Stack>
              </CardContent>
            </Card>
          )}

          {kcdData.current && kcdData.current.reorientation_active && (
            <Card elevation={1} sx={{ mb: 2, bgcolor: alpha('#ec4899', 0.06), border: 1, borderColor: alpha('#ec4899', 0.3) }}>
              <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
                <Stack direction="row" spacing={2} alignItems="center">
                  <Typography variant="subtitle2" sx={{ fontWeight: 700, color: '#ec4899' }}>↩️ Reorientation Active</Typography>
                  <Typography variant="body2" color="text.secondary">
                    Cycle {kcdData.current.current_cycle} — Direction: <strong>{kcdData.current.current_cycle_direction}</strong> (reversed from birth group)
                  </Typography>
                </Stack>
              </CardContent>
            </Card>
          )}

          {kcdData.current && kcdData.current.in_lions_leap && (
            <Card elevation={1} sx={{ mb: 2, bgcolor: alpha('#f59e0b', 0.1), border: 2, borderColor: '#f59e0b' }}>
              <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
                <Stack direction="row" spacing={2} alignItems="center">
                  <Typography variant="subtitle2" sx={{ fontWeight: 700, color: '#f59e0b' }}>⚡ Currently in Lion's Leap Period</Typography>
                  <Typography variant="body2" color="text.secondary">
                    Intensified karmic energy — major life change in progress
                  </Typography>
                </Stack>
              </CardContent>
            </Card>
          )}

          {/* KCD Current Period */}
          {kcdData.current && kcdData.current.main_dasha && (
            <Card elevation={3} sx={{ mb: 2, border: 2, borderColor: '#7c3aed', background: `linear-gradient(135deg, ${alpha('#7c3aed', 0.1)} 0%, ${alpha('#2563eb', 0.05)} 100%)` }}>
              <CardContent>
                <Typography variant="overline" color="text.secondary" fontWeight="bold">Currently Running</Typography>
                <Stack direction="row" spacing={2} alignItems="center" sx={{ mt: 0.5 }}>
                  <Box sx={{ width: 16, height: 16, borderRadius: '50%', bgcolor: '#7c3aed', animation: 'pulse 2s infinite', '@keyframes pulse': { '0%, 100%': { opacity: 1 }, '50%': { opacity: 0.5 } } }} />
                  <Typography variant="h5" fontWeight="bold" sx={{ color: '#7c3aed' }}>
                    {SIGN_SYMBOLS[kcdData.current.main_dasha.sign] || ''} {kcdData.current.main_dasha.sign}
                  </Typography>
                  {kcdData.current.main_dasha.is_deha && <Chip label="Deha" size="small" sx={{ bgcolor: '#7c3aed', color: 'white', fontWeight: 600 }} />}
                  {kcdData.current.main_dasha.is_jeeva && <Chip label="Jeeva" size="small" sx={{ bgcolor: '#2563eb', color: 'white', fontWeight: 600 }} />}
                  {kcdData.current.sub_dasha && (
                    <>
                      <Typography color="text.secondary">/</Typography>
                      <Typography variant="h6" fontWeight="bold" color="text.secondary">
                        {SIGN_SYMBOLS[kcdData.current.sub_dasha.sign] || ''} {kcdData.current.sub_dasha.sign}
                      </Typography>
                    </>
                  )}
                </Stack>
              </CardContent>
            </Card>
          )}
        </Box>
      )}

      {/* System Selector Tabs */}
      <Paper elevation={2} sx={{ mb: 3 }}>
        <Tabs
          value={selectedSystem}
          onChange={handleSystemChange}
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
          {DASHA_SYSTEMS.map((system, idx) => {
            const IconComponent = system.icon;
            return (
              <Tab
                key={system.id}
                icon={<IconComponent />}
                label={system.label}
                iconPosition="start"
              />
            );
          })}
        </Tabs>

        {/* Dasha Table */}
        <Box sx={{ p: 2 }}>
          {dashaData.length === 0 ? (
            <Paper sx={{ p: 3, textAlign: 'center', bgcolor: alpha(theme.palette.warning.main, 0.1) }}>
              <Typography color="text.secondary">
                {currentSystem.label} data not available
              </Typography>
            </Paper>
          ) : (
            <>
              <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 2 }}>
                <currentSystem.icon sx={{ color: theme.palette.primary.main }} />
                <Typography variant="h6" fontWeight="bold">
                  {currentSystem.label}
                </Typography>
                <Chip label={`${dashaData.length} periods`} size="small" />
              </Stack>

              <Divider sx={{ mb: 2 }} />

              <TableContainer>
                <Table size="medium">
                  <TableHead>
                    <TableRow sx={{ bgcolor: alpha(theme.palette.primary.main, 0.1) }}>
                      <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>
                        Period / Lord
                      </TableCell>
                      <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>
                        Start Date
                      </TableCell>
                      <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>
                        End Date
                      </TableCell>
                      <TableCell sx={{ fontWeight: 'bold', fontSize: '0.95rem' }}>
                        Duration
                      </TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {dashaData.map((dasha: DashaPeriod, idx: number) => (
                      <DashaRow
                        key={idx}
                        period={dasha}
                        level={1}
                        planetColors={PLANET_COLORS}
                      />
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </>
          )}
        </Box>
      </Paper>

      {/* Legend */}
      <Paper
        elevation={0}
        sx={{
          p: 2,
          bgcolor: alpha(theme.palette.grey[100], 0.5),
          borderRadius: 2,
        }}
      >
        <Typography variant="caption" color="text.secondary" fontWeight="bold" gutterBottom>
          Legend:
        </Typography>
        <Stack direction="row" spacing={3} flexWrap="wrap">
          <Stack direction="row" spacing={0.5} alignItems="center">
            <Circle sx={{ fontSize: 12, color: theme.palette.primary.main }} />
            <Typography variant="caption">Mahadasha (Level 1)</Typography>
          </Stack>
          <Stack direction="row" spacing={0.5} alignItems="center">
            <FiberManualRecord sx={{ fontSize: 10, color: theme.palette.secondary.main }} />
            <Typography variant="caption">Antardasha (Level 2)</Typography>
          </Stack>
          <Stack direction="row" spacing={0.5} alignItems="center">
            <TripOrigin sx={{ fontSize: 8, color: theme.palette.grey[600] }} />
            <Typography variant="caption">Pratyantardasha (Level 3)</Typography>
          </Stack>
        </Stack>
      </Paper>
    </Box>
  );
}
