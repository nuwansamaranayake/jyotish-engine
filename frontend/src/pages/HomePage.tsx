import { Container, Typography, Button } from '@mui/material';
import { Link } from 'react-router-dom';

export default function HomePage() {
  return (
    <Container maxWidth="md" sx={{ mt: 8 }}>
      <Typography variant="h3" gutterBottom>
        Welcome to Jyotish Engine
      </Typography>
      <Typography variant="body1" paragraph>
        Open Source Vedic Astrology Calculator
      </Typography>
      <Button variant="contained" component={Link} to="/dashboard">
        Get Started
      </Button>
    </Container>
  );
}
