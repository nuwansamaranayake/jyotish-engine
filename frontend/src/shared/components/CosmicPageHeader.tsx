import React from 'react';
import { Paper, Typography, Stack, Box, useTheme, alpha } from '@mui/material';

interface CosmicPageHeaderProps {
  title: string;
  subtitle: string;
  icon: React.ReactElement;
  userName?: string;
}

export function CosmicPageHeader({ title, subtitle, icon, userName }: CosmicPageHeaderProps) {
  const theme = useTheme();

  return (
    <Paper
      elevation={0}
      sx={{
        background: `linear-gradient(135deg, ${theme.palette.primary.dark} 0%, ${theme.palette.primary.main} 50%, ${theme.palette.secondary.dark} 100%)`,
        color: 'white',
        p: 4,
        mb: 3,
        borderRadius: 2,
        position: 'relative',
        overflow: 'hidden',
        boxShadow: `0 8px 32px ${alpha(theme.palette.primary.main, 0.3)}`,
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: `radial-gradient(circle at 20% 50%, ${alpha(theme.palette.secondary.light, 0.2)} 0%, transparent 50%),
                       radial-gradient(circle at 80% 50%, ${alpha(theme.palette.primary.light, 0.2)} 0%, transparent 50%)`,
          pointerEvents: 'none',
        },
      }}
    >
      <Stack direction="row" spacing={3} alignItems="center" sx={{ position: 'relative', zIndex: 1 }}>
        {/* Logo - Floating on the left with mystical glow */}
        <Box
          sx={{
            position: 'absolute',
            left: -30,
            top: '50%',
            transform: 'translateY(-50%)',
            width: 160,
            height: 160,
            opacity: 0.18,
            filter: 'blur(3px)',
          }}
        >
          <Box
            component="img"
            src="/assets/images/jyotish-engine-logo.png"
            alt=""
            sx={{
              width: '100%',
              height: '100%',
              objectFit: 'contain',
            }}
            onError={(e) => {
              e.currentTarget.style.display = 'none';
            }}
          />
        </Box>

        {/* Icon container */}
        <Box
          sx={{
            width: 72,
            height: 72,
            borderRadius: '50%',
            background: alpha('#fff', 0.1),
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            border: `2px solid ${alpha(theme.palette.secondary.light, 0.5)}`,
            boxShadow: `0 0 20px ${alpha(theme.palette.secondary.main, 0.4)}`,
          }}
        >
          {React.cloneElement(icon, { 
            sx: { fontSize: 44, color: theme.palette.secondary.light } 
          })}
        </Box>

        {/* Title and subtitle */}
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="h3" fontWeight="bold" sx={{ mb: 0.5 }}>
            {title}
          </Typography>
          <Typography variant="body1" sx={{ opacity: 0.9, letterSpacing: '0.05em' }}>
            {subtitle}
          </Typography>
          {userName && (
            <Typography 
              variant="body2" 
              sx={{ 
                mt: 1,
                opacity: 0.8,
                fontStyle: 'italic',
                color: theme.palette.secondary.light,
              }}
            >
              Birth Chart for: {userName}
            </Typography>
          )}
        </Box>

        {/* Logo - Right side */}
        <Box
          sx={{
            width: 100,
            height: 100,
            position: 'relative',
            flexShrink: 0,
          }}
        >
          <Box
            component="img"
            src="/assets/images/jyotish-engine-logo.png"
            alt="Jyotish Engine"
            sx={{
              width: '100%',
              height: '100%',
              objectFit: 'contain',
              filter: 'drop-shadow(0 0 16px rgba(212, 165, 116, 0.7))',
            }}
            onError={(e) => {
              e.currentTarget.style.display = 'none';
            }}
          />
        </Box>
      </Stack>
    </Paper>
  );
}
