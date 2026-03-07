import { Box, Typography, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow } from '@mui/material';

interface DashaData {
  current?: {
    mahadasha?: { planet: string; start: string; end: string };
    antardasha?: { planet: string; start: string; end: string };
    pratyantardasha?: { planet: string };
  };
  mahadashas?: Array<{
    planet: string;
    start_date: string;
    end_date: string;
  }>;
}

interface Props {
  data: DashaData;
}

export function DashasDisplay({ data }: Props) {
  return (
    <Box>
      {/* Current Period */}
      {data.current && (
        <Paper elevation={1} sx={{ p: 2, mb: 3, bgcolor: 'primary.light' }}>
          <Typography variant="h6" gutterBottom>Current Dasha Period</Typography>
          {data.current.mahadasha && (
            <Typography>Mahadasha: {data.current.mahadasha.planet}</Typography>
          )}
          {data.current.antardasha && (
            <Typography>Antardasha: {data.current.antardasha.planet}</Typography>
          )}
          {data.current.pratyantardasha && (
            <Typography>Pratyantardasha: {data.current.pratyantardasha.planet}</Typography>
          )}
        </Paper>
      )}

      {/* Mahadasha Timeline */}
      {data.mahadashas && (
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow sx={{ bgcolor: 'action.hover' }}>
                <TableCell><strong>Mahadasha</strong></TableCell>
                <TableCell><strong>Start Date</strong></TableCell>
                <TableCell><strong>End Date</strong></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {data.mahadashas.map((dasha, index) => (
                <TableRow key={index}>
                  <TableCell>{dasha.planet}</TableCell>
                  <TableCell>{dasha.start_date}</TableCell>
                  <TableCell>{dasha.end_date}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Box>
  );
}
