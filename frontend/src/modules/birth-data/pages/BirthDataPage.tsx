import { Container, Typography, Box } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { useState } from 'react';
import { BirthDataForm } from '../components/BirthDataForm';
import { SavedProfiles } from '../components/SavedProfiles';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import type { BirthData, Profile } from '@/shared/types';

export default function BirthDataPage() {
  const navigate = useNavigate();
  const { setBirthData } = useBirthData();
  const [selectedProfile, setSelectedProfile] = useState<Profile | null>(null);
  
  const handleSubmit = (data: BirthData) => {
    setBirthData(data);
    navigate('/dashboard');
  };
  
  const handleProfileSelect = (profile: Profile) => {
    // Load selected profile as initial data
    setSelectedProfile(profile);
  };
  
  return (
    <Container maxWidth="md">
      <Typography variant="h4" gutterBottom>
        Birth Data
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Enter birth details or load a saved profile.
      </Typography>
      
      {/* Load Profile Button */}
      <SavedProfiles onSelect={handleProfileSelect} />
      
      {/* Birth Data Form */}
      <BirthDataForm onSubmit={handleSubmit} initialData={selectedProfile || undefined} />
    </Container>
  );
}
