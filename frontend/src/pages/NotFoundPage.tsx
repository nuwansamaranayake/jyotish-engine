import { Container, Typography, Button } from '@mui/material';
import { Link } from 'react-router-dom';

export default function NotFoundPage() {
  return (
    <Container sx={{ mt: 8, textAlign: 'center' }}>
      <Typography variant="h1">404</Typography>
      <Typography variant="h5">Page Not Found</Typography>
      <Button component={Link} to="/" sx={{ mt: 2 }}>
        Go Home
      </Button>
    </Container>
  );
}
