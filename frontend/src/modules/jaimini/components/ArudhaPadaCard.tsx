import {
  Card,
  CardContent,
  CardHeader,
  Typography,
  Chip,
  Box,
  Divider
} from '@mui/material';
import InfoIcon from '@mui/icons-material/Info';
import HomeIcon from '@mui/icons-material/Home';
import VisibilityIcon from '@mui/icons-material/Visibility';
import type { ArudhaPada } from '../types/arudha';

interface Props {
  arudhaKey: string;
  arudhaData: ArudhaPada;
}

export function ArudhaPadaCard({ arudhaKey, arudhaData }: Props) {
  // Get color based on Arudha type
  const getColor = (key: string): 'primary' | 'secondary' | 'success' | 'default' => {
    if (key === 'AL') return 'primary';
    if (key === 'A10') return 'secondary';
    if (key === 'A12') return 'success';
    return 'default';
  };

  return (
    <Card>
      <CardHeader
        title={arudhaData.name}
        subheader={arudhaKey}
        avatar={<InfoIcon color={getColor(arudhaKey)} />}
      />
      <CardContent>
        {/* Signification */}
        <Box sx={{ mb: 2 }}>
          <Typography variant="caption" color="text.secondary">
            Life Area
          </Typography>
          <Typography variant="body1" fontWeight="medium">
            {arudhaData.signification}
          </Typography>
        </Box>

        <Divider sx={{ my: 2 }} />

        {/* Original House */}
        <Box sx={{ mb: 2 }}>
          <Typography variant="caption" color="text.secondary" display="flex" alignItems="center">
            <HomeIcon fontSize="small" sx={{ mr: 0.5 }} />
            Actual House (Reality)
          </Typography>
          <Typography variant="h6">
            {arudhaData.house_number}
          </Typography>
        </Box>

        <Divider sx={{ my: 2 }} />

        {/* Arudha Pada Location */}
        <Box sx={{ mb: 2 }}>
          <Typography variant="caption" color="text.secondary" display="flex" alignItems="center">
            <VisibilityIcon fontSize="small" sx={{ mr: 0.5 }} />
            Arudha Pada (Manifestation)
          </Typography>
          <Typography variant="h6">
            House {arudhaData.arudha_pada_house}
          </Typography>
          <Box sx={{ mt: 1 }}>
            <Chip
              label={arudhaData.arudha_pada_sign}
              color={getColor(arudhaKey)}
              sx={{ mr: 1 }}
            />
            <Chip
              label={`Lord: ${arudhaData.arudha_pada_lord}`}
              variant="outlined"
              size="small"
            />
          </Box>
        </Box>

        {arudhaData.planets_in_arudha.length > 0 && (
          <>
            <Divider sx={{ my: 2 }} />
            <Box sx={{ mb: 2 }}>
              <Typography variant="caption" color="text.secondary">
                Planets Influencing Arudha
              </Typography>
              <Box sx={{ mt: 1 }}>
                {arudhaData.planets_in_arudha.map((planet) => (
                  <Chip
                    key={planet}
                    label={planet}
                    size="small"
                    sx={{ mr: 0.5, mb: 0.5 }}
                  />
                ))}
              </Box>
            </Box>
          </>
        )}

        <Divider sx={{ my: 2 }} />

        {/* Interpretation */}
        <Box>
          <Typography variant="caption" color="text.secondary" gutterBottom>
            Interpretation
          </Typography>
          <Typography variant="body2">
            {arudhaData.interpretation}
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
}
