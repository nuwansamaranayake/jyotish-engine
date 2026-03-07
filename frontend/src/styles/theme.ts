import { createTheme } from '@mui/material/styles';

// Jyotish Engine Color Palette
const cosmicColors = {
  darkCharcoal: '#2B2D31',
  deepCrimson: '#8B1A1A',
  ruby: '#C92A2A',
  burntOrange: '#D94F30',
  copper: '#C87941',
  gold: '#D4A574',
  brightGold: '#E8B96E',
  warmGold: '#F4D19B',
  lightCream: '#FFF4E6',
  shadowBlack: '#1A1B1E',
};

export const lightTheme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: cosmicColors.ruby,
      light: cosmicColors.burntOrange,
      dark: cosmicColors.deepCrimson,
    },
    secondary: {
      main: cosmicColors.gold,
      light: cosmicColors.brightGold,
      dark: cosmicColors.copper,
    },
    background: {
      default: cosmicColors.lightCream,
      paper: '#FFFFFF',
    },
    error: {
      main: cosmicColors.deepCrimson,
    },
    warning: {
      main: cosmicColors.burntOrange,
    },
    info: {
      main: cosmicColors.copper,
    },
    success: {
      main: '#2E7D32',
    },
  },
  typography: {
    fontFamily: '"Inter", "Cinzel", "Helvetica", "Arial", sans-serif',
    h1: { fontWeight: 700 },
    h2: { fontWeight: 700 },
    h3: { fontWeight: 600 },
    h4: { fontWeight: 600 },
    h5: { fontWeight: 500 },
    h6: { fontWeight: 500 },
  },
});

export const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: cosmicColors.ruby,
      light: cosmicColors.burntOrange,
      dark: cosmicColors.deepCrimson,
    },
    secondary: {
      main: cosmicColors.gold,
      light: cosmicColors.brightGold,
      dark: cosmicColors.copper,
    },
    background: {
      default: cosmicColors.shadowBlack,
      paper: cosmicColors.darkCharcoal,
    },
    error: {
      main: cosmicColors.ruby,
    },
    warning: {
      main: cosmicColors.burntOrange,
    },
    info: {
      main: cosmicColors.copper,
    },
    success: {
      main: '#66BB6A',
    },
    text: {
      primary: '#FFFFFF',
      secondary: 'rgba(255, 255, 255, 0.7)',
    },
  },
  typography: {
    fontFamily: '"Inter", "Cinzel", "Helvetica", "Arial", sans-serif',
    h1: { fontWeight: 700 },
    h2: { fontWeight: 700 },
    h3: { fontWeight: 600 },
    h4: { fontWeight: 600 },
    h5: { fontWeight: 500 },
    h6: { fontWeight: 500 },
  },
});
