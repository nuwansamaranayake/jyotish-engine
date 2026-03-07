import React from 'react';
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
} from '@mui/material';
import {
  CalendarMonth,
  WbSunny,
  NightsStay,
  Star,
  Schedule,
  Warning,
  CheckCircle,
  ExpandMore,
  Circle,
  Thermostat,
  WaterDrop,
  LocalFlorist,
  AcUnit,
} from '@mui/icons-material';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';

interface PanchangDisplayEnhancedProps {
  data: any;
}

const TITHI_COLORS: { [key: string]: string } = {
  Shukla: '#4CAF50',
  Krishna: '#424242',
};

const NATURE_COLORS: { [key: string]: string } = {
  Auspicious: '#4CAF50',
  Neutral: '#FF9800',
  Cruel: '#F44336',
  Fierce: '#D32F2F',
  Moderate: '#FFC107',
};

const RITU_INFO: { [key: string]: { color: string; icon: any } } = {
  Vasanta: { color: '#FF69B4', icon: LocalFlorist },
  Grishma: { color: '#FF6B35', icon: WbSunny },
  Varsha: { color: '#4A90E2', icon: WaterDrop },
  Sharad: { color: '#FFD700', icon: Star },
  Hemanta: { color: '#87CEEB', icon: AcUnit },
  Shishira: { color: '#B0C4DE', icon: AcUnit },
};

