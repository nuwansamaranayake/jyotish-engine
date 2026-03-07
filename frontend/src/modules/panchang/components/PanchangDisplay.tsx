import { Box, Grid, Card, CardContent, Typography } from '@mui/material';

interface PanchangData {
  tithi?: { name: string; paksha?: string };
  nakshatra?: { name: string; pada?: number };
  yoga?: { name: string };
  karana?: { name: string };
  vara?: { name: string; day?: string };
}

interface Props {
  data: PanchangData;
}

export function PanchangDisplay({ data }: Props) {
  return (
    <Grid container spacing={2}>
      {data.tithi && (
        <Grid item xs={12} sm={6} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">Tithi</Typography>
              <Typography variant="h5">{data.tithi.name}</Typography>
              {data.tithi.paksha && (
                <Typography variant="caption" color="text.secondary">{data.tithi.paksha}</Typography>
              )}
            </CardContent>
          </Card>
        </Grid>
      )}
      
      {data.nakshatra && (
        <Grid item xs={12} sm={6} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">Nakshatra</Typography>
              <Typography variant="h5">{data.nakshatra.name}</Typography>
              {data.nakshatra.pada && (
                <Typography variant="caption" color="text.secondary">Pada: {data.nakshatra.pada}</Typography>
              )}
            </CardContent>
          </Card>
        </Grid>
      )}
      
      {data.yoga && (
        <Grid item xs={12} sm={6} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">Yoga</Typography>
              <Typography variant="h5">{data.yoga.name}</Typography>
            </CardContent>
          </Card>
        </Grid>
      )}
      
      {data.karana && (
        <Grid item xs={12} sm={6} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">Karana</Typography>
              <Typography variant="h5">{data.karana.name}</Typography>
            </CardContent>
          </Card>
        </Grid>
      )}
      
      {data.vara && (
        <Grid item xs={12} sm={6} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" color="primary">Vara (Day)</Typography>
              <Typography variant="h5">{data.vara.name || data.vara.day}</Typography>
            </CardContent>
          </Card>
        </Grid>
      )}
    </Grid>
  );
}
