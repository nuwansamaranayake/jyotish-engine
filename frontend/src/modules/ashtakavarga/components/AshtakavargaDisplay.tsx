import { Box, Typography, Card, CardContent } from '@mui/material';

interface AshtakavargaDisplayProps {
  data: any;
}

export function AshtakavargaDisplay({ data }: AshtakavargaDisplayProps) {
  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Ashtakavarga Chart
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
