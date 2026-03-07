import { Paper, Typography, Table, TableHead, TableRow, TableCell, TableBody, Chip, Stack } from '@mui/material';

type PlanetInBhava = {
  planet: string;
  bhava_strength: number;
  strength_level: string;
  retrograde: boolean;
};

type BhavaInfo = {
  house_number: number;
  sign: string;
  lord: string;
  cusp_degree: number;
  bhava_madhya: number;
  planets: PlanetInBhava[];
};

type BhavaChart = {
  house_system: string;
  ascendant_degree: number;
  houses: BhavaInfo[];
  strongest_houses?: number[];
  empty_houses?: number[];
};

export function BhavaChartCard({ data }: { data: BhavaChart }) {
  return (
    <Paper elevation={2} sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Bhava Chart ({data.house_system.replace('_', ' ')})
      </Typography>
      <Typography variant="body2" color="text.secondary" gutterBottom>
        Ascendant degree used: {data.ascendant_degree.toFixed(2)}°
      </Typography>

      <Table size="small">
        <TableHead>
          <TableRow sx={{ bgcolor: 'action.hover' }}>
            <TableCell>House</TableCell>
            <TableCell>Sign / Lord</TableCell>
            <TableCell>Bhava Madhya</TableCell>
            <TableCell>Planets</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {data.houses.map((house) => (
            <TableRow key={house.house_number}>
              <TableCell>
                <Chip label={house.house_number} size="small" color="primary" />
              </TableCell>
              <TableCell>
                <div><strong>{house.sign}</strong></div>
                <Typography variant="caption" color="text.secondary">Lord: {house.lord}</Typography>
              </TableCell>
              <TableCell>
                <Typography variant="body2">{house.bhava_madhya.toFixed(2)}°</Typography>
                <Typography variant="caption" color="text.secondary">Cusp {house.cusp_degree.toFixed(2)}°</Typography>
              </TableCell>
              <TableCell>
                {house.planets.length === 0 ? (
                  <Typography variant="caption" color="text.secondary">None</Typography>
                ) : (
                  <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
                    {house.planets.map((p) => (
                      <Chip
                        key={p.planet}
                        label={`${p.planet} (${p.bhava_strength.toFixed(0)}%)`}
                        color={
                          p.strength_level === 'Very Strong' ? 'success' :
                          p.strength_level === 'Strong' ? 'primary' :
                          p.strength_level === 'Moderate' ? 'warning' : 'default'
                        }
                        variant="outlined"
                        size="small"
                      />
                    ))}
                  </Stack>
                )}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Paper>
  );
}
