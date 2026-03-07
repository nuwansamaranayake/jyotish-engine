import { useState } from 'react';
import {
  TextField,
  Button,
  Box,
  List,
  ListItem,
  ListItemText,
  Paper,
  CircularProgress,
  InputAdornment,
} from '@mui/material';
import { Search as SearchIcon } from '@mui/icons-material';
import { geocodingService } from '@/services/geocoding/openstreetmap';

interface Location {
  displayName: string;
  lat: number;
  lon: number;
  city?: string;
  country?: string;
  timezone: string;
}

interface Props {
  onSelect: (location: {
    name: string;
    latitude: number;
    longitude: number;
    timezone: string;
  }) => void;
}

export function LocationSearch({ onSelect }: Props) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Location[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  const handleSearch = async () => {
    if (!query.trim()) {
      setError('Please enter a location');
      return;
    }
    
    setLoading(true);
    setError('');
    setResults([]);
    
    try {
      const locations = await geocodingService.search(query);
      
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
  
  const handleSelect = (location: Location) => {
    // Use the timezone already resolved in search results (with country code).
    // Do NOT re-resolve — getTimezone(lat,lon) loses the country code
    // and returns wrong results for Adelaide, Perth, etc.
    onSelect({
      name: location.displayName,
      latitude: location.lat,
      longitude: location.lon,
      timezone: location.timezone,
    });
    
    setResults([]);
    setQuery(location.displayName);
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
        label="Location"
        placeholder="City, Country (e.g., London, UK)"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        onKeyPress={handleKeyPress}
        error={!!error}
        helperText={error || 'Enter location and click Search (or press Enter)'}
        InputProps={{
          endAdornment: (
            <InputAdornment position="end">
              <Button
                variant="contained"
                onClick={handleSearch}
                disabled={loading || !query.trim()}
                startIcon={loading ? <CircularProgress size={20} /> : <SearchIcon />}
              >
                {loading ? 'Searching...' : 'Search'}
              </Button>
            </InputAdornment>
          ),
        }}
      />
      
      {results.length > 0 && (
        <Paper elevation={3} sx={{ mt: 2, maxHeight: 400, overflow: 'auto' }}>
          <List>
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
                  primary={location.displayName}
                  secondary={`Lat: ${location.lat.toFixed(4)}, Lon: ${location.lon.toFixed(4)}`}
                />
              </ListItem>
            ))}
          </List>
        </Paper>
      )}
    </Box>
  );
}
