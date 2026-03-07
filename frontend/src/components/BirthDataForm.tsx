/**
 * Birth Data Form Component
 */

import { useState } from 'react';
import { geocodingService } from '../services/geocoding';
import { storageService, type BirthDataProfile } from '../services/storageService';
import { d1ChartAPI, formatBirthDataForAPI } from '../services/api';
import type { ChartResponse } from '../types/chart.types';
import SavedProfiles from './SavedProfiles';
import ChartDisplay from './ChartDisplay';

// Define types inline to avoid import issues
interface LocationResult {
  name: string;
  latitude: number;
  longitude: number;
  timezone: string;
  country: string;
}

interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
}

interface BirthDataFormProps {
  onSubmit?: (birthData: BirthData) => void;
}

export default function BirthDataForm({ onSubmit }: BirthDataFormProps) {
  const [formData, setFormData] = useState({
    name: '',
    birth_date: '',
    birth_time: '',
    location_name: '',
    latitude: 0,
    longitude: 0,
    timezone: 'UTC',
    ayanamsa_type: 'LAHIRI',
    house_system: 'W',
  });

  const [locationQuery, setLocationQuery] = useState('');
  const [locationResults, setLocationResults] = useState<LocationResult[]>([]);
  const [showLocationDropdown, setShowLocationDropdown] = useState(false);
  const [isSearching, setIsSearching] = useState(false);
  const [saveProfile, setSaveProfile] = useState(true);
  const [includeVarshaphal, setIncludeVarshaphal] = useState(false);
  const [varshaphalYear, setVarshaphalYear] = useState(new Date().getFullYear());
  const [generatedChart, setGeneratedChart] = useState<ChartResponse | null>(null);
  const [profilesKey, setProfilesKey] = useState(0); // Force re-render of SavedProfiles
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleLocationSearch = async (query: string) => {
    setLocationQuery(query);
    
    if (query.length < 3) {
      setLocationResults([]);
      setShowLocationDropdown(false);
      return;
    }

    setIsSearching(true);
    setShowLocationDropdown(true);

    try {
      const results = await geocodingService.searchLocations(query);
      setLocationResults(results);
    } catch (error) {
      console.error('Location search failed:', error);
      setLocationResults([]);
    } finally {
      setIsSearching(false);
    }
  };

  const handleLocationSelect = (location: LocationResult) => {
    setFormData({
      ...formData,
      location_name: location.name,
      latitude: location.latitude,
      longitude: location.longitude,
      timezone: location.timezone,
    });
    setLocationQuery(location.name);
    setShowLocationDropdown(false);
  };

  const handleLoadProfile = (profile: BirthDataProfile) => {
    setFormData({
      name: profile.name,
      birth_date: profile.birth_date,
      birth_time: profile.birth_time,
      location_name: profile.location_name,
      latitude: profile.latitude,
      longitude: profile.longitude,
      timezone: profile.timezone,
      ayanamsa_type: profile.ayanamsa_type,
      house_system: profile.house_system,
    });
    setLocationQuery(profile.location_name);
    
    // Scroll to form
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsGenerating(true);
    
    try {
      // Save profile if checkbox is checked
      if (saveProfile) {
        const saved = storageService.saveProfile({
          name: formData.name,
          birth_date: formData.birth_date,
          birth_time: formData.birth_time,
          location_name: formData.location_name,
          latitude: formData.latitude,
          longitude: formData.longitude,
          timezone: formData.timezone,
          ayanamsa_type: formData.ayanamsa_type,
          house_system: formData.house_system,
        });
        
        if (saved) {
          // Force SavedProfiles to re-render
          setProfilesKey(prev => prev + 1);
        }
      }
      
      // Combine date and time into ISO 8601 format
      // IMPORTANT: We want to send the LOCAL time, not convert it to UTC here
      // The backend will handle the timezone conversion using pytz
      const birthDatetime = `${formData.birth_date}T${formData.birth_time}:00`;
      
      const birthData: any = {
        name: formData.name,
        birth_datetime: birthDatetime,
        latitude: formData.latitude,
        longitude: formData.longitude,
        location_name: formData.location_name,
        timezone: formData.timezone,
        ayanamsa_type: formData.ayanamsa_type,
      };
      
      // Add Varshaphal parameters if enabled
      if (includeVarshaphal) {
        birthData.include_varshaphal = true;
        birthData.varshaphal_year = varshaphalYear;
      }

      console.log('Submitting birth data...', birthData);
      
      // If onSubmit prop is provided, use it (for comprehensive chart)
      if (onSubmit) {
        onSubmit(birthData);
        return;
      }
      
      // Otherwise, use the new D1 chart API
      const chartResponse = await d1ChartAPI.generate(birthData);
      
      console.log('Chart generated successfully:', chartResponse.chart_id);
      setGeneratedChart(chartResponse);
      
      // Scroll to chart display
      setTimeout(() => {
        document.getElementById('chart-display')?.scrollIntoView({ behavior: 'smooth' });
      }, 100);
      
    } catch (err: any) {
      console.error('Chart generation failed:', err);
      setError(
        err.response?.data?.detail || 
        err.message || 
        'Failed to generate chart. Please try again.'
      );
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <div style={{ maxWidth: '600px', margin: '0 auto', padding: '20px' }}>
      <h1 style={{ fontSize: '2rem', fontWeight: 'bold', marginBottom: '2rem', textAlign: 'center' }}>
        🌟 Create Birth Chart
      </h1>

      {/* Saved Profiles Component */}
      <SavedProfiles key={profilesKey} onLoadProfile={handleLoadProfile} />

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        {/* Name Input */}
        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
            Name
          </label>
          <input
            type="text"
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            required
            placeholder="Enter full name"
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              fontSize: '1rem',
            }}
          />
        </div>

        {/* Date Input */}
        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
            Date of Birth
          </label>
          <input
            type="date"
            value={formData.birth_date}
            onChange={(e) => setFormData({ ...formData, birth_date: e.target.value })}
            required
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              fontSize: '1rem',
            }}
          />
        </div>

        {/* Time Input */}
        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
            Time of Birth
          </label>
          <input
            type="time"
            value={formData.birth_time}
            onChange={(e) => setFormData({ ...formData, birth_time: e.target.value })}
            required
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              fontSize: '1rem',
            }}
          />
        </div>

        {/* Location Search */}
        <div style={{ position: 'relative' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
            Birth Location
          </label>
          <input
            type="text"
            value={locationQuery}
            onChange={(e) => handleLocationSearch(e.target.value)}
            placeholder="Start typing location..."
            required
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              fontSize: '1rem',
            }}
          />

          {/* Location Dropdown */}
          {showLocationDropdown && (
            <div
              style={{
                position: 'absolute',
                top: '100%',
                left: 0,
                right: 0,
                backgroundColor: 'white',
                border: '1px solid #d1d5db',
                borderRadius: '0.5rem',
                marginTop: '0.25rem',
                maxHeight: '200px',
                overflowY: 'auto',
                zIndex: 10,
                boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
              }}
            >
              {isSearching && (
                <div style={{ padding: '1rem', textAlign: 'center', color: '#6b7280' }}>
                  Searching...
                </div>
              )}

              {!isSearching && locationResults.length === 0 && (
                <div style={{ padding: '1rem', textAlign: 'center', color: '#6b7280' }}>
                  No locations found
                </div>
              )}

              {!isSearching && locationResults.map((location, index) => (
                <div
                  key={index}
                  onClick={() => handleLocationSelect(location)}
                  style={{
                    padding: '0.75rem',
                    cursor: 'pointer',
                    borderBottom: index < locationResults.length - 1 ? '1px solid #e5e7eb' : 'none',
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.backgroundColor = '#f3f4f6';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.backgroundColor = 'white';
                  }}
                >
                  <div style={{ fontSize: '0.875rem' }}>{location.name}</div>
                  <div style={{ fontSize: '0.75rem', color: '#6b7280' }}>
                    {location.timezone}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Coordinates Display */}
        {formData.latitude !== 0 && (
          <div style={{ fontSize: '0.875rem', color: '#6b7280' }}>
            <strong>Coordinates:</strong> {formData.latitude.toFixed(4)}°N, {formData.longitude.toFixed(4)}°E
            <br />
            <strong>Timezone:</strong> {formData.timezone}
          </div>
        )}

        {/* Ayanamsa Selection */}
        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
            Ayanamsa
          </label>
          <select
            value={formData.ayanamsa_type}
            onChange={(e) => setFormData({ ...formData, ayanamsa_type: e.target.value })}
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              fontSize: '1rem',
            }}
          >
            <option value="LAHIRI">Lahiri (Default)</option>
            <option value="RAMAN">Raman</option>
            <option value="KRISHNAMURTI">Krishnamurti (KP)</option>
            <option value="YUKTESHWAR">Yukteshwar</option>
          </select>
        </div>

        {/* House System Selection */}
        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
            House System
          </label>
          <select
            value={formData.house_system}
            onChange={(e) => setFormData({ ...formData, house_system: e.target.value })}
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              fontSize: '1rem',
            }}
          >
            <option value="W">Whole Sign (Default)</option>
            <option value="E">Equal House</option>
            <option value="P">Placidus</option>
          </select>
        </div>

        {/* Varshaphal (Annual Chart) Checkbox */}
        <div>
          <label style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '0.5rem',
            cursor: 'pointer',
            padding: '0.75rem',
            backgroundColor: '#fef3c7',
            borderRadius: '0.5rem',
            border: '1px solid #fde68a',
          }}>
            <input
              type="checkbox"
              checked={includeVarshaphal}
              onChange={(e) => setIncludeVarshaphal(e.target.checked)}
              style={{ width: '1.25rem', height: '1.25rem', cursor: 'pointer' }}
            />
            <span style={{ fontSize: '0.875rem', fontWeight: '500' }}>
              📅 Include Varshaphal (Annual Chart)
            </span>
          </label>
          
          {includeVarshaphal && (
            <div style={{ marginTop: '0.5rem', paddingLeft: '2rem' }}>
              <label style={{ display: 'block', marginBottom: '0.25rem', fontSize: '0.75rem', fontWeight: '500', color: '#92400e' }}>
                Year for Annual Predictions:
              </label>
              <input
                type="number"
                value={varshaphalYear}
                onChange={(e) => setVarshaphalYear(parseInt(e.target.value))}
                min={1900}
                max={2100}
                style={{
                  width: '120px',
                  padding: '0.5rem',
                  border: '1px solid #fde68a',
                  borderRadius: '0.375rem',
                  fontSize: '0.875rem',
                }}
              />
              <div style={{ marginTop: '0.25rem', fontSize: '0.7rem', color: '#78350f' }}>
                ℹ️ Solar return chart for year-specific predictions
              </div>
            </div>
          )}
        </div>

        {/* Save Profile Checkbox */}
        <div>
          <label style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '0.5rem',
            cursor: 'pointer',
            padding: '0.75rem',
            backgroundColor: '#f9fafb',
            borderRadius: '0.5rem',
            border: '1px solid #e5e7eb',
          }}>
            <input
              type="checkbox"
              checked={saveProfile}
              onChange={(e) => setSaveProfile(e.target.checked)}
              style={{ width: '1.25rem', height: '1.25rem', cursor: 'pointer' }}
            />
            <span style={{ fontSize: '0.875rem', fontWeight: '500' }}>
              💾 Save this profile for later use
            </span>
          </label>
        </div>

        {/* Error Message */}
        {error && (
          <div style={{
            padding: '1rem',
            backgroundColor: '#fee2e2',
            border: '1px solid #fecaca',
            borderRadius: '0.5rem',
            color: '#991b1b',
            fontSize: '0.875rem',
          }}>
            <strong>❌ Error:</strong> {error}
          </div>
        )}

        {/* Submit Button */}
        <button
          type="submit"
          disabled={isGenerating}
          style={{
            width: '100%',
            padding: '1rem',
            backgroundColor: isGenerating ? '#9ca3af' : '#3b82f6',
            color: 'white',
            border: 'none',
            borderRadius: '0.5rem',
            fontSize: '1rem',
            fontWeight: '600',
            cursor: isGenerating ? 'not-allowed' : 'pointer',
            transition: 'background-color 0.2s',
            opacity: isGenerating ? 0.7 : 1,
          }}
          onMouseEnter={(e) => {
            if (!isGenerating) {
              e.currentTarget.style.backgroundColor = '#2563eb';
            }
          }}
          onMouseLeave={(e) => {
            if (!isGenerating) {
              e.currentTarget.style.backgroundColor = '#3b82f6';
            }
          }}
        >
          {isGenerating ? '⏳ Processing...' : onSubmit ? '🚀 Generate Comprehensive Chart' : '🌟 Generate Birth Chart'}
        </button>
      </form>

      {/* Info Box */}
      <div
        style={{
          marginTop: '2rem',
          padding: '1rem',
          backgroundColor: '#f0f9ff',
          border: '1px solid #bae6fd',
          borderRadius: '0.5rem',
          fontSize: '0.875rem',
          color: '#0c4a6e',
        }}
      >
        <strong>📍 Location Search:</strong> Using OpenStreetMap (free). Type at least 3 characters to search.
        <br />
        <strong>🕐 Timezone:</strong> Automatically detected from your selected location.
      </div>

      {/* Chart Display */}
      {generatedChart && (
        <div id="chart-display">
          <ChartDisplay birthData={generatedChart} />
        </div>
      )}
    </div>
  );
}
