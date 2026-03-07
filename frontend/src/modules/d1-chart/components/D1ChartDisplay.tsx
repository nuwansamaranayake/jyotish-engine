import {
  Box,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
} from '@mui/material';

interface Planet {
  planet: string;
  longitude: number;
  longitude_in_rashi: number;
  sign: string;
  house: number;
  nakshatra: {
    name: string;
    pada: number;
  };
  is_retrograde: boolean;
  dignity: string;
}

interface D1ChartData {
  ascendant: number;
  ascendant_sign: string;
  planets: Planet[];
}

interface Props {
  data: D1ChartData;
}

export function D1ChartDisplay({ data }: Props) {
  const getDignityColor = (dignity: string) => {
    switch (dignity) {
      case 'Exalted': return 'success';
      case 'Debilitated': return 'error';
      case 'Own Sign': return 'primary';
      case 'Moolatrikona': return 'warning';
      default: return 'default';
    }
  };

  return (
    <Box>
      {/* Ascendant Info */}
      <Paper elevation={1} sx={{ p: 2, mb: 3, bgcolor: 'primary.main', color: 'white' }}>
        <Typography variant="h6">
          Ascendant: {data.ascendant_sign} ({data.ascendant.toFixed(2)}°)
        </Typography>
      </Paper>

      {/* Planetary Positions Table */}
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow sx={{ bgcolor: 'action.hover' }}>
              <TableCell><strong>Planet</strong></TableCell>
              <TableCell><strong>Sign</strong></TableCell>
              <TableCell><strong>House</strong></TableCell>
              <TableCell><strong>Degree</strong></TableCell>
              <TableCell><strong>Nakshatra</strong></TableCell>
              <TableCell><strong>Dignity</strong></TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {data.planets.map((planet) => (
              <TableRow key={planet.planet}>
                <TableCell>
                  {planet.planet}
                  {planet.is_retrograde && (
                    <Chip label="R" size="small" color="error" sx={{ ml: 1 }} />
                  )}
                </TableCell>
                <TableCell>{planet.sign}</TableCell>
                <TableCell>
                  <Chip label={planet.house} size="small" color="primary" />
                </TableCell>
                <TableCell>{planet.longitude_in_rashi.toFixed(2)}°</TableCell>
                <TableCell>
                  {planet.nakshatra.name} ({planet.nakshatra.pada})
                </TableCell>
                <TableCell>
                  <Chip 
                    label={planet.dignity} 
                    size="small" 
                    color={getDignityColor(planet.dignity) as any}
                  />
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );
}
