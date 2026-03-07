import { Box, Typography, Card, CardContent } from '@mui/material';

interface NadiAstrologyDisplayProps {
  data: any;
}

export function NadiAstrologyDisplay({ data }: NadiAstrologyDisplayProps) {
  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Nadi Astrology Analysis
      </Typography>
      <Card>
        <CardContent>
          <Typography variant="body2" component="pre" sx={{ whiteSpace: 'pre-wrap', overflow: 'auto' }}>
            {JSON.stringify(data.analysis || data, null, 2)}
          </Typography>
        </CardContent>
      </Card>
    </Box>
  );
}