export function PanchangDisplayEnhanced({ data }: PanchangDisplayEnhancedProps) {
  const theme = useTheme();

  // Check if we have dual panchang response (birth + today)
  const hasDualResponse = data.birth_panchang && data.todays_panchang;
  
  // For birth panchang
  const birthData = hasDualResponse ? data.birth_panchang : data;
  const birthTithi = birthData.tithi || {};
  const birthNakshatra = birthData.nakshatra || {};
  const birthYoga = birthData.yoga || {};
  const birthKarana = birthData.karana || {};
  const birthVara = birthData.vara || {};
  const birthRitu = birthData.ritu || {};
  const birthMasa = birthData.masa || {};
  
  // For today's panchang (only if dual response)
  const todayData = hasDualResponse ? data.todays_panchang : null;
  const todayTithi = todayData?.tithi || {};
  const todayNakshatra = todayData?.nakshatra || {};
  const todayYoga = todayData?.yoga || {};
  const todayKarana = todayData?.karana || {};
  const todayVara = todayData?.vara || {};
  const rahukala = todayData?.rahukala || data.rahukala || {};
  const yamaganda = todayData?.yamaghanta || data.yamaghanta || data.yamaganda || {};
  const gulika = todayData?.gulikakala || data.gulikakala || data.gulika || {};
  const abhijit = todayData?.abhijit_muhurta || data.abhijit_muhurta || {};
  const sunTiming = todayData?.sun_timings || data.sun_timings || data.sun_timing || {};
  const moonTiming = todayData?.moon_timings || data.moon_timings || data.moon_timing || {};
  const auspiciousInfo = todayData?.auspicious_info || data.auspicious_info || {};
  
  // Legacy fields
  const ritu = data.ritu || birthRitu || {};
  const masa = data.masa || birthMasa || {};
  const pakshaDetails = data.paksha_details || {};
  const ayana = data.ayana || {};
  const summary = data.summary || {};

  const RituIcon = birthRitu.name ? RITU_INFO[birthRitu.name]?.icon || Thermostat : Thermostat;
  const rituColor = birthRitu.name ? RITU_INFO[birthRitu.name]?.color || theme.palette.primary.main : theme.palette.primary.main;

  return (
    <Box sx={{ width: '100%' }}>
      <CosmicPageHeader
        title={hasDualResponse ? "Panchang Analysis" : "Birth Panchang"}
        subtitle={hasDualResponse ? "Birth Panchang & Today's Panchang" : "Complete Vedic Calendar Elements at Birth Time"}
        icon={<CalendarMonth />}
      />

      {/* Summary Card */}
      {summary.overall_quality && (
        <Card
          elevation={3}
          sx={{
            mb: 3,
            background: `linear-gradient(135deg, ${alpha(theme.palette.success.main, 0.1)} 0%, ${alpha(theme.palette.info.main, 0.05)} 100%)`,
            border: 2,
            borderColor: theme.palette.success.main,
          }}
        >
          <CardContent>
            <Typography variant="overline" color="text.secondary" fontWeight="bold">
              Overall Quality
            </Typography>
            <Typography variant="h5" fontWeight="bold" color="success.main" gutterBottom>
              {summary.overall_quality}
            </Typography>
            <Divider sx={{ my: 2 }} />
            <Grid container spacing={2}>
              {summary.best_time && (
                <Grid item xs={12} md={6}>
                  <Stack spacing={1}>
                    <Typography variant="caption" color="text.secondary" fontWeight="bold">
                      BEST TIME
                    </Typography>
                    <Chip
                      icon={<CheckCircle />}
                      label={summary.best_time}
                      color="success"
                      sx={{ fontWeight: 600 }}
                    />
                  </Stack>
                </Grid>
              )}
              {summary.avoid_times && summary.avoid_times.length > 0 && (
                <Grid item xs={12} md={6}>
                  <Stack spacing={1}>
                    <Typography variant="caption" color="text.secondary" fontWeight="bold">
                      AVOID TIMES
                    </Typography>
                    <Stack direction="row" spacing={0.5} flexWrap="wrap">
                      {summary.avoid_times.map((time: string, idx: number) => (
                        <Chip
                          key={idx}
                          icon={<Warning />}
                          label={time}
                          color="error"
                          size="small"
                          sx={{ mb: 0.5 }}
                        />
                      ))}
                    </Stack>
                  </Stack>
                </Grid>
              )}
            </Grid>
          </CardContent>
        </Card>
      )}

      {/* Birth Panchang Section */}
      {hasDualResponse && (
        <>
          <Typography variant="h5" fontWeight="bold" sx={{ mt: 3, mb: 2 }}>
            Birth Panchang
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
            Essential Vedic calendar elements at time of birth ({birthData.date})
          </Typography>
        </>
      )}

      {/* Main Panchang Elements Grid */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        {/* Tithi */}
        <Grid item xs={12} md={6} lg={4}>
          <Card elevation={2} sx={{ height: '100%' }}>
            <CardContent>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                <Circle sx={{ color: TITHI_COLORS[birthTithi.paksha] || theme.palette.primary.main }} />
                <Typography variant="h6" fontWeight="bold">
                  Tithi
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  (Lunar Day)
                </Typography>
              </Stack>
              
              <Typography variant="h5" fontWeight="bold" color="primary.main">
                {birthTithi.name || 'N/A'}
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {birthTithi.number && `#${birthTithi.number}`} • {birthTithi.paksha} Paksha
              </Typography>

              {(birthTithi.percentage !== undefined || birthTithi.balance_percentage !== undefined) && (
                <Box sx={{ mt: 2 }}>
                  <Stack direction="row" justifyContent="space-between" sx={{ mb: 0.5 }}>
                    <Typography variant="caption">Progress</Typography>
                    <Typography variant="caption" fontWeight="bold">
                      {(birthTithi.percentage || birthTithi.balance_percentage || 0).toFixed(1)}%
                    </Typography>
                  </Stack>
                  <LinearProgress
                    variant="determinate"
                    value={birthTithi.percentage || birthTithi.balance_percentage || 0}
                    sx={{
                      height: 8,
                      borderRadius: 4,
                      bgcolor: alpha(TITHI_COLORS[birthTithi.paksha] || theme.palette.primary.main, 0.2),
                      '& .MuiLinearProgress-bar': {
                        bgcolor: TITHI_COLORS[birthTithi.paksha] || theme.palette.primary.main,
                      },
                    }}
                  />
                </Box>
              )}

              <Divider sx={{ my: 2 }} />

              <Grid container spacing={1}>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Deity
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {birthTithi.deity || 'N/A'}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Lord
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {birthTithi.lord || 'N/A'}
                  </Typography>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Nakshatra */}
        <Grid item xs={12} md={6} lg={4}>
          <Card elevation={2} sx={{ height: '100%' }}>
            <CardContent>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                <Star sx={{ color: theme.palette.warning.main }} />
                <Typography variant="h6" fontWeight="bold">
                  Nakshatra
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  (Lunar Mansion)
                </Typography>
              </Stack>
              
              <Typography variant="h5" fontWeight="bold" color="warning.main">
                {birthNakshatra.name || 'N/A'}
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {birthNakshatra.number && `#${birthNakshatra.number}`} • Pada {birthNakshatra.pada || 1}
              </Typography>

              {birthNakshatra.percentage !== undefined && (
                <Box sx={{ mt: 2 }}>
                  <Stack direction="row" justifyContent="space-between" sx={{ mb: 0.5 }}>
                    <Typography variant="caption">Progress</Typography>
                    <Typography variant="caption" fontWeight="bold">
                      {birthNakshatra.percentage.toFixed(1)}%
                    </Typography>
                  </Stack>
                  <LinearProgress
                    variant="determinate"
                    value={birthNakshatra.percentage}
                    sx={{
                      height: 8,
                      borderRadius: 4,
                      bgcolor: alpha(theme.palette.warning.main, 0.2),
                      '& .MuiLinearProgress-bar': {
                        bgcolor: theme.palette.warning.main,
                      },
                    }}
                  />
                </Box>
              )}

              <Divider sx={{ my: 2 }} />

              <Grid container spacing={1}>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Deity
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {birthNakshatra.deity || 'N/A'}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Lord
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {birthNakshatra.lord || 'N/A'}
                  </Typography>
                </Grid>
              </Grid>

              {birthNakshatra.characteristics && (
                <Box sx={{ mt: 2 }}>
                  <Typography variant="caption" color="text.secondary">
                    Characteristics
                  </Typography>
                  <Typography variant="body2">
                    {birthNakshatra.characteristics}
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Vara (Weekday) */}
        <Grid item xs={12} md={6} lg={4}>
          <Card elevation={2} sx={{ height: '100%' }}>
            <CardContent>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                <CalendarMonth sx={{ color: theme.palette.info.main }} />
                <Typography variant="h6" fontWeight="bold">
                  Vara
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  (Weekday)
                </Typography>
              </Stack>
              
              <Typography variant="h5" fontWeight="bold" color="info.main">
                {birthVara.english || birthVara.day || 'N/A'}
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {birthVara.sanskrit || birthVara.sanskrit_name || 'N/A'}
              </Typography>

              <Divider sx={{ my: 2 }} />

              <Grid container spacing={1}>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Lord
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {birthVara.lord || 'N/A'}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Element
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {birthVara.element || 'N/A'}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Color
                  </Typography>
                  <Stack direction="row" spacing={0.5} alignItems="center">
                    <Box
                      sx={{
                        width: 16,
                        height: 16,
                        borderRadius: '50%',
                        bgcolor: birthVara.color?.toLowerCase() || 'gray',
                        border: '1px solid',
                        borderColor: 'divider',
                      }}
                    />
                    <Typography variant="body2" fontWeight="bold">
                      {birthVara.color || 'N/A'}
                    </Typography>
                  </Stack>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Deity
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {birthVara.deity || 'N/A'}
                  </Typography>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Yoga */}
        <Grid item xs={12} md={6} lg={4}>
          <Card elevation={2} sx={{ height: '100%' }}>
            <CardContent>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                <Star sx={{ color: NATURE_COLORS[birthYoga.nature] || theme.palette.secondary.main }} />
                <Typography variant="h6" fontWeight="bold">
                  Yoga
                </Typography>
              </Stack>
              
              <Typography variant="h5" fontWeight="bold" sx={{ color: NATURE_COLORS[birthYoga.nature] || theme.palette.secondary.main }}>
                {birthYoga.name || 'N/A'}
              </Typography>
              <Chip
                label={birthYoga.nature || 'Neutral'}
                size="small"
                sx={{
                  mt: 1,
                  bgcolor: alpha(NATURE_COLORS[birthYoga.nature] || theme.palette.secondary.main, 0.2),
                  color: NATURE_COLORS[birthYoga.nature] || theme.palette.secondary.main,
                  fontWeight: 600,
                }}
              />

              {birthYoga.description && (
                <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
                  {birthYoga.description}
                </Typography>
              )}

              {(birthYoga.suitable_for || birthYoga.avoid_for) && (
                <Box sx={{ mt: 2 }}>
                  {birthYoga.suitable_for && birthYoga.suitable_for.length > 0 && (
                    <Box sx={{ mb: 1 }}>
                      <Typography variant="caption" color="success.main" fontWeight="bold">
                        ✓ SUITABLE FOR
                      </Typography>
                      <Stack direction="row" spacing={0.5} flexWrap="wrap" sx={{ mt: 0.5 }}>
                        {birthYoga.suitable_for.slice(0, 2).map((item: string, idx: number) => (
                          <Chip key={idx} label={item} size="small" color="success" variant="outlined" sx={{ mb: 0.5 }} />
                        ))}
                      </Stack>
                    </Box>
                  )}

                  {birthYoga.avoid_for && birthYoga.avoid_for.length > 0 && (
                    <Box>
                      <Typography variant="caption" color="error.main" fontWeight="bold">
                        ✗ AVOID FOR
                      </Typography>
                      <Stack direction="row" spacing={0.5} flexWrap="wrap" sx={{ mt: 0.5 }}>
                        {birthYoga.avoid_for.slice(0, 2).map((item: string, idx: number) => (
                          <Chip key={idx} label={item} size="small" color="error" variant="outlined" sx={{ mb: 0.5 }} />
                        ))}
                      </Stack>
                    </Box>
                  )}
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Karana */}
        <Grid item xs={12} md={6} lg={4}>
          <Card elevation={2} sx={{ height: '100%' }}>
            <CardContent>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                <Schedule sx={{ color: theme.palette.secondary.main }} />
                <Typography variant="h6" fontWeight="bold">
                  Karana
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  (Half Tithi)
                </Typography>
              </Stack>
              
              <Typography variant="h5" fontWeight="bold" color="secondary.main">
                {birthKarana.name || 'N/A'}
              </Typography>
              <Chip
                label={birthKarana.nature || 'Movable'}
                size="small"
                sx={{
                  mt: 1,
                  bgcolor: alpha(theme.palette.secondary.main, 0.2),
                  color: theme.palette.secondary.main,
                  fontWeight: 600,
                }}
              />

              <Divider sx={{ my: 2 }} />

              <Grid container spacing={1}>
                <Grid item xs={6}>
                  <Typography variant="caption" color="text.secondary">
                    Deity
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {birthKarana.deity || 'N/A'}
                  </Typography>
                </Grid>
                {birthKarana.number && (
                  <Grid item xs={6}>
                    <Typography variant="caption" color="text.secondary">
                      Number
                    </Typography>
                    <Typography variant="body2" fontWeight="bold">
                      #{birthKarana.number}
                    </Typography>
                  </Grid>
                )}
              </Grid>

              {birthKarana.characteristics && (
                <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
                  {birthKarana.characteristics}
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Ritu & Masa */}
        <Grid item xs={12} md={6} lg={4}>
          <Card elevation={2} sx={{ height: '100%' }}>
            <CardContent>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                <RituIcon sx={{ color: rituColor }} />
                <Typography variant="h6" fontWeight="bold">
                  Ritu & Masa
                </Typography>
              </Stack>
              
              <Typography variant="h5" fontWeight="bold" sx={{ color: rituColor }}>
                {ritu.name || 'N/A'}
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {ritu.english} Season
              </Typography>

              <Divider sx={{ my: 2 }} />

              <Box sx={{ mb: 2 }}>
                <Typography variant="caption" color="text.secondary" fontWeight="bold">
                  LUNAR MONTH
                </Typography>
                <Typography variant="body1" fontWeight="bold">
                  {masa.name || 'N/A'}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  {masa.english_approximate}
                </Typography>
              </Box>

              {ritu.characteristics && (
                <Typography variant="body2" color="text.secondary">
                  {ritu.characteristics}
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Today's Panchang Section - only shown for dual responses */}
      {hasDualResponse && todayData && (
        <>
          <Divider sx={{ my: 4 }} />
          <Typography variant="h5" fontWeight="bold" sx={{ mt: 4, mb: 2 }}>
            Today's Panchang
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
            Complete Vedic calendar for today ({todayData.date}) with timings and auspicious periods
          </Typography>

          {/* Auspiciousness Summary */}
          {auspiciousInfo.level && (
            <Card
              elevation={3}
              sx={{
                mb: 3,
                background: `linear-gradient(135deg, ${alpha(theme.palette.success.main, 0.1)} 0%, ${alpha(theme.palette.info.main, 0.05)} 100%)`,
                border: 2,
                borderColor: theme.palette.success.main,
              }}
            >
              <CardContent>
                <Typography variant="overline" color="text.secondary" fontWeight="bold">
                  Overall Auspiciousness
                </Typography>
                <Typography variant="h5" fontWeight="bold" color="success.main" gutterBottom>
                  {auspiciousInfo.level}
                </Typography>
                {auspiciousInfo.recommendation && (
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    {auspiciousInfo.recommendation}
                  </Typography>
                )}
                {auspiciousInfo.reasons && auspiciousInfo.reasons.length > 0 && (
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="caption" color="text.secondary" fontWeight="bold" gutterBottom>
                      REASONS:
                    </Typography>
                    <Stack spacing={0.5} sx={{ mt: 1 }}>
                      {auspiciousInfo.reasons.map((reason: string, idx: number) => (
                        <Chip key={idx} label={reason} size="small" color="success" variant="outlined" />
                      ))}
                    </Stack>
                  </Box>
                )}
              </CardContent>
            </Card>
          )}

          {/* Today's Panchang Grid */}
          <Grid container spacing={3} sx={{ mb: 3 }}>
            {/* Today's Tithi */}
            <Grid item xs={12} md={6} lg={3}>
              <Card elevation={2} sx={{ height: '100%' }}>
                <CardContent>
                  <Typography variant="overline" color="text.secondary">Tithi</Typography>
                  <Typography variant="h6" fontWeight="bold" color="primary.main">
                    {todayTithi.name || 'N/A'}
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    {todayTithi.paksha} Paksha
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            {/* Today's Nakshatra */}
            <Grid item xs={12} md={6} lg={3}>
              <Card elevation={2} sx={{ height: '100%' }}>
                <CardContent>
                  <Typography variant="overline" color="text.secondary">Nakshatra</Typography>
                  <Typography variant="h6" fontWeight="bold" color="warning.main">
                    {todayNakshatra.name || 'N/A'}
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    Pada {todayNakshatra.pada || 1}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            {/* Today's Yoga */}
            <Grid item xs={12} md={6} lg={3}>
              <Card elevation={2} sx={{ height: '100%' }}>
                <CardContent>
                  <Typography variant="overline" color="text.secondary">Yoga</Typography>
                  <Typography variant="h6" fontWeight="bold" color="secondary.main">
                    {todayYoga.name || 'N/A'}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            {/* Today's Karana */}
            <Grid item xs={12} md={6} lg={3}>
              <Card elevation={2} sx={{ height: '100%' }}>
                <CardContent>
                  <Typography variant="overline" color="text.secondary">Karana</Typography>
                  <Typography variant="h6" fontWeight="bold" color="secondary.main">
                    {todayKarana.name || 'N/A'}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </>
      )}

      {/* Timing Details Accordions - only shown when we have timing data */}
      {((!hasDualResponse) || (rahukala.start || sunTiming.sunrise || abhijit.start)) && (
        <Paper elevation={2} sx={{ mb: 3 }}>
          {/* Inauspicious Periods */}
          {(rahukala.start || yamaganda.start || gulika.start) && (
            <Accordion>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Stack direction="row" spacing={2} alignItems="center">
              <Warning sx={{ color: theme.palette.error.main }} />
              <Box>
                <Typography variant="h6" fontWeight="bold">
                  Inauspicious Periods
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Times to avoid important activities
                </Typography>
              </Box>
            </Stack>
          </AccordionSummary>
          <AccordionDetails>
            <Grid container spacing={2}>
              {/* Rahu Kala */}
              <Grid item xs={12} md={4}>
                <Card variant="outlined" sx={{ bgcolor: alpha(theme.palette.error.main, 0.05) }}>
                  <CardContent>
                    <Typography variant="subtitle2" fontWeight="bold" color="error.main" gutterBottom>
                      Rahu Kala
                    </Typography>
                    <Stack spacing={1}>
                      <Box>
                        <Typography variant="caption" color="text.secondary">
                          Time
                        </Typography>
                        <Typography variant="body2" fontWeight="bold">
                          {rahukala.start} - {rahukala.end}
                        </Typography>
                      </Box>
                      {rahukala.duration_minutes && (
                        <Typography variant="caption" color="text.secondary">
                          Duration: {rahukala.duration_minutes} minutes
                        </Typography>
                      )}
                      {rahukala.avoid && (
                        <Box>
                          <Typography variant="caption" color="error.main" fontWeight="bold">
                            AVOID:
                          </Typography>
                          <List dense>
                            {rahukala.avoid.slice(0, 3).map((item: string, idx: number) => (
                              <ListItem key={idx} sx={{ py: 0 }}>
                                <ListItemIcon sx={{ minWidth: 24 }}>
                                  <Circle sx={{ fontSize: 6, color: 'error.main' }} />
                                </ListItemIcon>
                                <ListItemText
                                  primary={item}
                                  primaryTypographyProps={{ variant: 'caption' }}
                                />
                              </ListItem>
                            ))}
                          </List>
                        </Box>
                      )}
                    </Stack>
                  </CardContent>
                </Card>
              </Grid>

              {/* Yamaganda */}
              <Grid item xs={12} md={4}>
                <Card variant="outlined" sx={{ bgcolor: alpha(theme.palette.warning.main, 0.05) }}>
                  <CardContent>
                    <Typography variant="subtitle2" fontWeight="bold" color="warning.main" gutterBottom>
                      Yamaganda
                    </Typography>
                    <Stack spacing={1}>
                      <Box>
                        <Typography variant="caption" color="text.secondary">
                          Time
                        </Typography>
                        <Typography variant="body2" fontWeight="bold">
                          {yamaganda.start} - {yamaganda.end}
                        </Typography>
                      </Box>
                      {yamaganda.duration_minutes && (
                        <Typography variant="caption" color="text.secondary">
                          Duration: {yamaganda.duration_minutes} minutes
                        </Typography>
                      )}
                      {yamaganda.severity && (
                        <Chip
                          label={yamaganda.severity}
                          size="small"
                          color="warning"
                          sx={{ alignSelf: 'flex-start' }}
                        />
                      )}
                    </Stack>
                  </CardContent>
                </Card>
              </Grid>

              {/* Gulika */}
              <Grid item xs={12} md={4}>
                <Card variant="outlined" sx={{ bgcolor: alpha(theme.palette.grey[700], 0.05) }}>
                  <CardContent>
                    <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                      Gulika (Mandi)
                    </Typography>
                    <Stack spacing={1}>
                      <Box>
                        <Typography variant="caption" color="text.secondary">
                          Time
                        </Typography>
                        <Typography variant="body2" fontWeight="bold">
                          {gulika.start} - {gulika.end}
                        </Typography>
                      </Box>
                      {gulika.duration_minutes && (
                        <Typography variant="caption" color="text.secondary">
                          Duration: {gulika.duration_minutes} minutes
                        </Typography>
                      )}
                    </Stack>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </AccordionDetails>
            </Accordion>
          )}

        {/* Auspicious Period */}
        {abhijit.start && (
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMore />}>
            <Stack direction="row" spacing={2} alignItems="center">
              <CheckCircle sx={{ color: theme.palette.success.main }} />
              <Box>
                <Typography variant="h6" fontWeight="bold">
                  Auspicious Period
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Most favorable time
                </Typography>
              </Box>
            </Stack>
          </AccordionSummary>
          <AccordionDetails>
            <Card variant="outlined" sx={{ bgcolor: alpha(theme.palette.success.main, 0.05) }}>
              <CardContent>
                <Typography variant="subtitle2" fontWeight="bold" color="success.main" gutterBottom>
                  Abhijit Muhurta
                </Typography>
                <Stack spacing={2}>
                  <Box>
                    <Typography variant="caption" color="text.secondary">
                      Time
                    </Typography>
                    <Typography variant="h6" fontWeight="bold" color="success.main">
                      {abhijit.start} - {abhijit.end}
                    </Typography>
                    {abhijit.duration_minutes && (
                      <Typography variant="caption" color="text.secondary">
                        Duration: {abhijit.duration_minutes} minutes
                      </Typography>
                    )}
                  </Box>

                  {abhijit.nature && (
                    <Chip
                      label={abhijit.nature}
                      color="success"
                      sx={{ alignSelf: 'flex-start', fontWeight: 600 }}
                    />
                  )}

                  {abhijit.suitable_for && (
                    <Box>
                      <Typography variant="caption" color="success.main" fontWeight="bold" gutterBottom>
                        SUITABLE FOR:
                      </Typography>
                      <List dense>
                        {abhijit.suitable_for.map((item: string, idx: number) => (
                          <ListItem key={idx} sx={{ py: 0 }}>
                            <ListItemIcon sx={{ minWidth: 24 }}>
                              <CheckCircle sx={{ fontSize: 16, color: 'success.main' }} />
                            </ListItemIcon>
                            <ListItemText
                              primary={item}
                              primaryTypographyProps={{ variant: 'body2' }}
                            />
                          </ListItem>
                        ))}
                      </List>
                    </Box>
                  )}

                  {abhijit.note && (
                    <Paper sx={{ p: 1.5, bgcolor: alpha(theme.palette.info.main, 0.1) }}>
                      <Typography variant="caption" color="info.main" fontWeight="bold">
                        ℹ️ {abhijit.note}
                      </Typography>
                    </Paper>
                  )}
                </Stack>
              </CardContent>
            </Card>
          </AccordionDetails>
          </Accordion>
        )}

        {/* Celestial Timings */}
        {(sunTiming.sunrise || moonTiming.moonrise) && (
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMore />}>
            <Stack direction="row" spacing={2} alignItems="center">
              <WbSunny sx={{ color: theme.palette.warning.main }} />
              <Box>
                <Typography variant="h6" fontWeight="bold">
                  Celestial Timings
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Sun & Moon rise/set times
                </Typography>
              </Box>
            </Stack>
          </AccordionSummary>
          <AccordionDetails>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <Card variant="outlined" sx={{ bgcolor: alpha(theme.palette.warning.main, 0.05) }}>
                  <CardContent>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                      <WbSunny sx={{ color: theme.palette.warning.main }} />
                      <Typography variant="subtitle2" fontWeight="bold">
                        Sun Timing
                      </Typography>
                    </Stack>
                    <Grid container spacing={2}>
                      <Grid item xs={6}>
                        <Typography variant="caption" color="text.secondary">
                          Sunrise
                        </Typography>
                        <Typography variant="body1" fontWeight="bold">
                          {sunTiming.sunrise || 'N/A'}
                        </Typography>
                      </Grid>
                      <Grid item xs={6}>
                        <Typography variant="caption" color="text.secondary">
                          Sunset
                        </Typography>
                        <Typography variant="body1" fontWeight="bold">
                          {sunTiming.sunset || 'N/A'}
                        </Typography>
                      </Grid>
                      {sunTiming.day_length_hours && (
                        <Grid item xs={12}>
                          <Typography variant="caption" color="text.secondary">
                            Day Length: {sunTiming.day_length_hours.toFixed(1)} hours
                          </Typography>
                        </Grid>
                      )}
                    </Grid>
                  </CardContent>
                </Card>
              </Grid>

              <Grid item xs={12} md={6}>
                <Card variant="outlined" sx={{ bgcolor: alpha(theme.palette.info.main, 0.05) }}>
                  <CardContent>
                    <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 2 }}>
                      <NightsStay sx={{ color: theme.palette.info.main }} />
                      <Typography variant="subtitle2" fontWeight="bold">
                        Moon Timing
                      </Typography>
                    </Stack>
                    <Grid container spacing={2}>
                      <Grid item xs={6}>
                        <Typography variant="caption" color="text.secondary">
                          Moonrise
                        </Typography>
                        <Typography variant="body1" fontWeight="bold">
                          {moonTiming.moonrise || 'N/A'}
                        </Typography>
                      </Grid>
                      <Grid item xs={6}>
                        <Typography variant="caption" color="text.secondary">
                          Moonset
                        </Typography>
                        <Typography variant="body1" fontWeight="bold">
                          {moonTiming.moonset || 'N/A'}
                        </Typography>
                      </Grid>
                      {moonTiming.moon_visible_hours && (
                        <Grid item xs={12}>
                          <Typography variant="caption" color="text.secondary">
                            Visible: {moonTiming.moon_visible_hours.toFixed(1)} hours
                          </Typography>
                        </Grid>
                      )}
                    </Grid>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </AccordionDetails>
          </Accordion>
        )}

        {/* Additional Details */}
        {(pakshaDetails.current_paksha || ayana.name) && (
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMore />}>
            <Stack direction="row" spacing={2} alignItems="center">
              <Star sx={{ color: theme.palette.secondary.main }} />
              <Box>
                <Typography variant="h6" fontWeight="bold">
                  Additional Details
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Paksha, Ayana, and more
                </Typography>
              </Box>
            </Stack>
          </AccordionSummary>
          <AccordionDetails>
            <Grid container spacing={2}>
              {pakshaDetails.current_paksha && (
                <Grid item xs={12} md={6}>
                  <Card variant="outlined">
                    <CardContent>
                      <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                        Paksha Details
                      </Typography>
                      <Grid container spacing={1}>
                        <Grid item xs={6}>
                          <Typography variant="caption" color="text.secondary">
                            Current
                          </Typography>
                          <Typography variant="body2" fontWeight="bold">
                            {pakshaDetails.current_paksha}
                          </Typography>
                        </Grid>
                        {pakshaDetails.days_remaining && (
                          <Grid item xs={6}>
                            <Typography variant="caption" color="text.secondary">
                              Days Remaining
                            </Typography>
                            <Typography variant="body2" fontWeight="bold">
                              {pakshaDetails.days_remaining}
                            </Typography>
                          </Grid>
                        )}
                        {pakshaDetails.next_event && (
                          <Grid item xs={12}>
                            <Typography variant="caption" color="text.secondary">
                              Next Event
                            </Typography>
                            <Typography variant="body2" fontWeight="bold">
                              {pakshaDetails.next_event}
                            </Typography>
                          </Grid>
                        )}
                      </Grid>
                    </CardContent>
                  </Card>
                </Grid>
              )}

              {ayana.name && (
                <Grid item xs={12} md={6}>
                  <Card variant="outlined">
                    <CardContent>
                      <Typography variant="subtitle2" fontWeight="bold" gutterBottom>
                        Ayana (Solar Position)
                      </Typography>
                      <Typography variant="body1" fontWeight="bold" color="primary.main" gutterBottom>
                        {ayana.name}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {ayana.description}
                      </Typography>
                      {ayana.significance && (
                        <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                          {ayana.significance}
                        </Typography>
                      )}
                    </CardContent>
                  </Card>
                </Grid>
              )}
            </Grid>
          </AccordionDetails>
          </Accordion>
        )}
        </Paper>
      )}
    </Box>
  );
}
