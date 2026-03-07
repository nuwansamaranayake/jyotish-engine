import { Box, Typography, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip } from '@mui/material';

interface TransitsDisplayProps {
  data: any;
}

export function TransitsDisplay({ data }: TransitsDisplayProps) {
  const transits = data.transits || data.current_transits || [];

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Current Planetary Transits
      </Typography>
      
      <TableContainer>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Planet</TableCell>
              <TableCell>Current Sign</TableCell>
              <TableCell>Degree</TableCell>
              <TableCell>House</TableCell>
              <TableCell>Effect</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {transits.map((transit: any, index: number) => (
              <TableRow key={index}>
                <TableCell>
                  <Typography fontWeight="medium">{transit.planet}</Typography>
                </TableCell>
                <TableCell>{transit.sign || transit.current_sign}</TableCell>
                <TableCell>{transit.degree?.toFixed(2) || transit.longitude?.toFixed(2)}°</TableCell>
                <TableCell>{transit.house || transit.transiting_house}</TableCell>
                <TableCell>
                  {transit.effect && (
                    <Chip 
                      label={transit.effect} 
                      size="small"
                      color={transit.effect === 'beneficial' ? 'success' : transit.effect === 'challenging' ? 'warning' : 'default'}
                    />
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {data.aspects && (
        <Box sx={{ mt: 3 }}>
          <Typography variant="h6" gutterBottom>
            Current Aspects
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {JSON.stringify(data.aspects, null, 2)}
          </Typography>
        </Box>
      )}
    </Box>
  );
}
