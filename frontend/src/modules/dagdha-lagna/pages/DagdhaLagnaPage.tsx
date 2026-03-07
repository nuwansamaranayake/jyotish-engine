import { Container, Paper, CircularProgress, Alert, Box, Typography, Grid, Card, CardContent, Chip } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import { Navigate } from 'react-router-dom';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import { dagdhaLagnaAPI } from '@/services/api';
import { CosmicPageHeader } from '@/shared/components/CosmicPageHeader';
import { Event } from '@mui/icons-material';

export default function DagdhaLagnaPage() {
  const { birthData } = useBirthData();

  if (!birthData) {
    return <Navigate to="/birth-data" />;
  }

  const { data: todayData } = useQuery({
    queryKey: ['dagdha-today', birthData.latitude, birthData.longitude],
    queryFn: () => dagdhaLagnaAPI.getTodayStatus(birthData.latitude, birthData.longitude),
    staleTime: 1000 * 60 * 60, // 1 hour
  });

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      <CosmicPageHeader
        title="Dagdha Lagna"
        subtitle="Burnt Ascendant - Muhurta Analysis"
        icon={<Event />}
        userName={birthData.name}
      />

      {/* Today's Status */}
      {todayData && (
        <Paper sx={{ p: 3, mb: 3 }}>
          <Typography variant="h6" gutterBottom>
            Today's Dagdha Status
          </Typography>
          <Alert severity="info" sx={{ mb: 2 }}>
            {todayData.weekday} - Avoid {todayData.dagdha_sign_today} ascendant today
          </Alert>
          <Grid container spacing={2}>
            <Grid item xs={12} md={4}>
              <Card variant="outlined">
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    Date
                  </Typography>
                  <Typography variant="h6">
                    {new Date(todayData.date).toLocaleDateString()}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {todayData.weekday}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card variant="outlined" sx={{ bgcolor: 'error.50' }}>
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    Dagdha Sign Today
                  </Typography>
                  <Typography variant="h6" color="error.main">
                    {todayData.dagdha_sign_today}
                  </Typography>
                  <Chip label="Avoid" color="error" size="small" sx={{ mt: 1 }} />
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card variant="outlined" sx={{ bgcolor: 'success.50' }}>
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    Safe Signs Today
                  </Typography>
                  <Typography variant="body2">
                    {todayData.safe_signs?.slice(0, 3).join(', ')}...
                  </Typography>
                  <Chip label="Choose These" color="success" size="small" sx={{ mt: 1 }} />
                </CardContent>
              </Card>
            </Grid>
          </Grid>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
            Recommendation: {todayData.recommendation}
          </Typography>
        </Paper>
      )}

      {/* Dagdha Reference */}
      <Paper sx={{ p: 3 }}>
        <Typography variant="h6" gutterBottom>
          Dagdha Lagna Combinations
        </Typography>
        <Typography variant="body2" color="text.secondary" paragraph>
          Dagdha means "burnt" - certain weekday + ascendant combinations are considered inauspicious
          for starting new ventures in Vedic Muhurta.
        </Typography>
        <Grid container spacing={1}>
          {[
            { day: 'Sunday', sign: 'Libra' },
            { day: 'Monday', sign: 'Scorpio' },
            { day: 'Tuesday', sign: 'Leo' },
            { day: 'Wednesday', sign: 'Sagittarius' },
            { day: 'Thursday', sign: 'Capricorn' },
            { day: 'Friday', sign: 'Virgo' },
            { day: 'Saturday', sign: 'Pisces' },
          ].map((combo) => (
            <Grid item xs={12} sm={6} md={4} lg={3} key={combo.day}>
              <Card variant="outlined" sx={{ bgcolor: 'warning.50' }}>
                <CardContent sx={{ py: 1.5 }}>
                  <Typography variant="body2" fontWeight="bold">
                    {combo.day}
                  </Typography>
                  <Typography variant="caption" color="error.main">
                    {combo.sign} (Avoid)
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </Paper>

      {/* Usage Guidelines */}
      <Paper sx={{ p: 3, mt: 3 }}>
        <Typography variant="h6" gutterBottom>
          When to Avoid Dagdha Lagna
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <Card variant="outlined" sx={{ bgcolor: 'error.50' }}>
              <CardContent>
                <Typography variant="subtitle2" color="error.main" gutterBottom>
                  Activities to Avoid
                </Typography>
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  <li><Typography variant="body2">Marriage ceremonies</Typography></li>
                  <li><Typography variant="body2">Business launches</Typography></li>
                  <li><Typography variant="body2">Important purchases</Typography></li>
                  <li><Typography variant="body2">Starting education</Typography></li>
                  <li><Typography variant="body2">Long journeys</Typography></li>
                </ul>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={6}>
            <Card variant="outlined" sx={{ bgcolor: 'success.50' }}>
              <CardContent>
                <Typography variant="subtitle2" color="success.main" gutterBottom>
                  Activities that Can be Done
                </Typography>
                <ul style={{ margin: 0, paddingLeft: 20 }}>
                  <li><Typography variant="body2">Demolition work</Typography></li>
                  <li><Typography variant="body2">Debt repayment</Typography></li>
                  <li><Typography variant="body2">Medical treatment</Typography></li>
                  <li><Typography variant="body2">Breaking old patterns</Typography></li>
                  <li><Typography variant="body2">Spiritual practices</Typography></li>
                </ul>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Paper>

      {/* Cancellation (Dagdha Yoga Bhanga) */}
      <Paper sx={{ p: 3, mt: 3 }}>
        <Typography variant="h6" gutterBottom>
          Dagdha Yoga Bhanga (Cancellation)
        </Typography>
        <Alert severity="info">
          When Moon is in the same sign as the ascendant, Dagdha is cancelled or significantly reduced.
          This is called Dagdha Yoga Bhanga.
        </Alert>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
          If you must perform an important activity during Dagdha Lagna, check if Moon is in the same
          sign as the ascendant. If yes, the inauspiciousness is nullified.
        </Typography>
      </Paper>

      {/* Metadata */}
      <Paper sx={{ p: 2, mt: 3, bgcolor: 'grey.50' }}>
        <Typography variant="caption" color="text.secondary">
          Based on classical Muhurta texts | Location: {birthData.location_name}
        </Typography>
      </Paper>
    </Container>
  );
}
