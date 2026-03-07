import { Box, AppBar, Toolbar, Typography, IconButton, Drawer, List, ListItem, ListItemIcon, ListItemText, ListSubheader, Divider, alpha, useTheme } from '@mui/material';
import { Link } from 'react-router-dom';
import { Menu as MenuIcon, Home as HomeIcon, Dashboard as DashboardIcon } from '@mui/icons-material';
import { useState } from 'react';
import { moduleRegistry } from '@/core/registry/ModuleRegistry';
import { useBirthData } from '@/core/contexts/BirthDataContext';
import ThemeToggle from './ThemeToggle';

const DRAWER_WIDTH = 280;

export function AppLayout({ children }: { children: React.ReactNode }) {
  const [drawerOpen, setDrawerOpen] = useState(true);
  const { birthData } = useBirthData();
  const navigationItems = moduleRegistry.getNavigationItems();
  const canNavigate = true; // allow menu access; individual pages redirect if needed
  const theme = useTheme();
  
  // Group by category
  const grouped = navigationItems.reduce((acc, item) => {
    if (!acc[item.category]) acc[item.category] = [];
    acc[item.category].push(item);
    return acc;
  }, {} as Record<string, typeof navigationItems>);
  
  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      {/* Header */}
      <AppBar 
        position="fixed" 
        sx={{ 
          zIndex: (theme) => theme.zIndex.drawer + 1,
          background: `linear-gradient(135deg, ${theme.palette.primary.dark} 0%, ${theme.palette.primary.main} 50%, ${theme.palette.secondary.dark} 100%)`,
          boxShadow: `0 4px 20px ${alpha(theme.palette.primary.main, 0.4)}`,
        }}
      >
        <Toolbar sx={{ minHeight: '72px !important' }}>
          <IconButton
            color="inherit"
            edge="start"
            onClick={() => setDrawerOpen(!drawerOpen)}
            sx={{ mr: 2 }}
          >
            <MenuIcon />
          </IconButton>
          
          {/* Title on Left */}
          <Box sx={{ display: 'flex', alignItems: 'center', flexGrow: 1 }}>
            <Box>
              <Typography 
                variant="h5" 
                sx={{ 
                  fontWeight: 700,
                  background: `linear-gradient(45deg, ${theme.palette.secondary.light}, ${theme.palette.secondary.main})`,
                  backgroundClip: 'text',
                  WebkitBackgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                  textShadow: '0 0 20px rgba(212, 165, 116, 0.3)',
                }}
              >
                Jyotish Engine
              </Typography>
              <Typography
                variant="caption"
                sx={{
                  color: alpha('#fff', 0.7),
                  letterSpacing: '0.1em',
                  textTransform: 'uppercase',
                }}
              >
                Open Source Vedic Astrology Calculator
              </Typography>
            </Box>
          </Box>
          
          {birthData && (
            <Typography 
              variant="body2" 
              sx={{ 
                mr: 3,
                px: 2,
                py: 0.5,
                borderRadius: 1,
                background: alpha(theme.palette.secondary.main, 0.2),
                border: `1px solid ${alpha(theme.palette.secondary.main, 0.3)}`,
                fontWeight: 500,
              }}
            >
              {birthData.name}
            </Typography>
          )}
          
          <ThemeToggle />
          
          {/* Logo on Right */}
          <Box
            component="img"
            src="/assets/images/jyotish-engine-logo.png"
            alt="Jyotish Engine Logo"
            sx={{
              height: 56,
              width: 56,
              ml: 2,
              filter: 'drop-shadow(0 0 12px rgba(212, 165, 116, 0.7))',
              transition: 'all 0.4s ease',
              '&:hover': {
                transform: 'scale(1.1) rotate(360deg)',
                filter: 'drop-shadow(0 0 16px rgba(212, 165, 116, 0.9))',
              },
            }}
            onError={(e) => {
              // Fallback if image doesn't load
              e.currentTarget.style.display = 'none';
            }}
          />
        </Toolbar>
      </AppBar>
      
      {/* Sidebar */}
      <Drawer
        variant="persistent"
        open={drawerOpen}
        sx={{
          width: DRAWER_WIDTH,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: DRAWER_WIDTH,
            boxSizing: 'border-box',
            background: theme.palette.mode === 'dark' 
              ? `linear-gradient(180deg, ${theme.palette.background.paper} 0%, ${alpha(theme.palette.background.default, 0.95)} 100%)`
              : theme.palette.background.paper,
            borderRight: `1px solid ${alpha(theme.palette.primary.main, 0.1)}`,
          },
        }}
      >
        <Toolbar />
        <Box sx={{ overflow: 'auto' }}>
          <List>
            <ListItem button component={Link} to="/">
              <ListItemIcon><HomeIcon /></ListItemIcon>
              <ListItemText primary="Home" />
            </ListItem>
            <ListItem button component={Link} to="/dashboard">
              <ListItemIcon><DashboardIcon /></ListItemIcon>
              <ListItemText primary="Dashboard" />
            </ListItem>
          </List>
          
          <Divider />
          
          {/* Dynamic navigation from modules */}
          {Object.entries(grouped).map(([category, items]) => (
            <List key={category}>
              <ListSubheader>{category.toUpperCase()}</ListSubheader>
              {items.map((item) => (
                <ListItem 
                  key={item.id} 
                  button 
                  component={canNavigate ? Link : 'div'} 
                  to={canNavigate ? item.path : undefined}
                  disabled={!canNavigate}
                  sx={{
                    opacity: canNavigate ? 1 : 0.5,
                    cursor: canNavigate ? 'pointer' : 'not-allowed',
                    '&:hover': {
                      backgroundColor: canNavigate ? 'action.hover' : 'transparent'
                    }
                  }}
                >
                  <ListItemText 
                    primary={item.label}
                    primaryTypographyProps={{
                      color: canNavigate ? 'textPrimary' : 'textSecondary'
                    }}
                  />
                </ListItem>
              ))}
            </List>
          ))}
        </Box>
      </Drawer>
      
      {/* Main content */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: 3,
          width: { sm: `calc(100% - ${DRAWER_WIDTH}px)` },
          ml: drawerOpen ? 0 : `-${DRAWER_WIDTH}px`,
          transition: (theme) => theme.transitions.create(['margin'], {
            easing: theme.transitions.easing.sharp,
            duration: theme.transitions.duration.leavingScreen,
          }),
        }}
      >
        <Toolbar />
        {children}
      </Box>
    </Box>
  );
}
