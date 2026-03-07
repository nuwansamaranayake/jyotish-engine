import { useState, useEffect, useMemo } from 'react';
import {
  TextField,
  Button,
  Box,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Paper,
  Typography,
  Alert,
  CircularProgress,
} from '@mui/material';
import { Save as SaveIcon } from '@mui/icons-material';
import { LocationSearch } from './LocationSearch';
import { profilesAPI } from '../api/profiles';
import { isValidIANATimezone, formatTimezoneDisplay } from '@/services/geocoding/timezone-resolver';
import type { BirthData } from '@/shared/types';

interface Props {
  onSubmit: (data: BirthData) => void;
  initialData?: Partial<BirthData>;
}

// Map stored values to display values
const normalizeAyanamsa = (value?: string): string => {
  if (!value) return 'Lahiri';
  const upper = value.toUpperCase();
  if (upper === 'LAHIRI') return 'Lahiri';
  if (upper === 'RAMAN') return 'Raman';
  if (upper === 'KP') return 'KP';
  if (upper === 'YUKTESHWAR') return 'Yukteshwar';
  return 'Lahiri';
};

const normalizeHouseSystem = (value?: string): string => {
  if (!value) return 'Whole Sign';
  const upper = value.toUpperCase();
  if (upper === 'W' || upper === 'WHOLE SIGN' || upper === 'WHOLE_SIGN') return 'Whole Sign';
  if (upper === 'E' || upper === 'EQUAL HOUSE' || upper === 'EQUAL_HOUSE') return 'Equal House';
  if (upper === 'P' || upper === 'PLACIDUS') return 'Placidus';
  return 'Whole Sign';
};

