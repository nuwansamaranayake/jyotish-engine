import { useState } from 'react';
import {
  TextField,
  Box,
  List,
  ListItem,
  ListItemText,
  Paper,
  CircularProgress,
  InputAdornment,
  IconButton,
  Typography,
} from '@mui/material';
import { Search as SearchIcon, Clear as ClearIcon } from '@mui/icons-material';
import { geocodingService } from '@/services/geocoding';
import type { TransitLocation } from '../types/transit';

interface TransitLocationSearchProps {
  value: TransitLocation;
  onChange: (location: TransitLocation) => void;
}

export function TransitLocationSearch({ value, onChange }: TransitLocationSearchProps) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSearch = async () => {
    if (!query.trim() || query.length < 3) {
      setError('Please enter at least 3 characters');
      return;
    }

    setLoading(true);
    setError('');
    setResults([]);

    try {
      const locations = await geocodingService.searchLocations(query);
      
      if (locations.length === 0) {
        setError('No locations found. Try a different search term.');
      } else {
        setResults(locations);
      }
    } catch (err) {
      setError('Search failed. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelect = (location: any) => {
    onChange({
      latitude: location.latitude,
      longitude: location.longitude,
      timezone: location.timezone,
      locationName: location.name
    });
    
    setResults([]);
    setQuery(location.name);
  };

  const handleClear = () => {
    setQuery('');
    setResults([]);
    setError('');
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  return (
    <Box>
      <TextField
        fullWidth
        label="Search Location"
        placeholder="City, Country (e.g., New York, USA)"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onKeyPress={handleKeyPress}
        error={!!error}
        helperText={error || 'Enter location and press Enter or click Search'}
        size="small"
        InputProps={{
          endAdornment: (
            <InputAdornment position="end">
              {query && (
                <IconButton size="small" onClick={handleClear} edge="end" sx={{ mr: 0.5 }}>
                  <ClearIcon fontSize="small" />
                </IconButton>
              )}
              <IconButton
                onClick={handleSearch}
                disabled={loading || !query.trim()}
                edge="end"
              >
                {loading ? <CircularProgress size={20} /> : <SearchIcon />}
              </IconButton>
            </InputAdornment>
          ),
        }}
      />

      {results.length > 0 && (
        <Paper elevation={3} sx={{ mt: 1, maxHeight: 300, overflow: 'auto' }}>
          <List dense>
            {results.map((location, index) => (
              <ListItem
                key={index}
                button
                onClick={() => handleSelect(location)}
                sx={{
                  '&:hover': {
                    bgcolor: 'action.hover',
                  },
                }}
              >
                <ListItemText
                  primary={location.name}
                  secondary={
                    <Typography variant="caption" component="span" color="text.secondary">
                      {location.latitude.toFixed(4)}°, {location.longitude.toFixed(4)}° • {location.timezone}
                    </Typography>
                  }
                />
              </ListItem>
            ))}
          </List>
        </Paper>
      )}
    </Box>
  );
}
