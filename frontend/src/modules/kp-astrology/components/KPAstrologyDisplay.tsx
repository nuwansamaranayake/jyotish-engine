import { Box, Typography, Grid, Card, CardContent, Table, TableBody, TableCell, TableContainer, TableHead, TableRow } from '@mui/material';

interface KPAstrologyDisplayProps {
  data: any;
}

export function KPAstrologyDisplay({ data }: KPAstrologyDisplayProps) {
  const analysis = data.analysis || data;

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        KP Astrology Analysis
      </Typography>
      
      <Grid container spacing={3}>
        {/* Cusps */}
        {analysis.cusps && (
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  House Cusps
                </Typography>
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>House</TableCell>
                        <TableCell>Cusp</TableCell>
                        <TableCell>Sign Lord</TableCell>
                        <TableCell>Star Lord</TableCell>
                        <TableCell>Sub Lord</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {(Array.isArray(analysis.cusps) ? analysis.cusps : Object.values(analysis.cusps)).map((cusp: any, idx: number) => (
                        <TableRow key={idx}>
                          <TableCell>{idx + 1}</TableCell>
                          <TableCell>{cusp.degree || cusp.longitude || 'N/A'}</TableCell>
                          <TableCell>{cusp.sign_lord || cusp.signLord || 'N/A'}</TableCell>
                          <TableCell>{cusp.star_lord || cusp.starLord || 'N/A'}</TableCell>
                          <TableCell>{cusp.sub_lord || cusp.subLord || 'N/A'}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Ruling Planets */}
        {analysis.ruling_planets && (
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Ruling Planets
                </Typography>
                <Typography variant="body2" component="pre" sx={{ whiteSpace: 'pre-wrap' }}>
                  {JSON.stringify(analysis.ruling_planets, null, 2)}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* General Analysis */}
        {!analysis.cusps && !analysis.ruling_planets && (
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="body2" component="pre" sx={{ whiteSpace: 'pre-wrap', overflow: 'auto' }}>
                  {JSON.stringify(analysis, null, 2)}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}
      </Grid>
    </Box>
  );
}
