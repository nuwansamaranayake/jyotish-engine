import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  TextField,
  Button,
  Grid,
  Typography,
  Chip,
  Stack,
  Collapse,
  IconButton
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  MyLocation as MyLocationIcon,
  Today as TodayIcon
} from '@mui/icons-material';
import type { BirthData } from '@/shared/types';
import type { TransitRequestParams, TransitLocation } from '../types/transit';
import { TransitLocationSearch } from './TransitLocationSearch';

interface TransitLocationPickerProps {
  birthData: BirthData;
  value: TransitRequestParams;
  onChange: (params: TransitRequestParams) => void;
}

export function TransitLocationPicker({ birthData, value, onChange }: TransitLocationPickerProps) {
  const [expanded, setExpanded] = useState(false);
  
  // Format current values for display
  const currentDate = value.transitDate || new Date().toISOString().split('T')[0];
  const currentTime = value.transitTime || new Date().toTimeString().slice(0, 5);
  const currentLocation = value.transitLocation || {
    latitude: birthData.latitude,
    longitude: birthData.longitude,
    timezone: birthData.timezone,
    locationName: birthData.location_name
  };

  const isUsingBirthLocation = 
    !value.transitLocation || 
    (value.transitLocation.latitude === birthData.latitude && 
     value.transitLocation.longitude === birthData.longitude);

  const isCurrentDateTime = !value.transitDate && !value.transitTime;

  const handleDateChange = (newDate: string) => {
    onChange({
      ...value,
      transitDate: newDate
    });
  };

  const handleTimeChange = (newTime: string) => {
    onChange({
      ...value,
      transitTime: newTime
    });
  };

  const handleLocationChange = (field: keyof TransitLocation, newValue: string | number) => {
    onChange({
      ...value,
      transitLocation: {
        ...currentLocation,
        [field]: newValue
      }
    });
  };

  const resetToNow = () => {
    onChange({
      ...value,
      transitDate: undefined,
      transitTime: undefined
    });
  };

  const resetToBirthLocation = () => {
    onChange({
      ...value,
      transitLocation: undefined
    });
  };

  return (
    <Card sx={{ mb: 3 }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
          <Typography variant="h6">
            Transit Parameters
          </Typography>
          <IconButton
            onClick={() => setExpanded(!expanded)}
            sx={{
              transform: expanded ? 'rotate(180deg)' : 'rotate(0deg)',
              transition: 'transform 0.3s'
            }}
          >
            <ExpandMoreIcon />
          </IconButton>
        </Box>

        {/* Summary chips when collapsed */}
        {!expanded && (
          <Stack direction="row" spacing={1} flexWrap="wrap">
            <Chip 
              label={isCurrentDateTime ? 'Current Date/Time' : `${currentDate} ${currentTime}`}
              color={isCurrentDateTime ? 'primary' : 'default'}
              size="small"
            />
            <Chip 
              label={isUsingBirthLocation ? 'Birth Location' : 'Custom Location'}
              color={isUsingBirthLocation ? 'primary' : 'default'}
              size="small"
            />
            {!isUsingBirthLocation && currentLocation.locationName && (
              <Chip 
                label={currentLocation.locationName}
                size="small"
                variant="outlined"
              />
            )}
          </Stack>
        )}

        {/* Expanded form */}
        <Collapse in={expanded}>
          <Box sx={{ mt: 2 }}>
            <Grid container spacing={2}>
              {/* Date & Time */}
              <Grid item xs={12}>
                <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>
                  Date & Time
                </Typography>
              </Grid>
              
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Transit Date"
                  type="date"
                  value={currentDate}
                  onChange={(e) => handleDateChange(e.target.value)}
                  InputLabelProps={{ shrink: true }}
                  size="small"
                />
              </Grid>
              
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Transit Time"
                  type="time"
                  value={currentTime}
                  onChange={(e) => handleTimeChange(e.target.value)}
                  InputLabelProps={{ shrink: true }}
                  size="small"
                />
              </Grid>

              <Grid item xs={12}>
                <Button
                  startIcon={<TodayIcon />}
                  onClick={resetToNow}
                  disabled={isCurrentDateTime}
                  size="small"
                >
                  Reset to Current Date/Time
                </Button>
              </Grid>

              {/* Location */}
              <Grid item xs={12} sx={{ mt: 2 }}>
                <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>
                  Location
                </Typography>
                <Typography variant="caption" color="text.secondary" display="block" gutterBottom>
                  Important for accurate Moon house positions (~13°/day movement)
                </Typography>
              </Grid>

              <Grid item xs={12}>
                <TransitLocationSearch
                  value={currentLocation}
                  onChange={(location) => onChange({ ...value, transitLocation: location })}
                />
              </Grid>

              {currentLocation.locationName && (
                <Grid item xs={12}>
                  <Chip
                    label={`${currentLocation.locationName} • ${currentLocation.latitude.toFixed(4)}°, ${currentLocation.longitude.toFixed(4)}° • ${currentLocation.timezone}`}
                    onDelete={resetToBirthLocation}
                    color={isUsingBirthLocation ? 'primary' : 'default'}
                    sx={{ maxWidth: '100%' }}
                  />
                </Grid>
              )}

              <Grid item xs={12}>
                <Button
                  startIcon={<MyLocationIcon />}
                  onClick={resetToBirthLocation}
                  disabled={isUsingBirthLocation}
                  size="small"
                >
                  Reset to Birth Location
                </Button>
              </Grid>
            </Grid>
          </Box>
        </Collapse>
      </CardContent>
    </Card>
  );
}