export function BirthDataForm({ onSubmit, initialData }: Props) {
  const [formData, setFormData] = useState<Partial<BirthData>>({
    name: initialData?.name || '',
    birth_datetime: initialData?.birth_datetime || '',
    latitude: initialData?.latitude,
    longitude: initialData?.longitude,
    timezone: initialData?.timezone || '',
    location_name: initialData?.location_name || '',
    ayanamsa_type: normalizeAyanamsa(initialData?.ayanamsa_type),
    house_system: normalizeHouseSystem(initialData?.house_system),
  });
  
  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const [showValidation, setShowValidation] = useState(false);

  const validationErrors = useMemo(() => {
    const errors: string[] = [];
    if (!formData.name) errors.push('Name is required');
    if (!formData.birth_datetime) errors.push('Birth date and time is required');
    if (formData.latitude === undefined || formData.latitude === null) errors.push('Location is required (latitude missing)');
    if (formData.longitude === undefined || formData.longitude === null) errors.push('Location is required (longitude missing)');
    if (formData.timezone && !isValidIANATimezone(formData.timezone)) errors.push('Invalid timezone — please re-select your birth location');
    return errors;
  }, [formData]);
  const isFormValid = validationErrors.length === 0;
  
  // Update form when initialData changes (e.g. when profile is loaded)
  useEffect(() => {
    if (initialData) {
      setFormData({
        name: initialData.name || '',
        birth_datetime: initialData.birth_datetime || '',
        latitude: initialData.latitude,
        longitude: initialData.longitude,
        timezone: initialData.timezone || '',
        location_name: initialData.location_name || '',
        ayanamsa_type: normalizeAyanamsa(initialData.ayanamsa_type),
        house_system: normalizeHouseSystem(initialData.house_system),
      });
    }
  }, [initialData]);
  
  const handleChange = (field: keyof BirthData, value: any) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };
  
  const handleLocationSelect = (location: {
    name: string;
    latitude: number;
    longitude: number;
    timezone: string;
  }) => {
    setFormData((prev) => ({
      ...prev,
      location_name: location.name,
      latitude: location.latitude,
      longitude: location.longitude,
      timezone: location.timezone,
    }));
  };
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setShowValidation(true);

    if (!isFormValid) {
      return;
    }

    onSubmit(formData as BirthData);
  };
  
  const handleSaveProfile = async () => {
    if (!formData.name || !formData.birth_datetime || !formData.latitude || !formData.longitude) {
      setSaveMessage({ type: 'error', text: 'Please fill all required fields before saving' });
      return;
    }
    
    setSaving(true);
    setSaveMessage(null);
    
    try {
      await profilesAPI.create(formData as BirthData);
      setSaveMessage({ type: 'success', text: `Profile "${formData.name}" saved successfully!` });
      setTimeout(() => setSaveMessage(null), 3000);
    } catch (error) {
      setSaveMessage({ type: 'error', text: 'Failed to save profile' });
    } finally {
      setSaving(false);
    }
  };
  
  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Enter Birth Details
      </Typography>
      
      <Box component="form" onSubmit={handleSubmit} sx={{ mt: 2 }}>
        <TextField
          fullWidth
          label="Name"
          required
          value={formData.name}
          onChange={(e) => handleChange('name', e.target.value)}
          sx={{ mb: 2 }}
        />
        
        <TextField
          fullWidth
          label="Birth Date & Time"
          type="datetime-local"
          required
          value={formData.birth_datetime?.slice(0, 16)}
          onChange={(e) => handleChange('birth_datetime', e.target.value)}
          InputLabelProps={{ shrink: true }}
          sx={{ mb: 2 }}
        />
        
        <LocationSearch onSelect={handleLocationSelect} />
        
        {formData.location_name && (
          <Box sx={{ mt: 2, p: 2, bgcolor: 'action.hover', borderRadius: 1 }}>
            <Typography variant="body2">
              <strong>Selected:</strong> {formData.location_name}
            </Typography>
            <Typography variant="caption">
              Lat: {formData.latitude?.toFixed(4)}, Lon: {formData.longitude?.toFixed(4)}
            </Typography>
            <Typography variant="caption" display="block">
              Timezone: {formatTimezoneDisplay(formData.timezone || '')}
            </Typography>
          </Box>
        )}
        
        <FormControl fullWidth sx={{ mt: 2 }}>
          <InputLabel>Ayanamsa</InputLabel>
          <Select
            value={formData.ayanamsa_type}
            label="Ayanamsa"
            onChange={(e) => handleChange('ayanamsa_type', e.target.value)}
          >
            <MenuItem value="Lahiri">Lahiri</MenuItem>
            <MenuItem value="Raman">Raman</MenuItem>
            <MenuItem value="KP">KP</MenuItem>
            <MenuItem value="Yukteshwar">Yukteshwar</MenuItem>
          </Select>
        </FormControl>
        
        <FormControl fullWidth sx={{ mt: 2 }}>
          <InputLabel>House System</InputLabel>
          <Select
            value={formData.house_system}
            label="House System"
            onChange={(e) => handleChange('house_system', e.target.value)}
          >
            <MenuItem value="Whole Sign">Whole Sign</MenuItem>
            <MenuItem value="Equal House">Equal House</MenuItem>
            <MenuItem value="Placidus">Placidus</MenuItem>
          </Select>
        </FormControl>
        
        <TextField
          fullWidth
          label="Varshaphal Year (optional)"
          type="number"
          value={formData.varshaphal_year || new Date().getFullYear()}
          onChange={(e) => handleChange('varshaphal_year', parseInt(e.target.value))}
          helperText="Year for Varshaphal (Solar Return) calculations"
          sx={{ mt: 2 }}
        />
        
        {saveMessage && (
          <Alert severity={saveMessage.type} sx={{ mt: 2 }}>
            {saveMessage.text}
          </Alert>
        )}

        {showValidation && validationErrors.length > 0 && (
          <Alert severity="warning" sx={{ mt: 2 }}>
            {validationErrors.join('. ')}
          </Alert>
        )}

        <Box sx={{ mt: 3, display: 'flex', gap: 2 }}>
          <Button
            variant="outlined"
            size="large"
            startIcon={saving ? <CircularProgress size={20} /> : <SaveIcon />}
            onClick={handleSaveProfile}
            disabled={saving || !isFormValid}
            sx={{ flex: 1 }}
          >
            {saving ? 'Saving...' : 'Save Profile'}
          </Button>

          <Button
            type="submit"
            variant="contained"
            size="large"
            disabled={!isFormValid}
            sx={{ flex: 2 }}
          >
            Calculate Chart
          </Button>
        </Box>
      </Box>
    </Paper>
  );
}
